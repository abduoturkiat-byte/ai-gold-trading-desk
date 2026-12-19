import pytest
from pydantic import ValidationError

from app.config import ConfigError, Settings

SECRET = "s3cretpass"


def test_defaults_when_nothing_is_set():
    s = Settings.from_env(environ={}, env_file=None)
    assert s.environment == "development"
    assert s.database_url == "sqlite:///./data/agtd.db"
    assert s.db_auto_create is True
    assert s.log_level == "INFO"
    assert s.log_format == "text"
    assert s.log_file is None
    assert s.database_type == "sqlite"
    assert s.is_production is False


def test_reads_prefixed_variables_case_insensitively_for_choices():
    s = Settings.from_env(
        environ={
            "AGTD_ENVIRONMENT": "Production",
            "AGTD_LOG_LEVEL": "debug",
            "AGTD_LOG_FORMAT": "JSON",
            "AGTD_DB_AUTO_CREATE": "false",
            "AGTD_LOG_FILE": "logs/x.log",
        },
        env_file=None,
    )
    assert s.environment == "production"
    assert s.is_production is True
    assert s.log_level == "DEBUG"
    assert s.log_format == "json"
    assert s.db_auto_create is False
    assert s.log_file == "logs/x.log"


def test_unprefixed_variables_are_ignored():
    s = Settings.from_env(environ={"LOG_LEVEL": "DEBUG", "DATABASE_URL": "mysql://x"}, env_file=None)
    assert s.log_level == "INFO"
    assert s.database_url == "sqlite:///./data/agtd.db"


def test_empty_values_are_treated_as_unset():
    s = Settings.from_env(environ={"AGTD_LOG_LEVEL": "", "AGTD_LOG_FILE": "  "}, env_file=None)
    assert s.log_level == "INFO"
    assert s.log_file is None


def test_env_file_is_loaded_and_real_environment_wins(tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text("AGTD_LOG_LEVEL=ERROR\nAGTD_ENVIRONMENT=testing\n", encoding="utf-8")
    s = Settings.from_env(environ={"AGTD_LOG_LEVEL": "WARNING"}, env_file=env_file)
    assert s.environment == "testing"  # from the file
    assert s.log_level == "WARNING"  # real environment overrides the file


def test_missing_env_file_is_not_an_error(tmp_path):
    s = Settings.from_env(environ={}, env_file=tmp_path / "does-not-exist.env")
    assert s.environment == "development"


@pytest.mark.parametrize(
    "variable,value",
    [
        ("AGTD_LOG_LEVEL", "LOUD"),
        ("AGTD_LOG_FORMAT", "xml"),
        ("AGTD_ENVIRONMENT", "staging"),
        ("AGTD_DB_AUTO_CREATE", "maybe"),
    ],
)
def test_invalid_values_raise_config_error_naming_the_variable(variable, value):
    with pytest.raises(ConfigError) as excinfo:
        Settings.from_env(environ={variable: value}, env_file=None)
    assert variable in str(excinfo.value)


def test_unsupported_database_scheme_is_rejected_without_leaking_the_password():
    with pytest.raises(ConfigError) as excinfo:
        Settings.from_env(environ={"AGTD_DATABASE_URL": f"mysql://user:{SECRET}@host/db"}, env_file=None)
    message = str(excinfo.value)
    assert "AGTD_DATABASE_URL" in message
    assert SECRET not in message
    assert excinfo.value.__cause__ is None
    assert excinfo.value.__suppress_context__ is True


def test_database_url_without_scheme_is_rejected():
    with pytest.raises(ConfigError):
        Settings.from_env(environ={"AGTD_DATABASE_URL": "not-a-url"}, env_file=None)


def test_postgresql_url_is_accepted_and_type_exposed_without_credentials():
    s = Settings(database_url=f"postgresql+psycopg://user:{SECRET}@host:5432/db")
    assert s.database_type == "postgresql"
    assert SECRET not in repr(s)
    assert SECRET not in str(s)


def test_settings_are_immutable():
    s = Settings()
    with pytest.raises(ValidationError):
        s.log_level = "DEBUG"
