Brand Kit & Media Hub
=====================

Open-source Brand Kit, Social Banner Studio, 300-DPI Business Cards, Letterheads, Design Tokens, Printable Brand Book & Email Signatures

:Technical Name: ``odoo_brand_kit_media_hub_coquicloud``
:Version: ``18.0.3.2.0``
:License: ``LGPL-3``
:Edition: Free & Open Source (pricing varies by license edition on Odoo Apps Store)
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

1. **Install & Verify Dependencies** (``Apps > Update Apps List``): Place the addon in your Odoo addons path, refresh Apps, and install Brand Kit & Media Hub. Confirm role groups and menu access appear cleanly.
2. **Configure Settings & Defaults** (``Brand Kit > Configuration > Settings``): Open Brand Kit > Configuration > Settings and configure Enable Public Web Display (/brand-kit), Default Brand Kit, Require Login Globally. Save changes so every new record inherits your organization rules automatically.
3. **Create Records & Run Core Actions** (``Brand Kit > Brand Kits``): Navigate to Brand Kit > Brand Kits, create your first operational record, and execute key buttons (Rotate Share Token, Open Public Portal, JSON Manifest) to verify state transitions.
4. **Go Live, Automate & Monitor** (``/brand-kit``): Publish and test the live route (/brand-kit) from an incognito browser to confirm end-to-end access.

Menus
-----

* ``Brand Kit``
* ``Brand Kit > Brand Kits``
* ``Brand Kit > Media Library``
* ``Brand Kit > Identity & Copy``
* ``Brand Kit > Identity & Copy > Color Swatches``
* ``Brand Kit > Identity & Copy > Typography``
* ``Brand Kit > Identity & Copy > Approved Copy``
* ``Brand Kit > Email Signatures``
* ``Brand Kit > Social Banners``
* ``Brand Kit > Business Cards``
* ``Brand Kit > Letterheads & Docs``
* ``Brand Kit > Brand Guidelines``
* ``Brand Kit > Asset Requests``
* ``Brand Kit > Analytics``
* ``Brand Kit > Categories``
* ``Brand Kit > Configuration``
* ``Brand Kit > Configuration > Settings``
* ``Brand Kit > Configuration > About``
* ``Brand Kit > Configuration > Support``
* ``Brand Kit > Configuration > What's Next?``

Settings & Configuration
------------------------

* **Enable Public Web Display (/brand-kit)** (``brand_kit_public_enabled``): Master switch. When OFF, /brand-kit returns 404 for public visitors while remaining accessible in Odoo backend.
* **Default Brand Kit** (``brand_kit_default_kit_id``): Kit served when visitors open /brand-kit without specifying a slug.
* **Require Login Globally** (``brand_kit_require_login``): Forces visitors to sign in before viewing any Brand Kit page, overriding per-kit Public mode.
* **Enable 1-Click Press Kit ZIP** (``brand_kit_allow_zip_bundle``): Configurable in Odoo Settings.
* **Enable JSON Manifest API** (``brand_kit_allow_json_api``): Configurable in Odoo Settings.
* **Track Privacy-Safe Downloads & Copies** (``brand_kit_enable_analytics``): Configurable in Odoo Settings.
* **Show "Request Format" Form** (``brand_kit_allow_asset_requests``): Configurable in Odoo Settings.
* **Create CRM Lead on Asset Request** (``brand_kit_create_crm_lead``): When CRM is installed, automatically logs new asset requests as CRM opportunities.
* **Default Portal Theme** (``brand_kit_default_theme``): Configurable in Odoo Settings.
* **Max Single Attachment in ZIP (MB)** (``brand_kit_zip_max_mb``): Attachments larger than this threshold are linked inside BRAND_GUIDELINES.md instead of loaded into RAM.
* **Support Helpdesk URL** (``brand_kit_support_url``): Configurable in Odoo Settings.
* **Technical Blog URL** (``brand_kit_blog_url``): Configurable in Odoo Settings.
* **Show Attribution Footer Badge** (``brand_kit_show_attribution``): Configurable in Odoo Settings.

HTTP & API Routes
-----------------

