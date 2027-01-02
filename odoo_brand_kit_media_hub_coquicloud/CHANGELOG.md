# Changelog

## [20.0.3.4.1] — 2027-01-01

- Verified multi-version support for Odoo 17.0, 18.0, 19.0, and 20.0 (Community & Enterprise).
- Refreshed light commercial documentation (`static/description/index.html`, `README.md`, `doc/index.rst`) with full AST menu, button, settings, and route coverage.
- Standardized **Coqui Cloud Dev Co.** vendor metadata with evergreen license badges (zero baked-in prices).

## [20.0.3.4.0] — 2027-01-01

- **100% Zero-Hardcode UI Labels & Copy:** Exposed every remaining visible label, placeholder, button, section heading, access-denied message, Day/Night label, and footer badge as editable `translate=True` fields on `brand.kit` (`Portal Labels & Controls` tab) plus an optional `ui_labels_json` dictionary for granular micro-label overrides.
- **R2/R4-Compliant Update Notifier & Non-Intrusive Red Badge:** Added an optional opt-in daily read-only JSON release check (`coqui_hub.update_check_enabled`, `default=False` — zero telemetry, zero code download) pointing at `https://coqui.cloud/api/module-updates.json`, a non-intrusive red indicator dot on the `Configuration` menu (`NEW` pill on `About` & `What's Next & Backlog`), an in-modal release notes banner with **Get Update** / **Dismiss This Version** / **Check for Updates Now**, and `/coqui-hub/api/update-status` cached JSON endpoint.
- **Layout Polish:** Added extra bottom scroll clearance so floating site overlays (`Ctrl+K`) never overlap studio export buttons.

## [20.0.3.3.0] — 2027-01-01

- **Security Hardening:** Added global multi-company isolation rules (`security/ir.access.csv` on Odoo 18.0; auto-backported `security/ir_rule_backport.xml` on Odoo 17–19) on `brand.kit` and all 11 child models; restricted `brand.kit.download.log` to read-only for regular internal users (`base.group_user`) and full CRUD for admins (`base.group_system`).
- **XSS, SSRF, Injection & Cache Defense:** Switched share-token comparison to `hmac.compare_digest()`; blocked protocol-relative `//` URLs across redirects/media/assets/fonts; sanitized CSS font families & custom property names; stripped CRLF control characters in `.vcf` vCards; added `X-Content-Type-Options: nosniff`, SVG `Content-Security-Policy` sandbox, HTML/JS/XML download attachment enforcement, private `no-store` caching + `Referrer-Policy: no-referrer` on token-protected kits, `16 KB` POST body cap & rate limiting on `/brand-kit/api/track`, `brand_kit.public_enabled` gating on `/brand-kit/qr.svg`, and safe URL-encoded login redirects.
- **Day/Night Theme Isolation & Tab Bar Fix:** Replaced invalid nested `<main>` wrapper with `<div class="bk-container bk-main">` and added strict heading/panel isolation so buyer themes can never paint Night Mode headings white-on-white; wrapped category tabs cleanly so zero pills clip at the right edge.
- **Letterhead Margin Fix & 6 Executive Templates:** Fixed the font-family quote bug that collapsed preview margins to `0px`, and shipped 6 executive layouts (`Executive Header Band`, `Architectural Left Rail`, `Executive Split Header`, `Classic Top Bar`, `Formal Boardroom Serif`, `Modern Geometric Corner`) plus default signer name/title fields, signature block, and upgraded Word `.doc` export.
- **Banner & Business Card Polish:** Added `Architectural Glass` banner theme (layered blueprint grid, volumetric glow, corner brackets, eyebrow badge pill) and QR-clearance protection for long card address lines.

## [20.0.3.2.0] — 2026-12-29

- Added **Custom Uploaded Artwork Mode** (`design_mode`: `Interactive Builder` vs `Custom Uploaded Artwork`) across **Business Cards** (front PNG/JPG/WebP, back PNG/JPG/WebP, optional print-ready PDF + specs note + custom 4-up print sheet + `.vcf` vCard), **Social Banners** (full-res uploaded artwork), and **Letterheads & Docs** (custom PDF/DOCX/image upload with inline PDF/image preview).
- Added secure token-aware routes `/brand-kit/card/<id>/media/<front|back|pdf>`, `/brand-kit/banner/<id>/media`, and `/brand-kit/letterhead/<id>/file`, and bundled published custom artwork files into `/press-kit.zip`.
- Added 2026 Day/Night styling for custom artwork preview frames and preset badges.

## [20.0.2.0.1] — 2026-12-27

- Verified multi-version support for Odoo 17.0, 18.0, 19.0, and 20.0 (Community & Enterprise).
- Refreshed light commercial documentation (`static/description/index.html`, `README.md`, `doc/index.rst`) with full AST menu/settings/route coverage.
- Standardized **Coqui Cloud Dev Co.** vendor metadata and USD pricing parity.

## 2.0.0 — 2026-12-27
- **Executive Signature Studio Upgrade (parity + enhancements over standalone Signature Studio):**
  - Added 4 MSO Outlook-safe signature layouts (`Classic Split-Column`, `Modern Card`, `Compact Horizontal`, `Minimalist`).
  - Added **Dynamic Logo & Animated GIF Switcher** pulling live from any image, GIF, WebP, or badge asset in the Brand Kit.
  - Added circular **Profile Photo / Avatar**, **Certification / Trust Badge** (with verification URL), **Social Badges**, **Action CTAs**, **Mission / Vision bar**, **Confidentiality Notice**, and **Automatic UTM Campaign Tagging**.
  - Added 10 per-preset customization checkboxes and Persona / Preset Switcher pills on `/brand-kit`.
  - Added **5-Button Executive Export Bar**: *Copy Visual (Rich Text)*, *Copy Clean HTML Code*, *Download `.html` File*, *Copy `<iframe>` Embed Code*, and *Copy Standalone Link*.
  - Added live **Raw Identity Assets** download strip + dynamic RFC-valid **`.vcf` vCard** generator (`/brand-kit/signature/<id>/vcard.vcf`) and standalone preview route (`/brand-kit/signature/<id>/view`).

## 1.0.0 — 2026-12-27
- Initial open-source (`LGPL-3`) release of **Brand Kit & Media Hub**.
- Added multi-brand `brand.kit`, `brand.kit.category`, `brand.kit.asset`, `brand.kit.color`, `brand.kit.font`, `brand.kit.copy`, `brand.kit.signature`, `brand.kit.download.log`, and `brand.kit.request` models.
- Added hybrid `ir.attachment` + external CDN storage with secondary file formats (e.g. `.mp3` + `.wav`) and cache-busting query versions.
- Added automatic WCAG 2.1 luminance contrast ratio calculations for color swatches.
- Added interactive live HTML email signature builder with 1-click **Apply to My Odoo Signature**.
- Added global Web Display toggle + per-kit access modes (`public`, `token`, `portal`, `internal`) with expiring/rotatable share tokens.
- Added dynamic tabbed `/brand-kit` portal with search, auto-pausing media players, checkerboard alpha toggle, Press Kit `.zip` generator, JSON manifest API, privacy-safe analytics, and asset request workflow.
- Added Website Builder drag-and-drop **Brand Kit Spotlight** snippet.
- Added mandatory 4-submenu `Configuration` menu (`Settings`, `About`, `Support`, `What's Next?`).
