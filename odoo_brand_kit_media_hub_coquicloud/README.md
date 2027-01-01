# Brand Kit & Media Hub

> **Technical name:** `odoo_brand_kit_media_hub_coquicloud` | **Version:** `17.0.3.2.0` | **License:** `LGPL-3` | **Edition:** **Free & Open Source**
> **Author:** Coqui Cloud Dev Co. | **Support:** `support@coqui.cloud` | **Shop:** Odoo Apps Store (pricing varies by license edition)

Open-source Brand Kit, Social Banner Studio, 300-DPI Business Cards, Letterheads, Design Tokens, Printable Brand Book & Email Signatures

## Compatibility

- **Verified:** Odoo **20.0**, **19.0**, **18.0**, **17.0** (Community & Enterprise)
- **On Request:** Odoo 16.0 & earlier (48-hour priority backport via `support@coqui.cloud`)
- **Dependencies:** `website`, `mail`

## At a Glance

| Metric | Count |
| :--- | ---: |
| Menus | 20 |
| Settings (`res.config.settings`) | 13 |
| Models | 14 |
| Form Notebook Tabs | 13 |
| XML View Buttons | 17 |
| Python Action Methods | 14 |
| HTTP/API Routes | 17 |
| Scheduled Jobs (`ir.cron`) | 0 |
| Automated Test Files | 1 |

## Real-World Use Cases

1. **In-House Marketing Teams** — Centralize approved logos, hex palettes, fonts, and campaign assets so every team stays visually consistent.
2. **Creative & Web Agencies** — Organize client brand kits, downloadable zip packs, and usage rules in one searchable Odoo portal.
3. **Franchises & Multi-Brand Groups** — Distribute compliant templates, social graphics, and press kits across locations with zero scattered drives.
4. **Sales & Proposal Teams** — Grab up-to-date vector logos, product shots, and official boilerplate copy straight from Odoo.

## Quick-Start: 4-Step How-To

1. **Install & Verify Dependencies** (`Apps > Update Apps List`) — Place the addon in your Odoo addons path, refresh Apps, and install Brand Kit & Media Hub. Confirm role groups and menu access appear cleanly.
2. **Configure Settings & Defaults** (`Brand Kit > Configuration > Settings`) — Open Brand Kit > Configuration > Settings and configure Enable Public Web Display (/brand-kit), Default Brand Kit, Require Login Globally. Save changes so every new record inherits your organization rules automatically.
3. **Create Records & Run Core Actions** (`Brand Kit > Brand Kits`) — Navigate to Brand Kit > Brand Kits, create your first operational record, and execute key buttons (Rotate Share Token, Open Public Portal, JSON Manifest) to verify state transitions.
4. **Go Live, Automate & Monitor** (`/brand-kit`) — Publish and test the live route (/brand-kit) from an incognito browser to confirm end-to-end access.

## Complete Menu Tree

| Menu Path | Type | Action |
| :--- | :--- | :--- |
| `Brand Kit` | Root App | `-` |
| `Brand Kit > Brand Kits` | Screen | `action_brand_kit` |
| `Brand Kit > Media Library` | Screen | `action_brand_kit_asset` |
| `Brand Kit > Identity & Copy` | Folder | `-` |
| `Brand Kit > Identity & Copy > Color Swatches` | Screen | `action_brand_kit_color` |
| `Brand Kit > Identity & Copy > Typography` | Screen | `action_brand_kit_font` |
| `Brand Kit > Identity & Copy > Approved Copy` | Screen | `action_brand_kit_copy` |
| `Brand Kit > Email Signatures` | Screen | `action_brand_kit_signature` |
| `Brand Kit > Social Banners` | Screen | `action_brand_kit_banner_preset` |
| `Brand Kit > Business Cards` | Screen | `action_brand_kit_card_template` |
| `Brand Kit > Letterheads & Docs` | Screen | `action_brand_kit_letterhead` |
| `Brand Kit > Brand Guidelines` | Screen | `action_brand_kit_guideline_rule` |
| `Brand Kit > Asset Requests` | Screen | `action_brand_kit_request` |
| `Brand Kit > Analytics` | Screen | `action_brand_kit_log` |
| `Brand Kit > Categories` | Screen | `action_brand_kit_category` |
| `Brand Kit > Configuration` | Folder | `-` |
| `Brand Kit > Configuration > Settings` | Screen | `action_brand_kit_settings` |
| `Brand Kit > Configuration > About` | Screen | `action_brand_kit_info_about` |
| `Brand Kit > Configuration > Support` | Screen | `action_brand_kit_info_support` |
| `Brand Kit > Configuration > What's Next?` | Screen | `action_brand_kit_info_next` |

## Settings & Configuration Knobs

