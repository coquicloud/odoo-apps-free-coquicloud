/* Brand Kit & Media Hub — Vanilla JS Interactive Portal (v2.1.0) */
(function () {
    "use strict";

    function initBrandKit() {
        const root = document.querySelector(".bk-portal");
        if (!root || root.dataset.bkInit === "1") return;
        root.dataset.bkInit = "1";

        const kitId = root.dataset.kitId;
        const kitSlug = root.dataset.kitSlug || "default";
        const defaultMode = root.dataset.defaultMode || "day";
        const token = root.dataset.token || "";
        const toast = document.getElementById("bk-toast");
        let toastTimer;

        function showToast(msg) {
            if (!toast) return;
            toast.textContent = msg;
            toast.classList.add("show");
            clearTimeout(toastTimer);
            toastTimer = setTimeout(() => toast.classList.remove("show"), 2200);
        }

        // Day / Night Mode Switcher (persisted per kit slug)
        const modeBtn = document.getElementById("bk-theme-toggle");
        const dayLbl = (modeBtn && modeBtn.dataset.dayLabel) ? modeBtn.dataset.dayLabel : "Day Mode";
        const nightLbl = (modeBtn && modeBtn.dataset.nightLabel) ? modeBtn.dataset.nightLabel : "Night Mode";
        const storageKey = "bk_mode_" + kitSlug;
        function applyMode(mode, persist) {
            const isNight = mode === "night";
            root.classList.toggle("bk-mode-night", isNight);
            root.classList.toggle("bk-mode-day", !isNight);
            if (modeBtn) {
                modeBtn.textContent = isNight ? ("☀️ " + dayLbl) : ("🌙 " + nightLbl);
            }
            if (persist) {
                try { localStorage.setItem(storageKey, isNight ? "night" : "day"); } catch (e) {}
            }
        }
        let savedMode = defaultMode;
        try {
            const s = localStorage.getItem(storageKey);
            if (s === "day" || s === "night") savedMode = s;
        } catch (e) {}
        applyMode(savedMode, false);
        if (modeBtn) {
            modeBtn.addEventListener("click", () => {
                const next = root.classList.contains("bk-mode-night") ? "day" : "night";
                applyMode(next, true);
                showToast(next === "night" ? "Switched to Night Mode" : "Switched to Day Mode");
            });
        }

        function pingTrack(action, assetId) {
            try {
                fetch("/brand-kit/api/track", {
                    method: "POST",
                    headers: { "Content-Type": "application/json" },
                    body: JSON.stringify({ kit_id: kitId, asset_id: assetId || null, action, token }),
                }).catch(() => {});
            } catch (e) {}
        }

        function pauseAll(exceptEl) {
            root.querySelectorAll("video, audio").forEach((m) => {
                if (m !== exceptEl && !m.paused) {
                    try { m.pause(); } catch (e) {}
                }
            });
        }

        root.addEventListener("play", (e) => {
            if (e.target && (e.target.tagName === "VIDEO" || e.target.tagName === "AUDIO")) {
                pauseAll(e.target);
            }
        }, true);

        // Tabs + URL hash persistence
        const tabs = Array.from(root.querySelectorAll(".bk-tab-btn"));
        const panels = Array.from(root.querySelectorAll(".bk-panel"));
        const valid = new Set(tabs.map((b) => b.dataset.tab));

        function activateTab(id, pushHash) {
            if (!valid.has(id)) return;
            pauseAll(null);
            tabs.forEach((b) => {
                const on = b.dataset.tab === id;
                b.classList.toggle("active", on);
                b.setAttribute("aria-selected", on ? "true" : "false");
            });
            panels.forEach((p) => p.classList.toggle("active", p.id === "bk-panel-" + id));
            if (pushHash && location.hash !== "#" + id) {
                history.replaceState(null, "", "#" + id);
            }
        }

        tabs.forEach((btn) => btn.addEventListener("click", () => activateTab(btn.dataset.tab, true)));
        const initHash = (location.hash || "").replace("#", "");
        if (valid.has(initHash)) activateTab(initHash, false);

        // Search filter inside all cards
        const search = document.getElementById("bk-search");
        if (search) {
            search.addEventListener("input", () => {
                const q = (search.value || "").trim().toLowerCase();
                root.querySelectorAll("[data-search]").forEach((el) => {
                    const hit = !q || (el.dataset.search || "").includes(q);
                    el.style.display = hit ? "" : "none";
                });
            });
        }

        // Copy direct URL buttons
        root.querySelectorAll(".bk-copy-url").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const raw = btn.dataset.url || "";
                const full = raw.startsWith("http") ? raw : location.origin + raw;
                try {
                    await navigator.clipboard.writeText(full);
                    showToast("Copied direct URL!");
                    pingTrack("copy_url", btn.dataset.assetId);
                } catch (e) {
                    prompt("Copy direct URL:", full);
                }
            });
        });

        // Copy color/font/copy-block text buttons
        root.querySelectorAll(".bk-copy-text").forEach((btn) => {
            btn.addEventListener("click", async () => {
                const txt = btn.dataset.text || "";
                try {
                    await navigator.clipboard.writeText(txt);
                    showToast("Copied to clipboard!");
                    pingTrack("copy_url", null);
                } catch (e) {
                    prompt("Copy text:", txt);
                }
            });
        });

        // Checkerboard dark/light toggle for transparent badges
        root.querySelectorAll(".bk-toggle-bg").forEach((btn) => {
            btn.addEventListener("click", () => {
                const box = btn.closest(".bk-card").querySelector(".bk-media-box");
                if (!box) return;
                const isDark = box.classList.contains("checker-dark");
                box.classList.toggle("checker-dark", !isDark);
                box.classList.toggle("checker-light", isDark);
            });
        });

        // Executive Email Signature Studio
        const esc = (s) => String(s || "").replace(/[&<>"']/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));
        const safeHref = (u) => (/^(https?:\/\/|mailto:|tel:|\/)/i.test((u || "").trim()) ? esc(u.trim()) : "");
        const absUrl = (u) => {
            u = (u || "").trim();
            return (u && u.startsWith("/")) ? (location.origin + u) : u;
        };

        const presetBtns = Array.from(root.querySelectorAll("#bk-sig-presets .bk-preset-pill"));
        const canvas = document.getElementById("bk-sig-live-canvas");
        let activePreset = presetBtns[0] || null;

        function withUtm(url, camp, useUtm) {
            url = (url || "").trim();
            if (!useUtm || !camp || !/^https?:\/\//i.test(url) || url.includes("utm_source=")) return url;
            const sep = url.includes("?") ? "&" : "?";
            return `${url}${sep}utm_source=email_signature&utm_medium=email&utm_campaign=${encodeURIComponent(camp)}`;
        }

        function buildStudioHtml() {
            if (!activePreset) return "";
            const d = activePreset.dataset;
            const theme = (document.getElementById("bk-sig-theme-select") || {}).value || d.theme || "light";
            const layout = (document.getElementById("bk-sig-layout-select") || {}).value || d.layout || "classic_split";
            const isDark = theme === "dark";
            const bg = isDark ? "#061c17" : "#ffffff";
            const fg = isDark ? "#f8fafc" : "#0f172a";
            const sub = isDark ? "#cbd5e1" : "#334155";
            const muted = isDark ? "#94a3b8" : "#64748b";
            const accent = d.accent || (isDark ? "#34d399" : "#059669");
            const border = isDark ? accent : "#cbd5e1";

            const chk = (id, fb) => { const el = document.getElementById(id); return el ? el.checked : fb; };
            const val = (id, fb) => { const el = document.getElementById(id); return el ? el.value : (fb || ""); };
            const useUtm = chk("bk-tog-utm", d.enableUtm === "1");
            const camp = d.utm || "";

            const pName = esc(val("bk-sig-name", d.name));
            const pTitle = esc(val("bk-sig-title", d.title));
            const pComp = esc(val("bk-sig-company", d.company));
            const pEmail = val("bk-sig-email", d.email).trim();
            const pPhone = val("bk-sig-phone", d.phone).trim();
            const pWeb = val("bk-sig-web", d.web).trim();

            const logoRaw = absUrl(val("bk-sig-logo-select", d.logo));
            const avatarRaw = absUrl(d.avatar);
            const badgeRaw = absUrl(d.badge);

            const leftParts = [];
            if (chk("bk-tog-avatar", d.showAvatar === "1") && safeHref(avatarRaw)) {
                leftParts.push(`<img src="${safeHref(avatarRaw)}" alt="${pName}" width="76" height="76" style="display:block;margin:0 auto 10px auto;border-radius:50%;border:3px solid ${accent};object-fit:cover;" />`);
            }
            if (chk("bk-tog-logo", d.showLogo === "1") && safeHref(logoRaw)) {
                leftParts.push(`<a href="${safeHref(withUtm(pWeb, camp, useUtm)) || "#"}" style="text-decoration:none;"><img src="${safeHref(logoRaw)}" alt="${pComp}" width="110" style="display:block;margin:0 auto 10px auto;border:0;border-radius:6px;" /></a>`);
            }
            if (chk("bk-tog-badge", d.showBadge === "1") && safeHref(badgeRaw)) {
                const bi = `<img src="${safeHref(badgeRaw)}" alt="${esc(d.badgeTitle || "Verified")}" width="64" height="64" style="display:block;margin:0 auto;border:0;" />`;
                const bv = safeHref(withUtm(d.badgeVerify, camp, useUtm));
                leftParts.push(bv ? `<a href="${bv}" target="_blank" style="display:inline-block;text-decoration:none;">${bi}</a>` : bi);
            }

            const contact = [];
            if (pPhone && chk("bk-tog-phone", d.showPhone === "1")) contact.push(`<strong style="color:${fg};">M:</strong> <a href="tel:${esc(pPhone.replace(/[^0-9+]/g, ""))}" style="color:${sub};text-decoration:none;">${esc(pPhone)}</a>`);
            if (pEmail) contact.push(`<strong style="color:${fg};">E:</strong> <a href="mailto:${esc(pEmail)}" style="color:${accent};text-decoration:none;">${esc(pEmail)}</a>`);

            const links = [];
            if (safeHref(pWeb)) links.push(`<strong style="color:${fg};">W:</strong> <a href="${safeHref(withUtm(pWeb, camp, useUtm))}" style="color:${accent};text-decoration:none;font-weight:600;">${esc(pWeb.replace(/^https?:\/\//, "").replace(/\/$/, ""))}</a>`);
            (d.links || "").split(",").forEach((item) => {
                const i = item.indexOf("|");
                if (i === -1) return;
                const lbl = item.slice(0, i).trim();
                const u = safeHref(withUtm(item.slice(i + 1).trim(), camp, useUtm));
                if (lbl && u) links.push(`<a href="${u}" style="color:${accent};text-decoration:none;font-weight:600;">${esc(lbl)}</a>`);
            });

            const pills = [];
            if (chk("bk-tog-socials", d.showSocials === "1")) {
                (d.socials || "").split(",").forEach((item) => {
                    const ps = item.split("|").map((x) => x.trim());
                    if (ps.length >= 2) {
                        const hex = (ps[2] || "10b981").replace(/[^0-9a-fA-F]/g, "").slice(0, 6) || "10b981";
                        const u = safeHref(withUtm(ps[1], camp, useUtm));
                        if (ps[0] && u) pills.push(`<a href="${u}" target="_blank" style="display:inline-block;margin:0 6px 4px 0;padding:3px 9px;border-radius:999px;background:#${hex};color:#ffffff;font-size:11px;font-weight:700;text-decoration:none;">${esc(ps[0])}</a>`);
                    }
                });
            }
            const vcUrl = `${location.origin}/brand-kit/signature/${d.sigId}/vcard.vcf?name=${encodeURIComponent(val("bk-sig-name", d.name))}&title=${encodeURIComponent(val("bk-sig-title", d.title))}&company=${encodeURIComponent(val("bk-sig-company", d.company))}&email=${encodeURIComponent(pEmail)}&phone=${encodeURIComponent(pPhone)}&website=${encodeURIComponent(pWeb)}`;
            if (chk("bk-tog-vcard", d.showVcard === "1") && d.showVcard !== "0") {
                pills.push(`<a href="${safeHref(vcUrl)}" style="display:inline-block;margin:0 6px 4px 0;padding:3px 9px;border-radius:999px;background:#6366f1;color:#ffffff;font-size:11px;font-weight:700;text-decoration:none;">Save Contact (.vcf)</a>`);
            }
            const dlVcard = document.getElementById("bk-dl-vcard");
            if (dlVcard) dlVcard.href = vcUrl;

            const ctas = [];
            if (chk("bk-tog-ctas", d.showCtas === "1")) {
                (d.ctas || "").split(",").forEach((item) => {
                    const ps = item.split("|").map((x) => x.trim());
                    if (ps.length >= 2) {
                        const hex = ps[2] && /^#?[0-9a-fA-F]{6}$/.test(ps[2]) ? ("#" + ps[2].replace("#", "")) : accent;
                        const u = safeHref(withUtm(ps[1], camp, useUtm));
                        if (ps[0] && u) ctas.push(`<div style="margin-bottom:3px;"><a href="${u}" target="_blank" style="font-size:12px;font-weight:700;color:${hex};text-decoration:none;">${esc(ps[0])} &rarr;</a></div>`);
                    }
                });
            }

            const extras = [];
            const showV = chk("bk-tog-vision", d.showVision === "1") && (d.visionText || "").trim();
            const showL = chk("bk-tog-legal", d.showLegal === "1") && (d.legal || "").trim();
            if (showV || showL) {
                extras.push(`<div style="border-top:1px solid ${border};padding-top:8px;margin-top:8px;">`);
                if (showV) extras.push(`<p style="margin:0 0 4px 0;font-size:11px;line-height:1.4;color:${sub};"><strong style="color:${accent};">${esc(d.visionLabel || "Mission")}:</strong> ${esc(d.visionText)}</p>`);
                if (showL) extras.push(`<p style="margin:0;font-size:10px;line-height:1.3;color:${muted};">${esc(d.legal)}</p>`);
                extras.push(`</div>`);
            }

            const rightHtml = `<div style="margin:0 0 2px 0;font-size:17px;font-weight:800;color:${fg};">${pName}</div>`
                + `<div style="margin:0 0 8px 0;font-size:13px;font-weight:600;color:${accent};">${pTitle}${pTitle && pComp ? " &bull; " : ""}${pComp}</div>`
                + (contact.length ? `<div style="margin:0 0 3px 0;font-size:12px;color:${sub};">${contact.join(" &nbsp;|&nbsp; ")}</div>` : "")
                + (links.length ? `<div style="margin:0 0 8px 0;font-size:12px;color:${sub};">${links.join(" &nbsp;|&nbsp; ")}</div>` : "")
                + (pills.length ? `<div style="margin:0 0 8px 0;">${pills.join("")}</div>` : "")
                + (ctas.length ? `<div style="margin:0 0 4px 0;">${ctas.join("")}</div>` : "")
                + extras.join("");

            let inner = "";
            if (layout === "minimal_clean") {
                inner = `<tr><td style="padding:10px 14px;border-left:3px solid ${accent};color:${fg};">${rightHtml}</td></tr>`;
            } else if (layout === "compact_bar") {
                const im = (chk("bk-tog-logo", d.showLogo === "1") && safeHref(logoRaw)) ? logoRaw : (chk("bk-tog-avatar", d.showAvatar === "1") && safeHref(avatarRaw) ? avatarRaw : "");
                inner = `<tr>${im ? `<td valign="middle" style="padding:10px 12px 10px 14px;"><img src="${safeHref(im)}" alt="${pComp}" width="92" style="display:block;border:0;border-radius:6px;" /></td>` : ""}<td valign="middle" style="padding:10px 14px;border-left:2px solid ${accent};color:${fg};">${rightHtml}</td></tr>`;
            } else {
                const leftTd = leftParts.length ? `<td valign="top" align="center" width="128" style="width:128px;min-width:128px;padding:12px 16px 12px 12px;border-right:2px solid ${accent};">${leftParts.join("")}</td>` : "";
                inner = `<tr>${leftTd}<td valign="top" style="padding:12px 16px 12px 18px;color:${fg};">${rightHtml}</td></tr>`;
            }
            const cardBorder = (layout === "modern_card" || isDark) ? `border:1px solid ${border};border-radius:12px;` : "";
            return `<!--[if mso]><table cellpadding="0" cellspacing="0" border="0" width="600" style="width:600px;"><tr><td><![endif]--><table cellpadding="0" cellspacing="0" border="0" width="100%" style="font-family:Segoe UI,Arial,sans-serif;width:100%;max-width:600px;background:${bg};${cardBorder}line-height:1.4;font-size:13px;color:${fg};mso-table-lspace:0pt;mso-table-rspace:0pt;">${inner}</table><!--[if mso]></td></tr></table><![endif]-->`;
        }

        function syncToggleChips() {
            root.querySelectorAll(".bk-sig-toggles label").forEach((lbl) => {
                const cb = lbl.querySelector('input[type="checkbox"]');
                if (cb) lbl.classList.toggle("is-on", !!cb.checked);
            });
        }

        function refreshStudio() {
            syncToggleChips();
            if (!canvas || !activePreset) return;
            const theme = (document.getElementById("bk-sig-theme-select") || {}).value || activePreset.dataset.theme || "light";
            canvas.classList.toggle("dark", theme === "dark");
            canvas.classList.toggle("light", theme !== "dark");
            canvas.innerHTML = buildStudioHtml();
        }

        function loadPreset(btn) {
            activePreset = btn;
            presetBtns.forEach((b) => b.classList.toggle("active", b === btn));
            const d = btn.dataset;
            const setVal = (id, v) => { const el = document.getElementById(id); if (el) el.value = v || ""; };
            const setChk = (id, flag) => { const el = document.getElementById(id); if (el) el.checked = flag === "1"; };
            setVal("bk-sig-name", d.name); setVal("bk-sig-title", d.title); setVal("bk-sig-company", d.company);
            setVal("bk-sig-email", d.email); setVal("bk-sig-phone", d.phone); setVal("bk-sig-web", d.web);
            setVal("bk-sig-logo-select", d.logo); setVal("bk-sig-layout-select", d.layout); setVal("bk-sig-theme-select", d.theme);
            setChk("bk-tog-avatar", d.showAvatar); setChk("bk-tog-logo", d.showLogo); setChk("bk-tog-badge", d.showBadge);
            setChk("bk-tog-phone", d.showPhone); setChk("bk-tog-socials", d.showSocials); setChk("bk-tog-vcard", d.showVcard);
            setChk("bk-tog-ctas", d.showCtas); setChk("bk-tog-vision", d.showVision); setChk("bk-tog-legal", d.showLegal);
            setChk("bk-tog-utm", d.enableUtm);
            refreshStudio();
        }

        if (activePreset && canvas) {
            presetBtns.forEach((b) => b.addEventListener("click", () => loadPreset(b)));
            ["bk-sig-name", "bk-sig-title", "bk-sig-company", "bk-sig-email", "bk-sig-phone", "bk-sig-web",
             "bk-sig-logo-select", "bk-sig-layout-select", "bk-sig-theme-select",
             "bk-tog-avatar", "bk-tog-logo", "bk-tog-badge", "bk-tog-phone", "bk-tog-socials",
             "bk-tog-vcard", "bk-tog-ctas", "bk-tog-vision", "bk-tog-legal", "bk-tog-utm"].forEach((id) => {
                const el = document.getElementById(id);
                if (el) { el.addEventListener("input", refreshStudio); el.addEventListener("change", refreshStudio); }
            });
            loadPreset(activePreset);
            syncToggleChips();

            const bind = (id, fn) => { const el = document.getElementById(id); if (el) el.addEventListener("click", fn); };
            bind("bk-exp-rich", async () => {
                const html = buildStudioHtml();
                try {
                    if (window.ClipboardItem) {
                        await navigator.clipboard.write([new ClipboardItem({
                            "text/html": new Blob([html], { type: "text/html" }),
                            "text/plain": new Blob([canvas.innerText || ""], { type: "text/plain" }),
                        })]);
                    } else { await navigator.clipboard.writeText(html); }
                    showToast("Copied visual signature — paste into Gmail / Outlook!");
                    pingTrack("copy_html", null);
                } catch (e) { await navigator.clipboard.writeText(html); showToast("Copied HTML fallback!"); }
            });
            bind("bk-exp-html", async () => {
                const html = buildStudioHtml();
                try { await navigator.clipboard.writeText(html); showToast("Copied clean MSO-safe HTML code!"); pingTrack("copy_html", null); }
                catch (e) { prompt("Copy HTML Code:", html); }
            });
            bind("bk-exp-download", () => {
                const html = `<!DOCTYPE html><html lang="en"><head><meta charset="UTF-8"><title>Email Signature</title></head><body>${buildStudioHtml()}</body></html>`;
                const a = document.createElement("a");
                a.href = URL.createObjectURL(new Blob([html], { type: "text/html" }));
                a.download = `signature_${(activePreset.dataset.name || "brand").toLowerCase().replace(/[^a-z0-9]+/g, "_")}.html`;
                document.body.appendChild(a); a.click(); a.remove();
                showToast("Downloaded .html signature file!");
            });
            bind("bk-exp-embed", async () => {
                const url = `${location.origin}/brand-kit/signature/${activePreset.dataset.sigId}/view${token ? "?token=" + encodeURIComponent(token) : ""}`;
                const code = `<iframe src="${url}" width="640" height="280" style="border:0;max-width:100%;" loading="lazy"></iframe>`;
                try { await navigator.clipboard.writeText(code); showToast("Copied iframe embed code!"); } catch (e) { prompt("Copy Embed Code:", code); }
            });
            bind("bk-exp-link", async () => {
                const url = `${location.origin}/brand-kit/signature/${activePreset.dataset.sigId}/view${token ? "?token=" + encodeURIComponent(token) : ""}`;
                try { await navigator.clipboard.writeText(url); showToast("Copied standalone signature link!"); } catch (e) { prompt("Copy Link:", url); }
            });
        }

        // Asset Request Modal
        const modal = document.getElementById("bk-req-modal");
        const openBtn = document.getElementById("bk-open-request");
        const closeBtn = document.getElementById("bk-close-request");
        const form = document.getElementById("bk-req-form");
        const statusEl = document.getElementById("bk-req-status");
        if (modal && openBtn && closeBtn && form) {
            openBtn.addEventListener("click", () => { modal.hidden = false; });
            closeBtn.addEventListener("click", () => { modal.hidden = true; });
            modal.addEventListener("click", (e) => { if (e.target === modal) modal.hidden = true; });
            form.addEventListener("submit", async (e) => {
                e.preventDefault();
                if (statusEl) statusEl.textContent = "Sending...";
                const fd = new FormData(form);
                const payload = Object.fromEntries(fd.entries());
                payload.kit_id = kitId;
                payload.token = token;
                try {
                    const res = await fetch("/brand-kit/api/request", {
                        method: "POST",
                        headers: { "Content-Type": "application/json" },
                        body: JSON.stringify(payload),
                    });
                    const data = await res.json();
                    if (data.ok) {
                        if (statusEl) statusEl.textContent = "Request sent!";
                        form.reset();
                        showToast("Asset request submitted!");
                        setTimeout(() => { modal.hidden = true; if (statusEl) statusEl.textContent = ""; }, 900);
                    } else {
                        if (statusEl) statusEl.textContent = data.error || "Could not submit.";
                    }
                } catch (err) {
                    if (statusEl) statusEl.textContent = "Network error.";
                }
            });
        }
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", initBrandKit);
    } else {
        initBrandKit();
    }
})();
