(function () {
  "use strict";

  var REFRESH_MS = 15000;

  function byId(id) {
    return document.getElementById(id);
  }

  function setText(id, value) {
    byId(id).textContent = value;
  }

  // Parses JSON even for non-2xx replies (/health answers 503 with a JSON body when degraded).
  function getJson(url) {
    return fetch(url, { cache: "no-store" }).then(function (response) {
      return response.json().then(function (body) {
        return { status: response.status, body: body };
      });
    });
  }

  function formatTime(iso) {
    var date = new Date(iso);
    if (isNaN(date.getTime())) {
      return String(iso);
    }
    return date.toLocaleString("en-GB", { hour12: false });
  }

  function setState(state, label) {
    byId("pulse").setAttribute("data-state", state);
    setText("status-text", label);
  }

  function renderModules(modules) {
    var list = byId("modules");
    list.textContent = "";
    modules.forEach(function (name) {
      var item = document.createElement("li");
      item.textContent = name;
      list.appendChild(item);
    });
  }

  function renderHealth(health) {
    var healthy = health.status === "ok";
    setState(healthy ? "ok" : "degraded", healthy ? "يعمل بشكل سليم" : "يعمل مع مشكلة");
    setText("database", health.database === "connected" ? "متصلة" : "غير متاحة");
    setText("version", health.version);
    setText("environment", health.environment);
    setText("server-time", formatTime(health.timestamp));
  }

  function renderInfo(info) {
    setText("phase", info.current_phase);
    setText("architecture", info.architecture_version);
    setText("db-type", info.database_type);
    renderModules(info.enabled_modules);
  }

  function refresh() {
    var button = byId("refresh");
    button.disabled = true;
    return Promise.all([getJson("/health"), getJson("/api/v1/system/info")])
      .then(function (results) {
        byId("error").hidden = true;
        renderHealth(results[0].body);
        renderInfo(results[1].body);
        setText("updated", "آخر تحديث: " + new Date().toLocaleTimeString("en-GB", { hour12: false }));
      })
      .catch(function () {
        byId("error").hidden = false;
        setState("error", "لا يوجد اتصال");
      })
      .then(function () {
        button.disabled = false;
      });
  }

  byId("refresh").addEventListener("click", refresh);
  refresh();
  window.setInterval(refresh, REFRESH_MS);
})();
