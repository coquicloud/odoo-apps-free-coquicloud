Brand Kit & Media Hub
=====================

Open-source Brand Kit, Social Banner Studio, 300-DPI Business Cards, Letterheads, Design Tokens, Printable Brand Book & Email Signatures

:Technical Name: ``odoo_brand_kit_media_hub_coquicloud``
:Version: ``20.0.3.4.1``
:License: ``LGPL-3``
:Edition: Free & Open Source (pricing varies dynamically on Odoo Apps Store)
:Vendor: Coqui Cloud Dev Co.
:Support: support@coqui.cloud
:Supported Versions: Odoo 17.0, 18.0, 19.0, 20.0 (Community & Enterprise)

Real-World Use Cases
--------------------

* **In-House Marketing Teams**: Centralize approved logos, hex palettes, fonts, and campaign assets so every team stays visually consistent.
* **Creative & Web Agencies**: Organize client brand kits, downloadable zip packs, and usage rules in one searchable Odoo portal.
* **Franchises & Multi-Brand Groups**: Distribute compliant templates, social graphics, and press kits across locations with zero scattered drives.
* **Sales & Proposal Teams**: Grab up-to-date vector logos, product shots, and official boilerplate copy straight from Odoo.

4-Step Quick-Start Guide
------------------------

1. **Install & Verify Dependencies** (``Apps > Update Apps List``): Place 'odoo_brand_kit_media_hub_coquicloud' in your addons path, click Update Apps List, and install Brand Kit & Media Hub. Confirm menus and security roles appear cleanly.
2. **Configure Domain Settings** (``Brand Kit > Configuration > Settings``): Open Brand Kit > Configuration > Settings and configure Enable Public Web Display (/brand-kit), Default Brand Kit, Require Login Globally. Save changes so new records inherit your organization defaults automatically.
3. **Operate Records & Actions** (``Brand Kit > Brand Kits``): Navigate to Brand Kit > Brand Kits, create your first record, and test core buttons (Open Live Portal, Seed Standard Studio Presets, Sync Brand to Odoo Company) to verify real workflow transitions.
4. **Verify Live Output & Roles** (``/brand-kit``): Open /brand-kit in an incognito browser to confirm live rendering, security permissions, and mobile responsiveness.

Menus
-----

* ``Brand Kit > Brand Kits`` -> ``action_brand_kit``
* ``Brand Kit > Configuration > Settings`` -> ``action_brand_kit_settings``
* ``Brand Kit > Identity & Copy > Color Swatches`` -> ``action_brand_kit_color``
* ``Brand Kit > Configuration > About`` -> ``action_brand_kit_info_about``
* ``Brand Kit > Identity & Copy > Typography`` -> ``action_brand_kit_font``
* ``Brand Kit > Media Library`` -> ``action_brand_kit_asset``
* ``Brand Kit > Configuration > Support`` -> ``action_brand_kit_info_support``
* ``Brand Kit > Identity & Copy``
* ``Brand Kit > Identity & Copy > Approved Copy`` -> ``action_brand_kit_copy``
* ``Brand Kit > Configuration > What's Next?`` -> ``action_brand_kit_info_next``
* ``Brand Kit > Email Signatures`` -> ``action_brand_kit_signature``
* ``Brand Kit > Social Banners`` -> ``action_brand_kit_banner_preset``
* ``Brand Kit > Business Cards`` -> ``action_brand_kit_card_template``
* ``Brand Kit > Letterheads & Docs`` -> ``action_brand_kit_letterhead``
* ``Brand Kit > Brand Guidelines`` -> ``action_brand_kit_guideline_rule``
* ``Brand Kit > Asset Requests`` -> ``action_brand_kit_request``
* ``Brand Kit``
* ``Brand Kit > Analytics`` -> ``action_brand_kit_log``
* ``Brand Kit > Categories`` -> ``action_brand_kit_category``
* ``Brand Kit > Configuration``
* ``Brand Kit > Configuration > Course & Training`` -> ``action_chub_brand_kit_media_hub_training``

Domain Settings & Configuration
-------------------------------

* **Enable Public Web Display (/brand-kit)** (``brand_kit_public_enabled``, ``Boolean``): Master switch. When OFF, /brand-kit returns 404 for public visitors while remaining accessible in Odoo backend.
* **Default Brand Kit** (``brand_kit_default_kit_id``, ``Many2one``): Kit served when visitors open /brand-kit without specifying a slug.
* **Require Login Globally** (``brand_kit_require_login``, ``Boolean``): Forces visitors to sign in before viewing any Brand Kit page, overriding per-kit Public mode.
* **Enable 1-Click Press Kit ZIP** (``brand_kit_allow_zip_bundle``, ``Boolean``): Configurable in Settings.
* **Enable JSON Manifest API** (``brand_kit_allow_json_api``, ``Boolean``): Configurable in Settings.
* **Track Privacy-Safe Downloads & Copies** (``brand_kit_enable_analytics``, ``Boolean``): Configurable in Settings.
* **Show "Request Format" Form** (``brand_kit_allow_asset_requests``, ``Boolean``): Configurable in Settings.
* **Create CRM Lead on Asset Request** (``brand_kit_create_crm_lead``, ``Boolean``): When CRM is installed, automatically logs new asset requests as CRM opportunities.
* **Default Portal Theme** (``brand_kit_default_theme``, ``Selection``) [options: executive_light=Day (Executive Light), dark_emerald=Night (Dark Emerald), midnight_slate=Night (Midnight Slate)]: Configurable in Settings.
* **Max Single Attachment in ZIP (MB)** (``brand_kit_zip_max_mb``, ``Integer``): Attachments larger than this threshold are linked inside BRAND_GUIDELINES.md instead of loaded into RAM.
* **Support Helpdesk URL** (``brand_kit_support_url``, ``Char``): Configurable in Settings.
* **Technical Blog URL** (``brand_kit_blog_url``, ``Char``): Configurable in Settings.
* **Show Attribution Footer Badge** (``brand_kit_show_attribution``, ``Boolean``): Configurable in Settings.

