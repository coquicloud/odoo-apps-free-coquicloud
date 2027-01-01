# Changelog

## [17.0.3.2.0] — 2026-12-29

- Verified multi-version support for Odoo 17.0, 18.0, 19.0, and 20.0 (Community & Enterprise).
- Refreshed light commercial documentation (`static/description/index.html`, `README.md`, `doc/index.rst`) with full AST menu, button, settings, and route coverage.
- Standardized **Coqui Cloud Dev Co.** vendor metadata with evergreen license badges (zero baked-in prices).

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
