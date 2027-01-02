# Brand Kit & Media Hub

> **Technical name:** `odoo_brand_kit_media_hub_coquicloud` | **Version:** `20.0.3.4.1` | **License:** `LGPL-3` | **Edition:** **Free & Open Source**
> **Author:** Coqui Cloud Dev Co. | **Support:** `support@coqui.cloud` | **Shop:** Odoo Apps Store (pricing varies by license edition)

Open-source Brand Kit, Social Banner Studio, 300-DPI Business Cards, Letterheads, Design Tokens, Printable Brand Book & Email Signatures

## Compatibility

- **Verified:** Odoo **20.0**, **19.0**, **18.0**, **17.0** (Community & Enterprise)
- **On Request:** Odoo 16.0 & earlier (48-hour priority backport via `support@coqui.cloud`)
- **Dependencies:** `website`, `mail`

## At a Glance

| Metric | Count |
| :--- | ---: |
| Domain Menus | 20 |
| Domain Settings (`res.config.settings`) | 13 |
| Direct `ir.config_parameter` Keys | 1 |
| Domain & Extension Models | 14 |
| Total Model Fields (0 Truncation) | 333 |
| `Selection` Fields Mapped | 32 |
| Domain XML View Buttons | 17 |
| Domain HTTP / JSON-RPC Routes | 17 |
| Access Rules (`ir.access.csv`) | 28 |
| Automated Test Files / Methods | 1 / 9 |

## Real-World Use Cases

1. **In-House Marketing Teams** — Centralize approved logos, hex palettes, fonts, and campaign assets so every team stays visually consistent.
2. **Creative & Web Agencies** — Organize client brand kits, downloadable zip packs, and usage rules in one searchable Odoo portal.
3. **Franchises & Multi-Brand Groups** — Distribute compliant templates, social graphics, and press kits across locations with zero scattered drives.
4. **Sales & Proposal Teams** — Grab up-to-date vector logos, product shots, and official boilerplate copy straight from Odoo.

## Quick-Start: 4-Step How-To

1. **Install & Verify Dependencies** (`Apps > Update Apps List`) — Place `odoo_brand_kit_media_hub_coquicloud` in your addons path, click Update Apps List, and install Brand Kit & Media Hub. Confirm menus and security roles appear cleanly.
2. **Configure Domain Settings** (`Brand Kit > Configuration > Settings`) — Open Brand Kit > Configuration > Settings and configure Enable Public Web Display (/brand-kit), Default Brand Kit, Require Login Globally. Save changes so new records inherit your organization defaults automatically.
3. **Operate Records & Actions** (`Brand Kit > Brand Kits`) — Navigate to Brand Kit > Brand Kits, create your first record, and test core buttons (Open Live Portal, Seed Standard Studio Presets, Sync Brand to Odoo Company) to verify real workflow transitions.
4. **Verify Live Output & Roles** (`/brand-kit`) — Open /brand-kit in an incognito browser to confirm live rendering, security permissions, and mobile responsiveness.

## Complete Menu Tree

| Menu Path | Scope | Target Model / Action | Groups |
| :--- | :--- | :--- | :--- |
| `Brand Kit > Brand Kits` | Domain | `action_brand_kit` (brand.kit) | `-` |
| `Brand Kit > Configuration > Settings` | Domain | `action_brand_kit_settings` (res.config.settings) | `-` |
| `Brand Kit > Identity & Copy > Color Swatches` | Domain | `action_brand_kit_color` (brand.kit.color) | `-` |
| `Brand Kit > Configuration > About` | Domain | `action_brand_kit_info_about` (brand.kit.info.wizard) | `-` |
| `Brand Kit > Identity & Copy > Typography` | Domain | `action_brand_kit_font` (brand.kit.font) | `-` |
| `Brand Kit > Media Library` | Domain | `action_brand_kit_asset` (brand.kit.asset) | `-` |
| `Brand Kit > Configuration > Support` | Domain | `action_brand_kit_info_support` (brand.kit.info.wizard) | `-` |
| `Brand Kit > Identity & Copy` | Domain | Folder | `-` |
| `Brand Kit > Identity & Copy > Approved Copy` | Domain | `action_brand_kit_copy` (brand.kit.copy) | `-` |
| `Brand Kit > Configuration > What's Next?` | Domain | `action_brand_kit_info_next` (brand.kit.info.wizard) | `-` |
| `Brand Kit > Email Signatures` | Domain | `action_brand_kit_signature` (brand.kit.signature) | `-` |
| `Brand Kit > Social Banners` | Domain | `action_brand_kit_banner_preset` (brand.kit.banner.preset) | `-` |
| `Brand Kit > Business Cards` | Domain | `action_brand_kit_card_template` (brand.kit.card.template) | `-` |
| `Brand Kit > Letterheads & Docs` | Domain | `action_brand_kit_letterhead` (brand.kit.letterhead) | `-` |
| `Brand Kit > Brand Guidelines` | Domain | `action_brand_kit_guideline_rule` (brand.kit.guideline.rule) | `-` |
| `Brand Kit > Asset Requests` | Domain | `action_brand_kit_request` (brand.kit.request) | `-` |
| `Brand Kit` | Root App | Folder | `-` |
| `Brand Kit > Analytics` | Domain | `action_brand_kit_log` (brand.kit.download.log) | `-` |
| `Brand Kit > Categories` | Domain | `action_brand_kit_category` (brand.kit.category) | `-` |
| `Brand Kit > Configuration` | Domain | Folder | `-` |
| `Brand Kit > Configuration > Course & Training` | Configuration Hub | `action_chub_brand_kit_media_hub_training` (coqui.hub.brand_kit_media_hub) | `-` |

## Domain Settings & Configuration Knobs