Direct Config Parameters
------------------------

* ``web.base.url`` (read, ui=no)

Models, Fields & Selection Variations
-------------------------------------

Model: brand.kit
~~~~~~~~~~~~~~~~

* ``name`` (Name, ``Char``): 
* ``slug`` (Slug, ``Char``): 
* ``sequence`` (Sequence, ``Integer``): 
* ``company_id`` (Company Id, ``Many2one`` -> res.company): 
* ``tagline`` (Tagline, ``Char``): 
* ``description`` (Description, ``Text``): 
* ``active`` (Active, ``Boolean``): 
* ``is_default`` (Is Default, ``Boolean``): Served at /brand-kit when no slug is specified.
* ``website_published`` (Published on Web, ``Boolean``): 
* ``access_mode`` (Access Mode, ``Selection``) | options: public=Public — Open to Anyone, token=Share Token — Private Link Only, portal=Portal Login — Registered Users & Staff, internal=Internal Only — Back-Office Staff: 
* ``share_token`` (Share Token, ``Char``): 
* ``share_token_expiry`` (Share Token Expiry, ``Date``): Optional expiry date for token-protected links.
* ``theme`` (Theme, ``Selection``) | options: executive_light=Day (Executive Light), dark_emerald=Night (Dark Emerald), midnight_slate=Night (Midnight Slate), custom=Custom Accent: 
* ``accent_color`` (Accent Color, ``Char``): 
* ``allow_zip_bundle`` (Allow Press Kit ZIP Download, ``Boolean``): 
* ``allow_json_api`` (Expose JSON Manifest API, ``Boolean``): 
* ``allow_asset_requests`` (Allow Custom Format Requests, ``Boolean``): 
* ``footer_attribution`` (Footer Attribution, ``Char``): Optional custom footer line. Leave blank to use company name.
* ``portal_eyebrow_label`` (Hero Eyebrow Label, ``Char``): 
* ``show_day_night_toggle`` (Show Day / Night Switcher, ``Boolean``): 
* ``show_search_bar`` (Show Live Search Bar, ``Boolean``): 
* ``show_identity_tab`` (Show Identity & Guidelines Tab, ``Boolean``): 
* ``identity_tab_label`` (Identity Tab Label, ``Char``): 
* ``identity_heading`` (Identity Heading, ``Char``): 
* ``identity_subtitle`` (Identity Subtitle, ``Char``): 
* ``show_signature_tab`` (Show Email Signature Studio Tab, ``Boolean``): 
* ``signature_tab_label`` (Signature Tab Label, ``Char``): 
* ``signature_heading`` (Signature Heading, ``Char``): 
* ``signature_subtitle`` (Signature Subtitle, ``Char``): 
* ``sig_show_compat_note`` (Show Email Client Compatibility Note, ``Boolean``): 
* ``sig_compat_note`` (Compatibility Note Text, ``Text``): 
* ``sig_allow_custom_edit`` (Allow Visitors to Edit Signature Fields, ``Boolean``): 
* ``sig_allow_rich_copy`` (Show Copy Visual (Rich Text) Button, ``Boolean``): 
* ``sig_allow_html_copy`` (Show Copy HTML Code Button, ``Boolean``): 
* ``sig_allow_html_download`` (Show Download.html Button, ``Boolean``): 
* ``sig_allow_embed_code`` (Show Copy Embed Code Button, ``Boolean``): 
* ``sig_allow_standalone_link`` (Show Copy Standalone Link Button, ``Boolean``): 
* ``sig_allow_vcard`` (Show Save Contact (.vcf) Button, ``Boolean``): 
* ``sig_show_raw_assets`` (Show Raw Identity Assets Bar, ``Boolean``): 
* ``zip_button_label`` (Zip Button Label, ``Char``): 
* ``json_button_label`` (Json Button Label, ``Char``): 
* ``request_button_label`` (Request Button Label, ``Char``): 
* ``request_modal_title`` (Request Modal Title, ``Char``): 
* ``request_modal_subtitle`` (Request Modal Subtitle, ``Char``): 
* ``show_banners_tab`` (Show Social & Web Banners Tab, ``Boolean``): 
* ``banners_tab_label`` (Banners Tab Label, ``Char``): 
* ``banners_heading`` (Banners Heading, ``Char``): 
* ``banners_subtitle`` (Banners Subtitle, ``Char``): 
* ``show_cards_tab`` (Show Business Cards Tab, ``Boolean``): 
* ``cards_tab_label`` (Cards Tab Label, ``Char``): 
* ``cards_heading`` (Cards Heading, ``Char``): 
* ``cards_subtitle`` (Cards Subtitle, ``Char``): 
* ``show_letterheads_tab`` (Show Letterheads & Docs Tab, ``Boolean``): 
* ``letterheads_tab_label`` (Letterheads Tab Label, ``Char``): 
* ``letterheads_heading`` (Letterheads Heading, ``Char``): 
* ``letterheads_subtitle`` (Letterheads Subtitle, ``Char``): 
* ``allow_design_tokens`` (Expose Design Tokens & Brand Book, ``Boolean``): 
* ``search_placeholder`` (Search Placeholder, ``Char``): 
* ``brand_book_button_label`` (Brand Book Button Label, ``Char``): 
* ``tokens_css_button_label`` (Tokens Css Button Label, ``Char``): 
* ``day_mode_label`` (Day Mode Label, ``Char``): 
* ``night_mode_label`` (Night Mode Label, ``Char``): 
* ``download_button_label`` (Download Button Label, ``Char``): 
* ``copy_url_button_label`` (Copy Url Button Label, ``Char``): 
* ``toggle_bg_button_label`` (Toggle Bg Button Label, ``Char``): 
* ``footer_badge_text`` (Footer Badge Text, ``Char``): 
* ``access_denied_title`` (Access Denied Title, ``Char``): 
* ``access_denied_message`` (Access Denied Message, ``Text``): 
* ``palette_section_heading`` (Palette Section Heading, ``Char``): 
* ``wcag_section_heading`` (Wcag Section Heading, ``Char``): 
* ``tokens_section_heading`` (Tokens Section Heading, ``Char``): 
* ``rules_section_heading`` (Rules Section Heading, ``Char``): 
* ``fonts_section_heading`` (Fonts Section Heading, ``Char``): 
* ``copy_section_heading`` (Copy Section Heading, ``Char``): 
* ``sig_preview_eyebrow`` (Sig Preview Eyebrow, ``Char``): 
* ``sig_preview_hint`` (Sig Preview Hint, ``Char``): 
* ``ui_labels_json`` (Advanced UI Label Overrides (JSON), ``Text``): Optional JSON dictionary overriding any micro-label key (buttons, placeholders, modal copy, stat pills, or Brand Book headings). Example: {"submit_request": "Send Message", "stat_assets": "Files"}.
* ``asset_ids`` (Media Assets, ``One2many`` -> brand.kit.asset): 
* ``color_ids`` (Color Swatches, ``One2many`` -> brand.kit.color): 
* ``font_ids`` (Typography Rules, ``One2many`` -> brand.kit.font): 
* ``copy_ids`` (Approved Copy Blocks, ``One2many`` -> brand.kit.copy): 
* ``signature_ids`` (Email Signatures, ``One2many`` -> brand.kit.signature): 
* ``banner_preset_ids`` (Banner Presets, ``One2many`` -> brand.kit.banner.preset): 
* ``card_template_ids`` (Business Card Templates, ``One2many`` -> brand.kit.card.template): 
* ``letterhead_ids`` (Letterheads & Docs, ``One2many`` -> brand.kit.letterhead): 
* ``guideline_rule_ids`` (Brand Guideline Rules, ``One2many`` -> brand.kit.guideline.rule): 
* ``request_ids`` (Asset Requests, ``One2many`` -> brand.kit.request): 
* ``log_ids`` (Usage Logs, ``One2many`` -> brand.kit.download.log): 
* ``asset_count`` (Asset Count, ``Integer``): 
* ``published_asset_count`` (Published Asset Count, ``Integer``): 
* ``total_downloads`` (Total Downloads, ``Integer``): 
* ``total_copies`` (Total Copies, ``Integer``): 
* ``public_url`` (Public Url, ``Char``): 
* ``manifest_url`` (Manifest Url, ``Char``): 
* ``zip_url`` (Zip Url, ``Char``): 

