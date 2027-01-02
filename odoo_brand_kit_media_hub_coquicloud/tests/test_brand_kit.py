# -*- coding: utf-8 -*-
import base64
import io
import json
import zipfile

from odoo.exceptions import ValidationError
from odoo.tests.common import HttpCase, tagged


@tagged('post_install', '-at_install')
class TestBrandKitMediaHub(HttpCase):

    def setUp(self):
        super().setUp()
        self.cat = self.env['brand.kit.category'].search([('code', '=', 'logos')], limit=1)
        if not self.cat:
            self.cat = self.env['brand.kit.category'].create({'name': 'Logos', 'code': 'logos'})
        self.kit = self.env['brand.kit'].create({
            'name': 'QA Test Brand',
            'slug': 'qa-test-brand',
            'tagline': 'Clean test brand kit',
            'is_default': True,
            'website_published': True,
            'access_mode': 'public',
        })
        self.asset = self.env['brand.kit.asset'].create({
            'name': 'QA Sample Badge',
            'kit_id': self.kit.id,
            'category_id': self.cat.id,
            'media_type': 'badge_alpha',
            'theme_hint': 'transparent',
            'storage_mode': 'attachment',
            'file_name': 'sample.txt',
            'file_data': base64.b64encode(b'hello-brand-kit'),
            'state': 'approved',
            'website_published': True,
        })
        self.color = self.env['brand.kit.color'].create({
            'kit_id': self.kit.id,
            'name': 'Deep Emerald',
            'role': 'primary',
            'hex_code': '#064e3b',
        })
        self.sig = self.env['brand.kit.signature'].create({
            'kit_id': self.kit.id,
            'name': 'Default Light Sig',
            'theme': 'light',
            'default_person_name': 'Jane Tester',
            'default_company_name': 'Acme <Test>',
            'default_email': 'jane@example.com',
            'links_csv': 'Home|https://example.com, Bad|javascript:alert(1)',
        })

    def test_01_wcag_color_metrics(self):
        self.assertTrue(self.color.rgb_value.startswith('rgb('))
        self.assertGreater(self.color.contrast_white, 7.0)
        self.assertGreater(self.color.contrast_black, 1.0)
        with self.assertRaises(ValidationError):
            self.env['brand.kit.color'].create({
                'kit_id': self.kit.id,
                'name': 'Invalid',
                'hex_code': 'not-a-hex',
            })

    def test_02_signature_escaping_and_apply(self):
        rendered = self.sig.render_signature_html()
        self.assertIn('Acme &lt;Test&gt;', rendered)
        self.assertNotIn('javascript:alert(1)', rendered)
        self.sig.action_apply_to_my_odoo_signature()
        self.assertIn('Acme', str(self.env.user.signature or ''))

    def test_03_public_portal_manifest_zip_and_toggle(self):
        ICP = self.env['ir.config_parameter'].sudo()
        if hasattr(ICP, 'set_str'):
            ICP.set_param('brand_kit.public_enabled', 'True')
        else:
            ICP.set_param('brand_kit.public_enabled', 'True')

        resp = self.url_open('/brand-kit/qa-test-brand')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('QA Test Brand', resp.text)

        mresp = self.url_open('/brand-kit/qa-test-brand/manifest.json')
        self.assertEqual(mresp.status_code, 200)
        payload = json.loads(mresp.text)
        self.assertEqual(len(payload['assets']), 1)

        zresp = self.url_open('/brand-kit/qa-test-brand/press-kit.zip')
        self.assertEqual(zresp.status_code, 200)
        with zipfile.ZipFile(io.BytesIO(zresp.content)) as zf:
            self.assertIn('BRAND_GUIDELINES.md', zf.namelist())

        # Flip global Web Display toggle OFF -> anonymous visitor gets 404
        if hasattr(ICP, 'set_str'):
            ICP.set_param('brand_kit.public_enabled', 'False')
        else:
            ICP.set_param('brand_kit.public_enabled', 'False')
        resp_off = self.url_open('/brand-kit/qa-test-brand')
        self.assertEqual(resp_off.status_code, 404)

    def test_04_token_access_and_rotation(self):
        self.kit.write({'access_mode': 'token'})
        bad = self.url_open('/brand-kit/qa-test-brand?token=wrongtoken')
        self.assertEqual(bad.status_code, 403)
        old_tok = self.kit.share_token
        good = self.url_open(f'/brand-kit/qa-test-brand?token={old_tok}')
        self.assertEqual(good.status_code, 200)
        self.kit.action_regenerate_token()
        self.assertNotEqual(self.kit.share_token, old_tok)
        revoked = self.url_open(f'/brand-kit/qa-test-brand?token={old_tok}')
        self.assertEqual(revoked.status_code, 403)

    def test_05_asset_request_endpoint(self):
        res = self.url_open(
            '/brand-kit/api/request',
            data=json.dumps({
                'kit_id': self.kit.id,
                'name': 'Alex Press',
                'email': 'alex@press.example',
                'asset_needed': 'SVG monochrome logo',
            }).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
        )
        self.assertEqual(res.status_code, 200)
        data = json.loads(res.text)
        self.assertTrue(data.get('ok'))
        req = self.env['brand.kit.request'].browse(data['id'])
        self.assertEqual(req.asset_needed, 'SVG monochrome logo')

    def test_06_signature_studio_vcard_and_standalone(self):
        self.sig.write({
            'layout_style': 'classic_split',
            'social_links_csv': 'LinkedIn|https://linkedin.com/in/test|0A66C2',
            'cta_links_csv': 'Book Call|https://example.com/book|059669',
            'vision_text': 'Clean reliable engineering.',
            'legal_notice': 'Confidential message.',
            'utm_campaign': 'qa_sig',
            'enable_utm': True,
        })
        html_out = self.sig.render_signature_html()
        self.assertIn('[if mso]', html_out)
        self.assertIn('utm_campaign=qa_sig', html_out)
        self.assertIn('Confidential message.', html_out)

        v_resp = self.url_open(f'/brand-kit/signature/{self.sig.id}/view')
        self.assertEqual(v_resp.status_code, 200)
        self.assertIn('Jane Tester', v_resp.text)

        vcf_resp = self.url_open(f'/brand-kit/signature/{self.sig.id}/vcard.vcf?name=Custom+User&email=custom@example.com')
        self.assertEqual(vcf_resp.status_code, 200)
        self.assertIn('BEGIN:VCARD', vcf_resp.text)
        self.assertIn('FN:Custom User', vcf_resp.text)

    def test_07_cmyk_seed_presets_tokens_brandbook_and_qr(self):
        # CMYK computation on color swatch
        self.assertTrue(self.color.cmyk_value and 'C:' in self.color.cmyk_value and 'K:' in self.color.cmyk_value)

        # Idempotent preset seeding (10 banners, 2 cards, 2 letterheads, 6 rules)
        self.kit.action_seed_standard_presets()
        self.assertEqual(len(self.kit.banner_preset_ids), 10)
        self.assertEqual(len(self.kit.card_template_ids), 2)
        self.assertEqual(len(self.kit.letterhead_ids), 2)
        self.assertEqual(len(self.kit.guideline_rule_ids), 6)
        self.kit.action_seed_standard_presets()
        self.assertEqual(len(self.kit.banner_preset_ids), 10)

        # Design tokens CSS & JSON
        css_resp = self.url_open('/brand-kit/qa-test-brand/tokens.css')
        self.assertEqual(css_resp.status_code, 200)
        self.assertIn(':root', css_resp.text)
        self.assertIn('#064e3b', css_resp.text.lower())

        tok_resp = self.url_open('/brand-kit/qa-test-brand/tokens.json')
        self.assertEqual(tok_resp.status_code, 200)
        tok_json = json.loads(tok_resp.text)
        self.assertIn('color', tok_json)

        # Printable brand book
        bb_resp = self.url_open('/brand-kit/qa-test-brand/brand-book')
        self.assertEqual(bb_resp.status_code, 200)
        self.assertIn('QA Test Brand', bb_resp.text)

        # Local QR SVG endpoint
        qr_resp = self.url_open('/brand-kit/qr.svg?data=https%3A%2F%2Fexample.com')
        self.assertEqual(qr_resp.status_code, 200)
        self.assertIn('<svg', qr_resp.text)

        # Letterhead download (HTML & Word .doc)
        lh = self.kit.letterhead_ids[:1]
        lh_resp = self.url_open(f'/brand-kit/letterhead/{lh.id}/download?fmt=html')
        self.assertEqual(lh_resp.status_code, 200)
        doc_resp = self.url_open(f'/brand-kit/letterhead/{lh.id}/download?fmt=doc')
        self.assertEqual(doc_resp.status_code, 200)

        # Enriched ZIP includes design tokens & letterheads
        zresp = self.url_open('/brand-kit/qa-test-brand/press-kit.zip')
        self.assertEqual(zresp.status_code, 200)
        with zipfile.ZipFile(io.BytesIO(zresp.content)) as zf:
            names = zf.namelist()
            self.assertIn('design_tokens.css', names)
            self.assertIn('design_tokens.json', names)
            self.assertTrue(any(n.startswith('letterheads/') for n in names))

        # Honeypot silent drop & bad email rejection
        hp_res = self.url_open(
            '/brand-kit/api/request',
            data=json.dumps({
                'kit_id': self.kit.id,
                'website_hp': 'http://spam.example',
                'name': 'Bot',
                'email': 'bot@example.com',
                'asset_needed': 'Spam',
            }).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
        )
        self.assertEqual(hp_res.status_code, 200)
        self.assertEqual(self.env['brand.kit.request'].search_count([('requester_name', '=', 'Bot')]), 0)

        bad_email = self.url_open(
            '/brand-kit/api/request',
            data=json.dumps({
                'kit_id': self.kit.id,
                'name': 'Bad',
                'email': 'not-an-email',
                'asset_needed': 'Logo',
            }).encode('utf-8'),
            headers={'Content-Type': 'application/json'},
        )
        self.assertEqual(bad_email.status_code, 400)

    def test_08_security_hardening_and_letterhead_templates(self):
        from ..controllers.main import _is_safe_redirect_url

        # Protocol-relative URL rejection
        self.assertFalse(_is_safe_redirect_url('//evil.example/phish'))
        with self.assertRaises(ValidationError):
            self.env['brand.kit.asset'].create({
                'name': 'Evil Redirect Asset',
                'kit_id': self.kit.id,
                'category_id': self.cat.id,
                'storage_mode': 'external_url',
                'external_url': '//evil.example/x.png',
            })

        # Font stylesheet URL constraint
        with self.assertRaises(ValidationError):
            self.env['brand.kit.font'].create({
                'kit_id': self.kit.id,
                'name': 'Bad Font',
                'import_url': 'javascript:alert(1)',
            })

        # Multi-company isolation rule exists (Odoo 20 ir.access or Odoo 17-19 ir.rule)
        if 'ir.rule' in self.env:
            rule = self.env.ref('odoo_brand_kit_media_hub_coquicloud.rule_bp_brand_kit_comp_rule')
            self.assertTrue(getattr(rule, 'global'))
        else:
            rule = self.env.ref('odoo_brand_kit_media_hub_coquicloud.brand_kit_comp_rule')
            self.assertIn('company_ids', rule.domain or '')

        # Download log is read-only for base.group_user
        regular_user = self.env['res.users'].create({
            'name': 'Regular BK User',
            'login': 'bk_regular_user_qa',
            'email': 'bk_regular_qa@example.com',
            'group_ids': [(6, 0, [self.env.ref('base.group_user').id])],
        })
        self.assertFalse(self.env['brand.kit.download.log'].with_user(regular_user).has_access('unlink'))

        # Stored XSS defense: HTML attachment forced to octet-stream + attachment
        html_asset = self.env['brand.kit.asset'].create({
            'name': 'Untrusted HTML',
            'kit_id': self.kit.id,
            'category_id': self.cat.id,
            'media_type': 'document',
            'storage_mode': 'attachment',
            'file_name': 'evil.html',
            'file_data': base64.b64encode(b'<script>alert(1)</script>'),
            'state': 'approved',
            'website_published': True,
        })
        h_resp = self.url_open(f'/brand-kit/asset/{html_asset.id}/media')
        self.assertEqual(h_resp.status_code, 200)
        self.assertIn('attachment', h_resp.headers.get('Content-Disposition', ''))
        self.assertEqual(h_resp.headers.get('Content-Type', '').split(';')[0], 'application/octet-stream')
        self.assertEqual(h_resp.headers.get('X-Content-Type-Options'), 'nosniff')

        # SVG sandbox CSP
        svg_asset = self.env['brand.kit.asset'].create({
            'name': 'Safe SVG',
            'kit_id': self.kit.id,
            'category_id': self.cat.id,
            'media_type': 'svg',
            'storage_mode': 'attachment',
            'file_name': 'logo.svg',
            'file_data': base64.b64encode(b'<svg xmlns="http://www.w3.org/2000/svg"></svg>'),
            'state': 'approved',
            'website_published': True,
        })
        s_resp = self.url_open(f'/brand-kit/asset/{svg_asset.id}/media')
        self.assertEqual(s_resp.status_code, 200)
        self.assertIn('sandbox', s_resp.headers.get('Content-Security-Policy', ''))
        self.assertEqual(s_resp.headers.get('X-Content-Type-Options'), 'nosniff')

        # Private token kit response headers
        self.kit.write({'access_mode': 'token'})
        t_resp = self.url_open(f'/brand-kit/qa-test-brand?token={self.kit.share_token}')
        self.assertEqual(t_resp.status_code, 200)
        self.assertEqual(t_resp.headers.get('Referrer-Policy'), 'no-referrer')
        self.assertIn('no-store', t_resp.headers.get('Cache-Control', ''))
        self.kit.write({'access_mode': 'public'})

        # vCard CRLF injection stripped
        vcf = self.sig.render_vcard_text(person='Jane\r\nEMAIL:evil@x.com')
        self.assertNotIn('\r\nEMAIL:evil@x.com', vcf)

        # Letterhead HTML across all 6 executive templates uses single-quoted font-family (no broken style=)
        self.kit.action_seed_standard_presets()
        lh = self.kit.letterhead_ids[:1]
        for layout in ('executive_band', 'architectural_rail', 'executive_split_header', 'classic_top_bar', 'minimal_serif', 'corner_frame'):
            out = lh.render_letterhead_html(overrides={'layout_style': layout, 'sender_name': 'Alex Morgan', 'sender_title': 'Director'})
            self.assertNotIn('style="font-family:"', out)
            self.assertNotIn('style="font-family:Georgia, "', out)
            self.assertIn('Alex Morgan', out)

        # qr.svg respects brand_kit.public_enabled=False
        ICP = self.env['ir.config_parameter'].sudo()
        if hasattr(ICP, 'set_str'):
            ICP.set_param('brand_kit.public_enabled', 'False')
        else:
            ICP.set_param('brand_kit.public_enabled', 'False')
        qr_off = self.url_open('/brand-kit/qr.svg?data=https%3A%2F%2Fexample.com')
        self.assertEqual(qr_off.status_code, 404)
        if hasattr(ICP, 'set_str'):
            ICP.set_param('brand_kit.public_enabled', 'True')
        else:
            ICP.set_param('brand_kit.public_enabled', 'True')

        # Nested <main> removed from portal page
        p_resp = self.url_open('/brand-kit/qa-test-brand')
        self.assertEqual(p_resp.status_code, 200)
        self.assertNotIn('<main class="bk-container bk-main">', p_resp.text)

    def test_09_zero_hardcode_labels_and_update_notifier(self):
        # Editable micro-label fields + JSON override dictionary
        self.kit.write({
            'search_placeholder': 'Find brand files...',
            'brand_book_button_label': 'Style Guide PDF',
            'download_button_label': 'Grab File',
            'footer_badge_text': 'Acme Brand Center',
            'ui_labels_json': json.dumps({'submit_request': 'Send Brand Request', 'stat_assets': 'Files'}),
        })
        self.assertEqual(self.kit.ui_label('submit_request', 'Fallback'), 'Send Brand Request')
        self.assertEqual(self.kit.ui_label('missing_key', 'Fallback'), 'Fallback')
        resp = self.url_open('/brand-kit/qa-test-brand')
        self.assertEqual(resp.status_code, 200)
        self.assertIn('Find brand files...', resp.text)
        self.assertIn('Style Guide PDF', resp.text)
        self.assertIn('Grab File', resp.text)
        self.assertIn('Acme Brand Center', resp.text)
        self.assertIn('Send Brand Request', resp.text)

        # Opt-in update checker: strictly False/no-op when disabled
        ICP = self.env['ir.config_parameter'].sudo()
        def set_icp(k, v):
            if hasattr(ICP, 'set_str'):
                ICP.set_param(k, v)
            else:
                ICP.set_param(k, v)

        set_icp('coqui_hub.update_check_enabled', 'False')
        hub = self.env['coqui.hub.brand_kit_media_hub']
        self.assertFalse(hub.check_module_updates(force=False))

        # Cached update state detection & dismiss workflow
        set_icp('coqui_hub.odoo_brand_kit_media_hub_coquicloud.latest_version', '99.0.9.9.9')
        set_icp('coqui_hub.odoo_brand_kit_media_hub_coquicloud.dismissed_version', '')
        st = hub._compute_update_state('odoo_brand_kit_media_hub_coquicloud')
        self.assertTrue(st['update_available'])
        self.assertEqual(st['latest_available_version'], '99.0.9.9.9')

        # Dismiss clears update_available without touching newer versions
        wiz = hub.create({'tab': 'about', 'latest_available_version': '99.0.9.9.9'})
        wiz.action_dismiss_update()
        st2 = hub._compute_update_state('odoo_brand_kit_media_hub_coquicloud')
        self.assertFalse(st2['update_available'])
        set_icp('coqui_hub.odoo_brand_kit_media_hub_coquicloud.dismissed_version', '')

        # /coqui-hub/api/update-status returns 401/302 for public and 200 JSON for authenticated user
        anon = self.url_open('/coqui-hub/api/update-status', allow_redirects=False)
        self.assertIn(anon.status_code, (302, 303, 401, 403))
        self.authenticate('admin', 'admin')
        auth_resp = self.url_open('/coqui-hub/api/update-status')
        self.assertEqual(auth_resp.status_code, 200)
        data = json.loads(auth_resp.text)
        self.assertTrue(data['modules']['odoo_brand_kit_media_hub_coquicloud']['update_available'])
        self.assertEqual(auth_resp.headers.get('X-Content-Type-Options'), 'nosniff')
        self.assertIn('no-store', auth_resp.headers.get('Cache-Control', ''))