| Label | Field | Type | Default | Parameter Key | Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Enable Public Web Display (/brand-kit) | `brand_kit_public_enabled` | `Boolean` | `True` | `-` | - | Master switch. When OFF, /brand-kit returns 404 for public visitors while remaining accessible in Odoo backend. |
| Default Brand Kit | `brand_kit_default_kit_id` | `Many2one` | `-` | `-` | - | Kit served when visitors open /brand-kit without specifying a slug. |
| Require Login Globally | `brand_kit_require_login` | `Boolean` | `False` | `-` | - | Forces visitors to sign in before viewing any Brand Kit page, overriding per-kit Public mode. |
| Enable 1-Click Press Kit ZIP | `brand_kit_allow_zip_bundle` | `Boolean` | `True` | `-` | - | Configurable in Settings. |
| Enable JSON Manifest API | `brand_kit_allow_json_api` | `Boolean` | `True` | `-` | - | Configurable in Settings. |
| Track Privacy-Safe Downloads & Copies | `brand_kit_enable_analytics` | `Boolean` | `True` | `-` | - | Configurable in Settings. |
| Show "Request Format" Form | `brand_kit_allow_asset_requests` | `Boolean` | `True` | `-` | - | Configurable in Settings. |
| Create CRM Lead on Asset Request | `brand_kit_create_crm_lead` | `Boolean` | `False` | `-` | - | When CRM is installed, automatically logs new asset requests as CRM opportunities. |
| Default Portal Theme | `brand_kit_default_theme` | `Selection` | `'executive_light'` | `-` | executive_light=Day (Executive Light), dark_emerald=Night (Dark Emerald), midnight_slate=Night (Midnight Slate) | Configurable in Settings. |
| Max Single Attachment in ZIP (MB) | `brand_kit_zip_max_mb` | `Integer` | `25` | `-` | - | Attachments larger than this threshold are linked inside BRAND_GUIDELINES.md instead of loaded into RAM. |
| Support Helpdesk URL | `brand_kit_support_url` | `Char` | `'Odoo Apps Store'` | `-` | - | Configurable in Settings. |
| Technical Blog URL | `brand_kit_blog_url` | `Char` | `'Odoo Apps Store'` | `-` | - | Configurable in Settings. |
| Show Attribution Footer Badge | `brand_kit_show_attribution` | `Boolean` | `True` | `-` | - | Configurable in Settings. |

### Configuration Hub & Opt-In Update Notifier Settings