Model: brand.kit.asset
~~~~~~~~~~~~~~~~~~~~~~

* ``name`` (Name, ``Char``): 
* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``category_id`` (Category Id, ``Many2one`` -> brand.kit.category): 
* ``code_badge`` (Code Badge, ``Char``): Short badge label displayed over media card, e.g. V0 • ORIGINAL or I1 • DARK.
* ``badge_style`` (Badge Style, ``Selection``) | options: emerald=Emerald, amber=Amber, sky=Sky Blue, slate=Slate: 
* ``description`` (Description, ``Text``): 
* ``sequence`` (Sequence, ``Integer``): 
* ``featured`` (Featured, ``Boolean``): 
* ``state`` (State, ``Selection``) | options: draft=Draft, approved=Approved, archived=Archived: 
* ``website_published`` (Show on Portal, ``Boolean``): 
* ``media_type`` (Media Type, ``Selection``) | options: video=Video (MP4 / WebM), audio=Audio (MP3 / WAV), image=Image (PNG / JPG), gif=Animated GIF, webp=Animated WebP, svg=Vector SVG, badge_alpha=Transparent Badge / Logo, document=Document / PDF, archive=Archive / ZIP: 
* ``theme_hint`` (Theme Hint, ``Selection``) | options: dark=Dark Backdrop, light=Light Backdrop, transparent=Transparent Checkerboard: 
* ``storage_mode`` (Storage Mode, ``Selection``) | options: attachment=Upload in Odoo (Attachment), external_url=External CDN / Static URL: 
* ``attachment_id`` (Primary Attachment, ``Many2one`` -> ir.attachment): 
* ``file_data`` (Upload File, ``Binary``): 
* ``file_name`` (File Name, ``Char``): 
* ``external_url`` (External Media URL, ``Char``): HTTPS or relative URL hosted on your CDN or static host.
* ``cache_version`` (Cache Version Tag, ``Char``): Optional query tag like 20261227b appended as ?v=...
* ``secondary_label`` (Secondary Format Label, ``Char``): Example: Download WAV or Download SVG.
* ``secondary_url`` (Secondary External URL, ``Char``): 
* ``secondary_attachment_id`` (Secondary Attachment, ``Many2one`` -> ir.attachment): 
* ``secondary_file_data`` (Upload Secondary File, ``Binary``): 
* ``secondary_file_name`` (Secondary File Name, ``Char``): 
* ``chips_csv`` (Metadata Pills (comma-separated), ``Char``): Example: 1080p • 6.5s, Clean Audio, Primary Default
* ``resolution_label`` (Resolution / Size Label, ``Char``): 
* ``duration_label`` (Duration Label, ``Char``): 
* ``license_note`` (Usage / License Note, ``Char``): 
* ``download_count`` (Download Count, ``Integer``): 
* ``copy_count`` (Copy Count, ``Integer``): 
* ``last_accessed_at`` (Last Accessed At, ``Datetime``): 
* ``resolved_url`` (Live Media URL, ``Char``): 
* ``resolved_download_url`` (Download URL, ``Char``): 
* ``resolved_secondary_url`` (Secondary Download URL, ``Char``): 
* ``chips_list`` (Chips List, ``Json``): 