* ``/brand-kit, /brand-kit/<string:slug>`` (http, auth=public)
* ``/brand-kit/asset/<int:asset_id>/media`` (http, auth=public)
* ``/brand-kit/asset/<int:asset_id>/download`` (http, auth=public)
* ``/brand-kit/<string:slug>/manifest.json`` (http, auth=public)
* ``/brand-kit/<string:slug>/press-kit.zip`` (http, auth=public)
* ``/brand-kit/api/track`` (http, auth=public)
* ``/brand-kit/api/request`` (http, auth=public)
* ``/brand-kit/signature/<int:sig_id>/view`` (http, auth=public)
* ``/brand-kit/signature/<int:sig_id>/vcard.vcf`` (http, auth=public)
* ``/brand-kit/<string:slug>/tokens.css`` (http, auth=public)
* ``/brand-kit/<string:slug>/tokens.json`` (http, auth=public)
* ``/brand-kit/<string:slug>/brand-book`` (http, auth=public)
* ``/brand-kit/letterhead/<int:lh_id>/download`` (http, auth=public)
* ``/brand-kit/card/<int:card_id>/media/<string:side>`` (http, auth=public)
* ``/brand-kit/banner/<int:banner_id>/media`` (http, auth=public)
* ``/brand-kit/letterhead/<int:lh_id>/file`` (http, auth=public)
* ``/brand-kit/qr.svg`` (http, auth=public)

Button-by-Button Control Guide
------------------------------

* **Open Live Portal** (``OBJECT`` on ``brand.kit``): Runs 'open public portal' (opens the corresponding view, wizard, or external URL).
* **Seed Standard Studio Presets** (``OBJECT`` on ``brand.kit``): Idempotently seed 10 banner presets, 2 business cards, 2 letterheads, and 6 guideline rules.
* **Sync Brand to Odoo Company** (``OBJECT`` on ``brand.kit``): Runs 'sync to company' (logs an audit note in chatter, saves updated record values).
* **Download Press Kit ZIP** (``OBJECT`` on ``brand.kit``): Runs 'open zip bundle' (opens the corresponding view, wizard, or external URL).
* **JSON Manifest** (``OBJECT`` on ``brand.kit``): Runs 'open json manifest' (opens the corresponding view, wizard, or external URL).
* **Rotate Share Token** (``OBJECT`` on ``brand.kit``): Runs 'regenerate token' (logs an audit note in chatter).
* **Open Public Portal** (``OBJECT`` on ``brand.kit``): Runs 'open public portal' (opens the corresponding view, wizard, or external URL).
* **Preview Media** (``OBJECT`` on ``brand.kit.asset``): Runs 'open media' (opens the corresponding view, wizard, or external URL).
* **Apply to My Odoo Signature** (``OBJECT`` on ``brand.kit.signature``): Runs 'apply to my odoo signature' (opens the corresponding view, wizard, or external URL, saves updated record values).
* **Open Standalone Link** (``OBJECT`` on ``brand.kit.signature``): Runs 'open standalone view' (opens the corresponding view, wizard, or external URL).
* **Apply to Company Reports** (``OBJECT`` on ``brand.kit.letterhead``): Runs 'apply to company reports' (logs an audit note in chatter, saves updated record values).
* **Start Work** (``OBJECT`` on ``brand.kit.request``): Runs 'mark in progress' (updates status to In Progress).
* **Mark Delivered** (``OBJECT`` on ``brand.kit.request``): Runs 'mark done' (updates status to Done).
* **Technical Notes & Architecture Blog** (``OBJECT`` on ``brand.kit.info.wizard``): Runs 'open blog' (opens the corresponding view, wizard, or external URL).
* **Open Support Ticket** (``OBJECT`` on ``brand.kit.info.wizard``): Runs 'open support ticket' (opens the corresponding view, wizard, or external URL).
* **Suggest an Improvement** (``OBJECT`` on ``brand.kit.info.wizard``): Runs 'open support ticket' (opens the corresponding view, wizard, or external URL).
* **Close** (``SPECIAL`` on ``brand.kit.info.wizard``): Closes the dialog (cancel).

Configuration Suite
-------------------

Standard 4-submenu Configuration layout: **Settings**, **About**, **Support**, and **What's Next?**.

Security & Troubleshooting
--------------------------

* Explicit role-based access rules in ``security/ir.access.csv`` (backported to ``ir.model.access.csv`` on Odoo 17-19).
* If menus or assets appear stale, refresh browser cache and run ``-u odoo_brand_kit_media_hub_coquicloud``.

Support
-------

For installation help, custom backports, or commercial inquiries contact
Coqui Cloud Dev Co. at ``support@coqui.cloud`` or visit Odoo Apps Store
