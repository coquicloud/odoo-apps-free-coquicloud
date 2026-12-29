# Brand Kit & Media Hub

> **Technical name:** `odoo_brand_kit_media_hub_coquicloud` | **Version:** `20.0.2.0.1` | **License:** `LGPL-3` | **Price:** **Free ($0 USD)**
> **Author:** Coqui Cloud Dev Co. | **Support:** `support@coqui.cloud` | **Shop:** Odoo Apps Store

Open-source Brand Kit, Marketing Media Library, Color Swatches, Fonts, Email Signatures & Toggleable Web Portal

## Compatibility

- **Verified:** Odoo **20.0**, **19.0**, **18.0**, **17.0** (Community & Enterprise)
- **On Request:** Odoo 16.0 & earlier (48-hour priority backport via `support@coqui.cloud`)
- **Dependencies:** `website`, `mail`

## At a Glance

| Metric | Count |
| :--- | ---: |
| Menus | 16 |
| Settings (`res.config.settings`) | 12 |
| Models | 10 |
| Form Notebook Tabs | 8 |
| Action Buttons | 11 |
| HTTP/API Routes | 9 |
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
3. **Create Records & Run Core Actions** (`Brand Kit > Brand Kits`) — Navigate to Brand Kit > Brand Kits, create your first operational record, and execute key buttons (Rotate Share Token, Open Live Portal, JSON Manifest) to verify state transitions.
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
| Support Helpdesk URL | `brand_kit_support_url` | `Char` | `-` | Configurable in Settings. |
| Technical Blog URL | `brand_kit_blog_url` | `Char` | `-` | Configurable in Settings. |
| Show Attribution Footer Badge | `brand_kit_show_attribution` | `Boolean` | `-` | Configurable in Settings. |

## Models, Tabs & Action Buttons

| Model | Type | Description | Form Tabs | Action Buttons |
| :--- | :--- | :--- | :--- | :--- |
| `brand.kit` | Model | Brand Kit | Media Assets, Color Swatches, Typography, Approved Copy, Email Signatures | Rotate Share Token, Open Live Portal, JSON Manifest, Download Press Kit ZIP |
| `brand.kit.asset` | Model | Brand Kit Media Asset | - | Preview Media |
| `brand.kit.category` | Model | Brand Kit Asset Category | - | - |
| `brand.kit.color` | Model | Brand Color Swatch | - | - |
| `brand.kit.copy` | Model | Approved Brand Copy Block | - | - |
| `brand.kit.download.log` | Model | Brand Kit Privacy-Safe Usage Log | - | - |
| `brand.kit.font` | Model | Brand Typography Rule | - | - |
| `brand.kit.info.wizard` | TransientModel | Brand Kit About, Support & Roadmap | - | Suggest an Improvement, Technical Notes & Architecture Blog |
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

## Support & Licensing

- **Vendor:** Coqui Cloud Dev Co.
- **License:** `LGPL-3` (see `LICENSE` in the module root)
- **Email:** `support@coqui.cloud`
- **Storefront:** Odoo Apps Store
- **eLearning Courses:** https://coqui.cloud/slides
- **Architecture Blog:** Odoo Apps Store