Model: brand.kit.banner.preset
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``sequence`` (Sequence, ``Integer``): 
* ``name`` (Name, ``Char``): 
* ``platform`` (Platform, ``Selection``) | options: facebook_cover=Facebook Page Cover, linkedin_company=LinkedIn Company Banner, linkedin_personal=LinkedIn Personal Cover, x_header=X / Twitter Header, youtube_banner=YouTube Channel Banner, instagram_square=Instagram / LinkedIn Square, story_vertical=Story / Reel Vertical, og_share=Open Graph Social Share, email_header=Email Newsletter Header, zoom_bg=Zoom / Teams Background, custom=Custom Dimensions: 
* ``width_px`` (Width (px), ``Integer``): 
* ``height_px`` (Height (px), ``Integer``): 
* ``safe_w_px`` (Safe Zone Width (px), ``Integer``): 
* ``safe_h_px`` (Safe Zone Height (px), ``Integer``): 
* ``safe_zone_note`` (Safe Zone Guide Note, ``Char``): 
* ``layout_style`` (Layout Style, ``Selection``) | options: split_hero=Split Hero, centered_badge=Centered Badge, left_editorial=Left Editorial, diagonal_tech=Diagonal Tech, minimal_bar=Minimal Bar: 
* ``bg_style`` (Bg Style, ``Selection``) | options: architectural_glass=Architectural Glass, gradient=Gradient, mesh_glow=Mesh Glow, geometric_grid=Geometric Grid, solid_dark=Solid Dark, solid_light=Solid Light: 
* ``primary_color`` (Primary HEX, ``Char``): 
* ``secondary_color`` (Secondary HEX, ``Char``): 
* ``text_color`` (Text HEX, ``Char``): 
* ``logo_asset_id`` (Default Logo Asset, ``Many2one`` -> brand.kit.asset): 
* ``default_headline`` (Default Headline, ``Char``): 
* ``default_subheadline`` (Default Subheadline, ``Char``): 
* ``default_cta`` (Default Cta, ``Char``): 
* ``default_url_label`` (Default Url Label, ``Char``): 
* ``show_safe_zone_default`` (Show Safe Zone by Default, ``Boolean``): 
* ``design_mode`` (Design Mode, ``Selection``) | options: builder=Interactive Canvas Builder, custom_upload=Custom Uploaded Artwork: 
* ``custom_banner_image`` (Custom Banner Artwork (PNG/JPG/WebP/SVG), ``Binary``): 
* ``custom_banner_filename`` (Banner Filename, ``Char``): 
* ``website_published`` (Show on Portal, ``Boolean``): 