| Label | Field | Type | Parameter Key | Description |
| :--- | :--- | :--- | :--- | :--- |
| Enable Public Web Display (/brand-kit) | `brand_kit_public_enabled` | `Boolean` | `-` | Master switch. When OFF, /brand-kit returns 404 for public visitors while remaining accessible in Odoo backend. |
| Default Brand Kit | `brand_kit_default_kit_id` | `Many2one` | `-` | Kit served when visitors open /brand-kit without specifying a slug. |
| Require Login Globally | `brand_kit_require_login` | `Boolean` | `-` | Forces visitors to sign in before viewing any Brand Kit page, overriding per-kit Public mode. |
| Enable 1-Click Press Kit ZIP | `brand_kit_allow_zip_bundle` | `Boolean` | `-` | Configurable in Settings. |
| Enable JSON Manifest API | `brand_kit_allow_json_api` | `Boolean` | `-` | Configurable in Settings. |
| Track Privacy-Safe Downloads & Copies | `brand_kit_enable_analytics` | `Boolean` | `-` | Configurable in Settings. |
| Show "Request Format" Form | `brand_kit_allow_asset_requests` | `Boolean` | `-` | Configurable in Settings. |
| Create CRM Lead on Asset Request | `brand_kit_create_crm_lead` | `Boolean` | `-` | When CRM is installed, automatically logs new asset requests as CRM opportunities. |
| Default Portal Theme | `brand_kit_default_theme` | `Selection` | `-` | Configurable in Settings. |
| Max Single Attachment in ZIP (MB) | `brand_kit_zip_max_mb` | `Integer` | `-` | Attachments larger than this threshold are linked inside BRAND_GUIDELINES.md instead of loaded into RAM. |
| Support Helpdesk URL | `brand_kit_support_url` | `Char` | `-` | Configurable in Settings. |
| Technical Blog URL | `brand_kit_blog_url` | `Char` | `-` | Configurable in Settings. |
| Show Attribution Footer Badge | `brand_kit_show_attribution` | `Boolean` | `-` | Configurable in Settings. |

## Models, Tabs & Action Buttons

| Model | Type | Description | Form Tabs | Action Buttons |
| :--- | :--- | :--- | :--- | :--- |
| `brand.kit` | Model | Brand Kit | Media Assets, Color Swatches, Typography, Approved Copy, Email Signatures, Social Banners, Business Cards, Letterheads, Brand Guidelines, Portal Labels & Controls | Rotate Share Token, Open Public Portal, JSON Manifest, Download Press Kit ZIP, Sync Brand to Odoo Company, Seed Standard Studio Presets |
| `brand.kit.asset` | Model | Brand Kit Media Asset | - | Preview Media |
| `brand.kit.banner.preset` | Model | Brand Kit Social & Web Banner Preset | - | - |
| `brand.kit.card.template` | Model | Brand Kit Business Card Template | - | - |
| `brand.kit.category` | Model | Brand Kit Asset Category | - | - |
| `brand.kit.color` | Model | Brand Color Swatch | - | - |
| `brand.kit.copy` | Model | Approved Brand Copy Block | - | - |
| `brand.kit.download.log` | Model | Brand Kit Privacy-Safe Usage Log | - | - |
| `brand.kit.font` | Model | Brand Typography Rule | - | - |
| `brand.kit.guideline.rule` | Model | Brand Kit Guideline Rule | - | - |
| `brand.kit.info.wizard` | TransientModel | Brand Kit About, Support & Roadmap | - | Suggest an Improvement, Technical Notes & Architecture Blog |
| `brand.kit.letterhead` | Model | Brand Kit Letterhead & Stationery Template | - | Apply to Company Reports |
| `brand.kit.request` | Model | Brand Asset / Custom Format Request | - | Start Work, Mark Delivered |
| `brand.kit.signature` | Model | Executive Dynamic HTML Email Signature Template | Logos, Photo & Trust Badge, Links, Socials, Mission & Legal, Default Toggle Matrix | Open Standalone Link, Apply to My Odoo Signature |

## HTTP & API Endpoints

| Route(s) | Type | Methods | Auth |
| :--- | :--- | :--- | :--- |
| `/brand-kit, /brand-kit/<string:slug>` | `http` | `GET` | `public` |
| `/brand-kit/asset/<int:asset_id>/media` | `http` | `GET` | `public` |
| `/brand-kit/asset/<int:asset_id>/download` | `http` | `GET` | `public` |
| `/brand-kit/<string:slug>/manifest.json` | `http` | `GET` | `public` |
| `/brand-kit/<string:slug>/press-kit.zip` | `http` | `GET` | `public` |
| `/brand-kit/api/track` | `http` | `POST` | `public` |
| `/brand-kit/api/request` | `http` | `POST` | `public` |
| `/brand-kit/signature/<int:sig_id>/view` | `http` | `GET` | `public` |
| `/brand-kit/signature/<int:sig_id>/vcard.vcf` | `http` | `GET` | `public` |
| `/brand-kit/<string:slug>/tokens.css` | `http` | `GET` | `public` |
| `/brand-kit/<string:slug>/tokens.json` | `http` | `GET` | `public` |
| `/brand-kit/<string:slug>/brand-book` | `http` | `GET` | `public` |
| `/brand-kit/letterhead/<int:lh_id>/download` | `http` | `GET` | `public` |
| `/brand-kit/card/<int:card_id>/media/<string:side>` | `http` | `GET` | `public` |
| `/brand-kit/banner/<int:banner_id>/media` | `http` | `GET` | `public` |
| `/brand-kit/letterhead/<int:lh_id>/file` | `http` | `GET` | `public` |
| `/brand-kit/qr.svg` | `http` | `GET` | `public` |

