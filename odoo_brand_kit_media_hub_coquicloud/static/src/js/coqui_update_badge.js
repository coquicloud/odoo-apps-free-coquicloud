/* Coqui Cloud Module Hub — Non-Intrusive Backend Update Badge (Odoo 17-20 Vanilla JS) */
(function () {
    "use strict";
    if (window.__coquiUpdBadgeBooted) return;
    window.__coquiUpdBadgeBooted = true;

    var CACHE_KEY = "coqui_hub_upd_status_v2";
    var CACHE_TTL_MS = 5 * 60 * 1000;
    var statusMap = null;
    var observerStarted = false;

    function readCache() {
        try {
            var raw = sessionStorage.getItem(CACHE_KEY);
            if (!raw) return null;
            var obj = JSON.parse(raw);
            if (!obj || (Date.now() - obj.ts) > CACHE_TTL_MS) return null;
            return obj.modules || null;
        } catch (e) {
            return null;
        }
    }

    function writeCache(modules) {
        try {
            sessionStorage.setItem(CACHE_KEY, JSON.stringify({ ts: Date.now(), modules: modules }));
        } catch (e) {}
    }

    function decorateMenus() {
        if (!statusMap) return;
        Object.keys(statusMap).forEach(function (tech) {
            var info = statusMap[tech];
            if (!info || !info.update_available) return;
            var tip = "Update available: v" + (info.latest_version || "");
            (info.config_menu_xmlids || []).forEach(function (xmlid) {
                document.querySelectorAll('[data-menu-xmlid="' + xmlid + '"]').forEach(function (el) {
                    if (!el.querySelector(".coqui-upd-dot")) {
                        var dot = document.createElement("span");
                        dot.className = "coqui-upd-dot";
                        dot.setAttribute("title", tip);
                        el.appendChild(dot);
                    }
                });
            });
            (info.item_menu_xmlids || []).forEach(function (xmlid) {
                document.querySelectorAll('[data-menu-xmlid="' + xmlid + '"]').forEach(function (el) {
                    if (!el.querySelector(".coqui-upd-pill")) {
                        var pill = document.createElement("span");
                        pill.className = "coqui-upd-pill";
                        pill.textContent = "NEW";
                        pill.setAttribute("title", tip);
                        el.appendChild(pill);
                    }
                });
            });
        });
    }

    function startObserver() {
        if (observerStarted || !document.body) return;
        observerStarted = true;
        var rafPending = false;
        var mo = new MutationObserver(function () {
            if (rafPending) return;
            rafPending = true;
            requestAnimationFrame(function () {
                rafPending = false;
                decorateMenus();
            });
        });
        mo.observe(document.body, { childList: true, subtree: true });
        decorateMenus();
    }

    function boot() {
        if (!document.body || !document.body.classList.contains("o_web_client")) return;
        var cached = readCache();
        if (cached) {
            statusMap = cached;
            startObserver();
            return;
        }
        fetch("/coqui-hub/api/update-status", { credentials: "same-origin" })
            .then(function (r) { return r.ok ? r.json() : null; })
            .then(function (data) {
                if (!data || !data.modules) return;
                statusMap = data.modules;
                writeCache(statusMap);
                startObserver();
            })
            .catch(function () {});
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", function () { setTimeout(boot, 800); });
    } else {
        setTimeout(boot, 800);
    }
})();