Model: brand.kit.card.template
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``sequence`` (Sequence, ``Integer``): 
* ``name`` (Name, ``Char``): 
* ``card_format`` (Card Format, ``Selection``) | options: us_standard=US Standard 3.5"×2", eu_iso=EU / ISO 85×55mm, square=Square 2.5"×2.5": 
* ``layout_style`` (Layout Style, ``Selection``) | options: executive_split=Executive Split, minimal_modern=Minimal Modern, bold_accent=Bold Accent, clean_band=Clean Band: 
* ``front_theme`` (Front Theme, ``Selection``) | options: light=Light, dark=Dark, brand=Brand Color: 
* ``back_theme`` (Back Theme, ``Selection``) | options: brand=Brand Color, dark=Dark, light=Light: 
* ``accent_color`` (Accent HEX, ``Char``): 
* ``logo_asset_id`` (Default Logo Asset, ``Many2one`` -> brand.kit.asset): 
* ``default_person_name`` (Default Full Name, ``Char``): 
* ``default_job_title`` (Default Job Title, ``Char``): 
* ``default_company_name`` (Default Company Name, ``Char``): 
* ``default_email`` (Default Email, ``Char``): 
* ``default_phone`` (Default Phone, ``Char``): 
* ``default_website`` (Default Website, ``Char``): 
* ``default_address`` (Default Address, ``Text``): 
* ``back_tagline`` (Back Side Tagline, ``Char``): 
* ``show_qr`` (Show QR Code, ``Boolean``): 
* ``qr_target_mode`` (Qr Target Mode, ``Selection``) | options: vcard=Digital vCard, website=Company Website, brand_kit=Brand Kit Portal: 
* ``show_bleed_marks`` (Show Bleed & Crop Marks, ``Boolean``): 
* ``design_mode`` (Design Mode, ``Selection``) | options: builder=Interactive Canvas Builder, custom_upload=Custom Uploaded Artwork: 
* ``custom_front_image`` (Custom Front Artwork (PNG/JPG/WebP), ``Binary``): 
* ``custom_front_filename`` (Front Filename, ``Char``): 
* ``custom_back_image`` (Custom Back Artwork (PNG/JPG/WebP), ``Binary``): 
* ``custom_back_filename`` (Back Filename, ``Char``): 
* ``custom_print_pdf`` (Print-Ready PDF (Optional), ``Binary``): 
* ``custom_print_pdf_filename`` (Print PDF Filename, ``Char``): 
* ``custom_artwork_note`` (Print Specs / Notes, ``Char``): 
* ``website_published`` (Show on Portal, ``Boolean``): 

Model: brand.kit.category
~~~~~~~~~~~~~~~~~~~~~~~~~

* ``name`` (Name, ``Char``): 
* ``code`` (Code, ``Char``): Unique lowercase identifier used for tab hashes and API filtering.
* ``icon_emoji`` (Icon Emoji, ``Char``): 
* ``sequence`` (Sequence, ``Integer``): 
* ``description`` (Description, ``Char``): 
* ``show_in_tabs`` (Show as Portal Tab, ``Boolean``): 
* ``active`` (Active, ``Boolean``): 

Model: brand.kit.color
~~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``sequence`` (Sequence, ``Integer``): 
* ``name`` (Name, ``Char``): 
* ``role`` (Role, ``Selection``) | options: primary=Primary Brand, secondary=Secondary Brand, accent=Accent / Highlight, surface=Background / Surface, neutral=Neutral / Text, semantic=Status / Semantic: 
* ``hex_code`` (Hex Code, ``Char``): Format: #RRGGBB
* ``css_var`` (Css Var, ``Char``): Example: --brand-emerald
* ``pantone_code`` (Pantone / Spot Code, ``Char``): Example: PMS 3395 C
* ``usage_notes`` (Usage Notes, ``Char``): 
* ``rgb_value`` (Rgb Value, ``Char``): 
* ``hsl_value`` (Hsl Value, ``Char``): 
* ``cmyk_value`` (CMYK, ``Char``): 
* ``contrast_white`` (WCAG vs White, ``Float``): 
* ``contrast_black`` (WCAG vs Black, ``Float``): 

Model: brand.kit.copy
~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``sequence`` (Sequence, ``Integer``): 
* ``title`` (Title, ``Char``): 
* ``copy_type`` (Copy Type, ``Selection``) | options: legal_entity=Official Legal Entity, tagline=Tagline / Slogan, bio_short=Short Bio / Elevator Pitch, bio_long=Long Bio / About, boilerplate=Press Release Boilerplate, dos_donts=Brand Do's & Don'ts, social_links=Official Social Links: 
* ``content`` (Content, ``Text``): 
* ``website_published`` (Show on Portal, ``Boolean``): 

Model: brand.kit.download.log
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``asset_id`` (Asset Id, ``Many2one`` -> brand.kit.asset): 
* ``action_type`` (Action Type, ``Selection``) | options: page_view=Portal View, download=Asset Download, copy_url=Copy URL, copy_html=Copy Signature HTML, zip_bundle=Press Kit ZIP, json_api=JSON Manifest: 
* ``visitor_ip_hash`` (Visitor Ip Hash, ``Char``): Truncated SHA-256 hash — zero raw IP PII stored.
* ``referer_host`` (Referer Host, ``Char``): 