## Button-by-Button Control Guide

| Button Label | Type | Model / View | Technical Name | What It Does |
| :--- | :--- | :--- | :--- | :--- |
| **Open Live Portal** | `OBJECT` | `brand.kit` | `action_open_public_portal` | Runs 'open public portal' (opens the corresponding view, wizard, or external URL). |
| **Seed Standard Studio Presets** | `OBJECT` | `brand.kit` | `action_seed_standard_presets` | Idempotently seed 10 banner presets, 2 business cards, 2 letterheads, and 6 guideline rules. |
| **Sync Brand to Odoo Company** | `OBJECT` | `brand.kit` | `action_sync_to_company` | Runs 'sync to company' (logs an audit note in chatter, saves updated record values). |
| **Download Press Kit ZIP** | `OBJECT` | `brand.kit` | `action_open_zip_bundle` | Runs 'open zip bundle' (opens the corresponding view, wizard, or external URL). |
| **JSON Manifest** | `OBJECT` | `brand.kit` | `action_open_json_manifest` | Runs 'open json manifest' (opens the corresponding view, wizard, or external URL). |
| **Rotate Share Token** | `OBJECT` | `brand.kit` | `action_regenerate_token` | Runs 'regenerate token' (logs an audit note in chatter). |
| **Open Public Portal** | `OBJECT` | `brand.kit` | `action_open_public_portal` | Runs 'open public portal' (opens the corresponding view, wizard, or external URL). |
| **Preview Media** | `OBJECT` | `brand.kit.asset` | `action_open_media` | Runs 'open media' (opens the corresponding view, wizard, or external URL). |
| **Apply to My Odoo Signature** | `OBJECT` | `brand.kit.signature` | `action_apply_to_my_odoo_signature` | Runs 'apply to my odoo signature' (opens the corresponding view, wizard, or external URL, saves updated record values). |
| **Open Standalone Link** | `OBJECT` | `brand.kit.signature` | `action_open_standalone_view` | Runs 'open standalone view' (opens the corresponding view, wizard, or external URL). |
| **Apply to Company Reports** | `OBJECT` | `brand.kit.letterhead` | `action_apply_to_company_reports` | Runs 'apply to company reports' (logs an audit note in chatter, saves updated record values). |
| **Start Work** | `OBJECT` | `brand.kit.request` | `action_mark_in_progress` | Runs 'mark in progress' (updates status to In Progress). |
| **Mark Delivered** | `OBJECT` | `brand.kit.request` | `action_mark_done` | Runs 'mark done' (updates status to Done). |
| **Technical Notes & Architecture Blog** | `OBJECT` | `brand.kit.info.wizard` | `action_open_blog` | Runs 'open blog' (opens the corresponding view, wizard, or external URL). |
| **Open Support Ticket** | `OBJECT` | `brand.kit.info.wizard` | `action_open_support_ticket` | Runs 'open support ticket' (opens the corresponding view, wizard, or external URL). |
| **Suggest an Improvement** | `OBJECT` | `brand.kit.info.wizard` | `action_open_support_ticket` | Runs 'open support ticket' (opens the corresponding view, wizard, or external URL). |
| **Close** | `SPECIAL` | `brand.kit.info.wizard` | `cancel` | Closes the dialog (cancel). |

## Configuration Suite (4-Submenu Standard)

1. **Settings** — Zero-hardcode parameters, toggles, labels, and defaults.
2. **About** — Live installed version, changelog, and developer notes (`Odoo Apps Store).
3. **Support** — Direct helpdesk link and copyable zero-secret diagnostics.
4. **What's Next?** — Roadmap highlights and improvement suggestion link.

## Security & Access Control

- Includes explicit `security/ir.access.csv` role-based access rules verified for Odoo 17.0 (automatically backported to `ir.model.access.csv` on Odoo 17–19).
- All operational records remain inside your own PostgreSQL database with zero forced SaaS lock-in.

## Troubleshooting & FAQ

- **Menus not visible after install?** Refresh your browser cache and check user group membership under *Settings > Users*.
- **Assets look stale?** Upgrade the module (`-u odoo_brand_kit_media_hub_coquicloud`) and regenerate web asset bundles.
- **Editions & Licensing?** Pricing varies by license edition (Self-Hosted, Turnkey Install, Agency Multi-Client) dynamically on Odoo Apps Store

## Support & Licensing

- **Vendor:** Coqui Cloud Dev Co.
- **License:** `LGPL-3` (see `LICENSE` in the module root)
- **Email:** `support@coqui.cloud`
- **Storefront:** Odoo Apps Store
- **eLearning Courses:** https://coqui.cloud/slides
- **Architecture Blog:** Odoo Apps Store