Shared across the standard 4-submenu **Configuration** tab (**Settings**, **About**, **Support**, **What's Next?**) with opt-in R2/R4-compliant update checks (`default=False`).

- **Brand Kit & Media Hub — Course URL** (`chub_brand_kit_media_hub_course_url`, `coqui_hub.odoo_brand_kit_media_hub_coquicloud.course_url`)
- **Brand Kit & Media Hub — Developer Notes URL** (`chub_brand_kit_media_hub_dev_notes_url`, `coqui_hub.odoo_brand_kit_media_hub_coquicloud.dev_notes_url`)
- **Brand Kit & Media Hub — Helpdesk URL** (`chub_brand_kit_media_hub_support_url`, `coqui_hub.odoo_brand_kit_media_hub_coquicloud.support_url`)
- **Brand Kit & Media Hub — Roadmap URL** (`chub_brand_kit_media_hub_roadmap_url`, `coqui_hub.odoo_brand_kit_media_hub_coquicloud.roadmap_url`)
- **Enable Daily Read-Only Update Checks (Opt-In)** (`chub_update_check_enabled`, `coqui_hub.update_check_enabled`)
- **Release Feed JSON URL** (`chub_update_feed_url`, `coqui_hub.update_feed_url`)

### Direct `ir.config_parameter` Keys

| Parameter Key | Ops | In Settings UI? | Source |
| :--- | :--- | :--- | :--- |
| `web.base.url` | `read` | No | `controllers/main.py:202` |

## Complete Models, Fields & `Selection` Variations Reference

### `brand.kit` (Model) — 95 field(s)

Brand Kit

**Form Notebook Tabs:** `Media Assets`, `Color Swatches`, `Typography`, `Approved Copy`, `Email Signatures`, `Social Banners`, `Business Cards`, `Letterheads`, `Brand Guidelines`, `Portal Labels & Controls`

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `name` | Name | `Char` | Req | - | - |
| `slug` | Slug | `Char` | Req | - | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `company_id` | Company Id | `Many2one` | Req | → `res.company`; default=`lambda self: self.env.company` | - |
| `tagline` | Tagline | `Char` | - | - | - |
| `description` | Description | `Text` | - | - | - |
| `active` | Active | `Boolean` | - | default=`True` | - |
| `is_default` | Is Default | `Boolean` | - | default=`False` | Served at /brand-kit when no slug is specified. |
| `website_published` | Published on Web | `Boolean` | - | default=`True` | - |
| `access_mode` | Access Mode | `Selection` | Req | default=`'public'`; options: public=Public — Open to Anyone, token=Share Token — Private Link Only, portal=Portal Login — Registered Users & Staff, internal=Internal Only — Back-Office Staff | - |
| `share_token` | Share Token | `Char` | - | default=`lambda self: uuid.uuid4().hex` | - |
| `share_token_expiry` | Share Token Expiry | `Date` | - | - | Optional expiry date for token-protected links. |
| `theme` | Theme | `Selection` | Req | default=`'executive_light'`; options: executive_light=Day (Executive Light), dark_emerald=Night (Dark Emerald), midnight_slate=Night (Midnight Slate), custom=Custom Accent | - |
| `accent_color` | Accent Color | `Char` | - | default=`'#10b981'` | - |
| `allow_zip_bundle` | Allow Press Kit ZIP Download | `Boolean` | - | default=`True` | - |
| `allow_json_api` | Expose JSON Manifest API | `Boolean` | - | default=`True` | - |
| `allow_asset_requests` | Allow Custom Format Requests | `Boolean` | - | default=`True` | - |
| `footer_attribution` | Footer Attribution | `Char` | - | default=`''` | Optional custom footer line. Leave blank to use company name. |
| `portal_eyebrow_label` | Hero Eyebrow Label | `Char` | - | default=`'Brand Kit & Media Hub'` | - |
| `show_day_night_toggle` | Show Day / Night Switcher | `Boolean` | - | default=`True` | - |
| `show_search_bar` | Show Live Search Bar | `Boolean` | - | default=`True` | - |
| `show_identity_tab` | Show Identity & Guidelines Tab | `Boolean` | - | default=`True` | - |
| `identity_tab_label` | Identity Tab Label | `Char` | - | default=`'Identity & Guidelines'` | - |
| `identity_heading` | Identity Heading | `Char` | - | default=`'Identity, Swatches & Approved Copy'` | - |
| `identity_subtitle` | Identity Subtitle | `Char` | - | default=`'Click any HEX code, CSS variable, or approved copy block to` | - |
| `show_signature_tab` | Show Email Signature Studio Tab | `Boolean` | - | default=`True` | - |
| `signature_tab_label` | Signature Tab Label | `Char` | - | default=`'Signature Builder'` | - |
| `signature_heading` | Signature Heading | `Char` | - | default=`'Executive Email Signature Studio'` | - |
| `signature_subtitle` | Signature Subtitle | `Char` | - | default=`'Outlook (MSO-safe), Gmail, Apple Mail & Odoo compatible HTM` | - |
| `sig_show_compat_note` | Show Email Client Compatibility Note | `Boolean` | - | default=`True` | - |
| `sig_compat_note` | Compatibility Note Text | `Text` | - | default=`'Gmail and Outlook block JavaScript & CSS animations, so thi` | - |
| `sig_allow_custom_edit` | Allow Visitors to Edit Signature Fields | `Boolean` | - | default=`True` | - |
| `sig_allow_rich_copy` | Show Copy Visual (Rich Text) Button | `Boolean` | - | default=`True` | - |
| `sig_allow_html_copy` | Show Copy HTML Code Button | `Boolean` | - | default=`True` | - |
| `sig_allow_html_download` | Show Download.html Button | `Boolean` | - | default=`True` | - |
| `sig_allow_embed_code` | Show Copy Embed Code Button | `Boolean` | - | default=`True` | - |
| `sig_allow_standalone_link` | Show Copy Standalone Link Button | `Boolean` | - | default=`True` | - |
| `sig_allow_vcard` | Show Save Contact (.vcf) Button | `Boolean` | - | default=`True` | - |
| `sig_show_raw_assets` | Show Raw Identity Assets Bar | `Boolean` | - | default=`True` | - |
| `zip_button_label` | Zip Button Label | `Char` | - | default=`'Download Press Kit ZIP'` | - |
| `json_button_label` | Json Button Label | `Char` | - | default=`'JSON API'` | - |
| `request_button_label` | Request Button Label | `Char` | - | default=`'Request Format'` | - |
| `request_modal_title` | Request Modal Title | `Char` | - | default=`'Request a Custom Format or Asset'` | - |
| `request_modal_subtitle` | Request Modal Subtitle | `Char` | - | default=`'Need a vector EPS, print-ready CMYK file, or co-branded gra` | - |
| `show_banners_tab` | Show Social & Web Banners Tab | `Boolean` | - | default=`True` | - |
| `banners_tab_label` | Banners Tab Label | `Char` | - | default=`'Social & Web Banners'` | - |
| `banners_heading` | Banners Heading | `Char` | - | default=`'Social Media & Platform Banner Studio'` | - |
| `banners_subtitle` | Banners Subtitle | `Char` | - | default=`'Generate pixel-perfect, high-resolution covers for Facebook` | - |
| `show_cards_tab` | Show Business Cards Tab | `Boolean` | - | default=`True` | - |
| `cards_tab_label` | Cards Tab Label | `Char` | - | default=`'Business Cards'` | - |
| `cards_heading` | Cards Heading | `Char` | - | default=`'Print & Digital Business Card Studio'` | - |
| `cards_subtitle` | Cards Subtitle | `Char` | - | default=`'Design 300-DPI front & back business cards with instant QR` | - |
| `show_letterheads_tab` | Show Letterheads & Docs Tab | `Boolean` | - | default=`True` | - |
| `letterheads_tab_label` | Letterheads Tab Label | `Char` | - | default=`'Letterheads & Docs'` | - |
| `letterheads_heading` | Letterheads Heading | `Char` | - | default=`'Official Letterheads, Memos & Stationery'` | - |
| `letterheads_subtitle` | Letterheads Subtitle | `Char` | - | default=`'Create branded letterheads, executive memos, and press rele` | - |
| `allow_design_tokens` | Expose Design Tokens & Brand Book | `Boolean` | - | default=`True` | - |
| `search_placeholder` | Search Placeholder | `Char` | - | default=`'Search assets, tags, colors...'` | - |
| `brand_book_button_label` | Brand Book Button Label | `Char` | - | default=`'Brand Book'` | - |
| `tokens_css_button_label` | Tokens Css Button Label | `Char` | - | default=`'Tokens CSS'` | - |
| `day_mode_label` | Day Mode Label | `Char` | - | default=`'Day Mode'` | - |
| `night_mode_label` | Night Mode Label | `Char` | - | default=`'Night Mode'` | - |
| `download_button_label` | Download Button Label | `Char` | - | default=`'Download'` | - |
| `copy_url_button_label` | Copy Url Button Label | `Char` | - | default=`'Copy URL'` | - |
| `toggle_bg_button_label` | Toggle Bg Button Label | `Char` | - | default=`'Toggle Bg'` | - |
| `footer_badge_text` | Footer Badge Text | `Char` | - | default=`'Open-Source Brand Kit & Media Hub (LGPL-3)'` | - |
| `access_denied_title` | Access Denied Title | `Char` | - | default=`'Private Brand Kit'` | - |
| `access_denied_message` | Access Denied Message | `Text` | - | default=`'This brand kit is protected. Please use the private share l` | - |
| `palette_section_heading` | Palette Section Heading | `Char` | - | default=`'Official Color Palette'` | - |
| `wcag_section_heading` | Wcag Section Heading | `Char` | - | default=`'Interactive WCAG 2.1 Contrast Pair Checker'` | - |
| `tokens_section_heading` | Tokens Section Heading | `Char` | - | default=`'Design Tokens & Printable Brand Book'` | - |
| `rules_section_heading` | Rules Section Heading | `Char` | - | default=`"Brand Do's & Don'ts"` | - |
| `fonts_section_heading` | Fonts Section Heading | `Char` | - | default=`'Typography Rules'` | - |
| `copy_section_heading` | Copy Section Heading | `Char` | - | default=`'Approved Brand Copy'` | - |
| `sig_preview_eyebrow` | Sig Preview Eyebrow | `Char` | - | default=`'Live Inbox Preview'` | - |
| `sig_preview_hint` | Sig Preview Hint | `Char` | - | default=`'MSO-safe tables • Outlook, Gmail & Apple Mail ready'` | - |
| `ui_labels_json` | Advanced UI Label Overrides (JSON) | `Text` | - | default=`'{}'` | Optional JSON dictionary overriding any micro-label key (buttons, placeholders, modal copy, stat pills, or Brand Book headings). Example: {"submit_request": "Send Message", "stat_assets": "Files"}. |
| `asset_ids` | Media Assets | `One2many` | - | → `brand.kit.asset` | - |
| `color_ids` | Color Swatches | `One2many` | - | → `brand.kit.color` | - |
| `font_ids` | Typography Rules | `One2many` | - | → `brand.kit.font` | - |
| `copy_ids` | Approved Copy Blocks | `One2many` | - | → `brand.kit.copy` | - |
| `signature_ids` | Email Signatures | `One2many` | - | → `brand.kit.signature` | - |
| `banner_preset_ids` | Banner Presets | `One2many` | - | → `brand.kit.banner.preset` | - |
| `card_template_ids` | Business Card Templates | `One2many` | - | → `brand.kit.card.template` | - |
| `letterhead_ids` | Letterheads & Docs | `One2many` | - | → `brand.kit.letterhead` | - |
| `guideline_rule_ids` | Brand Guideline Rules | `One2many` | - | → `brand.kit.guideline.rule` | - |
| `request_ids` | Asset Requests | `One2many` | - | → `brand.kit.request` | - |
| `log_ids` | Usage Logs | `One2many` | - | → `brand.kit.download.log` | - |
| `asset_count` | Asset Count | `Integer` | - | - | - |
| `published_asset_count` | Published Asset Count | `Integer` | - | - | - |
| `total_downloads` | Total Downloads | `Integer` | - | - | - |
| `total_copies` | Total Copies | `Integer` | - | - | - |
| `public_url` | Public Url | `Char` | - | - | - |
| `manifest_url` | Manifest Url | `Char` | - | - | - |
| `zip_url` | Zip Url | `Char` | - | - | - |

### `brand.kit.asset` (Model) — 34 field(s)

Brand Kit Media Asset

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `name` | Name | `Char` | Req | - | - |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `category_id` | Category Id | `Many2one` | Req | → `brand.kit.category` | - |
| `code_badge` | Code Badge | `Char` | - | - | Short badge label displayed over media card, e.g. V0 • ORIGINAL or I1 • DARK. |
| `badge_style` | Badge Style | `Selection` | Req | default=`'emerald'`; options: emerald=Emerald, amber=Amber, sky=Sky Blue, slate=Slate | - |
| `description` | Description | `Text` | - | - | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `featured` | Featured | `Boolean` | - | default=`False` | - |
| `state` | State | `Selection` | Req | default=`'approved'`; options: draft=Draft, approved=Approved, archived=Archived | - |
| `website_published` | Show on Portal | `Boolean` | - | default=`True` | - |
| `media_type` | Media Type | `Selection` | Req | default=`'image'`; options: video=Video (MP4 / WebM), audio=Audio (MP3 / WAV), image=Image (PNG / JPG), gif=Animated GIF, webp=Animated WebP, svg=Vector SVG, badge_alpha=Transparent Badge / Logo, document=Document / PDF, archive=Archive / ZIP | - |
| `theme_hint` | Theme Hint | `Selection` | Req | default=`'dark'`; options: dark=Dark Backdrop, light=Light Backdrop, transparent=Transparent Checkerboard | - |
| `storage_mode` | Storage Mode | `Selection` | Req | default=`'attachment'`; options: attachment=Upload in Odoo (Attachment), external_url=External CDN / Static URL | - |
| `attachment_id` | Primary Attachment | `Many2one` | - | → `ir.attachment` | - |
| `file_data` | Upload File | `Binary` | - | - | - |
| `file_name` | File Name | `Char` | - | - | - |
| `external_url` | External Media URL | `Char` | - | - | HTTPS or relative URL hosted on your CDN or static host. |
| `cache_version` | Cache Version Tag | `Char` | - | - | Optional query tag like 20261227b appended as ?v=... |
| `secondary_label` | Secondary Format Label | `Char` | - | - | Example: Download WAV or Download SVG. |
| `secondary_url` | Secondary External URL | `Char` | - | - | - |
| `secondary_attachment_id` | Secondary Attachment | `Many2one` | - | → `ir.attachment` | - |
| `secondary_file_data` | Upload Secondary File | `Binary` | - | - | - |
| `secondary_file_name` | Secondary File Name | `Char` | - | - | - |
| `chips_csv` | Metadata Pills (comma-separated) | `Char` | - | - | Example: 1080p • 6.5s, Clean Audio, Primary Default |
| `resolution_label` | Resolution / Size Label | `Char` | - | - | - |
| `duration_label` | Duration Label | `Char` | - | - | - |
| `license_note` | Usage / License Note | `Char` | - | - | - |
| `download_count` | Download Count | `Integer` | RO | default=`0` | - |
| `copy_count` | Copy Count | `Integer` | RO | default=`0` | - |
| `last_accessed_at` | Last Accessed At | `Datetime` | RO | - | - |
| `resolved_url` | Live Media URL | `Char` | - | - | - |
| `resolved_download_url` | Download URL | `Char` | - | - | - |
| `resolved_secondary_url` | Secondary Download URL | `Char` | - | - | - |
| `chips_list` | Chips List | `Json` | - | - | - |

### `brand.kit.banner.preset` (Model) — 24 field(s)

Brand Kit Social & Web Banner Preset

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `name` | Name | `Char` | Req | - | - |
| `platform` | Platform | `Selection` | Req | default=`'og_share'`; options: facebook_cover=Facebook Page Cover, linkedin_company=LinkedIn Company Banner, linkedin_personal=LinkedIn Personal Cover, x_header=X / Twitter Header, youtube_banner=YouTube Channel Banner, instagram_square=Instagram / LinkedIn Square, story_vertical=Story / Reel Vertical, og_share=Open Graph Social Share, email_header=Email Newsletter Header, zoom_bg=Zoom / Teams Background, custom=Custom Dimensions | - |
| `width_px` | Width (px) | `Integer` | Req | default=`1200` | - |
| `height_px` | Height (px) | `Integer` | Req | default=`630` | - |
| `safe_w_px` | Safe Zone Width (px) | `Integer` | - | default=`1080` | - |
| `safe_h_px` | Safe Zone Height (px) | `Integer` | - | default=`540` | - |
| `safe_zone_note` | Safe Zone Guide Note | `Char` | - | - | - |
| `layout_style` | Layout Style | `Selection` | Req | default=`'split_hero'`; options: split_hero=Split Hero, centered_badge=Centered Badge, left_editorial=Left Editorial, diagonal_tech=Diagonal Tech, minimal_bar=Minimal Bar | - |
| `bg_style` | Bg Style | `Selection` | Req | default=`'gradient'`; options: architectural_glass=Architectural Glass, gradient=Gradient, mesh_glow=Mesh Glow, geometric_grid=Geometric Grid, solid_dark=Solid Dark, solid_light=Solid Light | - |
| `primary_color` | Primary HEX | `Char` | - | default=`'#0f172a'` | - |
| `secondary_color` | Secondary HEX | `Char` | - | default=`'#059669'` | - |
| `text_color` | Text HEX | `Char` | - | default=`'#ffffff'` | - |
| `logo_asset_id` | Default Logo Asset | `Many2one` | - | → `brand.kit.asset` | - |
| `default_headline` | Default Headline | `Char` | - | - | - |
| `default_subheadline` | Default Subheadline | `Char` | - | - | - |
| `default_cta` | Default Cta | `Char` | - | - | - |
| `default_url_label` | Default Url Label | `Char` | - | - | - |
| `show_safe_zone_default` | Show Safe Zone by Default | `Boolean` | - | default=`False` | - |
| `design_mode` | Design Mode | `Selection` | Req | default=`'builder'`; options: builder=Interactive Canvas Builder, custom_upload=Custom Uploaded Artwork | - |
| `custom_banner_image` | Custom Banner Artwork (PNG/JPG/WebP/SVG) | `Binary` | - | - | - |
| `custom_banner_filename` | Banner Filename | `Char` | - | - | - |
| `website_published` | Show on Portal | `Boolean` | - | default=`True` | - |

### `brand.kit.card.template` (Model) — 29 field(s)

Brand Kit Business Card Template

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `name` | Name | `Char` | Req | - | - |
| `card_format` | Card Format | `Selection` | Req | default=`'us_standard'`; options: us_standard=US Standard 3.5"×2", eu_iso=EU / ISO 85×55mm, square=Square 2.5"×2.5" | - |
| `layout_style` | Layout Style | `Selection` | Req | default=`'executive_split'`; options: executive_split=Executive Split, minimal_modern=Minimal Modern, bold_accent=Bold Accent, clean_band=Clean Band | - |
| `front_theme` | Front Theme | `Selection` | Req | default=`'light'`; options: light=Light, dark=Dark, brand=Brand Color | - |
| `back_theme` | Back Theme | `Selection` | Req | default=`'brand'`; options: brand=Brand Color, dark=Dark, light=Light | - |
| `accent_color` | Accent HEX | `Char` | - | default=`'#059669'` | - |
| `logo_asset_id` | Default Logo Asset | `Many2one` | - | → `brand.kit.asset` | - |
| `default_person_name` | Default Full Name | `Char` | - | - | - |
| `default_job_title` | Default Job Title | `Char` | - | - | - |
| `default_company_name` | Default Company Name | `Char` | - | - | - |
| `default_email` | Default Email | `Char` | - | - | - |
| `default_phone` | Default Phone | `Char` | - | - | - |
| `default_website` | Default Website | `Char` | - | - | - |
| `default_address` | Default Address | `Text` | - | - | - |
| `back_tagline` | Back Side Tagline | `Char` | - | - | - |
| `show_qr` | Show QR Code | `Boolean` | - | default=`True` | - |
| `qr_target_mode` | Qr Target Mode | `Selection` | Req | default=`'vcard'`; options: vcard=Digital vCard, website=Company Website, brand_kit=Brand Kit Portal | - |
| `show_bleed_marks` | Show Bleed & Crop Marks | `Boolean` | - | default=`False` | - |
| `design_mode` | Design Mode | `Selection` | Req | default=`'builder'`; options: builder=Interactive Canvas Builder, custom_upload=Custom Uploaded Artwork | - |
| `custom_front_image` | Custom Front Artwork (PNG/JPG/WebP) | `Binary` | - | - | - |
| `custom_front_filename` | Front Filename | `Char` | - | - | - |
| `custom_back_image` | Custom Back Artwork (PNG/JPG/WebP) | `Binary` | - | - | - |
| `custom_back_filename` | Back Filename | `Char` | - | - | - |
| `custom_print_pdf` | Print-Ready PDF (Optional) | `Binary` | - | - | - |
| `custom_print_pdf_filename` | Print PDF Filename | `Char` | - | - | - |
| `custom_artwork_note` | Print Specs / Notes | `Char` | - | - | - |
| `website_published` | Show on Portal | `Boolean` | - | default=`True` | - |

### `brand.kit.category` (Model) — 7 field(s)

Brand Kit Asset Category

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `name` | Name | `Char` | Req | - | - |
| `code` | Code | `Char` | Req | - | Unique lowercase identifier used for tab hashes and API filtering. |
| `icon_emoji` | Icon Emoji | `Char` | - | default=`'📁'` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `description` | Description | `Char` | - | - | - |
| `show_in_tabs` | Show as Portal Tab | `Boolean` | - | default=`True` | - |
| `active` | Active | `Boolean` | - | default=`True` | - |

### `brand.kit.color` (Model) — 13 field(s)

Brand Color Swatch

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `name` | Name | `Char` | Req | - | - |
| `role` | Role | `Selection` | Req | default=`'primary'`; options: primary=Primary Brand, secondary=Secondary Brand, accent=Accent / Highlight, surface=Background / Surface, neutral=Neutral / Text, semantic=Status / Semantic | - |
| `hex_code` | Hex Code | `Char` | Req | default=`'#10b981'` | Format: #RRGGBB |
| `css_var` | Css Var | `Char` | - | - | Example: --brand-emerald |
| `pantone_code` | Pantone / Spot Code | `Char` | - | - | Example: PMS 3395 C |
| `usage_notes` | Usage Notes | `Char` | - | - | - |
| `rgb_value` | Rgb Value | `Char` | - | - | - |
| `hsl_value` | Hsl Value | `Char` | - | - | - |
| `cmyk_value` | CMYK | `Char` | - | - | - |
| `contrast_white` | WCAG vs White | `Float` | - | - | - |
| `contrast_black` | WCAG vs Black | `Float` | - | - | - |

### `brand.kit.copy` (Model) — 6 field(s)

Approved Brand Copy Block

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `title` | Title | `Char` | Req | - | - |
| `copy_type` | Copy Type | `Selection` | Req | default=`'boilerplate'`; options: legal_entity=Official Legal Entity, tagline=Tagline / Slogan, bio_short=Short Bio / Elevator Pitch, bio_long=Long Bio / About, boilerplate=Press Release Boilerplate, dos_donts=Brand Do's & Don'ts, social_links=Official Social Links | - |
| `content` | Content | `Text` | Req | - | - |
| `website_published` | Show on Portal | `Boolean` | - | default=`True` | - |

### `brand.kit.download.log` (Model) — 5 field(s)

Brand Kit Privacy-Safe Usage Log

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `asset_id` | Asset Id | `Many2one` | - | → `brand.kit.asset` | - |
| `action_type` | Action Type | `Selection` | Req | default=`'download'`; options: page_view=Portal View, download=Asset Download, copy_url=Copy URL, copy_html=Copy Signature HTML, zip_bundle=Press Kit ZIP, json_api=JSON Manifest | - |
| `visitor_ip_hash` | Visitor Ip Hash | `Char` | - | - | Truncated SHA-256 hash — zero raw IP PII stored. |
| `referer_host` | Referer Host | `Char` | - | - | - |

### `brand.kit.font` (Model) — 10 field(s)

Brand Typography Rule

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `name` | Name | `Char` | Req | - | - |
| `role` | Role | `Selection` | Req | default=`'body'`; options: display=Display / Hero, heading=Headings, body=Body Copy, mono=Code / Monospace | - |
| `font_family_css` | Font Family Css | `Char` | Req | default=`'Inter, "Segoe UI", system-ui, sans-serif'` | - |
| `weights` | Weights | `Char` | - | default=`'400, 600, 700'` | - |
| `import_url` | Stylesheet / Google Fonts URL | `Char` | - | - | - |
| `specimen_text` | Specimen Text | `Char` | - | default=`'The quick brown fox jumps over the lazy dog — 0123456789'` | - |
| `usage_notes` | Usage Notes | `Char` | - | - | - |
| `safe_font_family_css` | Safe Font Family Css | `Char` | - | - | - |

### `brand.kit.guideline.rule` (Model) — 8 field(s)

Brand Kit Guideline Rule

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `category` | Category | `Selection` | Req | default=`'logo'`; options: logo=Logo Usage, color=Color Palette, typography=Typography, voice=Voice & Tone, imagery=Imagery & Media, social=Social & Channels | - |
| `rule_type` | Rule Type | `Selection` | Req | default=`'do'`; options: do=Do, dont=Don't | - |
| `title` | Title | `Char` | Req | - | - |
| `description` | Description | `Text` | - | - | - |
| `example_text` | Example Text | `Char` | - | - | - |
| `website_published` | Show on Portal | `Boolean` | - | default=`True` | - |

### `brand.kit.info.wizard` (TransientModel) — 6 field(s)

Brand Kit About, Support & Roadmap

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `tab` | Tab | `Selection` | - | default=`'about'`; options: about=About, support=Support, next=What's Next? | - |
| `module_version` | Module Version | `Char` | RO | - | - |
| `changelog_text` | Changelog Text | `Text` | RO | - | - |
| `diagnostics_text` | Diagnostics Text | `Text` | RO | - | - |
| `support_url` | Support Url | `Char` | RO | - | - |
| `blog_url` | Blog Url | `Char` | RO | - | - |

### `brand.kit.letterhead` (Model) — 25 field(s)

Brand Kit Letterhead & Stationery Template

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `name` | Name | `Char` | Req | - | - |
| `paper_size` | Paper Size | `Selection` | Req | default=`'letter'`; options: letter=US Letter 8.5×11 in, a4=A4 210×297 mm | - |
| `doc_type` | Doc Type | `Selection` | Req | default=`'letterhead'`; options: letterhead=Official Letterhead, memo=Executive Memo, proposal_cover=Proposal Cover, press_release=Press Release | - |
| `layout_style` | Layout Style | `Selection` | Req | default=`'executive_band'`; options: executive_band=Executive Header Band, architectural_rail=Architectural Left Rail, executive_split_header=Executive Split Header, classic_top_bar=Classic Top Bar, minimal_serif=Formal Boardroom Serif, corner_frame=Modern Geometric Corner, left_accent_stripe=Left Accent Stripe (Classic) | - |
| `accent_color` | Accent HEX | `Char` | - | default=`'#059669'` | - |
| `logo_asset_id` | Header Logo Asset | `Many2one` | - | → `brand.kit.asset` | - |
| `company_display_name` | Company Display Name | `Char` | - | - | - |
| `header_tagline` | Header Tagline | `Char` | - | - | - |
| `address_line` | Address Line | `Char` | - | - | - |
| `phone` | Phone | `Char` | - | - | - |
| `email` | Email | `Char` | - | - | - |
| `website_url` | Website URL | `Char` | - | - | - |
| `legal_footer` | Legal / Footer Line | `Char` | - | - | - |
| `default_recipient` | Default Recipient | `Char` | - | - | - |
| `default_subject` | Default Subject / Title | `Char` | - | - | - |
| `default_body` | Default Body Text | `Text` | - | - | - |
| `default_sender_name` | Default Signer Name | `Char` | - | - | - |
| `default_sender_title` | Default Signer Title | `Char` | - | - | - |
| `show_watermark` | Show Faint Watermark | `Boolean` | - | default=`False` | - |
| `design_mode` | Design Mode | `Selection` | Req | default=`'builder'`; options: builder=Interactive Document Builder, custom_upload=Custom Uploaded File (PDF/DOCX/PNG) | - |
| `custom_file` | Custom Letterhead File (PDF/DOCX/PNG) | `Binary` | - | - | - |
| `custom_filename` | Custom Filename | `Char` | - | - | - |
| `website_published` | Show on Portal | `Boolean` | - | default=`True` | - |

### `brand.kit.request` (Model) — 9 field(s)

Brand Asset / Custom Format Request

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `requester_name` | Requester Name | `Char` | Req | - | - |
| `requester_email` | Requester Email | `Char` | Req | - | - |
| `requester_company` | Requester Company | `Char` | - | - | - |
| `asset_needed` | Asset Needed | `Char` | Req | - | - |
| `notes` | Notes | `Text` | - | - | - |
| `state` | State | `Selection` | Req | default=`'new'`; options: new=New, in_progress=In Progress, done=Delivered | - |
| `crm_lead_id` | Linked CRM Lead ID | `Integer` | RO | - | - |
| `requester_ip_hash` | Requester Ip Hash | `Char` | RO | - | - |

### `brand.kit.signature` (Model) — 40 field(s)

Executive Dynamic HTML Email Signature Template

**Form Notebook Tabs:** `Logos, Photo & Trust Badge`, `Links, Socials, Mission & Legal`, `Default Toggle Matrix`

| Field | Label | Type | Req/RO | Default / Relation / Selection Options | Help |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `kit_id` | Kit Id | `Many2one` | Req | → `brand.kit` | - |
| `sequence` | Sequence | `Integer` | - | default=`10` | - |
| `name` | Name | `Char` | Req | - | - |
| `layout_style` | Layout Style | `Selection` | Req | default=`'classic_split'`; options: classic_split=Classic Split-Column (MSO Safe), modern_card=Modern Card, compact_bar=Compact Horizontal Bar, minimal_clean=Minimalist Text-First | - |
| `theme` | Theme | `Selection` | Req | default=`'light'`; options: light=Light Background, dark=Dark Background | - |
| `asset_id` | Default Logo / Animated GIF Asset | `Many2one` | - | → `brand.kit.asset` | - |
| `avatar_asset_id` | Profile Photo / Avatar Asset | `Many2one` | - | → `brand.kit.asset` | - |
| `avatar_url` | External Profile Photo URL | `Char` | - | - | - |
| `badge_asset_id` | Trust / Certification Badge Asset | `Many2one` | - | → `brand.kit.asset` | - |
| `badge_url` | External Badge Image URL | `Char` | - | - | - |
| `badge_verify_url` | Badge Verification URL | `Char` | - | - | - |
| `badge_title` | Badge Title / Tooltip | `Char` | - | - | - |
| `default_person_name` | Default Full Name | `Char` | - | - | - |
| `default_job_title` | Default Job Title | `Char` | - | - | - |
| `default_company_name` | Default Company Name | `Char` | - | - | - |
| `default_email` | Default Email | `Char` | - | - | - |
| `default_phone` | Default Phone | `Char` | - | - | - |
| `default_website_url` | Default Website URL | `Char` | - | - | - |
| `accent_color` | Accent Color | `Char` | - | default=`'#10b981'` | - |
| `links_csv` | Header Quick Links (Label\|URL,...) | `Char` | - | - | Example: Shop\|https://example.com/shop, Support\|https://example.com/helpdesk |
| `social_links_csv` | Social Badges (Platform\|URL\|Hex,...) | `Char` | - | - | Example: LinkedIn\|https://linkedin.com/...\|0A66C2, GitHub\|https://github.com/...\|181717, YouTube\|https://youtube.com/...\|FF0000 |
| `cta_links_csv` | Action CTA Links (Label\|URL\|Hex,...) | `Char` | - | - | Example: Schedule Briefing\|https://...\|059669, Explore Shop\|https://...\|10b981 |
| `vision_label` | Vision Label | `Char` | - | default=`'Mission'` | - |
| `vision_text` | Mission / Tagline / Specializations | `Text` | - | - | - |
| `legal_notice` | Confidentiality / Legal Notice | `Text` | - | - | - |
| `utm_campaign` | UTM Campaign Slug | `Char` | - | - | Example: coquicloud_sig |
| `enable_utm` | Append UTM Tracking | `Boolean` | - | default=`True` | - |
| `show_avatar` | Show Profile Photo | `Boolean` | - | default=`True` | - |
| `show_logo` | Show Brand / Animated Logo | `Boolean` | - | default=`True` | - |
| `show_badge` | Show Trust Badge | `Boolean` | - | default=`True` | - |
| `show_phone` | Show Phone | `Boolean` | - | default=`True` | - |
| `show_socials` | Show Social Badges | `Boolean` | - | default=`True` | - |
| `show_vcard` | Show Save Contact (.vcf) | `Boolean` | - | default=`True` | - |
| `show_ctas` | Show Action CTAs | `Boolean` | - | default=`True` | - |
| `show_vision` | Show Vision / Mission | `Boolean` | - | default=`True` | - |
| `show_legal` | Show Confidentiality Notice | `Boolean` | - | default=`True` | - |
| `website_published` | Show on Portal | `Boolean` | - | default=`True` | - |
| `standalone_url` | Standalone Link | `Char` | - | - | - |
| `vcard_url` | vCard URL | `Char` | - | - | - |
| `preview_html` | Preview Html | `Html` | - | - | - |


## Button-by-Button Workflow Guide

| Button Label | Type | Model | Technical Name | Confirm | Preconditions / State / Side Effects |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **Open Live Portal** | `OBJECT` | `brand.kit` | `action_open_public_portal` | - | Opens URL /brand-kit/{...}{...}. |
| **Seed Standard Studio Presets** | `OBJECT` | `brand.kit` | `action_seed_standard_presets` | - | Idempotently seed 10 banner presets, 2 business cards, 2 letterheads, and 6 guideline rules. |
| **Sync Brand to Odoo Company** | `OBJECT` | `brand.kit` | `action_sync_to_company` | - | effects: write, message_post; Client action 'display_notification'. |
| **Download Press Kit ZIP** | `OBJECT` | `brand.kit` | `action_open_zip_bundle` | - | Opens URL /brand-kit/{...}/press-kit.zip{...}. |
| **JSON Manifest** | `OBJECT` | `brand.kit` | `action_open_json_manifest` | - | Opens URL /brand-kit/{...}/manifest.json{...}. |
| **Rotate Share Token** | `OBJECT` | `brand.kit` | `action_regenerate_token` | - | effects: message_post; Client action 'display_notification'. |
| **Open Public Portal** | `OBJECT` | `brand.kit` | `action_open_public_portal` | - | Opens URL /brand-kit/{...}{...}. |
| **Preview Media** | `OBJECT` | `brand.kit.asset` | `action_open_media` | - | Opens URL (dynamic). |
| **Apply to My Odoo Signature** | `OBJECT` | `brand.kit.signature` | `action_apply_to_my_odoo_signature` | - | effects: write; Client action 'display_notification'. |
| **Open Standalone Link** | `OBJECT` | `brand.kit.signature` | `action_open_standalone_view` | - | Opens URL /brand-kit/signature/{...}/view. |
| **Apply to Company Reports** | `OBJECT` | `brand.kit.letterhead` | `action_apply_to_company_reports` | - | effects: write, message_post; Client action 'display_notification'. |
| **Start Work** | `OBJECT` | `brand.kit.request` | `action_mark_in_progress` | - | sets status to in_progress; effects: write. \| States: in_progress |
| **Mark Delivered** | `OBJECT` | `brand.kit.request` | `action_mark_done` | - | sets status to done; effects: write. \| States: done |
| **Technical Notes & Architecture Blog** | `OBJECT` | `brand.kit.info.wizard` | `action_open_blog` | - | Opens URL (dynamic). |
| **Open Support Ticket** | `OBJECT` | `brand.kit.info.wizard` | `action_open_support_ticket` | - | Opens URL (dynamic). |
| **Suggest an Improvement** | `OBJECT` | `brand.kit.info.wizard` | `action_open_support_ticket` | - | Opens URL (dynamic). |
| **Close** | `SPECIAL` | `brand.kit.info.wizard` | `cancel` | - | Dialog control (cancel). |

## HTTP & JSON-RPC Endpoints

| Route(s) | Type | Methods | Auth | Function |
| :--- | :--- | :--- | :--- | :--- |
| `/brand-kit, /brand-kit/<string:slug>` | `http` | `GET` | `public` | `portal_view` |
| `/brand-kit/asset/<int:asset_id>/media` | `http` | `GET` | `public` | `asset_media` |
| `/brand-kit/asset/<int:asset_id>/download` | `http` | `GET` | `public` | `asset_download` |
| `/brand-kit/<string:slug>/manifest.json` | `http` | `GET` | `public` | `manifest_json` |
| `/brand-kit/<string:slug>/press-kit.zip` | `http` | `GET` | `public` | `press_kit_zip` |
| `/brand-kit/api/track` | `http` | `POST` | `public` | `api_track` |
| `/brand-kit/api/request` | `http` | `POST` | `public` | `api_request` |
| `/brand-kit/signature/<int:sig_id>/view` | `http` | `GET` | `public` | `signature_standalone_view` |
| `/brand-kit/signature/<int:sig_id>/vcard.vcf` | `http` | `GET` | `public` | `signature_vcard` |
| `/brand-kit/<string:slug>/tokens.css` | `http` | `GET` | `public` | `design_tokens_css` |
| `/brand-kit/<string:slug>/tokens.json` | `http` | `GET` | `public` | `design_tokens_json` |
| `/brand-kit/<string:slug>/brand-book` | `http` | `GET` | `public` | `brand_book_view` |
| `/brand-kit/letterhead/<int:lh_id>/download` | `http` | `GET` | `public` | `letterhead_download` |
| `/brand-kit/card/<int:card_id>/media/<string:side>` | `http` | `GET` | `public` | `card_custom_media` |
| `/brand-kit/banner/<int:banner_id>/media` | `http` | `GET` | `public` | `banner_custom_media` |
| `/brand-kit/letterhead/<int:lh_id>/file` | `http` | `GET` | `public` | `letterhead_custom_file` |
| `/brand-kit/qr.svg` | `http` | `GET` | `public` | `qr_svg` |

## Security & RBAC Matrix


| Rule ID | Model | Group | Op | Domain |
| :--- | :--- | :--- | :--- | :--- |
| `access_brand_kit_user` | `brand.kit` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_category_user` | `brand.kit.category` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_asset_user` | `brand.kit.asset` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_color_user` | `brand.kit.color` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_font_user` | `brand.kit.font` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_copy_user` | `brand.kit.copy` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_signature_user` | `brand.kit.signature` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_banner_preset_user` | `brand.kit.banner.preset` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_card_template_user` | `brand.kit.card.template` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_letterhead_user` | `brand.kit.letterhead` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_guideline_rule_user` | `brand.kit.guideline.rule` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_download_log_user` | `brand.kit.download.log` | `base.group_user` | `r` | `-` |
| `access_brand_kit_download_log_admin` | `brand.kit.download.log` | `base.group_system` | `crud` | `-` |
| `access_brand_kit_request_user` | `brand.kit.request` | `base.group_user` | `crud` | `-` |
| `access_brand_kit_info_wizard_user` | `brand.kit.info.wizard` | `base.group_user` | `crud` | `-` |
| `access_coqui_hub_brand_kit_media_hub` | `coqui.hub.brand.kit.media.hub` | `base.group_user` | `crud` | `-` |
| `brand_kit_comp_rule` | `brand.kit` | `(global / record rule)` | `crud` | `['\|', ('company_id', '=', False), ('company_id', 'in', company_ids)]` |
| `brand_kit_asset_comp_rule` | `brand.kit.asset` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_color_comp_rule` | `brand.kit.color` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_font_comp_rule` | `brand.kit.font` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_copy_comp_rule` | `brand.kit.copy` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_signature_comp_rule` | `brand.kit.signature` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_banner_preset_comp_rule` | `brand.kit.banner.preset` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_card_template_comp_rule` | `brand.kit.card.template` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_letterhead_comp_rule` | `brand.kit.letterhead` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_guideline_rule_comp_rule` | `brand.kit.guideline.rule` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_download_log_comp_rule` | `brand.kit.download.log` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |
| `brand_kit_request_comp_rule` | `brand.kit.request` | `(global / record rule)` | `crud` | `['\|', ('kit_id.company_id', '=', False), ('kit_id.company_id', 'in', company_ids` |

## Frontend JS / OWL Components

- **JS Asset:** `static/src/js/brand_kit.js`
- **JS Asset:** `static/src/js/brand_kit_studio.js`
- **JS Asset:** `static/src/js/coqui_update_badge.js`

## Troubleshooting & Support

- **Menus missing after install?** Refresh your browser cache and check group membership under *Settings > Users*.
- **Assets look stale?** Upgrade the module (`-u odoo_brand_kit_media_hub_coquicloud`) and regenerate asset bundles.
- **Editions & Licensing?** Pricing varies dynamically by license edition on Odoo Apps Store
- **Vendor:** Coqui Cloud Dev Co. • `support@coqui.cloud` • https://coqui.cloud/slides • Odoo Apps Store