Model: brand.kit.font
~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``sequence`` (Sequence, ``Integer``): 
* ``name`` (Name, ``Char``): 
* ``role`` (Role, ``Selection``) | options: display=Display / Hero, heading=Headings, body=Body Copy, mono=Code / Monospace: 
* ``font_family_css`` (Font Family Css, ``Char``): 
* ``weights`` (Weights, ``Char``): 
* ``import_url`` (Stylesheet / Google Fonts URL, ``Char``): 
* ``specimen_text`` (Specimen Text, ``Char``): 
* ``usage_notes`` (Usage Notes, ``Char``): 
* ``safe_font_family_css`` (Safe Font Family Css, ``Char``): 

Model: brand.kit.guideline.rule
~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``sequence`` (Sequence, ``Integer``): 
* ``category`` (Category, ``Selection``) | options: logo=Logo Usage, color=Color Palette, typography=Typography, voice=Voice & Tone, imagery=Imagery & Media, social=Social & Channels: 
* ``rule_type`` (Rule Type, ``Selection``) | options: do=Do, dont=Don't: 
* ``title`` (Title, ``Char``): 
* ``description`` (Description, ``Text``): 
* ``example_text`` (Example Text, ``Char``): 
* ``website_published`` (Show on Portal, ``Boolean``): 

Model: brand.kit.info.wizard
~~~~~~~~~~~~~~~~~~~~~~~~~~~~

* ``tab`` (Tab, ``Selection``) | options: about=About, support=Support, next=What's Next?: 
* ``module_version`` (Module Version, ``Char``): 
* ``changelog_text`` (Changelog Text, ``Text``): 
* ``diagnostics_text`` (Diagnostics Text, ``Text``): 
* ``support_url`` (Support Url, ``Char``): 
* ``blog_url`` (Blog Url, ``Char``): 

Model: brand.kit.letterhead
~~~~~~~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``sequence`` (Sequence, ``Integer``): 
* ``name`` (Name, ``Char``): 
* ``paper_size`` (Paper Size, ``Selection``) | options: letter=US Letter 8.5×11 in, a4=A4 210×297 mm: 
* ``doc_type`` (Doc Type, ``Selection``) | options: letterhead=Official Letterhead, memo=Executive Memo, proposal_cover=Proposal Cover, press_release=Press Release: 
* ``layout_style`` (Layout Style, ``Selection``) | options: executive_band=Executive Header Band, architectural_rail=Architectural Left Rail, executive_split_header=Executive Split Header, classic_top_bar=Classic Top Bar, minimal_serif=Formal Boardroom Serif, corner_frame=Modern Geometric Corner, left_accent_stripe=Left Accent Stripe (Classic): 
* ``accent_color`` (Accent HEX, ``Char``): 
* ``logo_asset_id`` (Header Logo Asset, ``Many2one`` -> brand.kit.asset): 
* ``company_display_name`` (Company Display Name, ``Char``): 
* ``header_tagline`` (Header Tagline, ``Char``): 
* ``address_line`` (Address Line, ``Char``): 
* ``phone`` (Phone, ``Char``): 
* ``email`` (Email, ``Char``): 
* ``website_url`` (Website URL, ``Char``): 
* ``legal_footer`` (Legal / Footer Line, ``Char``): 
* ``default_recipient`` (Default Recipient, ``Char``): 
* ``default_subject`` (Default Subject / Title, ``Char``): 
* ``default_body`` (Default Body Text, ``Text``): 
* ``default_sender_name`` (Default Signer Name, ``Char``): 
* ``default_sender_title`` (Default Signer Title, ``Char``): 
* ``show_watermark`` (Show Faint Watermark, ``Boolean``): 
* ``design_mode`` (Design Mode, ``Selection``) | options: builder=Interactive Document Builder, custom_upload=Custom Uploaded File (PDF/DOCX/PNG): 
* ``custom_file`` (Custom Letterhead File (PDF/DOCX/PNG), ``Binary``): 
* ``custom_filename`` (Custom Filename, ``Char``): 
* ``website_published`` (Show on Portal, ``Boolean``): 

Model: brand.kit.request
~~~~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``requester_name`` (Requester Name, ``Char``): 
* ``requester_email`` (Requester Email, ``Char``): 
* ``requester_company`` (Requester Company, ``Char``): 
* ``asset_needed`` (Asset Needed, ``Char``): 
* ``notes`` (Notes, ``Text``): 
* ``state`` (State, ``Selection``) | options: new=New, in_progress=In Progress, done=Delivered: 
* ``crm_lead_id`` (Linked CRM Lead ID, ``Integer``): 
* ``requester_ip_hash`` (Requester Ip Hash, ``Char``): 

Model: brand.kit.signature
~~~~~~~~~~~~~~~~~~~~~~~~~~

