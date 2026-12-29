Brand Kit & Media Hub
=====================

Open-source Brand Kit, Marketing Media Library, Color Swatches, Fonts, Email Signatures & Toggleable Web Portal

:Technical Name: ``odoo_brand_kit_media_hub_coquicloud``
:Version: ``17.0.2.0.1``
:License: ``LGPL-3``
:Price: Free ($0 USD)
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
3. **Create Records & Run Core Actions** (``Brand Kit > Brand Kits``): Navigate to Brand Kit > Brand Kits, create your first operational record, and execute key buttons (Rotate Share Token, Open Live Portal, JSON Manifest) to verify state transitions.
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

Support
-------

For installation help, custom backports, or commercial inquiries contact
Coqui Cloud Dev Co. at ``support@coqui.cloud`` or visit Odoo Apps Store
