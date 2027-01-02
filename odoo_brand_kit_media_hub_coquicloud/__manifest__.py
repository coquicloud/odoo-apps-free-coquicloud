# -*- coding: utf-8 -*-
{'name': 'Brand Kit & Media Hub',
 'version': '18.0.3.4.1',
 'category': 'Website/Website',
 'summary': 'Open-source Brand Kit, Social Banner Studio, 300-DPI Business Cards, Letterheads, '
            'Design Tokens, Printable Brand Book & Email Signatures',
 'description': 'Brand Kit & Media Hub v3.0 — Enterprise Brand Center & Collateral Studio\n'
                '========================================================================\n'
                'A 100% open-source (LGPL-3), zero-hardcode brand center for any organization\n'
                'on Odoo. Manage media assets, HEX/RGB/CMYK/Pantone swatches with WCAG 2.1\n'
                "contrast checking, typography rules, Do's & Don'ts guidelines, interactive\n"
                'Social & Web Banner studio (10 platforms + safe zones + PNG/SVG export),\n'
                '300-DPI Business Card studio (US/ISO/Square + local QR vCard + bleed marks),\n'
                'Official Letterheads & Docs (PDF, Word .doc, HTML), CSS/JSON Design Tokens,\n'
                'Printable Brand Guidelines Book, MSO-safe Email Signature Studio, 1-click\n'
                'Odoo Company brand sync, dynamic XML sitemap, and Day/Night theme toggle.',
 'author': 'Coqui Cloud Dev Co.',
 'maintainer': 'Coqui Cloud Dev Co.',
 'support': 'support@coqui.cloud',
 'license': 'LGPL-3',
 'live_test_url': 'https://coqui.cloud/brand-kit',
 'depends': ['website', 'mail'],
 'data': ['security/ir.model.access.csv',
          'security/ir_rule_backport.xml',
          'data/brand_kit_seed_data.xml',
          'data/coqui_update_cron.xml',
          'views/brand_kit_backend_views.xml',
          'views/res_config_settings_views.xml',
          'views/brand_kit_frontend_templates.xml',
          'views/coqui_module_hub_views.xml'],
 'assets': {'web.assets_frontend': ['odoo_brand_kit_media_hub_coquicloud/static/src/css/brand_kit.css',
                                    'odoo_brand_kit_media_hub_coquicloud/static/src/js/brand_kit.js',
                                    'odoo_brand_kit_media_hub_coquicloud/static/src/js/brand_kit_studio.js'],
            'web.assets_backend': ['odoo_brand_kit_media_hub_coquicloud/static/src/css/coqui_update_badge.css',
                                   'odoo_brand_kit_media_hub_coquicloud/static/src/js/coqui_update_badge.js']},
 'installable': True,
 'application': True,
 'post_init_hook': '_post_init_seed_starter_kit',
 'images': ['static/description/odoo_brand_kit_media_hub_coquicloud_screenshot.gif',
            'static/description/guide_features.jpg',
            'static/description/guide_howto.jpg',
            'static/description/video_preview.jpg']}