* ``kit_id`` (Kit Id, ``Many2one`` -> brand.kit): 
* ``sequence`` (Sequence, ``Integer``): 
* ``name`` (Name, ``Char``): 
* ``layout_style`` (Layout Style, ``Selection``) | options: classic_split=Classic Split-Column (MSO Safe), modern_card=Modern Card, compact_bar=Compact Horizontal Bar, minimal_clean=Minimalist Text-First: 
* ``theme`` (Theme, ``Selection``) | options: light=Light Background, dark=Dark Background: 
* ``asset_id`` (Default Logo / Animated GIF Asset, ``Many2one`` -> brand.kit.asset): 
* ``avatar_asset_id`` (Profile Photo / Avatar Asset, ``Many2one`` -> brand.kit.asset): 
* ``avatar_url`` (External Profile Photo URL, ``Char``): 
* ``badge_asset_id`` (Trust / Certification Badge Asset, ``Many2one`` -> brand.kit.asset): 
* ``badge_url`` (External Badge Image URL, ``Char``): 
* ``badge_verify_url`` (Badge Verification URL, ``Char``): 
* ``badge_title`` (Badge Title / Tooltip, ``Char``): 
* ``default_person_name`` (Default Full Name, ``Char``): 
* ``default_job_title`` (Default Job Title, ``Char``): 
* ``default_company_name`` (Default Company Name, ``Char``): 
* ``default_email`` (Default Email, ``Char``): 
* ``default_phone`` (Default Phone, ``Char``): 
* ``default_website_url`` (Default Website URL, ``Char``): 
* ``accent_color`` (Accent Color, ``Char``): 
* ``links_csv`` (Header Quick Links (Label|URL,...), ``Char``): Example: Shop|https://example.com/shop, Support|https://example.com/helpdesk
* ``social_links_csv`` (Social Badges (Platform|URL|Hex,...), ``Char``): Example: LinkedIn|https://linkedin.com/...|0A66C2, GitHub|https://github.com/...|181717, YouTube|https://youtube.com/...|FF0000
* ``cta_links_csv`` (Action CTA Links (Label|URL|Hex,...), ``Char``): Example: Schedule Briefing|https://...|059669, Explore Shop|https://...|10b981
* ``vision_label`` (Vision Label, ``Char``): 
* ``vision_text`` (Mission / Tagline / Specializations, ``Text``): 
* ``legal_notice`` (Confidentiality / Legal Notice, ``Text``): 
* ``utm_campaign`` (UTM Campaign Slug, ``Char``): Example: coquicloud_sig
* ``enable_utm`` (Append UTM Tracking, ``Boolean``): 
* ``show_avatar`` (Show Profile Photo, ``Boolean``): 
* ``show_logo`` (Show Brand / Animated Logo, ``Boolean``): 
* ``show_badge`` (Show Trust Badge, ``Boolean``): 
* ``show_phone`` (Show Phone, ``Boolean``): 
* ``show_socials`` (Show Social Badges, ``Boolean``): 
* ``show_vcard`` (Show Save Contact (.vcf), ``Boolean``): 
* ``show_ctas`` (Show Action CTAs, ``Boolean``): 
* ``show_vision`` (Show Vision / Mission, ``Boolean``): 
* ``show_legal`` (Show Confidentiality Notice, ``Boolean``): 
* ``website_published`` (Show on Portal, ``Boolean``): 
* ``standalone_url`` (Standalone Link, ``Char``): 
* ``vcard_url`` (vCard URL, ``Char``): 
* ``preview_html`` (Preview Html, ``Html``): 

Button-by-Button Workflow Guide
-------------------------------

* **Open Live Portal** (``OBJECT`` on ``brand.kit`` / ``action_open_public_portal``): Opens URL /brand-kit/{...}{...}.
* **Seed Standard Studio Presets** (``OBJECT`` on ``brand.kit`` / ``action_seed_standard_presets``): Idempotently seed 10 banner presets, 2 business cards, 2 letterheads, and 6 guideline rules.
* **Sync Brand to Odoo Company** (``OBJECT`` on ``brand.kit`` / ``action_sync_to_company``): effects: write, message_post; Client action 'display_notification'.
* **Download Press Kit ZIP** (``OBJECT`` on ``brand.kit`` / ``action_open_zip_bundle``): Opens URL /brand-kit/{...}/press-kit.zip{...}.
* **JSON Manifest** (``OBJECT`` on ``brand.kit`` / ``action_open_json_manifest``): Opens URL /brand-kit/{...}/manifest.json{...}.
* **Rotate Share Token** (``OBJECT`` on ``brand.kit`` / ``action_regenerate_token``): effects: message_post; Client action 'display_notification'.
* **Open Public Portal** (``OBJECT`` on ``brand.kit`` / ``action_open_public_portal``): Opens URL /brand-kit/{...}{...}.
* **Preview Media** (``OBJECT`` on ``brand.kit.asset`` / ``action_open_media``): Opens URL (dynamic).
* **Apply to My Odoo Signature** (``OBJECT`` on ``brand.kit.signature`` / ``action_apply_to_my_odoo_signature``): effects: write; Client action 'display_notification'.
* **Open Standalone Link** (``OBJECT`` on ``brand.kit.signature`` / ``action_open_standalone_view``): Opens URL /brand-kit/signature/{...}/view.
* **Apply to Company Reports** (``OBJECT`` on ``brand.kit.letterhead`` / ``action_apply_to_company_reports``): effects: write, message_post; Client action 'display_notification'.
* **Start Work** (``OBJECT`` on ``brand.kit.request`` / ``action_mark_in_progress``): sets status to in_progress; effects: write.
* **Mark Delivered** (``OBJECT`` on ``brand.kit.request`` / ``action_mark_done``): sets status to done; effects: write.
* **Technical Notes & Architecture Blog** (``OBJECT`` on ``brand.kit.info.wizard`` / ``action_open_blog``): Opens URL (dynamic).
* **Open Support Ticket** (``OBJECT`` on ``brand.kit.info.wizard`` / ``action_open_support_ticket``): Opens URL (dynamic).
* **Suggest an Improvement** (``OBJECT`` on ``brand.kit.info.wizard`` / ``action_open_support_ticket``): Opens URL (dynamic).
* **Close** (``SPECIAL`` on ``brand.kit.info.wizard`` / ``-``): Dialog control (cancel).

