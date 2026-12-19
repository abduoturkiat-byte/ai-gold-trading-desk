import json
import logging

from app.config import Settings
from app.logging_config import get_logger, reset_logging, setup_logging


def _handlers():
    return logging.getLogger("agtd").handlers


def test_text_logging_goes_to_stdout(capsys):
    setup_logging(Settings(log_level="INFO"))
    get_logger("unit").info("hello text")
    out = capsys.readouterr().out
    assert "hello text" in out
    assert "INFO" in out
    assert "agtd.unit" in out


def test_level_filtering(capsys):
    setup_logging(Settings(log_level="WARNING"))
    log = get_logger("unit")
    log.info("should not appear")
    log.warning("should appear")
    out = capsys.readouterr().out
    assert "should not appear" not in out
    assert "should appear" in out


def test_json_format_is_valid_json_with_utc_timestamp(capsys):
    setup_logging(Settings(log_level="INFO", log_format="json"))
    get_logger("unit").info("hello %s", "json")
    line = capsys.readouterr().out.strip().splitlines()[-1]
    payload = json.loads(line)
    assert payload["message"] == "hello json"
    assert payload["level"] == "INFO"
    assert payload["logger"] == "agtd.unit"
    assert payload["timestamp"].endswith("+00:00")


def test_json_format_includes_exception_details(capsys):
    setup_logging(Settings(log_level="INFO", log_format="json"))
    try:
        raise ValueError("boom")
    except ValueError:
        get_logger("unit").exception("failed")
    payload = json.loads(capsys.readouterr().out.strip().splitlines()[-1])
    assert "ValueError: boom" in payload["exception"]


def test_file_logging_creates_directory_and_writes(tmp_path):
    log_file = tmp_path / "nested" / "agtd.log"
    setup_logging(Settings(log_level="INFO", log_file=str(log_file)))
    get_logger("unit").info("to file")
    for handler in _handlers():
        handler.flush()
    assert "to file" in log_file.read_text(encoding="utf-8")


def test_setup_is_idempotent(capsys):
    settings = Settings(log_level="INFO")
    setup_logging(settings)
    setup_logging(settings)
    assert len(_handlers()) == 1
    get_logger("unit").info("only once")
    assert capsys.readouterr().out.count("only once") == 1


def test_reset_removes_managed_handlers():
    setup_logging(Settings())
    assert _handlers()
    reset_logging()
    assert not _handlers()
