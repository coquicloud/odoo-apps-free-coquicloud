/* Brand Kit & Collateral Studio — Enterprise v3.0.0 (Pure Vanilla JS + HTML5 Canvas) */
(function () {
    "use strict";

    // ── Shared Helpers ──────────────────────────────────────────────────────
    function esc(s) {
        return String(s || "").replace(/[&<>"']/g, function (c) {
            return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
        });
    }

    function normalizeHex(hex, fallback) {
        var h = String(hex || "").trim().replace(/^#/, "");
        if (/^[0-9a-fA-F]{3}$/.test(h)) {
            h = h[0] + h[0] + h[1] + h[1] + h[2] + h[2];
        }
        if (/^[0-9a-fA-F]{6}$/.test(h)) {
            return "#" + h.toLowerCase();
        }
        return fallback || "#059669";
    }

    function hexToRgb(hex) {
        var h = normalizeHex(hex, "#059669").slice(1);
        return {
            r: parseInt(h.slice(0, 2), 16),
            g: parseInt(h.slice(2, 4), 16),
            b: parseInt(h.slice(4, 6), 16),
        };
    }

    function withAlpha(hex, alpha) {
        var c = hexToRgb(hex);
        return "rgba(" + c.r + "," + c.g + "," + c.b + "," + alpha + ")";
    }

    function shadeHex(hex, factor) {
        var c = hexToRgb(hex);
        var clamp = function (v) { return Math.max(0, Math.min(255, Math.round(v))); };
        var r = clamp(c.r * factor);
        var g = clamp(c.g * factor);
        var b = clamp(c.b * factor);
        return "#" + [r, g, b].map(function (v) { return v.toString(16).padStart(2, "0"); }).join("");
    }

    function relLuminance(hex) {
        var c = hexToRgb(hex);
        var ch = function (v) {
            var x = v / 255;
            return x <= 0.03928 ? x / 12.92 : Math.pow((x + 0.055) / 1.055, 2.4);
        };
        return 0.2126 * ch(c.r) + 0.7152 * ch(c.g) + 0.0722 * ch(c.b);
    }

    function contrastRatio(hexA, hexB) {
        var l1 = relLuminance(hexA);
        var l2 = relLuminance(hexB);
        var hi = Math.max(l1, l2);
        var lo = Math.min(l1, l2);
        return (hi + 0.05) / (lo + 0.05);
    }

    function isLightHex(hex) {
        return relLuminance(hex) > 0.48;
    }

    function roundRectPath(ctx, x, y, w, h, r) {
        var rr = Math.min(r, w / 2, h / 2);
        ctx.beginPath();
        ctx.moveTo(x + rr, y);
        ctx.arcTo(x + w, y, x + w, y + h, rr);
        ctx.arcTo(x + w, y + h, x, y + h, rr);
        ctx.arcTo(x, y + h, x, y, rr);
        ctx.arcTo(x, y, x + w, y, rr);
        ctx.closePath();
    }

    function wrapLines(ctx, text, maxWidth, maxLines) {
        var str = String(text || "").replace(/\s+/g, " ").trim();
        if (!str) return [];
        var words = str.split(" ");
        var lines = [];
        var cur = "";
        for (var i = 0; i < words.length; i++) {
            var candidate = cur ? cur + " " + words[i] : words[i];
            if (ctx.measureText(candidate).width <= maxWidth || !cur) {
                cur = candidate;
            } else {
                lines.push(cur);
                cur = words[i];
                if (maxLines && lines.length >= maxLines - 1) {
                    var rest = words.slice(i + 1).join(" ");
                    cur = rest ? cur + " " + rest : cur;
                    if (ctx.measureText(cur).width > maxWidth) {
                        while (cur.length > 3 && ctx.measureText(cur + "…").width > maxWidth) {
                            cur = cur.slice(0, -1);
                        }
                        cur = cur.trim() + "…";
                    }
                    break;
                }
            }
        }
        if (cur) lines.push(cur);
        return maxLines ? lines.slice(0, maxLines) : lines;
    }

    function monogram(name) {
        var parts = String(name || "BK").trim().split(/\s+/).filter(Boolean);
        if (!parts.length) return "BK";
        if (parts.length === 1) return parts[0].slice(0, 2).toUpperCase();
        return (parts[0][0] + parts[1][0]).toUpperCase();
    }

    function drawMonogramBadge(ctx, cx, cy, size, label, bgColor, fgColor) {
        ctx.save();
        var half = size / 2;
        roundRectPath(ctx, cx - half, cy - half, size, size, size * 0.24);
        ctx.fillStyle = bgColor;
        ctx.fill();
        ctx.lineWidth = Math.max(2, size * 0.03);
        ctx.strokeStyle = withAlpha(fgColor, 0.35);
        ctx.stroke();
        ctx.fillStyle = fgColor;
        ctx.font = "800 " + Math.round(size * 0.4) + 'px "Segoe UI", system-ui, sans-serif';
        ctx.textAlign = "center";
        ctx.textBaseline = "middle";
        ctx.fillText(monogram(label), cx, cy + size * 0.02);
        ctx.restore();
    }

    function drawContainedImage(ctx, img, boxX, boxY, boxW, boxH) {
        if (!img || !img.naturalWidth || !img.naturalHeight) return false;
        var ratio = Math.min(boxW / img.naturalWidth, boxH / img.naturalHeight);
        var dw = img.naturalWidth * ratio;
        var dh = img.naturalHeight * ratio;
        ctx.drawImage(img, boxX + (boxW - dw) / 2, boxY + (boxH - dh) / 2, dw, dh);
        return true;
    }

    function downloadBlob(blob, filename) {
        var url = URL.createObjectURL(blob);
        var a = document.createElement("a");
        a.href = url;
        a.download = filename;
        document.body.appendChild(a);
        a.click();
        setTimeout(function () {
            a.remove();
            URL.revokeObjectURL(url);
        }, 250);
    }

    function safeSlug(s, fallback) {
        return String(s || fallback || "brand-asset")
            .toLowerCase()
            .replace(/[^a-z0-9]+/g, "_")
            .replace(/^_+|_+$/g, "") || (fallback || "brand_asset");
    }

    // Safe CORS-aware image loader + cache
    var _imgCache = new Map();
    function loadImageSafe(url) {
        var clean = String(url || "").trim();
        if (!clean) return Promise.resolve(null);
        if (_imgCache.has(clean)) return _imgCache.get(clean);
        var abs = clean.indexOf("/") === 0 ? (location.origin + clean) : clean;
        var p = new Promise(function (resolve) {
            var img = new Image();
            img.crossOrigin = "anonymous";
            img.onload = function () { resolve({ img: img, tainted: false }); };
            img.onerror = function () {
                // Retry without crossOrigin only for visual preview; flagged tainted on export
                var img2 = new Image();
                img2.onload = function () { resolve({ img: img2, tainted: true }); };
                img2.onerror = function () { resolve(null); };
                img2.src = abs;
            };
            img.src = abs;
        });
        _imgCache.set(clean, p);
        return p;
    }

    var _qrCache = new Map();
    function loadQrImage(dataText) {
        var key = String(dataText || "").trim();
        if (!key) return Promise.resolve(null);
        if (_qrCache.has(key)) return _qrCache.get(key);
        var url = "/brand-kit/qr.svg?data=" + encodeURIComponent(key);
        var p = fetch(url)
            .then(function (r) {
                if (!r.ok) throw new Error("QR HTTP " + r.status);
                return r.text();
            })
            .then(function (svgText) {
                return new Promise(function (resolve) {
                    var blob = new Blob([svgText], { type: "image/svg+xml;charset=utf-8" });
                    var bUrl = URL.createObjectURL(blob);
                    var img = new Image();
                    img.onload = function () { resolve(img); };
                    img.onerror = function () { URL.revokeObjectURL(bUrl); resolve(null); };
                    img.src = bUrl;
                });
            })
            .catch(function () { return null; });
        _qrCache.set(key, p);
        return p;
    }

    function imageToDataUri(url) {
        return loadImageSafe(url).then(function (entry) {
            if (!entry || entry.tainted || !entry.img) return "";
            try {
                var c = document.createElement("canvas");
                var maxD = 420;
                var sc = Math.min(1, maxD / Math.max(entry.img.naturalWidth, entry.img.naturalHeight));
                c.width = Math.max(1, Math.round(entry.img.naturalWidth * sc));
                c.height = Math.max(1, Math.round(entry.img.naturalHeight * sc));
                c.getContext("2d").drawImage(entry.img, 0, 0, c.width, c.height);
                return c.toDataURL("image/png");
            } catch (e) {
                return "";
            }
        });
    }

    function exportCanvasPng(canvas, filename, fallbackRenderFn, showToast) {
        try {
            var dataUrl = canvas.toDataURL("image/png");
            var a = document.createElement("a");
            a.href = dataUrl;
            a.download = filename;
            document.body.appendChild(a);
            a.click();
            a.remove();
            showToast("Downloaded " + filename);
        } catch (err) {
            // Tainted canvas fallback: re-render with monogram badge instead of external image
            if (typeof fallbackRenderFn === "function") {
                try {
                    fallbackRenderFn();
                    var safeUrl = canvas.toDataURL("image/png");
                    var a2 = document.createElement("a");
                    a2.href = safeUrl;
                    a2.download = filename;
                    document.body.appendChild(a2);
                    a2.click();
                    a2.remove();
                    showToast("Downloaded PNG (monogram fallback for cross-origin logo)");
                } catch (e2) {
                    showToast("Export blocked by browser security — try an uploaded Odoo logo.");
                }
            } else {
                showToast("Export blocked by browser security — try an uploaded Odoo logo.");
            }
        }
    }

    // ── Toast & Context ─────────────────────────────────────────────────────
    function makeToast() {
        var el = document.getElementById("bk-toast");
        var timer = null;
        return function (msg) {
            if (!el) return;
            el.textContent = msg;
            el.classList.add("show");
            clearTimeout(timer);
            timer = setTimeout(function () { el.classList.remove("show"); }, 2400);
        };
    }

    // ── 1. WCAG 2.1 Contrast Checker + Copy Tokens CSS ──────────────────────
    function initWcagChecker(root, showToast) {
        var fgIn = document.getElementById("bk-wcag-fg");
        var bgIn = document.getElementById("bk-wcag-bg");
        var preview = document.getElementById("bk-wcag-preview");
        var ratioEl = document.getElementById("bk-wcag-ratio");
        var aaNorm = document.getElementById("bk-wcag-aa-normal");
        var aaLarge = document.getElementById("bk-wcag-aa-large");
        var aaaNorm = document.getElementById("bk-wcag-aaa-normal");
        var fgHex = document.getElementById("bk-wcag-fg-hex");
        var bgHex = document.getElementById("bk-wcag-bg-hex");
        var swapBtn = document.getElementById("bk-wcag-swap");

        function update() {
            if (!fgIn || !bgIn) return;
            var fg = normalizeHex(fgIn.value, "#0f172a");
            var bg = normalizeHex(bgIn.value, "#ffffff");
            if (fgHex) fgHex.textContent = fg.toUpperCase();
            if (bgHex) bgHex.textContent = bg.toUpperCase();
            if (preview) {
                preview.style.color = fg;
                preview.style.backgroundColor = bg;
                preview.style.borderColor = withAlpha(fg, 0.25);
            }
            var r = contrastRatio(fg, bg);
            if (ratioEl) ratioEl.textContent = r.toFixed(2) + ":1";
            var setBadge = function (el, ok, lbl) {
                if (!el) return;
                el.classList.toggle("pass", ok);
                el.classList.toggle("fail", !ok);
                el.textContent = (ok ? "✓ " : "✕ ") + lbl;
            };
            setBadge(aaNorm, r >= 4.5, "AA Normal (4.5:1)");
            setBadge(aaLarge, r >= 3.0, "AA Large (3.0:1)");
            setBadge(aaaNorm, r >= 7.0, "AAA Normal (7.0:1)");
        }

        if (fgIn && bgIn) {
            fgIn.addEventListener("input", update);
            bgIn.addEventListener("input", update);
            if (swapBtn) {
                swapBtn.addEventListener("click", function () {
                    var t = fgIn.value;
                    fgIn.value = bgIn.value;
                    bgIn.value = t;
                    update();
                });
            }
            root.querySelectorAll(".bk-wcag-swatch").forEach(function (btn) {
                btn.addEventListener("click", function () {
                    var tgt = btn.dataset.target === "bg" ? bgIn : fgIn;
                    if (tgt && btn.dataset.hex) {
                        tgt.value = normalizeHex(btn.dataset.hex, tgt.value);
                        update();
                    }
                });
            });
            update();
        }

        // Copy Design Tokens CSS
        var copyTokensBtn = document.getElementById("bk-copy-tokens-css");
        if (copyTokensBtn) {
            copyTokensBtn.addEventListener("click", function () {
                var slug = root.dataset.kitSlug || "default";
                var token = root.dataset.token || "";
                var url = "/brand-kit/" + encodeURIComponent(slug) + "/tokens.css" + (token ? "?token=" + encodeURIComponent(token) : "");
                fetch(url)
                    .then(function (r) {
                        if (!r.ok) throw new Error("HTTP " + r.status);
                        return r.text();
                    })
                    .then(function (cssText) {
                        return navigator.clipboard.writeText(cssText).then(function () {
                            showToast("Copied CSS variables (tokens.css)!");
                        });
                    })
                    .catch(function () {
                        // Fallback build from DOM swatches
                        var lines = [":root {"];
                        root.querySelectorAll(".bk-color-card").forEach(function (card, idx) {
                            var chips = card.querySelectorAll(".bk-copy-chip");
                            var hex = chips[0] ? chips[0].textContent.trim() : "";
                            var vname = "--brand-color-" + (idx + 1);
                            chips.forEach(function (ch) {
                                var t = ch.textContent.trim();
                                if (t.indexOf("--") === 0) vname = t;
                            });
                            if (hex.indexOf("#") === 0) lines.push("  " + vname + ": " + hex + ";");
                        });
                        lines.push("}");
                        var out = lines.join("\n");
                        if (navigator.clipboard && navigator.clipboard.writeText) {
                            navigator.clipboard.writeText(out).then(function () {
                                showToast("Copied CSS variables!");
                            }).catch(function () {
                                prompt("Copy CSS Variables:", out);
                            });
                        } else {
                            prompt("Copy CSS Variables:", out);
                        }
                    });
            });
        }
    }

    // ── 2. Social & Web Banner Canvas Studio ────────────────────────────────
    function initBannerStudio(root, showToast) {
        var canvas = document.getElementById("bk-banner-canvas");
        if (!canvas) return;
        var ctx = canvas.getContext("2d");
        var presetBtns = Array.from(root.querySelectorAll("#bk-banner-presets .bk-preset-pill"));
        var activePreset = presetBtns[0] || null;
        var metaEl = document.getElementById("bk-bn-meta");
        var companyName = root.dataset.companyName || "Brand";
        var renderToken = 0;

        var el = function (id) { return document.getElementById(id); };
        var val = function (id, fb) { var n = el(id); return n ? n.value : (fb || ""); };
        var chk = function (id, fb) { var n = el(id); return n ? n.checked : !!fb; };

        function getState() {
            var d = activePreset ? activePreset.dataset : {};
            return {
                presetName: activePreset ? activePreset.textContent.trim() : "Banner",
                platform: d.platform || "social",
                w: Math.max(200, Math.min(4096, parseInt(d.width, 10) || 1200)),
                h: Math.max(120, Math.min(4096, parseInt(d.height, 10) || 628)),
                safeW: parseInt(d.safeW, 10) || 0,
                safeH: parseInt(d.safeH, 10) || 0,
                safeNote: d.safeNote || "",
                layout: val("bk-bn-layout", d.layout || "split_hero"),
                bgStyle: val("bk-bn-bg", d.bg || "gradient"),
                primary: normalizeHex(val("bk-bn-primary", d.primary || "#059669"), "#059669"),
                secondary: normalizeHex(val("bk-bn-secondary", d.secondary || "#0f172a"), "#0f172a"),
                text: normalizeHex(val("bk-bn-text", d.text || "#ffffff"), "#ffffff"),
                logoUrl: val("bk-bn-logo", d.logo || ""),
                headline: val("bk-bn-headline", d.headline || "Build Smarter With Our Brand"),
                subheadline: val("bk-bn-subheadline", d.subheadline || "Consistent visuals across every social & web channel."),
                cta: val("bk-bn-cta", d.cta || "Learn More"),
                urlLabel: val("bk-bn-url", d.urlLabel || ""),
                showSafe: chk("bk-bn-safe-zone", d.safeDefault === "1"),
            };
        }

        function drawBannerBackground(st) {
            var w = st.w, h = st.h;
            var p = st.primary, s = st.secondary;
            ctx.save();
            if (st.bgStyle === "architectural_glass") {
                var baseAg = isLightHex(s) ? "#0b1422" : shadeHex(s, 0.42);
                var agGrad = ctx.createLinearGradient(0, 0, w, h);
                agGrad.addColorStop(0, baseAg);
                agGrad.addColorStop(0.55, shadeHex(p, 0.48));
                agGrad.addColorStop(1, shadeHex(s, 0.72));
                ctx.fillStyle = agGrad;
                ctx.fillRect(0, 0, w, h);
                // Architectural blueprint grid
                var agStep = Math.max(32, Math.round(Math.min(w, h) / 11));
                ctx.strokeStyle = "rgba(255,255,255,0.065)";
                ctx.lineWidth = Math.max(1, Math.round(agStep / 48));
                for (var agx = 0; agx <= w; agx += agStep) {
                    ctx.beginPath(); ctx.moveTo(agx, 0); ctx.lineTo(agx, h); ctx.stroke();
                }
                for (var agy = 0; agy <= h; agy += agStep) {
                    ctx.beginPath(); ctx.moveTo(0, agy); ctx.lineTo(w, agy); ctx.stroke();
                }
                // Volumetric corner glows
                var g1 = ctx.createRadialGradient(w * 0.14, h * 0.18, 0, w * 0.14, h * 0.18, Math.max(w, h) * 0.56);
                g1.addColorStop(0, withAlpha(p, 0.52));
                g1.addColorStop(1, "rgba(0,0,0,0)");
                ctx.fillStyle = g1;
                ctx.fillRect(0, 0, w, h);
                var g2 = ctx.createRadialGradient(w * 0.88, h * 0.82, 0, w * 0.88, h * 0.82, Math.max(w, h) * 0.48);
                g2.addColorStop(0, "rgba(255,255,255,0.16)");
                g2.addColorStop(1, "rgba(255,255,255,0)");
                ctx.fillStyle = g2;
                ctx.fillRect(0, 0, w, h);
                // Frosted inner glass frame & architectural corner brackets
                var fp = Math.round(Math.min(w, h) * 0.045);
                roundRectPath(ctx, fp, fp, w - fp * 2, h - fp * 2, Math.round(Math.min(w, h) * 0.032));
                ctx.fillStyle = "rgba(255,255,255,0.045)";
                ctx.fill();
                ctx.strokeStyle = "rgba(255,255,255,0.16)";
                ctx.lineWidth = Math.max(1.5, Math.round(Math.min(w, h) * 0.0025));
                ctx.stroke();
                var bl = Math.round(Math.min(w, h) * 0.06);
                ctx.strokeStyle = withAlpha(p, 0.85);
                ctx.lineWidth = Math.max(2.5, Math.round(Math.min(w, h) * 0.005));
                ctx.beginPath();
                ctx.moveTo(fp, fp + bl); ctx.lineTo(fp, fp); ctx.lineTo(fp + bl, fp);
                ctx.moveTo(w - fp - bl, h - fp); ctx.lineTo(w - fp, h - fp); ctx.lineTo(w - fp, h - fp - bl);
                ctx.stroke();
            } else if (st.bgStyle === "solid_light") {
                ctx.fillStyle = "#f8fafc";
                ctx.fillRect(0, 0, w, h);
                var step = Math.max(28, Math.round(Math.min(w, h) / 14));
                ctx.fillStyle = withAlpha(p, 0.11);
                for (var gx = step; gx < w; gx += step) {
                    for (var gy = step; gy < h; gy += step) {
                        ctx.beginPath();
                        ctx.arc(gx, gy, Math.max(1.5, step * 0.045), 0, Math.PI * 2);
                        ctx.fill();
                    }
                }
                var topBar = ctx.createLinearGradient(0, 0, w, 0);
                topBar.addColorStop(0, p);
                topBar.addColorStop(1, s);
                ctx.fillStyle = topBar;
                ctx.fillRect(0, 0, w, Math.max(8, Math.round(h * 0.018)));
            } else if (st.bgStyle === "solid_dark") {
                var baseDark = isLightHex(s) ? "#0b1220" : shadeHex(s, 0.55);
                ctx.fillStyle = baseDark;
                ctx.fillRect(0, 0, w, h);
                var glowD = ctx.createRadialGradient(w * 0.85, h * 0.15, 0, w * 0.85, h * 0.15, Math.max(w, h) * 0.72);
                glowD.addColorStop(0, withAlpha(p, 0.34));
                glowD.addColorStop(1, "rgba(0,0,0,0)");
                ctx.fillStyle = glowD;
                ctx.fillRect(0, 0, w, h);
                ctx.fillStyle = p;
                ctx.fillRect(0, h - Math.max(8, Math.round(h * 0.016)), w, Math.max(8, Math.round(h * 0.016)));
            } else if (st.bgStyle === "mesh_glow") {
                var baseM = isLightHex(s) ? shadeHex(p, 0.3) : shadeHex(s, 0.75);
                ctx.fillStyle = baseM;
                ctx.fillRect(0, 0, w, h);
                var orb1 = ctx.createRadialGradient(w * 0.18, h * 0.22, 0, w * 0.18, h * 0.22, Math.max(w, h) * 0.6);
                orb1.addColorStop(0, withAlpha(p, 0.65));
                orb1.addColorStop(1, "rgba(0,0,0,0)");
                ctx.fillStyle = orb1;
                ctx.fillRect(0, 0, w, h);
                var orb2 = ctx.createRadialGradient(w * 0.82, h * 0.78, 0, w * 0.82, h * 0.78, Math.max(w, h) * 0.55);
                orb2.addColorStop(0, withAlpha(s, 0.85));
                orb2.addColorStop(1, "rgba(0,0,0,0)");
                ctx.fillStyle = orb2;
                ctx.fillRect(0, 0, w, h);
                var orb3 = ctx.createRadialGradient(w * 0.62, h * 0.18, 0, w * 0.62, h * 0.18, Math.max(w, h) * 0.42);
                orb3.addColorStop(0, "rgba(255,255,255,0.22)");
                orb3.addColorStop(1, "rgba(255,255,255,0)");
                ctx.fillStyle = orb3;
                ctx.fillRect(0, 0, w, h);
            } else if (st.bgStyle === "geometric_grid") {
                var gg = ctx.createLinearGradient(0, 0, w, h);
                gg.addColorStop(0, s);
                gg.addColorStop(1, shadeHex(p, 0.62));
                ctx.fillStyle = gg;
                ctx.fillRect(0, 0, w, h);
                var cell = Math.max(36, Math.round(Math.min(w, h) / 10));
                ctx.strokeStyle = "rgba(255,255,255,0.09)";
                ctx.lineWidth = Math.max(1, Math.round(cell / 48));
                for (var x = 0; x <= w; x += cell) {
                    ctx.beginPath(); ctx.moveTo(x, 0); ctx.lineTo(x, h); ctx.stroke();
                }
                for (var y = 0; y <= h; y += cell) {
                    ctx.beginPath(); ctx.moveTo(0, y); ctx.lineTo(w, y); ctx.stroke();
                }
                ctx.strokeStyle = withAlpha(p, 0.45);
                ctx.lineWidth = Math.max(2, Math.round(Math.min(w, h) * 0.004));
                ctx.beginPath();
                ctx.arc(w * 0.9, h * 0.18, Math.min(w, h) * 0.28, 0, Math.PI * 2);
                ctx.stroke();
                ctx.beginPath();
                ctx.arc(w * 0.9, h * 0.18, Math.min(w, h) * 0.4, 0, Math.PI * 2);
                ctx.stroke();
            } else {
                // Default: gradient with subtle architectural depth & sheen
                var lin = ctx.createLinearGradient(0, 0, w, h);
                lin.addColorStop(0, p);
                lin.addColorStop(1, s);
                ctx.fillStyle = lin;
                ctx.fillRect(0, 0, w, h);
                var sheen = ctx.createRadialGradient(w * 0.22, h * 0.12, 0, w * 0.22, h * 0.12, Math.max(w, h) * 0.68);
                sheen.addColorStop(0, "rgba(255,255,255,0.22)");
                sheen.addColorStop(1, "rgba(255,255,255,0)");
                ctx.fillStyle = sheen;
                ctx.fillRect(0, 0, w, h);
                var bInset = Math.round(Math.min(w, h) * 0.04);
                ctx.strokeStyle = "rgba(255,255,255,0.14)";
                ctx.lineWidth = Math.max(1, Math.round(Math.min(w, h) * 0.002));
                roundRectPath(ctx, bInset, bInset, w - bInset * 2, h - bInset * 2, Math.round(Math.min(w, h) * 0.025));
                ctx.stroke();
            }
            ctx.restore();
        }

        function drawCtaPill(text, x, y, fontSize, bgHex, fgHex, align) {
            if (!text) return 0;
            ctx.save();
            ctx.font = "700 " + fontSize + 'px "Segoe UI", system-ui, sans-serif';
            var padX = Math.round(fontSize * 1.15);
            var h = Math.round(fontSize * 2.25);
            var w = Math.round(ctx.measureText(text).width + padX * 2);
            var dx = align === "center" ? x - w / 2 : (align === "right" ? x - w : x);
            roundRectPath(ctx, dx, y, w, h, h / 2);
            ctx.fillStyle = bgHex;
            ctx.fill();
            ctx.fillStyle = fgHex;
            ctx.textAlign = "center";
            ctx.textBaseline = "middle";
            ctx.fillText(text, dx + w / 2, y + h / 2 + fontSize * 0.04);
            ctx.restore();
            return w;
        }

        function drawBanner(st, imgEntry, includeSafe, skipLogoImg) {
            canvas.width = st.w;
            canvas.height = st.h;
            var w = st.w, h = st.h;
            var isLightBg = st.bgStyle === "solid_light";
            var textCol = isLightBg && isLightHex(st.text) ? "#0f172a" : st.text;
            var subCol = withAlpha(textCol, isLightBg ? 0.76 : 0.86);
            var ctaBg = isLightBg ? st.primary : (contrastRatio("#ffffff", st.primary) >= 3.2 ? "#ffffff" : st.primary);
            var ctaFg = isLightBg ? "#ffffff" : (ctaBg === "#ffffff" ? (isLightHex(st.primary) ? "#0f172a" : st.primary) : "#ffffff");
            var pad = Math.round(Math.min(w, h) * 0.085);
            var img = (!skipLogoImg && imgEntry) ? imgEntry.img : null;

            drawBannerBackground(st);

            // Subtle decorative diagonal polygon for diagonal_tech
            if (st.layout === "diagonal_tech") {
                ctx.save();
                ctx.beginPath();
                ctx.moveTo(w * 0.64, 0);
                ctx.lineTo(w, 0);
                ctx.lineTo(w, h);
                ctx.lineTo(w * 0.54, h);
                ctx.closePath();
                ctx.fillStyle = isLightBg ? withAlpha(st.primary, 0.12) : "rgba(255,255,255,0.12)";
                ctx.fill();
                ctx.beginPath();
                ctx.moveTo(w * 0.64, 0);
                ctx.lineTo(w * 0.54, h);
                ctx.strokeStyle = isLightBg ? st.primary : withAlpha("#ffffff", 0.42);
                ctx.lineWidth = Math.max(3, Math.round(Math.min(w, h) * 0.008));
                ctx.stroke();
                ctx.restore();
            }

            if (st.layout === "centered_badge") {
                var logoSize = Math.round(Math.min(w, h) * 0.22);
                var cx = w / 2;
                var curY = pad;
                if (img) {
                    var pillW = logoSize * 1.3;
                    var pillH = logoSize;
                    roundRectPath(ctx, cx - pillW / 2, curY, pillW, pillH, pillH * 0.22);
                    ctx.fillStyle = isLightBg ? "#ffffff" : "rgba(255,255,255,0.92)";
                    ctx.fill();
                    drawContainedImage(ctx, img, cx - pillW / 2 + pillH * 0.12, curY + pillH * 0.12, pillW - pillH * 0.24, pillH * 0.76);
                } else {
                    drawMonogramBadge(ctx, cx, curY + logoSize / 2, logoSize, companyName, isLightBg ? st.primary : "rgba(255,255,255,0.2)", isLightBg ? "#ffffff" : textCol);
                }
                curY += logoSize + Math.round(h * 0.055);
                var maxTw = w - pad * 2.4;
                var hSize = Math.round(Math.min(w * 0.068, h * 0.11));
                ctx.font = "800 " + hSize + 'px "Segoe UI", system-ui, sans-serif';
                var hLines = wrapLines(ctx, st.headline, maxTw, 2);
                ctx.fillStyle = textCol;
                ctx.textAlign = "center";
                ctx.textBaseline = "top";
                hLines.forEach(function (ln) {
                    ctx.fillText(ln, cx, curY);
                    curY += Math.round(hSize * 1.15);
                });
                curY += Math.round(h * 0.02);
                var sSize = Math.round(Math.max(14, hSize * 0.42));
                ctx.font = "500 " + sSize + 'px "Segoe UI", system-ui, sans-serif';
                var sLines = wrapLines(ctx, st.subheadline, maxTw * 0.9, 2);
                ctx.fillStyle = subCol;
                sLines.forEach(function (ln) {
                    ctx.fillText(ln, cx, curY);
                    curY += Math.round(sSize * 1.32);
                });
                curY += Math.round(h * 0.04);
                var cSize = Math.round(Math.max(14, hSize * 0.36));
                if (st.cta) {
                    drawCtaPill(st.cta, cx, curY, cSize, ctaBg, ctaFg, "center");
                }
                if (st.urlLabel) {
                    ctx.fillStyle = withAlpha(textCol, 0.78);
                    ctx.font = "600 " + Math.round(Math.max(12, cSize * 0.85)) + 'px "Segoe UI", system-ui, sans-serif';
                    ctx.textAlign = "center";
                    ctx.textBaseline = "bottom";
                    ctx.fillText(st.urlLabel, cx, h - pad * 0.65);
                }
            } else if (st.layout === "minimal_bar" && w >= h * 1.45) {
                var boxS = Math.round(h * 0.54);
                var lx = pad;
                var ly = (h - boxS) / 2;
                if (img) {
                    roundRectPath(ctx, lx, ly, boxS, boxS, boxS * 0.2);
                    ctx.fillStyle = isLightBg ? "#ffffff" : "rgba(255,255,255,0.92)";
                    ctx.fill();
                    drawContainedImage(ctx, img, lx + boxS * 0.1, ly + boxS * 0.1, boxS * 0.8, boxS * 0.8);
                } else {
                    drawMonogramBadge(ctx, lx + boxS / 2, h / 2, boxS, companyName, isLightBg ? st.primary : "rgba(255,255,255,0.22)", "#ffffff");
                }
                var divX = lx + boxS + Math.round(pad * 0.75);
                ctx.fillStyle = withAlpha(textCol, 0.28);
                ctx.fillRect(divX, h * 0.24, Math.max(2, Math.round(w * 0.002)), h * 0.52);

                var rightZone = st.cta ? Math.round(w * 0.24) : 0;
                var txX = divX + Math.round(pad * 0.75);
                var txW = Math.max(200, w - txX - pad - rightZone);
                var mhSize = Math.round(Math.min(h * 0.17, txW * 0.075));
                ctx.font = "800 " + mhSize + 'px "Segoe UI", system-ui, sans-serif';
                var mhLines = wrapLines(ctx, st.headline, txW, 2);
                var msSize = Math.round(Math.max(13, mhSize * 0.44));
                ctx.font = "500 " + msSize + 'px "Segoe UI", system-ui, sans-serif';
                var msLines = wrapLines(ctx, st.subheadline, txW, 2);
                var totalH = mhLines.length * mhSize * 1.15 + msLines.length * msSize * 1.3 + (st.urlLabel ? msSize * 1.5 : 0);
                var ty = (h - totalH) / 2;

                ctx.textAlign = "left";
                ctx.textBaseline = "top";
                ctx.fillStyle = textCol;
                ctx.font = "800 " + mhSize + 'px "Segoe UI", system-ui, sans-serif';
                mhLines.forEach(function (ln) {
                    ctx.fillText(ln, txX, ty);
                    ty += Math.round(mhSize * 1.15);
                });
                ctx.fillStyle = subCol;
                ctx.font = "500 " + msSize + 'px "Segoe UI", system-ui, sans-serif';
                msLines.forEach(function (ln) {
                    ctx.fillText(ln, txX, ty);
                    ty += Math.round(msSize * 1.3);
                });
                if (st.urlLabel) {
                    ctx.fillStyle = withAlpha(textCol, 0.8);
                    ctx.font = "700 " + Math.round(msSize * 0.92) + 'px "Segoe UI", system-ui, sans-serif';
                    ctx.fillText(st.urlLabel, txX, ty + msSize * 0.25);
                }
                if (st.cta) {
                    var mcSize = Math.round(Math.max(14, h * 0.055));
                    drawCtaPill(st.cta, w - pad, (h - mcSize * 2.25) / 2, mcSize, ctaBg, ctaFg, "right");
                }
            } else if (st.layout === "left_editorial") {
                // Bold vertical accent bar on left
                var barW = Math.max(10, Math.round(w * 0.014));
                ctx.fillStyle = isLightBg ? st.primary : withAlpha("#ffffff", 0.7);
                ctx.fillRect(0, 0, barW, h);

                var edPad = pad + barW;
                var topY = pad;
                var markS = Math.round(Math.min(w, h) * 0.14);
                if (img) {
                    roundRectPath(ctx, edPad, topY, markS * 1.3, markS, markS * 0.18);
                    ctx.fillStyle = isLightBg ? "#ffffff" : "rgba(255,255,255,0.94)";
                    ctx.fill();
                    drawContainedImage(ctx, img, edPad + markS * 0.1, topY + markS * 0.1, markS * 1.1, markS * 0.8);
                } else {
                    drawMonogramBadge(ctx, edPad + markS / 2, topY + markS / 2, markS, companyName, isLightBg ? st.primary : "rgba(255,255,255,0.22)", "#ffffff");
                }
                var eyX = edPad + (img ? markS * 1.3 : markS) + Math.round(pad * 0.45);
                ctx.fillStyle = withAlpha(textCol, 0.82);
                ctx.font = "700 " + Math.round(Math.max(13, markS * 0.24)) + 'px "Segoe UI", system-ui, sans-serif';
                ctx.textAlign = "left";
                ctx.textBaseline = "middle";
                ctx.fillText(companyName.toUpperCase(), eyX, topY + markS / 2);

                var maxW = w - edPad - pad * 1.2;
                var ehSize = Math.round(Math.min(w * 0.072, h * 0.135));
                ctx.font = "800 " + ehSize + 'px "Segoe UI", system-ui, sans-serif';
                var ehLines = wrapLines(ctx, st.headline, maxW, 3);
                var hy = topY + markS + Math.round(h * 0.08);
                ctx.textBaseline = "top";
                ctx.fillStyle = textCol;
                ehLines.forEach(function (ln) {
                    ctx.fillText(ln, edPad, hy);
                    hy += Math.round(ehSize * 1.12);
                });

                var esSize = Math.round(Math.max(14, ehSize * 0.4));
                ctx.font = "500 " + esSize + 'px "Segoe UI", system-ui, sans-serif';
                var esLines = wrapLines(ctx, st.subheadline, maxW * 0.85, 2);
                ctx.fillStyle = subCol;
                hy += Math.round(h * 0.025);
                esLines.forEach(function (ln) {
                    ctx.fillText(ln, edPad, hy);
                    hy += Math.round(esSize * 1.32);
                });

                var ecSize = Math.round(Math.max(14, ehSize * 0.34));
                var footY = h - pad - ecSize * 2.25;
                if (st.cta) {
                    drawCtaPill(st.cta, edPad, footY, ecSize, ctaBg, ctaFg, "left");
                }
                if (st.urlLabel) {
                    ctx.fillStyle = withAlpha(textCol, 0.82);
                    ctx.font = "700 " + Math.round(Math.max(12, ecSize * 0.88)) + 'px "Segoe UI", system-ui, sans-serif';
                    ctx.textAlign = "right";
                    ctx.textBaseline = "middle";
                    ctx.fillText(st.urlLabel, w - pad, footY + ecSize * 1.12);
                }
            } else {
                // split_hero / diagonal_tech (or narrow minimal_bar)
                var isTall = h > w * 1.05;
                var leftW = isTall ? w - pad * 2 : Math.round((w - pad * 2) * 0.62);
                var shSize = Math.round(Math.min(leftW * 0.115, h * 0.125));
                ctx.font = "800 " + shSize + 'px "Segoe UI", system-ui, sans-serif';
                var shLines = wrapLines(ctx, st.headline, leftW, 3);
                var ssSize = Math.round(Math.max(14, shSize * 0.42));
                ctx.font = "500 " + ssSize + 'px "Segoe UI", system-ui, sans-serif';
                var ssLines = wrapLines(ctx, st.subheadline, leftW * 0.94, 3);
                var scSize = Math.round(Math.max(14, shSize * 0.34));
                var eySize = Math.round(Math.max(11, scSize * 0.74));
                var eyText = companyName ? companyName.toUpperCase() : "";

                var blockH = (eyText ? eySize * 2.6 : 0) + shLines.length * shSize * 1.14 + ssLines.length * ssSize * 1.32 + (st.cta ? scSize * 2.9 : 0) + (st.urlLabel ? ssSize * 1.6 : 0) + shSize * 0.5;
                var startY = isTall ? pad * 1.1 : Math.max(pad, Math.round((h - blockH) / 2));

                ctx.textAlign = "left";
                ctx.textBaseline = "top";
                var yCursor = startY;
                if (eyText) {
                    ctx.font = "700 " + eySize + 'px "Segoe UI", system-ui, sans-serif';
                    var ew = Math.min(leftW, Math.round(ctx.measureText(eyText).width + eySize * 1.8));
                    var eh = Math.round(eySize * 1.9);
                    roundRectPath(ctx, pad, yCursor, ew, eh, eh / 2);
                    ctx.fillStyle = isLightBg ? withAlpha(st.primary, 0.12) : "rgba(255,255,255,0.14)";
                    ctx.fill();
                    ctx.strokeStyle = isLightBg ? withAlpha(st.primary, 0.35) : "rgba(255,255,255,0.28)";
                    ctx.lineWidth = 1.5;
                    ctx.stroke();
                    ctx.fillStyle = isLightBg ? st.primary : textCol;
                    ctx.textBaseline = "middle";
                    ctx.fillText(eyText, pad + eySize * 0.9, yCursor + eh / 2);
                    ctx.textBaseline = "top";
                    yCursor += eh + Math.round(eySize * 0.9);
                }
                ctx.fillStyle = textCol;
                ctx.font = "800 " + shSize + 'px "Segoe UI", system-ui, sans-serif';
                shLines.forEach(function (ln) {
                    ctx.fillText(ln, pad, yCursor);
                    yCursor += Math.round(shSize * 1.14);
                });
                yCursor += Math.round(shSize * 0.25);
                ctx.fillStyle = subCol;
                ctx.font = "500 " + ssSize + 'px "Segoe UI", system-ui, sans-serif';
                ssLines.forEach(function (ln) {
                    ctx.fillText(ln, pad, yCursor);
                    yCursor += Math.round(ssSize * 1.32);
                });
                if (st.cta) {
                    yCursor += Math.round(ssSize * 0.9);
                    drawCtaPill(st.cta, pad, yCursor, scSize, ctaBg, ctaFg, "left");
                    yCursor += Math.round(scSize * 2.25);
                }
                if (st.urlLabel) {
                    yCursor += Math.round(ssSize * 0.65);
                    ctx.fillStyle = withAlpha(textCol, 0.8);
                    ctx.font = "700 " + Math.round(ssSize * 0.88) + 'px "Segoe UI", system-ui, sans-serif';
                    ctx.fillText(st.urlLabel, pad, yCursor);
                }

                // Right / Bottom frosted logo showcase card
                var cardS = isTall
                    ? Math.round(Math.min(w * 0.62, h - yCursor - pad * 1.6))
                    : Math.round(Math.min((w - pad * 2) * 0.34, h * 0.68));
                if (cardS > 60) {
                    var cxBox = isTall ? (w - cardS) / 2 : w - pad - cardS;
                    var cyBox = isTall ? h - pad - cardS : (h - cardS) / 2;
                    ctx.save();
                    roundRectPath(ctx, cxBox, cyBox, cardS, cardS, cardS * 0.14);
                    ctx.fillStyle = isLightBg ? "#ffffff" : "rgba(255,255,255,0.92)";
                    ctx.shadowColor = "rgba(0,0,0,0.22)";
                    ctx.shadowBlur = Math.round(cardS * 0.14);
                    ctx.shadowOffsetY = Math.round(cardS * 0.04);
                    ctx.fill();
                    ctx.restore();
                    if (img) {
                        var innerPad = Math.round(cardS * 0.14);
                        drawContainedImage(ctx, img, cxBox + innerPad, cyBox + innerPad, cardS - innerPad * 2, cardS - innerPad * 2);
                    } else {
                        drawMonogramBadge(ctx, cxBox + cardS / 2, cyBox + cardS / 2, cardS * 0.72, companyName, st.primary, "#ffffff");
                    }
                }
            }

            // Safe-zone overlay (preview ONLY — excluded from PNG/SVG export!)
            if (includeSafe && st.safeW > 0 && st.safeH > 0) {
                var sx = (w - Math.min(w, st.safeW)) / 2;
                var sy = (h - Math.min(h, st.safeH)) / 2;
                var sw = Math.min(w, st.safeW);
                var sh = Math.min(h, st.safeH);
                ctx.save();
                ctx.fillStyle = "rgba(15, 23, 42, 0.24)";
                ctx.beginPath();
                ctx.rect(0, 0, w, h);
                ctx.rect(sx, sy, sw, sh);
                ctx.fill("evenodd");
                ctx.setLineDash([Math.max(8, Math.round(w * 0.01)), Math.max(6, Math.round(w * 0.008))]);
                ctx.strokeStyle = "#22d3ee";
                ctx.lineWidth = Math.max(2, Math.round(Math.min(w, h) * 0.004));
                ctx.strokeRect(sx, sy, sw, sh);
                ctx.setLineDash([]);
                var lbl = "SAFE ZONE " + st.safeW + "×" + st.safeH + (st.safeNote ? " • " + st.safeNote : "");
                var lFont = Math.max(12, Math.round(Math.min(w, h) * 0.025));
                ctx.font = "700 " + lFont + 'px "Segoe UI", system-ui, sans-serif';
                var lw = Math.min(sw - 16, ctx.measureText(lbl).width + 20);
                roundRectPath(ctx, sx + 10, sy + 10, lw, lFont * 1.9, 6);
                ctx.fillStyle = "rgba(8, 51, 68, 0.88)";
                ctx.fill();
                ctx.fillStyle = "#67e8f9";
                ctx.textAlign = "left";
                ctx.textBaseline = "middle";
                ctx.fillText(lbl, sx + 20, sy + 10 + lFont * 0.95);
                ctx.restore();
            }

            if (metaEl) {
                metaEl.textContent = st.w + " × " + st.h + " px"
                    + (st.safeW && st.safeH ? "  •  Safe Zone: " + st.safeW + " × " + st.safeH + " px" : "")
                    + (st.safeNote ? "  •  " + st.safeNote : "");
            }
        }

        function refreshBanner() {
            var st = getState();
            var myTok = ++renderToken;
            loadImageSafe(st.logoUrl).then(function (entry) {
                if (myTok !== renderToken) return;
                drawBanner(st, entry, st.showSafe, false);
            });
        }

        function applyPreset(btn) {
            activePreset = btn;
            presetBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
            var d = btn.dataset;
            var customStage = el("bk-banner-custom-stage");
            var builderWrap = el("bk-banner-builder-wrap");
            if (d.designMode === "custom_upload" && customStage && builderWrap) {
                builderWrap.style.display = "none";
                customStage.style.display = "";
                var cImg = el("bk-bn-custom-img");
                var cMeta = el("bk-bn-custom-meta");
                var cDl = el("bk-bn-custom-dl");
                if (cImg) cImg.src = d.customBanner || "";
                if (cMeta) cMeta.textContent = (d.width || "") + " × " + (d.height || "") + " px" + (d.customFilename ? "  •  " + d.customFilename : "");
                if (cDl) {
                    cDl.href = d.customBannerDl || d.customBanner || "#";
                    cDl.style.display = d.customBanner ? "" : "none";
                }
                return;
            }
            if (customStage) customStage.style.display = "none";
            if (builderWrap) builderWrap.style.display = "";
            var setV = function (id, v) { var n = el(id); if (n) n.value = v || ""; };
            var setC = function (id, f) { var n = el(id); if (n) n.checked = f === "1"; };
            setV("bk-bn-layout", d.layout || "split_hero");
            setV("bk-bn-bg", d.bg || "gradient");
            setV("bk-bn-primary", normalizeHex(d.primary || "#059669"));
            setV("bk-bn-secondary", normalizeHex(d.secondary || "#0f172a"));
            setV("bk-bn-text", normalizeHex(d.text || "#ffffff"));
            setV("bk-bn-logo", d.logo || "");
            setV("bk-bn-headline", d.headline || "");
            setV("bk-bn-subheadline", d.subheadline || "");
            setV("bk-bn-cta", d.cta || "");
            setV("bk-bn-url", d.urlLabel || "");
            setC("bk-bn-safe-zone", d.safeDefault || "0");
            refreshBanner();
        }

        presetBtns.forEach(function (b) {
            b.addEventListener("click", function () { applyPreset(b); });
        });

        ["bk-bn-headline", "bk-bn-subheadline", "bk-bn-cta", "bk-bn-url",
         "bk-bn-layout", "bk-bn-bg", "bk-bn-primary", "bk-bn-secondary",
         "bk-bn-text", "bk-bn-logo", "bk-bn-safe-zone"].forEach(function (id) {
            var n = el(id);
            if (n) {
                n.addEventListener("input", refreshBanner);
                n.addEventListener("change", refreshBanner);
            }
        });

        root.querySelectorAll(".bk-bn-swatch").forEach(function (btn) {
            btn.addEventListener("click", function () {
                var targetId = btn.dataset.target === "secondary" ? "bk-bn-secondary" : (btn.dataset.target === "text" ? "bk-bn-text" : "bk-bn-primary");
                var inp = el(targetId);
                if (inp && btn.dataset.color) {
                    inp.value = normalizeHex(btn.dataset.color);
                    refreshBanner();
                }
            });
        });

        var resetBtn = el("bk-bn-reset");
        if (resetBtn) {
            resetBtn.addEventListener("click", function () {
                if (activePreset) applyPreset(activePreset);
                showToast("Preset reset to defaults");
            });
        }

        var dlPngBtn = el("bk-bn-dl-png");
        if (dlPngBtn) {
            dlPngBtn.addEventListener("click", function () {
                var st = getState();
                var fname = safeSlug(st.presetName + "_" + st.w + "x" + st.h, "banner") + ".png";
                loadImageSafe(st.logoUrl).then(function (entry) {
                    drawBanner(st, entry, false, false);
                    exportCanvasPng(canvas, fname, function () {
                        drawBanner(st, null, false, true);
                    }, showToast);
                    // Restore preview safe-zone overlay after export
                    setTimeout(function () {
                        drawBanner(st, entry, st.showSafe, false);
                    }, 60);
                });
            });
        }

        var dlSvgBtn = el("bk-bn-dl-svg");
        if (dlSvgBtn) {
            dlSvgBtn.addEventListener("click", function () {
                var st = getState();
                var w = st.w, h = st.h;
                var isLightBg = st.bgStyle === "solid_light";
                var textCol = isLightBg && isLightHex(st.text) ? "#0f172a" : st.text;
                var ctaBg = isLightBg ? st.primary : "#ffffff";
                var ctaFg = isLightBg ? "#ffffff" : st.primary;
                var pad = Math.round(Math.min(w, h) * 0.085);
                var hSize = Math.round(Math.min(w * 0.06, h * 0.115));
                var sSize = Math.round(Math.max(14, hSize * 0.42));
                var cSize = Math.round(Math.max(14, hSize * 0.35));
                ctx.font = "800 " + hSize + 'px "Segoe UI", system-ui, sans-serif';
                var hLines = wrapLines(ctx, st.headline, st.layout === "centered_badge" ? w - pad * 2 : (w - pad * 2) * 0.62, 3);
                ctx.font = "500 " + sSize + 'px "Segoe UI", system-ui, sans-serif';
                var sLines = wrapLines(ctx, st.subheadline, st.layout === "centered_badge" ? w - pad * 2 : (w - pad * 2) * 0.58, 2);

                imageToDataUri(st.logoUrl).then(function (dataUri) {
                    var bgDef = "";
                    var bgRect = "";
                    if (st.bgStyle === "architectural_glass") {
                var baseAg = isLightHex(s) ? "#0b1422" : shadeHex(s, 0.42);
                var agGrad = ctx.createLinearGradient(0, 0, w, h);
                agGrad.addColorStop(0, baseAg);
                agGrad.addColorStop(0.55, shadeHex(p, 0.48));
                agGrad.addColorStop(1, shadeHex(s, 0.72));
                ctx.fillStyle = agGrad;
                ctx.fillRect(0, 0, w, h);
                // Architectural blueprint grid
                var agStep = Math.max(32, Math.round(Math.min(w, h) / 11));
                ctx.strokeStyle = "rgba(255,255,255,0.065)";
                ctx.lineWidth = Math.max(1, Math.round(agStep / 48));
                for (var agx = 0; agx <= w; agx += agStep) {
                    ctx.beginPath(); ctx.moveTo(agx, 0); ctx.lineTo(agx, h); ctx.stroke();
                }
                for (var agy = 0; agy <= h; agy += agStep) {
                    ctx.beginPath(); ctx.moveTo(0, agy); ctx.lineTo(w, agy); ctx.stroke();
                }
                // Volumetric corner glows
                var g1 = ctx.createRadialGradient(w * 0.14, h * 0.18, 0, w * 0.14, h * 0.18, Math.max(w, h) * 0.56);
                g1.addColorStop(0, withAlpha(p, 0.52));
                g1.addColorStop(1, "rgba(0,0,0,0)");
                ctx.fillStyle = g1;
                ctx.fillRect(0, 0, w, h);
                var g2 = ctx.createRadialGradient(w * 0.88, h * 0.82, 0, w * 0.88, h * 0.82, Math.max(w, h) * 0.48);
                g2.addColorStop(0, "rgba(255,255,255,0.16)");
                g2.addColorStop(1, "rgba(255,255,255,0)");
                ctx.fillStyle = g2;
                ctx.fillRect(0, 0, w, h);
                // Frosted inner glass frame & architectural corner brackets
                var fp = Math.round(Math.min(w, h) * 0.045);
                roundRectPath(ctx, fp, fp, w - fp * 2, h - fp * 2, Math.round(Math.min(w, h) * 0.032));
                ctx.fillStyle = "rgba(255,255,255,0.045)";
                ctx.fill();
                ctx.strokeStyle = "rgba(255,255,255,0.16)";
                ctx.lineWidth = Math.max(1.5, Math.round(Math.min(w, h) * 0.0025));
                ctx.stroke();
                var bl = Math.round(Math.min(w, h) * 0.06);
                ctx.strokeStyle = withAlpha(p, 0.85);
                ctx.lineWidth = Math.max(2.5, Math.round(Math.min(w, h) * 0.005));
                ctx.beginPath();
                ctx.moveTo(fp, fp + bl); ctx.lineTo(fp, fp); ctx.lineTo(fp + bl, fp);
                ctx.moveTo(w - fp - bl, h - fp); ctx.lineTo(w - fp, h - fp); ctx.lineTo(w - fp, h - fp - bl);
                ctx.stroke();
            } else if (st.bgStyle === "solid_light") {
                        bgRect = `<rect width="${w}" height="${h}" fill="#f8fafc"/><rect width="${w}" height="${Math.max(8, Math.round(h * 0.018))}" fill="${st.primary}"/>`;
                    } else if (st.bgStyle === "solid_dark") {
                        bgRect = `<rect width="${w}" height="${h}" fill="${shadeHex(st.secondary, 0.55)}"/><rect y="${h - 10}" width="${w}" height="10" fill="${st.primary}"/>`;
                    } else if (st.bgStyle === "architectural_glass") {
                        bgDef = `<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="${shadeHex(st.secondary, 0.45)}"/><stop offset="55%" stop-color="${shadeHex(st.primary, 0.5)}"/><stop offset="100%" stop-color="${shadeHex(st.secondary, 0.72)}"/></linearGradient>`;
                        var fpSvg = Math.round(Math.min(w, h) * 0.045);
                        bgRect = `<rect width="${w}" height="${h}" fill="url(#bg)"/><rect x="${fpSvg}" y="${fpSvg}" width="${w - fpSvg * 2}" height="${h - fpSvg * 2}" rx="20" fill="#ffffff" fill-opacity="0.05" stroke="#ffffff" stroke-opacity="0.2" stroke-width="2"/>`;
                    } else {
                        bgDef = `<linearGradient id="bg" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="${st.primary}"/><stop offset="100%" stop-color="${st.secondary}"/></linearGradient>`;
                        bgRect = `<rect width="${w}" height="${h}" fill="url(#bg)"/>`;
                    }
                    var anchor = st.layout === "centered_badge" ? "middle" : "start";
                    var tx = st.layout === "centered_badge" ? w / 2 : pad;
                    var ty = st.layout === "centered_badge" ? Math.round(h * 0.42) : Math.round(h * 0.28);
                    var textSvg = "";
                    hLines.forEach(function (ln, i) {
                        textSvg += `<text x="${tx}" y="${ty + i * Math.round(hSize * 1.15)}" text-anchor="${anchor}" fill="${textCol}" font-family="Segoe UI, system-ui, sans-serif" font-weight="800" font-size="${hSize}">${esc(ln)}</text>`;
                    });
                    var sy = ty + hLines.length * Math.round(hSize * 1.15) + Math.round(sSize * 0.4);
                    sLines.forEach(function (ln, i) {
                        textSvg += `<text x="${tx}" y="${sy + i * Math.round(sSize * 1.32)}" text-anchor="${anchor}" fill="${textCol}" fill-opacity="0.86" font-family="Segoe UI, system-ui, sans-serif" font-weight="500" font-size="${sSize}">${esc(ln)}</text>`;
                    });
                    var cy = sy + sLines.length * Math.round(sSize * 1.32) + Math.round(cSize * 0.9);
                    var ctaSvg = "";
                    if (st.cta) {
                        var cw = Math.round(st.cta.length * cSize * 0.62 + cSize * 2.2);
                        var ch = Math.round(cSize * 2.25);
                        var cx = st.layout === "centered_badge" ? (w - cw) / 2 : pad;
                        ctaSvg = `<rect x="${cx}" y="${cy}" width="${cw}" height="${ch}" rx="${ch / 2}" fill="${ctaBg}"/><text x="${cx + cw / 2}" y="${cy + ch / 2 + cSize * 0.34}" text-anchor="middle" fill="${ctaFg}" font-family="Segoe UI, system-ui, sans-serif" font-weight="700" font-size="${cSize}">${esc(st.cta)}</text>`;
                    }
                    var urlSvg = st.urlLabel
                        ? `<text x="${tx}" y="${h - pad * 0.65}" text-anchor="${anchor}" fill="${textCol}" fill-opacity="0.78" font-family="Segoe UI, system-ui, sans-serif" font-weight="700" font-size="${Math.round(cSize * 0.85)}">${esc(st.urlLabel)}</text>`
                        : "";
                    var cardS = Math.round(Math.min(w * 0.28, h * 0.6));
                    var logoX = st.layout === "centered_badge" ? (w - cardS * 0.55) / 2 : w - pad - cardS;
                    var logoY = st.layout === "centered_badge" ? pad : (h - cardS) / 2;
                    var boxS = st.layout === "centered_badge" ? cardS * 0.55 : cardS;
                    var logoSvg = dataUri
                        ? `<rect x="${logoX}" y="${logoY}" width="${boxS}" height="${boxS}" rx="${Math.round(boxS * 0.14)}" fill="#ffffff" fill-opacity="0.94"/><image href="${dataUri}" x="${logoX + Math.round(boxS * 0.12)}" y="${logoY + Math.round(boxS * 0.12)}" width="${Math.round(boxS * 0.76)}" height="${Math.round(boxS * 0.76)}" preserveAspectRatio="xMidYMid meet"/>`
                        : `<rect x="${logoX}" y="${logoY}" width="${boxS}" height="${boxS}" rx="${Math.round(boxS * 0.2)}" fill="${st.primary}"/><text x="${logoX + boxS / 2}" y="${logoY + boxS / 2 + boxS * 0.14}" text-anchor="middle" fill="#ffffff" font-family="Segoe UI, system-ui, sans-serif" font-weight="800" font-size="${Math.round(boxS * 0.36)}">${esc(monogram(companyName))}</text>`;

                    var svg = `<?xml version="1.0" encoding="UTF-8"?>\n<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 ${w} ${h}" width="${w}" height="${h}"><defs>${bgDef}</defs>${bgRect}${logoSvg}${textSvg}${ctaSvg}${urlSvg}</svg>`;
                    downloadBlob(new Blob([svg], { type: "image/svg+xml;charset=utf-8" }), safeSlug(st.presetName + "_" + w + "x" + h, "banner") + ".svg");
                    showToast("Downloaded vector .svg banner!");
                });
            });
        }

        if (activePreset) applyPreset(activePreset);
        else refreshBanner();
    }

    // ── 3. Business Card Dual 300-DPI Canvas Studio ─────────────────────────
    function initCardStudio(root, showToast) {
        var fCanvas = document.getElementById("bk-card-front-canvas");
        var bCanvas = document.getElementById("bk-card-back-canvas");
        if (!fCanvas || !bCanvas) return;
        var presetBtns = Array.from(root.querySelectorAll("#bk-card-presets .bk-preset-pill"));
        var activePreset = presetBtns[0] || null;
        var kitSlug = root.dataset.kitSlug || "default";
        var token = root.dataset.token || "";
        var renderToken = 0;

        var el = function (id) { return document.getElementById(id); };
        var val = function (id, fb) { var n = el(id); return n ? n.value : (fb || ""); };
        var chk = function (id, fb) { var n = el(id); return n ? n.checked : !!fb; };

        var CARD_SIZES = {
            us_standard: { w: 1050, h: 600, label: '3.5" × 2.0" (1050×600 px @ 300 DPI)', physW: "3.5in", physH: "2in" },
            eu_iso: { w: 1004, h: 650, label: "85 × 55 mm (1004×650 px @ 300 DPI)", physW: "85mm", physH: "55mm" },
            square: { w: 750, h: 750, label: '2.5" × 2.5" (750×750 px @ 300 DPI)', physW: "2.5in", physH: "2.5in" },
        };

        function getState() {
            var d = activePreset ? activePreset.dataset : {};
            var fmt = val("bk-bc-format", d.format || "us_standard");
            return {
                presetName: activePreset ? activePreset.textContent.trim() : "Card",
                fmt: fmt,
                size: CARD_SIZES[fmt] || CARD_SIZES.us_standard,
                layout: val("bk-bc-layout", d.layout || "executive_split"),
                frontTheme: val("bk-bc-front-theme", d.frontTheme || "light"),
                backTheme: val("bk-bc-back-theme", d.backTheme || "dark"),
                accent: normalizeHex(val("bk-bc-accent", d.accent || "#059669"), "#059669"),
                logoUrl: val("bk-bc-logo", d.logo || ""),
                name: val("bk-bc-name", d.name || ""),
                title: val("bk-bc-title", d.title || ""),
                company: val("bk-bc-company", d.company || root.dataset.companyName || ""),
                email: val("bk-bc-email", d.email || ""),
                phone: val("bk-bc-phone", d.phone || ""),
                web: val("bk-bc-web", d.web || ""),
                address: val("bk-bc-address", d.address || ""),
                tagline: val("bk-bc-tagline", d.tagline || ""),
                qrMode: val("bk-bc-qr-mode", d.qrMode || "vcard"),
                showQr: chk("bk-bc-show-qr", d.showQr !== "0"),
                showBleed: chk("bk-bc-show-bleed", false),
            };
        }

        function cleanVcard(v) {
            return String(v || "").replace(/[\x00-\x1f\x7f]+/g, " ").replace(/;/g, "\\;").trim();
        }

        function buildVcard(st) {
            var lines = ["BEGIN:VCARD", "VERSION:3.0", "FN:" + (cleanVcard(st.name || st.company) || "Contact")];
            if (st.company) lines.push("ORG:" + cleanVcard(st.company));
            if (st.title) lines.push("TITLE:" + cleanVcard(st.title));
            if (st.phone) lines.push("TEL;TYPE=WORK,CELL:" + cleanVcard(st.phone));
            if (st.email) lines.push("EMAIL;TYPE=WORK,INTERNET:" + cleanVcard(st.email));
            if (st.web) lines.push("URL:" + cleanVcard(st.web));
            if (st.address) lines.push("ADR;TYPE=WORK:;;" + cleanVcard(st.address) + ";;;;");
            lines.push("END:VCARD");
            return lines.join("\r\n") + "\r\n";
        }

        function getQrPayload(st) {
            if (st.qrMode === "website") {
                return st.web || location.origin;
            }
            if (st.qrMode === "brand_kit") {
                return location.origin + "/brand-kit/" + encodeURIComponent(kitSlug) + (token ? "?token=" + encodeURIComponent(token) : "");
            }
            return buildVcard(st);
        }

        function themeColors(theme, accent) {
            if (theme === "brand") {
                return {
                    bg: accent,
                    fg: isLightHex(accent) ? "#0f172a" : "#ffffff",
                    muted: isLightHex(accent) ? "rgba(15,23,42,0.74)" : "rgba(255,255,255,0.82)",
                    accentLine: isLightHex(accent) ? "#0f172a" : "#ffffff",
                    subtle: "rgba(255,255,255,0.14)",
                };
            }
            if (theme === "dark") {
                return {
                    bg: "#0b1420",
                    fg: "#f8fafc",
                    muted: "#cbd5e1",
                    accentLine: accent,
                    subtle: "rgba(255,255,255,0.08)",
                };
            }
            return {
                bg: "#ffffff",
                fg: "#0f172a",
                muted: "#475569",
                accentLine: accent,
                subtle: "#f1f5f9",
            };
        }

        function drawCropMarks(ctx, bleed, w, h) {
            ctx.save();
            var mLen = 22;
            var gap = 5;
            ctx.strokeStyle = "#334155";
            ctx.lineWidth = 1.5;
            var corners = [
                [bleed, bleed, -1, -1],
                [bleed + w, bleed, 1, -1],
                [bleed, bleed + h, -1, 1],
                [bleed + w, bleed + h, 1, 1],
            ];
            corners.forEach(function (c) {
                var cx = c[0], cy = c[1], dx = c[2], dy = c[3];
                ctx.beginPath();
                ctx.moveTo(cx + dx * gap, cy);
                ctx.lineTo(cx + dx * (gap + mLen), cy);
                ctx.moveTo(cx, cy + dy * gap);
                ctx.lineTo(cx, cy + dy * (gap + mLen));
                ctx.stroke();
            });
            ctx.setLineDash([6, 6]);
            ctx.strokeStyle = "rgba(14,165,233,0.45)";
            ctx.lineWidth = 1;
            ctx.strokeRect(bleed, bleed, w, h);
            ctx.restore();
        }

        function drawFront(st, imgEntry, qrImg, skipLogo) {
            var bleed = st.showBleed ? 36 : 0;
            var w = st.size.w, h = st.size.h;
            fCanvas.width = w + bleed * 2;
            fCanvas.height = h + bleed * 2;
            var ctx = fCanvas.getContext("2d");
            var tc = themeColors(st.frontTheme, st.accent);
            var img = (!skipLogo && imgEntry) ? imgEntry.img : null;

            ctx.fillStyle = st.showBleed ? "#e2e8f0" : tc.bg;
            ctx.fillRect(0, 0, fCanvas.width, fCanvas.height);

            ctx.save();
            ctx.translate(bleed, bleed);
            ctx.fillStyle = tc.bg;
            ctx.fillRect(0, 0, w, h);

            var pad = Math.round(Math.min(w, h) * 0.088);

            if (st.layout === "bold_accent") {
                var panelW = st.fmt === "square" ? w : Math.round(w * 0.36);
                var panelH = st.fmt === "square" ? Math.round(h * 0.38) : h;
                ctx.fillStyle = st.frontTheme === "brand" ? shadeHex(st.accent, 0.72) : st.accent;
                ctx.fillRect(0, 0, panelW, panelH);
                var lBox = Math.round(Math.min(panelW, panelH) * 0.56);
                var lx = (panelW - lBox) / 2;
                var ly = (panelH - lBox) / 2;
                if (img) {
                    roundRectPath(ctx, lx, ly, lBox, lBox, lBox * 0.16);
                    ctx.fillStyle = "rgba(255,255,255,0.95)";
                    ctx.fill();
                    drawContainedImage(ctx, img, lx + lBox * 0.1, ly + lBox * 0.1, lBox * 0.8, lBox * 0.8);
                } else {
                    drawMonogramBadge(ctx, panelW / 2, panelH / 2, lBox * 0.85, st.company || st.name, "rgba(255,255,255,0.22)", "#ffffff");
                }
                var tx = st.fmt === "square" ? pad : panelW + pad;
                var ty = st.fmt === "square" ? panelH + pad * 0.85 : pad * 1.15;
                var tw = st.fmt === "square" ? w - pad * 2 : w - panelW - pad * 1.8;
                drawFrontDetails(ctx, st, tc, tx, ty, tw, h - ty - pad * 0.8);
            } else if (st.layout === "clean_band") {
                var bandH = Math.round(h * 0.22);
                ctx.fillStyle = st.frontTheme === "brand" ? shadeHex(st.accent, 0.72) : st.accent;
                ctx.fillRect(0, h - bandH, w, bandH);
                var lm = Math.round(Math.min(w, h) * 0.18);
                if (img) {
                    drawContainedImage(ctx, img, w - pad - lm * 1.3, pad * 0.9, lm * 1.3, lm);
                } else {
                    drawMonogramBadge(ctx, w - pad - lm / 2, pad * 0.9 + lm / 2, lm * 0.82, st.company || st.name, st.accent, "#ffffff");
                }
                drawFrontDetails(ctx, st, tc, pad, pad * 1.05, w - pad * 2.5 - lm, h - bandH - pad * 1.3, true);
                ctx.fillStyle = "#ffffff";
                ctx.font = "700 " + Math.round(Math.min(w, h) * 0.036) + 'px "Segoe UI", system-ui, sans-serif';
                ctx.textBaseline = "middle";
                ctx.textAlign = "left";
                ctx.fillText(st.web || st.email || st.company, pad, h - bandH / 2);
                ctx.textAlign = "right";
                ctx.fillText(st.phone || "", w - pad, h - bandH / 2);
            } else if (st.layout === "minimal_modern") {
                ctx.fillStyle = tc.accentLine;
                ctx.fillRect(0, 0, w, Math.max(10, Math.round(h * 0.022)));
                var ms = Math.round(Math.min(w, h) * 0.15);
                if (img) drawContainedImage(ctx, img, pad, pad, ms * 1.5, ms);
                else drawMonogramBadge(ctx, pad + ms / 2, pad + ms / 2, ms * 0.9, st.company || st.name, st.accent, "#ffffff");
                ctx.fillStyle = tc.accentLine;
                ctx.font = "700 " + Math.round(Math.min(w, h) * 0.034) + 'px "Segoe UI", system-ui, sans-serif';
                ctx.textAlign = "right";
                ctx.textBaseline = "top";
                ctx.fillText((st.company || "").toUpperCase(), w - pad, pad + ms * 0.3);
                drawFrontDetails(ctx, st, tc, pad, pad + ms + pad * 0.55, w - pad * 2, h - (pad * 2 + ms));
            } else {
                // executive_split
                var leftW = Math.round(w * 0.56);
                ctx.fillStyle = tc.accentLine;
                ctx.fillRect(leftW, pad, Math.max(3, Math.round(w * 0.004)), h - pad * 2);
                var es = Math.round(Math.min(w, h) * 0.16);
                if (img) drawContainedImage(ctx, img, pad, pad * 0.95, es * 1.4, es);
                else drawMonogramBadge(ctx, pad + es / 2, pad * 0.95 + es / 2, es * 0.85, st.company || st.name, st.accent, "#ffffff");
                ctx.textAlign = "left";
                ctx.textBaseline = "top";
                var nameSize = Math.round(Math.min(w, h) * 0.088);
                ctx.fillStyle = tc.fg;
                ctx.font = "800 " + nameSize + 'px "Segoe UI", system-ui, sans-serif';
                var nLines = wrapLines(ctx, st.name || "Your Name", leftW - pad * 1.4, 2);
                var ny = h - pad - nLines.length * nameSize * 1.15 - Math.round(nameSize * 1.3);
                nLines.forEach(function (ln) { ctx.fillText(ln, pad, ny); ny += Math.round(nameSize * 1.12); });
                ctx.fillStyle = tc.accentLine;
                ctx.font = "600 " + Math.round(nameSize * 0.48) + 'px "Segoe UI", system-ui, sans-serif';
                wrapLines(ctx, st.title || "Title", leftW - pad * 1.4, 2).forEach(function (ln) {
                    ctx.fillText(ln, pad, ny + 4);
                    ny += Math.round(nameSize * 0.58);
                });

                var rx = leftW + Math.round(pad * 0.72);
                var qrClear = (st.showQr && qrImg) ? Math.round(Math.min(w, h) * 0.21 + 26) : 0;
                var rw = Math.max(120, w - rx - pad * 0.85 - (qrClear ? Math.round(qrClear * 0.45) : 0));
                var ry = pad * 1.25;
                ctx.fillStyle = tc.fg;
                ctx.font = "700 " + Math.round(Math.min(w, h) * 0.044) + 'px "Segoe UI", system-ui, sans-serif';
                wrapLines(ctx, st.company || "", rw, 2).forEach(function (ln) { ctx.fillText(ln, rx, ry); ry += Math.round(Math.min(w, h) * 0.056); });
                ry += 14;
                var fSize = Math.round(Math.min(w, h) * 0.036);
                ctx.font = "500 " + fSize + 'px "Segoe UI", system-ui, sans-serif';
                ctx.fillStyle = tc.muted;
                var maxY = qrClear ? h - pad - Math.round(Math.min(w, h) * 0.24) : h - pad * 0.5;
                [st.phone, st.email, st.web, st.address].filter(Boolean).forEach(function (item) {
                    var availW = ry >= maxY ? Math.max(100, w - rx - pad * 0.85 - qrClear) : rw;
                    wrapLines(ctx, item, availW, 2).forEach(function (ln) {
                        ctx.fillText(ln, rx, ry);
                        ry += Math.round(fSize * 1.45);
                    });
                    ry += 5;
                });
            }

            if (st.showQr && qrImg && st.layout !== "clean_band") {
                var qs = Math.round(Math.min(w, h) * 0.21);
                var qx = w - pad - qs;
                var qy = h - pad - qs;
                roundRectPath(ctx, qx - 8, qy - 8, qs + 16, qs + 16, 12);
                ctx.fillStyle = "#ffffff";
                ctx.fill();
                ctx.strokeStyle = "rgba(15,23,42,0.14)";
                ctx.lineWidth = 1.5;
                ctx.stroke();
                ctx.drawImage(qrImg, qx, qy, qs, qs);
            }

            ctx.restore();
            if (st.showBleed) drawCropMarks(ctx, bleed, w, h);
        }

        function drawFrontDetails(ctx, st, tc, x, y, maxW, maxH, skipContactFooter) {
            ctx.textAlign = "left";
            ctx.textBaseline = "top";
            var nSize = Math.round(Math.min(st.size.w, st.size.h) * 0.088);
            ctx.fillStyle = tc.fg;
            ctx.font = "800 " + nSize + 'px "Segoe UI", system-ui, sans-serif';
            var cy = y;
            wrapLines(ctx, st.name || "Your Name", maxW, 2).forEach(function (ln) {
                ctx.fillText(ln, x, cy);
                cy += Math.round(nSize * 1.12);
            });
            ctx.fillStyle = tc.accentLine;
            var tSize = Math.round(nSize * 0.48);
            ctx.font = "600 " + tSize + 'px "Segoe UI", system-ui, sans-serif';
            if (st.title) {
                ctx.fillText(st.title, x, cy + 4);
                cy += Math.round(tSize * 1.5);
            }
            cy += Math.round(tSize * 0.65);
            if (!skipContactFooter) {
                var cSize = Math.round(Math.min(st.size.w, st.size.h) * 0.036);
                ctx.fillStyle = tc.muted;
                ctx.font = "500 " + cSize + 'px "Segoe UI", system-ui, sans-serif';
                [st.phone, st.email, st.web, st.address].filter(Boolean).forEach(function (line) {
                    if (cy > y + maxH) return;
                    wrapLines(ctx, line, maxW * 0.85, 2).forEach(function (ln) {
                        ctx.fillText(ln, x, cy);
                        cy += Math.round(cSize * 1.42);
                    });
                });
            }
        }

        function drawBack(st, imgEntry, qrImg, skipLogo) {
            var bleed = st.showBleed ? 36 : 0;
            var w = st.size.w, h = st.size.h;
            bCanvas.width = w + bleed * 2;
            bCanvas.height = h + bleed * 2;
            var ctx = bCanvas.getContext("2d");
            var tc = themeColors(st.backTheme, st.accent);
            var img = (!skipLogo && imgEntry) ? imgEntry.img : null;

            ctx.fillStyle = st.showBleed ? "#e2e8f0" : tc.bg;
            ctx.fillRect(0, 0, bCanvas.width, bCanvas.height);

            ctx.save();
            ctx.translate(bleed, bleed);
            ctx.fillStyle = tc.bg;
            ctx.fillRect(0, 0, w, h);

            // Subtle corner geometry
            ctx.fillStyle = withAlpha(tc.accentLine, st.backTheme === "brand" ? 0.14 : 0.12);
            ctx.beginPath();
            ctx.arc(w * 0.92, h * 0.1, Math.min(w, h) * 0.36, 0, Math.PI * 2);
            ctx.fill();
            ctx.fillRect(0, h - Math.max(10, Math.round(h * 0.024)), w, Math.max(10, Math.round(h * 0.024)));

            var cx = w / 2;
            var lSize = Math.round(Math.min(w, h) * 0.32);
            var topY = Math.round(h * 0.16);
            if (img) {
                roundRectPath(ctx, cx - lSize * 0.65, topY, lSize * 1.3, lSize, lSize * 0.18);
                ctx.fillStyle = "rgba(255,255,255,0.95)";
                ctx.fill();
                drawContainedImage(ctx, img, cx - lSize * 0.52, topY + lSize * 0.12, lSize * 1.04, lSize * 0.76);
            } else {
                drawMonogramBadge(ctx, cx, topY + lSize / 2, lSize * 0.92, st.company || st.name, st.backTheme === "brand" ? "rgba(255,255,255,0.22)" : st.accent, "#ffffff");
            }

            var curY = topY + lSize + Math.round(h * 0.075);
            ctx.textAlign = "center";
            ctx.textBaseline = "top";
            ctx.fillStyle = tc.fg;
            var cSize = Math.round(Math.min(w, h) * 0.072);
            ctx.font = "800 " + cSize + 'px "Segoe UI", system-ui, sans-serif';
            ctx.fillText(st.company || "Company Name", cx, curY);
            curY += Math.round(cSize * 1.28);

            if (st.tagline) {
                ctx.fillStyle = tc.muted;
                var tgSize = Math.round(Math.min(w, h) * 0.039);
                ctx.font = "500 " + tgSize + 'px "Segoe UI", system-ui, sans-serif';
                wrapLines(ctx, st.tagline, w * 0.76, 2).forEach(function (ln) {
                    ctx.fillText(ln, cx, curY);
                    curY += Math.round(tgSize * 1.32);
                });
            }

            if (st.showQr && qrImg) {
                var qs = Math.round(Math.min(w, h) * 0.24);
                var qx = w - Math.round(Math.min(w, h) * 0.08) - qs;
                var qy = h - Math.round(Math.min(w, h) * 0.1) - qs;
                roundRectPath(ctx, qx - 8, qy - 8, qs + 16, qs + 16, 12);
                ctx.fillStyle = "#ffffff";
                ctx.fill();
                ctx.drawImage(qrImg, qx, qy, qs, qs);
                ctx.fillStyle = tc.muted;
                ctx.font = "700 " + Math.round(Math.min(w, h) * 0.024) + 'px "Segoe UI", system-ui, sans-serif';
                ctx.textAlign = "center";
                ctx.fillText(st.qrMode === "vcard" ? "SCAN TO SAVE" : (st.qrMode === "brand_kit" ? "BRAND KIT" : "VISIT SITE"), qx + qs / 2, qy - 18);
            } else if (st.web) {
                ctx.fillStyle = tc.accentLine;
                ctx.font = "700 " + Math.round(Math.min(w, h) * 0.038) + 'px "Segoe UI", system-ui, sans-serif';
                ctx.textAlign = "center";
                ctx.textBaseline = "bottom";
                ctx.fillText(st.web.replace(/^https?:\/\//i, ""), cx, h - Math.round(h * 0.08));
            }

            ctx.restore();
            if (st.showBleed) drawCropMarks(ctx, bleed, w, h);
        }

        function refreshCards() {
            var st = getState();
            var myTok = ++renderToken;
            var meta = el("bk-bc-meta");
            if (meta) meta.textContent = st.size.label + (st.showBleed ? "  •  +0.12\" Bleed & Crop Marks" : "");
            Promise.all([
                loadImageSafe(st.logoUrl),
                st.showQr ? loadQrImage(getQrPayload(st)) : Promise.resolve(null),
            ]).then(function (res) {
                if (myTok !== renderToken) return;
                drawFront(st, res[0], res[1], false);
                drawBack(st, res[0], res[1], false);
            });
        }

        function applyPreset(btn) {
            activePreset = btn;
            presetBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
            var d = btn.dataset;
            var customStage = el("bk-card-custom-stage");
            var builderWrap = el("bk-card-builder-wrap");
            if (d.designMode === "custom_upload" && customStage && builderWrap) {
                builderWrap.style.display = "none";
                customStage.style.display = "";
                var fWrap = el("bk-bc-custom-front-wrap"), fImg = el("bk-bc-custom-front-img"), fDl = el("bk-bc-custom-dl-front");
                var bWrap = el("bk-bc-custom-back-wrap"), bImg = el("bk-bc-custom-back-img"), bDl = el("bk-bc-custom-dl-back");
                var pDl = el("bk-bc-custom-dl-pdf");
                var cMeta = el("bk-bc-custom-meta");
                if (fImg) fImg.src = d.customFront || "";
                if (fWrap) fWrap.style.display = d.customFront ? "" : "none";
                if (fDl) { fDl.href = d.customFrontDl || d.customFront || "#"; fDl.style.display = d.customFront ? "" : "none"; }
                if (bImg) bImg.src = d.customBack || "";
                if (bWrap) bWrap.style.display = d.customBack ? "" : "none";
                if (bDl) { bDl.href = d.customBackDl || d.customBack || "#"; bDl.style.display = d.customBack ? "" : "none"; }
                if (pDl) { pDl.href = d.customPdfDl || d.customPdf || "#"; pDl.style.display = d.customPdf ? "" : "none"; }
                if (cMeta) {
                    var sz = CARD_SIZES[d.format || "us_standard"] || CARD_SIZES.us_standard;
                    cMeta.textContent = d.customNote || ("Official Print Artwork • " + sz.label);
                }
                return;
            }
            if (customStage) customStage.style.display = "none";
            if (builderWrap) builderWrap.style.display = "";
            var setV = function (id, v) { var n = el(id); if (n) n.value = v || ""; };
            var setC = function (id, f) { var n = el(id); if (n) n.checked = f; };
            setV("bk-bc-format", d.format || "us_standard");
            setV("bk-bc-layout", d.layout || "executive_split");
            setV("bk-bc-front-theme", d.frontTheme || "light");
            setV("bk-bc-back-theme", d.backTheme || "dark");
            setV("bk-bc-accent", normalizeHex(d.accent || "#059669"));
            setV("bk-bc-logo", d.logo || "");
            setV("bk-bc-name", d.name || "");
            setV("bk-bc-title", d.title || "");
            setV("bk-bc-company", d.company || root.dataset.companyName || "");
            setV("bk-bc-email", d.email || "");
            setV("bk-bc-phone", d.phone || "");
            setV("bk-bc-web", d.web || "");
            setV("bk-bc-address", d.address || "");
            setV("bk-bc-tagline", d.tagline || "");
            setV("bk-bc-qr-mode", d.qrMode || "vcard");
            setC("bk-bc-show-qr", d.showQr !== "0");
            setC("bk-bc-show-bleed", d.showBleed === "1");
            refreshCards();
        }

        var customVcardBtn = el("bk-bc-custom-vcard");
        if (customVcardBtn) {
            customVcardBtn.addEventListener("click", function () {
                var d = activePreset ? activePreset.dataset : {};
                var st = {
                    name: d.name || "",
                    title: d.title || "",
                    company: d.company || root.dataset.companyName || "",
                    email: d.email || "",
                    phone: d.phone || "",
                    web: d.web || "",
                    address: d.address || "",
                };
                downloadBlob(new Blob([buildVcard(st)], { type: "text/vcard;charset=utf-8" }), safeSlug(st.name || st.company, "contact") + ".vcf");
                showToast("Downloaded vCard (.vcf)!");
            });
        }

        var customPrintBtn = el("bk-bc-custom-print");
        if (customPrintBtn) {
            customPrintBtn.addEventListener("click", function () {
                var d = activePreset ? activePreset.dataset : {};
                var sz = CARD_SIZES[d.format || "us_standard"] || CARD_SIZES.us_standard;
                var fUrl = d.customFront || "";
                var bUrl = d.customBack || fUrl;
                if (!fUrl) { showToast("No artwork uploaded yet."); return; }
                var win = window.open("", "_blank", "width=920,height=700");
                if (!win) { showToast("Popup blocked — allow popups to print."); return; }
                win.document.write(
                    `<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(d.name || d.company || "Business Card")} — Print Sheet</title>`
                    + `<style>@page{margin:0.4in;}body{font-family:Segoe UI,Arial,sans-serif;text-align:center;color:#0f172a;margin:0;padding:16px;}h2{font-size:14px;margin:0 0 14px;}.grid{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;}.card-img{width:${sz.physW};height:${sz.physH};object-fit:cover;border:0.5pt dashed #94a3b8;display:block;}p{font-size:11px;color:#64748b;margin-top:14px;}@media print{.no-print{display:none;}}</style></head>`
                    + `<body><div class="no-print"><h2>${esc(d.name || d.company || "Business Card")} — ${esc(sz.label)}</h2><button onclick="window.print()" style="margin-bottom:16px;padding:8px 18px;font-weight:700;cursor:pointer;">Print / Save as PDF</button></div>`
                    + `<div class="grid"><img class="card-img" src="${esc(fUrl)}" alt="Front"/><img class="card-img" src="${esc(bUrl)}" alt="Back"/><img class="card-img" src="${esc(fUrl)}" alt="Front"/><img class="card-img" src="${esc(bUrl)}" alt="Back"/></div>`
                    + `<p class="no-print">Print at 100% scale (disable "Fit to Page") for exact physical dimensions.</p></body></html>`
                );
                win.document.close();
                setTimeout(function () { try { win.focus(); win.print(); } catch (e) {} }, 350);
            });
        }

        presetBtns.forEach(function (b) { b.addEventListener("click", function () { applyPreset(b); }); });
        ["bk-bc-name", "bk-bc-title", "bk-bc-company", "bk-bc-email", "bk-bc-phone", "bk-bc-web",
         "bk-bc-address", "bk-bc-tagline", "bk-bc-format", "bk-bc-layout", "bk-bc-front-theme",
         "bk-bc-back-theme", "bk-bc-accent", "bk-bc-logo", "bk-bc-qr-mode", "bk-bc-show-qr", "bk-bc-show-bleed"].forEach(function (id) {
            var n = el(id);
            if (n) { n.addEventListener("input", refreshCards); n.addEventListener("change", refreshCards); }
        });

        var dlFront = el("bk-bc-dl-front");
        if (dlFront) {
            dlFront.addEventListener("click", function () {
                var st = getState();
                exportCanvasPng(fCanvas, safeSlug(st.name || st.company, "card") + "_front_300dpi.png", function () {
                    drawFront(st, null, null, true);
                }, showToast);
            });
        }

        var dlBack = el("bk-bc-dl-back");
        if (dlBack) {
            dlBack.addEventListener("click", function () {
                var st = getState();
                exportCanvasPng(bCanvas, safeSlug(st.name || st.company, "card") + "_back_300dpi.png", function () {
                    drawBack(st, null, null, true);
                }, showToast);
            });
        }

        var dlVcard = el("bk-bc-dl-vcard");
        if (dlVcard) {
            dlVcard.addEventListener("click", function () {
                var st = getState();
                downloadBlob(new Blob([buildVcard(st)], { type: "text/vcard;charset=utf-8" }), safeSlug(st.name || st.company, "contact") + ".vcf");
                showToast("Downloaded vCard (.vcf)!");
            });
        }

        var printBtn = el("bk-bc-print");
        if (printBtn) {
            printBtn.addEventListener("click", function () {
                var st = getState();
                var fUrl = "", bUrl = "";
                try {
                    fUrl = fCanvas.toDataURL("image/png");
                    bUrl = bCanvas.toDataURL("image/png");
                } catch (e) {
                    showToast("Use an uploaded Odoo logo for print sheet export.");
                    return;
                }
                var win = window.open("", "_blank", "width=920,height=700");
                if (!win) { showToast("Popup blocked — allow popups to print."); return; }
                win.document.write(
                    `<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(st.name || st.company)} — Business Cards Print Sheet</title>`
                    + `<style>@page{margin:0.4in;}body{font-family:Segoe UI,Arial,sans-serif;text-align:center;color:#0f172a;margin:0;padding:16px;}h2{font-size:14px;margin:0 0 14px;}.grid{display:flex;flex-wrap:wrap;gap:14px;justify-content:center;}.card-img{width:${st.size.physW};height:${st.size.physH};border:0.5pt dashed #94a3b8;display:block;}p{font-size:11px;color:#64748b;margin-top:14px;}@media print{.no-print{display:none;}}</style></head>`
                    + `<body><div class="no-print"><h2>${esc(st.name || st.company)} — ${esc(st.size.label)}</h2><button onclick="window.print()" style="margin-bottom:16px;padding:8px 18px;font-weight:700;cursor:pointer;">Print / Save as PDF</button></div>`
                    + `<div class="grid"><img class="card-img" src="${fUrl}" alt="Front"/><img class="card-img" src="${bUrl}" alt="Back"/><img class="card-img" src="${fUrl}" alt="Front"/><img class="card-img" src="${bUrl}" alt="Back"/></div>`
                    + `<p class="no-print">Print at 100% scale (disable "Fit to Page") for exact physical dimensions.</p></body></html>`
                );
                win.document.close();
                setTimeout(function () { try { win.focus(); win.print(); } catch (e) {} }, 250);
            });
        }

        if (activePreset) applyPreset(activePreset);
        else refreshCards();
    }

    // ── 4. Letterhead & Document Studio ─────────────────────────────────────
    function initLetterheadStudio(root, showToast) {
        var preview = document.getElementById("bk-lh-preview");
        if (!preview) return;
        var presetBtns = Array.from(root.querySelectorAll("#bk-lh-presets .bk-preset-pill"));
        var activePreset = presetBtns[0] || null;
        var el = function (id) { return document.getElementById(id); };
        var val = function (id, fb) { var n = el(id); return n ? n.value : (fb || ""); };
        var chk = function (id, fb) { var n = el(id); return n ? n.checked : !!fb; };

        // Default date if empty
        var dateEl = el("bk-lh-date");
        if (dateEl && !dateEl.value) {
            try {
                dateEl.value = new Date().toLocaleDateString("en-US", { year: "numeric", month: "long", day: "numeric" });
            } catch (e) {}
        }

        function getState() {
            var d = activePreset ? activePreset.dataset : {};
            return {
                presetName: activePreset ? activePreset.textContent.trim() : "Letterhead",
                company: val("bk-lh-company", d.company || root.dataset.companyName || ""),
                tagline: val("bk-lh-tagline", d.tagline || ""),
                address: val("bk-lh-address", d.address || ""),
                phone: val("bk-lh-phone", d.phone || ""),
                email: val("bk-lh-email", d.email || ""),
                web: val("bk-lh-web", d.web || ""),
                date: val("bk-lh-date", ""),
                recipient: val("bk-lh-recipient", "Valued Partner\nCompany Name\nCity, State ZIP"),
                subject: val("bk-lh-subject", d.subject || ""),
                body: val("bk-lh-body", d.body || ""),
                senderName: val("bk-lh-sender-name", d.senderName || ""),
                senderTitle: val("bk-lh-sender-title", d.senderTitle || ""),
                footer: val("bk-lh-footer", d.footer || ""),
                paper: val("bk-lh-paper", d.paper || "letter"),
                layout: val("bk-lh-layout", d.layout || "executive_band"),
                accent: normalizeHex(val("bk-lh-accent", d.accent || "#059669"), "#059669"),
                logoUrl: val("bk-lh-logo", d.logo || ""),
                watermark: chk("bk-lh-watermark", d.watermark === "1"),
            };
        }

        function absUrl(u) {
            u = String(u || "").trim();
            return u.indexOf("/") === 0 ? (location.origin + u) : u;
        }

        function buildLetterheadInnerHtml(st, forPrintDoc) {
            var ac = st.accent;
            var logo = st.logoUrl ? `<img src="${esc(absUrl(st.logoUrl))}" alt="${esc(st.company)}" style="max-height:50px;max-width:155px;object-fit:contain;display:block;"/>` : "";
            var logoLight = st.logoUrl ? `<img src="${esc(absUrl(st.logoUrl))}" alt="${esc(st.company)}" style="max-height:46px;max-width:150px;object-fit:contain;display:block;background:rgba(255,255,255,0.95);padding:5px 9px;border-radius:8px;"/>` : "";
            var mono = `<div style="width:46px;height:46px;border-radius:10px;background:${ac};color:#ffffff;font-weight:800;font-size:18px;display:flex;align-items:center;justify-content:center;letter-spacing:0.03em;flex:0 0 auto;">${esc(monogram(st.company))}</div>`;
            var contactBits = [st.address, st.phone, st.email, st.web].filter(Boolean).map(esc).join(" &nbsp;&bull;&nbsp; ");
            var contactStack = [st.address, st.phone, st.email, st.web].filter(Boolean).map(function (x) { return `<div>${esc(x)}</div>`; }).join("");
            var bodyHtml = esc(st.body || "").replace(/\r?\n/g, "<br/>");
            var recHtml = esc(st.recipient || "").replace(/\r?\n/g, "<br/>");
            // IMPORTANT: single quotes inside fontFam so HTML style="..." attribute NEVER breaks!
            var fontFam = st.layout === "minimal_serif" ? "Georgia, 'Times New Roman', serif" : "'Segoe UI', system-ui, Arial, sans-serif";

            var wmHtml = st.watermark
                ? `<div style="position:absolute;top:52%;left:50%;transform:translate(-50%,-50%) rotate(-32deg);font-size:56px;font-weight:800;letter-spacing:0.08em;color:${ac};opacity:0.06;white-space:nowrap;pointer-events:none;user-select:none;text-transform:uppercase;z-index:0;">${esc(st.company)}</div>`
                : "";

            var metaBox = (st.recipient || st.subject)
                ? `<div style="background:#f8fafc;border:1px solid #e2e8f0;border-left:4px solid ${ac};border-radius:6px;padding:12px 16px;margin-bottom:22px;">`
                    + (st.recipient ? `<div style="font-size:11.5px;color:#0f172a;line-height:1.5;margin-bottom:${st.subject ? "8px" : "0"};"><span style="font-size:9.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#64748b;display:block;margin-bottom:2px;">To</span>${recHtml}</div>` : "")
                    + (st.subject ? `<div style="font-size:13.5px;font-weight:800;color:#0f172a;"><span style="font-size:9.5px;font-weight:700;text-transform:uppercase;letter-spacing:0.08em;color:#64748b;display:block;margin-bottom:2px;">Subject</span>RE: ${esc(st.subject)}</div>` : "")
                    + `</div>`
                : "";

            var sigHtml = (st.senderName || st.senderTitle)
                ? `<div style="margin-top:28px;padding-top:10px;">`
                    + `<div style="font-size:12px;color:#475569;margin-bottom:22px;">Sincerely,</div>`
                    + `<div style="width:160px;border-top:2px solid ${ac};margin-bottom:8px;"></div>`
                    + (st.senderName ? `<div style="font-size:13.5px;font-weight:800;color:#0f172a;">${esc(st.senderName)}</div>` : "")
                    + (st.senderTitle ? `<div style="font-size:11px;color:#64748b;">${esc(st.senderTitle)}</div>` : "")
                    + `</div>`
                : "";

            var footerHtml = `<div style="margin-top:36px;padding-top:14px;border-top:2px solid ${ac};font-size:9.5px;color:#64748b;display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;line-height:1.5;">`
                + `<span style="font-weight:600;color:#475569;">${esc(st.footer || st.company)}</span>`
                + `<span>${contactBits}</span>`
                + `</div>`;

            var minH = forPrintDoc ? "100%" : "740px";
            var contentCore = `<div style="flex:1;">`
                + (st.date ? `<div style="font-size:11.5px;color:#64748b;margin-bottom:16px;font-weight:600;">${esc(st.date)}</div>` : "")
                + metaBox
                + `<div style="font-size:12.5px;color:#1e293b;line-height:1.7;">${bodyHtml}</div>`
                + sigHtml
                + `</div>`;

            if (st.layout === "executive_band") {
                return `<div class="bk-lh-inner" style="position:relative;overflow:hidden;box-sizing:border-box;width:100%;height:100%;min-height:${minH};display:flex;flex-direction:column;background:#ffffff;color:#0f172a;font-family:${fontFam};">`
                    + wmHtml
                    + `<div style="position:relative;z-index:1;background:linear-gradient(135deg,#0f172a 0%,${ac} 100%);padding:30px 48px;color:#ffffff;display:flex;justify-content:space-between;align-items:center;gap:20px;">`
                    + `<div style="display:flex;align-items:center;gap:14px;min-width:0;">${logoLight || mono}<div><div style="font-size:21px;font-weight:800;color:#ffffff;line-height:1.15;">${esc(st.company)}</div>`
                    + (st.tagline ? `<div style="font-size:11px;color:rgba(255,255,255,0.88);margin-top:3px;font-weight:500;">${esc(st.tagline)}</div>` : "")
                    + `</div></div>`
                    + `<div style="text-align:right;font-size:10px;color:rgba(255,255,255,0.92);line-height:1.55;flex:0 0 auto;">${contactStack}</div>`
                    + `</div>`
                    + `<div style="position:relative;z-index:1;flex:1;display:flex;flex-direction:column;justify-content:space-between;padding:36px 48px 40px 48px;">${contentCore}${footerHtml}</div>`
                    + `</div>`;
            }

            if (st.layout === "architectural_rail") {
                return `<div class="bk-lh-inner" style="position:relative;overflow:hidden;box-sizing:border-box;width:100%;height:100%;min-height:${minH};display:flex;flex-direction:row;background:#ffffff;color:#0f172a;font-family:${fontFam};">`
                    + wmHtml
                    + `<div style="position:relative;z-index:1;width:205px;flex:0 0 205px;background:#0f172a;color:#f8fafc;border-right:5px solid ${ac};padding:36px 22px;display:flex;flex-direction:column;gap:16px;">`
                    + (logoLight || mono)
                    + `<div><div style="font-size:16px;font-weight:800;color:#ffffff;line-height:1.25;">${esc(st.company)}</div>`
                    + (st.tagline ? `<div style="font-size:10.5px;color:${ac};font-weight:600;margin-top:5px;">${esc(st.tagline)}</div>` : "")
                    + `</div>`
                    + `<div style="height:1px;background:rgba(255,255,255,0.16);"></div>`
                    + `<div style="font-size:10px;color:#cbd5e1;line-height:1.6;"><div style="font-size:9px;text-transform:uppercase;letter-spacing:0.1em;color:#94a3b8;margin-bottom:6px;">Contact</div>${contactStack}</div>`
                    + `</div>`
                    + `<div style="position:relative;z-index:1;flex:1;display:flex;flex-direction:column;justify-content:space-between;padding:40px 42px 36px 38px;">${contentCore}`
                    + `<div style="margin-top:32px;padding-top:12px;border-top:1px solid #cbd5e1;font-size:9.5px;color:#64748b;">${esc(st.footer || st.company)}</div></div>`
                    + `</div>`;
            }

            if (st.layout === "corner_frame") {
                return `<div class="bk-lh-inner" style="position:relative;overflow:hidden;box-sizing:border-box;width:100%;height:100%;min-height:${minH};display:flex;flex-direction:column;background:#ffffff;color:#0f172a;font-family:${fontFam};">`
                    + `<div style="height:6px;background:linear-gradient(90deg,${ac} 0%,#0f172a 100%);width:100%;flex:0 0 6px;"></div>`
                    + wmHtml
                    + `<div style="position:relative;z-index:1;flex:1;display:flex;flex-direction:column;justify-content:space-between;padding:40px 48px 40px 48px;">`
                    + `<div>`
                    + `<div style="border-top:3px solid ${ac};border-right:3px solid ${ac};padding:18px 20px 18px 0;margin-bottom:26px;display:flex;justify-content:space-between;align-items:center;gap:16px;">`
                    + `<div style="display:flex;align-items:center;gap:12px;">${logo || mono}<div><div style="font-size:21px;font-weight:800;color:#0f172a;line-height:1.15;">${esc(st.company)}</div>`
                    + (st.tagline ? `<div style="font-size:11px;color:${ac};font-weight:600;margin-top:2px;">${esc(st.tagline)}</div>` : "")
                    + `</div></div>`
                    + `<div style="text-align:right;font-size:10px;color:#475569;line-height:1.5;">${contactStack}</div></div>`
                    + contentCore + `</div>${footerHtml}</div></div>`;
            }

            var headerHtml = "";
            if (st.layout === "executive_split_header") {
                headerHtml = `<div style="display:flex;justify-content:space-between;align-items:flex-start;gap:16px;padding-bottom:18px;border-bottom:2.5px solid ${ac};margin-bottom:26px;">`
                    + `<div style="display:flex;align-items:center;gap:12px;">${logo || mono}<div><div style="font-size:20px;font-weight:800;color:#0f172a;line-height:1.15;">${esc(st.company)}</div>`
                    + (st.tagline ? `<div style="font-size:11px;color:${ac};font-weight:600;margin-top:2px;">${esc(st.tagline)}</div>` : "")
                    + `</div></div>`
                    + `<div style="text-align:right;font-size:10px;color:#475569;line-height:1.5;">${contactStack}</div></div>`;
            } else if (st.layout === "left_accent_stripe") {
                headerHtml = `<div style="display:flex;align-items:center;gap:14px;padding:4px 0 18px;border-bottom:1px solid #cbd5e1;margin-bottom:24px;">`
                    + `${logo || mono}`
                    + `<div><div style="font-size:21px;font-weight:800;color:#0f172a;line-height:1.15;">${esc(st.company)}</div>`
                    + (st.tagline ? `<div style="font-size:11px;color:${ac};font-weight:600;margin-top:2px;">${esc(st.tagline)}</div>` : "")
                    + `<div style="font-size:10px;color:#64748b;margin-top:4px;">${contactBits}</div></div></div>`;
            } else if (st.layout === "minimal_serif") {
                headerHtml = `<div style="text-align:center;padding-bottom:18px;border-bottom:3px double #0f172a;margin-bottom:26px;">`
                    + (logo ? `<div style="display:flex;justify-content:center;margin-bottom:10px;">${logo}</div>` : "")
                    + `<div style="font-size:24px;font-weight:700;letter-spacing:0.06em;text-transform:uppercase;color:#0f172a;">${esc(st.company)}</div>`
                    + (st.tagline ? `<div style="font-size:11.5px;font-style:italic;color:${ac};margin-top:3px;">${esc(st.tagline)}</div>` : "")
                    + `<div style="font-size:10px;color:#475569;margin-top:8px;letter-spacing:0.03em;">${contactBits}</div></div>`;
            } else {
                // classic_top_bar (top bar rendered as sibling outside padded wrapper)
                headerHtml = `<div style="display:flex;justify-content:space-between;align-items:center;gap:14px;padding-bottom:18px;border-bottom:1.5px solid #cbd5e1;margin-bottom:24px;">`
                    + `<div style="display:flex;align-items:center;gap:12px;">${logo || mono}<div><div style="font-size:20px;font-weight:800;color:#0f172a;">${esc(st.company)}</div>`
                    + (st.tagline ? `<div style="font-size:11px;color:${ac};font-weight:600;">${esc(st.tagline)}</div>` : "")
                    + `</div></div>`
                    + `<div style="text-align:right;font-size:10px;color:#64748b;line-height:1.5;">${contactStack}</div></div>`;
            }

            var topBar = st.layout === "classic_top_bar" ? `<div style="background:${ac};height:10px;width:100%;flex:0 0 10px;"></div>` : "";
            var leftStripeStyle = st.layout === "left_accent_stripe" ? `border-left:10px solid ${ac};` : "";
            return `<div class="bk-lh-inner" style="position:relative;overflow:hidden;box-sizing:border-box;width:100%;height:100%;min-height:${minH};display:flex;flex-direction:column;background:#ffffff;color:#0f172a;font-family:${fontFam};${leftStripeStyle}">`
                + topBar
                + wmHtml
                + `<div style="position:relative;z-index:1;flex:1;display:flex;flex-direction:column;justify-content:space-between;padding:42px 48px 40px 48px;">`
                + `<div>${headerHtml}${contentCore}</div>`
                + footerHtml
                + `</div></div>`;
        }

        function refreshLetterhead() {
            var st = getState();
            preview.classList.toggle("paper-a4", st.paper === "a4");
            preview.classList.toggle("paper-letter", st.paper !== "a4");
            preview.innerHTML = buildLetterheadInnerHtml(st, false);
        }

        function applyPreset(btn) {
            activePreset = btn;
            presetBtns.forEach(function (b) { b.classList.toggle("active", b === btn); });
            var d = btn.dataset;
            var customStage = el("bk-lh-custom-stage");
            var builderWrap = el("bk-lh-builder-wrap");
            if (d.designMode === "custom_upload" && customStage && builderWrap) {
                builderWrap.style.display = "none";
                customStage.style.display = "";
                var cPrev = el("bk-lh-custom-preview");
                var cMeta = el("bk-lh-custom-meta");
                var cDl = el("bk-lh-custom-dl");
                var url = d.customFile || "";
                var fname = (d.customFilename || "").toLowerCase();
                if (cPrev) {
                    if (!url) {
                        cPrev.innerHTML = '<div style="padding:36px;text-align:center;color:var(--bk-muted);">No custom file uploaded yet.</div>';
                    } else if (fname.endsWith(".pdf")) {
                        cPrev.innerHTML = '<iframe src="' + esc(url) + '" title="Custom Letterhead PDF" style="width:100%;height:640px;border:0;border-radius:10px;background:#fff;"></iframe>';
                    } else if (/\.(png|jpe?g|webp|gif|svg)$/.test(fname)) {
                        cPrev.innerHTML = '<img src="' + esc(url) + '" alt="Custom Letterhead" style="max-width:100%;height:auto;border-radius:10px;display:block;margin:0 auto;"/>';
                    } else {
                        cPrev.innerHTML = '<div style="padding:40px 24px;text-align:center;"><strong>&#128196; ' + esc(d.customFilename || "Custom Document") + '</strong><p style="margin:8px 0 0;color:var(--bk-muted);font-size:13px;">Download this template file below to edit and print locally.</p></div>';
                    }
                }
                if (cMeta) cMeta.textContent = "Custom Uploaded File" + (d.customFilename ? "  •  " + d.customFilename : "");
                if (cDl) { cDl.href = d.customFileDl || url || "#"; cDl.style.display = url ? "" : "none"; }
                return;
            }
            if (customStage) customStage.style.display = "none";
            if (builderWrap) builderWrap.style.display = "";
            var setV = function (id, v) { var n = el(id); if (n) n.value = v || ""; };
            var setC = function (id, f) { var n = el(id); if (n) n.checked = f === "1"; };
            setV("bk-lh-company", d.company || root.dataset.companyName || "");
            setV("bk-lh-tagline", d.tagline || "");
            setV("bk-lh-address", d.address || "");
            setV("bk-lh-phone", d.phone || "");
            setV("bk-lh-email", d.email || "");
            setV("bk-lh-web", d.web || "");
            setV("bk-lh-subject", d.subject || "");
            setV("bk-lh-body", d.body || "");
            setV("bk-lh-sender-name", d.senderName || "");
            setV("bk-lh-sender-title", d.senderTitle || "");
            setV("bk-lh-footer", d.footer || "");
            setV("bk-lh-paper", d.paper || "letter");
            setV("bk-lh-layout", d.layout || "executive_band");
            setV("bk-lh-accent", normalizeHex(d.accent || "#059669"));
            setV("bk-lh-logo", d.logo || "");
            setC("bk-lh-watermark", d.watermark || "0");
            var savedLink = el("bk-lh-dl-saved");
            if (savedLink && d.id) {
                var tok = root.dataset.token || "";
                savedLink.href = "/brand-kit/letterhead/" + encodeURIComponent(d.id) + "/download?fmt=doc" + (tok ? "&token=" + encodeURIComponent(tok) : "");
            }
            refreshLetterhead();
        }

        presetBtns.forEach(function (b) { b.addEventListener("click", function () { applyPreset(b); }); });
        ["bk-lh-company", "bk-lh-tagline", "bk-lh-address", "bk-lh-phone", "bk-lh-email", "bk-lh-web",
         "bk-lh-date", "bk-lh-recipient", "bk-lh-subject", "bk-lh-body", "bk-lh-sender-name", "bk-lh-sender-title", "bk-lh-footer",
         "bk-lh-paper", "bk-lh-layout", "bk-lh-accent", "bk-lh-logo", "bk-lh-watermark"].forEach(function (id) {
            var n = el(id);
            if (n) { n.addEventListener("input", refreshLetterhead); n.addEventListener("change", refreshLetterhead); }
        });

        var printBtn = el("bk-lh-print");
        if (printBtn) {
            printBtn.addEventListener("click", function () {
                var st = getState();
                var pageSize = st.paper === "a4" ? "A4" : "letter";
                var dims = st.paper === "a4" ? "width:210mm;height:297mm;" : "width:8.5in;height:11in;";
                var win = window.open("", "_blank", "width=880,height=920");
                if (!win) { showToast("Popup blocked — allow popups to print."); return; }
                win.document.write(
                    `<!DOCTYPE html><html><head><meta charset="utf-8"><title>${esc(st.subject || st.company)}</title>`
                    + `<style>@page{size:${pageSize};margin:0;}*{box-sizing:border-box;}body{margin:0;padding:0;background:#ffffff;}${""}.sheet{${dims}margin:0 auto;}</style></head>`
                    + `<body><div class="sheet">${buildLetterheadInnerHtml(st, true)}</div></body></html>`
                );
                win.document.close();
                setTimeout(function () { try { win.focus(); win.print(); } catch (e) {} }, 250);
            });
        }

        var dlHtmlBtn = el("bk-lh-dl-html");
        if (dlHtmlBtn) {
            dlHtmlBtn.addEventListener("click", function () {
                var st = getState();
                var pageSize = st.paper === "a4" ? "A4" : "letter";
                var doc = `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>${esc(st.subject || st.company)}</title>`
                    + `<style>@page{size:${pageSize};margin:0;}*{box-sizing:border-box;}body{margin:24px auto;background:#f1f5f9;display:flex;justify-content:center;font-family:"Segoe UI",Arial,sans-serif;}.sheet{width:${st.paper === "a4" ? "210mm" : "8.5in"};min-height:${st.paper === "a4" ? "297mm" : "11in"};box-shadow:0 12px 32px rgba(15,23,42,0.14);}@media print{body{margin:0;background:#fff;}.sheet{box-shadow:none;}}</style></head>`
                    + `<body><div class="sheet">${buildLetterheadInnerHtml(st, true)}</div></body></html>`;
                downloadBlob(new Blob([doc], { type: "text/html;charset=utf-8" }), safeSlug(st.company + "_" + st.presetName, "letterhead") + ".html");
                showToast("Downloaded standalone .html letterhead!");
            });
        }

        var dlDocBtn = el("bk-lh-dl-doc");
        if (dlDocBtn) {
            dlDocBtn.addEventListener("click", function () {
                var st = getState();
                var ac = st.accent;
                var logoTag = st.logoUrl ? `<img src="${esc(absUrl(st.logoUrl))}" alt="${esc(st.company)}" style="max-height:42pt;max-width:130pt;margin-bottom:6pt;display:block;"/>` : "";
                var contactLine = [st.address, st.phone, st.email, st.web].filter(Boolean).map(esc).join(" | ");
                var bodyHtml = esc(st.body || "").replace(/\r?\n/g, "<br/>");
                var recHtml = esc(st.recipient || "").replace(/\r?\n/g, "<br/>");
                var headerBg = st.layout === "executive_band" ? "#0f172a" : "#ffffff";
                var headerFg = st.layout === "executive_band" ? "#ffffff" : "#0f172a";
                var headerSub = st.layout === "executive_band" ? "#e2e8f0" : ac;
                var contactFg = st.layout === "executive_band" ? "#f1f5f9" : "#475569";
                var fontFam = st.layout === "minimal_serif" ? "Georgia, 'Times New Roman', serif" : "'Segoe UI', Arial, sans-serif";
                var sigBlock = (st.senderName || st.senderTitle)
                    ? `<p style="margin-top:24pt;">Sincerely,</p><p style="margin-top:20pt;border-top:1.5pt solid ${ac};width:150pt;padding-top:6pt;"><strong>${esc(st.senderName)}</strong>${st.senderTitle ? `<br/><span style="color:#64748b;font-size:9.5pt;">${esc(st.senderTitle)}</span>` : ""}</p>`
                    : "";
                var wordHtml = `<html xmlns:o="urn:schemas-microsoft-com:office:office" xmlns:w="urn:schemas-microsoft-com:office:word" xmlns="http://www.w3.org/TR/REC-html40">`
                    + `<head><meta charset="utf-8"><title>${esc(st.subject || st.company)}</title>`
                    + `<style>@page{margin:0.75in;}body{font-family:${fontFam};color:#0f172a;font-size:11pt;line-height:1.55;}h1{margin:0;font-size:18pt;color:${headerFg};}</style></head><body>`
                    + `<table width="100%" cellpadding="12" cellspacing="0" style="background:${headerBg};border-bottom:3pt solid ${ac};margin-bottom:18pt;"><tr>`
                    + `<td valign="middle">${logoTag}<h1>${esc(st.company)}</h1>${st.tagline ? `<div style="color:${headerSub};font-weight:bold;font-size:9.5pt;">${esc(st.tagline)}</div>` : ""}</td>`
                    + `<td valign="middle" align="right" style="font-size:8.5pt;color:${contactFg};line-height:1.5;">${st.address ? esc(st.address) + "<br/>" : ""}${st.phone ? esc(st.phone) + "<br/>" : ""}${st.email ? esc(st.email) + "<br/>" : ""}${st.web ? esc(st.web) : ""}</td>`
                    + `</tr></table>`
                    + (st.date ? `<p style="color:#475569;font-size:10pt;">${esc(st.date)}</p>` : "")
                    + (st.recipient ? `<p>${recHtml}</p>` : "")
                    + (st.subject ? `<p style="font-weight:bold;border-left:3pt solid ${ac};padding:6pt 10pt;background:#f8fafc;">RE: ${esc(st.subject)}</p>` : "")
                    + `<p>${bodyHtml}</p>`
                    + sigBlock
                    + `<hr style="border:0;border-top:1.5pt solid ${ac};margin-top:34pt;"/>`
                    + `<p style="font-size:8pt;color:#64748b;text-align:center;">${esc(st.footer || st.company)}${contactLine ? " — " + contactLine : ""}</p>`
                    + `</body></html>`;
                downloadBlob(new Blob(["\ufeff" + wordHtml], { type: "application/msword" }), safeSlug(st.company + "_" + st.presetName, "letterhead") + ".doc");
                showToast("Downloaded Word (.doc) letterhead!");
            });
        }

        if (activePreset) applyPreset(activePreset);
        else refreshLetterhead();
    }

    // ── Boot ────────────────────────────────────────────────────────────────
    function boot() {
        var root = document.querySelector(".bk-portal");
        if (!root || root.dataset.bkStudioInit === "1") return;
        root.dataset.bkStudioInit = "1";
        var showToast = makeToast();
        initWcagChecker(root, showToast);
        initBannerStudio(root, showToast);
        initCardStudio(root, showToast);
        initLetterheadStudio(root, showToast);
    }

    if (document.readyState === "loading") {
        document.addEventListener("DOMContentLoaded", boot);
    } else {
        boot();
    }
})();