HTTP & JSON-RPC Routes
----------------------

* ``/brand-kit, /brand-kit/<string:slug>`` (http, GET, auth=public)
* ``/brand-kit/asset/<int:asset_id>/media`` (http, GET, auth=public)
* ``/brand-kit/asset/<int:asset_id>/download`` (http, GET, auth=public)
* ``/brand-kit/<string:slug>/manifest.json`` (http, GET, auth=public)
* ``/brand-kit/<string:slug>/press-kit.zip`` (http, GET, auth=public)
* ``/brand-kit/api/track`` (http, POST, auth=public)
* ``/brand-kit/api/request`` (http, POST, auth=public)
* ``/brand-kit/signature/<int:sig_id>/view`` (http, GET, auth=public)
* ``/brand-kit/signature/<int:sig_id>/vcard.vcf`` (http, GET, auth=public)
* ``/brand-kit/<string:slug>/tokens.css`` (http, GET, auth=public)
* ``/brand-kit/<string:slug>/tokens.json`` (http, GET, auth=public)
* ``/brand-kit/<string:slug>/brand-book`` (http, GET, auth=public)
* ``/brand-kit/letterhead/<int:lh_id>/download`` (http, GET, auth=public)
* ``/brand-kit/card/<int:card_id>/media/<string:side>`` (http, GET, auth=public)
* ``/brand-kit/banner/<int:banner_id>/media`` (http, GET, auth=public)
* ``/brand-kit/letterhead/<int:lh_id>/file`` (http, GET, auth=public)
* ``/brand-kit/qr.svg`` (http, GET, auth=public)

Security & Access Control
-------------------------

* ``access_brand_kit_user``: model=``brand.kit``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_category_user``: model=``brand.kit.category``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_asset_user``: model=``brand.kit.asset``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_color_user``: model=``brand.kit.color``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_font_user``: model=``brand.kit.font``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_copy_user``: model=``brand.kit.copy``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_signature_user``: model=``brand.kit.signature``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_banner_preset_user``: model=``brand.kit.banner.preset``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_card_template_user``: model=``brand.kit.card.template``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_letterhead_user``: model=``brand.kit.letterhead``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_guideline_rule_user``: model=``brand.kit.guideline.rule``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_download_log_user``: model=``brand.kit.download.log``, group=``base.group_user``, op=``r``
* ``access_brand_kit_download_log_admin``: model=``brand.kit.download.log``, group=``base.group_system``, op=``crud``
* ``access_brand_kit_request_user``: model=``brand.kit.request``, group=``base.group_user``, op=``crud``
* ``access_brand_kit_info_wizard_user``: model=``brand.kit.info.wizard``, group=``base.group_user``, op=``crud``
* ``access_coqui_hub_brand_kit_media_hub``: model=``coqui.hub.brand.kit.media.hub``, group=``base.group_user``, op=``crud``
* ``brand_kit_comp_rule``: model=``brand.kit``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_asset_comp_rule``: model=``brand.kit.asset``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_color_comp_rule``: model=``brand.kit.color``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_font_comp_rule``: model=``brand.kit.font``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_copy_comp_rule``: model=``brand.kit.copy``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_signature_comp_rule``: model=``brand.kit.signature``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_banner_preset_comp_rule``: model=``brand.kit.banner.preset``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_card_template_comp_rule``: model=``brand.kit.card.template``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_letterhead_comp_rule``: model=``brand.kit.letterhead``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_guideline_rule_comp_rule``: model=``brand.kit.guideline.rule``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_download_log_comp_rule``: model=``brand.kit.download.log``, group=``(global / record rule)``, op=``crud``
* ``brand_kit_request_comp_rule``: model=``brand.kit.request``, group=``(global / record rule)``, op=``crud``

Support
-------

Contact Coqui Cloud Dev Co. at ``support@coqui.cloud`` or visit Odoo Apps Store
