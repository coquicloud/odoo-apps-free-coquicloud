# -*- coding: utf-8 -*-
import html
import re
from urllib.parse import urlencode
from markupsafe import Markup

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError

from .brand_kit import _hex_to_rgb, _safe_href


def _icp_get_base_url(env):
    icp = env['ir.config_parameter'].sudo()
    if hasattr(icp, 'get_str'):
        return (icp.get_str('web.base.url', '') or '').rstrip('/')
    return (icp.get_param('web.base.url', '') or '').rstrip('/')


class BrandKitBannerPreset(models.Model):
    _name = 'brand.kit.banner.preset'
    _description = 'Brand Kit Social & Web Banner Preset'
    _order = 'sequence, id'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True, translate=True)
    platform = fields.Selection(
        [
            ('facebook_cover', 'Facebook Page Cover'),
            ('linkedin_company', 'LinkedIn Company Banner'),
            ('linkedin_personal', 'LinkedIn Personal Cover'),
            ('x_header', 'X / Twitter Header'),
            ('youtube_banner', 'YouTube Channel Banner'),
            ('instagram_square', 'Instagram / LinkedIn Square'),
            ('story_vertical', 'Story / Reel Vertical'),
            ('og_share', 'Open Graph Social Share'),
            ('email_header', 'Email Newsletter Header'),
            ('zoom_bg', 'Zoom / Teams Background'),
            ('custom', 'Custom Dimensions'),
        ],
        default='og_share',
        required=True,
    )
    width_px = fields.Integer(required=True, default=1200, string='Width (px)')
    height_px = fields.Integer(required=True, default=630, string='Height (px)')
    safe_w_px = fields.Integer(default=1080, string='Safe Zone Width (px)')
    safe_h_px = fields.Integer(default=540, string='Safe Zone Height (px)')
    safe_zone_note = fields.Char(string='Safe Zone Guide Note')
    layout_style = fields.Selection(
        [
            ('split_hero', 'Split Hero'),
            ('centered_badge', 'Centered Badge'),
            ('left_editorial', 'Left Editorial'),
            ('diagonal_tech', 'Diagonal Tech'),
            ('minimal_bar', 'Minimal Bar'),
        ],
        default='split_hero',
        required=True,
    )
    bg_style = fields.Selection(
        [
            ('gradient', 'Gradient'),
            ('mesh_glow', 'Mesh Glow'),
            ('geometric_grid', 'Geometric Grid'),
            ('solid_dark', 'Solid Dark'),
            ('solid_light', 'Solid Light'),
        ],
        default='gradient',
        required=True,
    )
    primary_color = fields.Char(default='#0f172a', string='Primary HEX')
    secondary_color = fields.Char(default='#059669', string='Secondary HEX')
    text_color = fields.Char(default='#ffffff', string='Text HEX')
    logo_asset_id = fields.Many2one('brand.kit.asset', string='Default Logo Asset', ondelete='set null')
    default_headline = fields.Char(translate=True)
    default_subheadline = fields.Char(translate=True)
    default_cta = fields.Char(translate=True)
    default_url_label = fields.Char()
    show_safe_zone_default = fields.Boolean(default=False, string='Show Safe Zone by Default')
    design_mode = fields.Selection(
        [
            ('builder', 'Interactive Canvas Builder'),
            ('custom_upload', 'Custom Uploaded Artwork'),
        ],
        default='builder',
        required=True,
        string='Design Mode',
    )
    custom_banner_image = fields.Binary(string='Custom Banner Artwork (PNG/JPG/WebP/SVG)', attachment=True)
    custom_banner_filename = fields.Char(string='Banner Filename')
    website_published = fields.Boolean(default=True, string='Show on Portal')

    def _custom_media_url(self, token=None, download=False):
        self.ensure_one()
        if not self.custom_banner_image:
            return ''
        url = f'/brand-kit/banner/{self.id}/media'
        params = {}
        if token and self.kit_id.access_mode == 'token':
            params['token'] = token
        if download:
            params['download'] = '1'
        return f'{url}?{urlencode(params)}' if params else url

    @api.constrains('primary_color', 'secondary_color', 'text_color')
    def _check_hex_colors(self):
        for rec in self:
            for fname in ('primary_color', 'secondary_color', 'text_color'):
                val = (getattr(rec, fname) or '').strip()
                if val and not _hex_to_rgb(val):
                    raise ValidationError(_('Banner color "%s" must be a valid HEX code like #059669.', val))

    @api.constrains('width_px', 'height_px')
    def _check_dimensions(self):
        for rec in self:
            if rec.width_px <= 0 or rec.height_px <= 0:
                raise ValidationError(_('Banner width and height must be positive pixel integers.'))


class BrandKitCardTemplate(models.Model):
    _name = 'brand.kit.card.template'
    _description = 'Brand Kit Business Card Template'
    _order = 'sequence, id'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True, translate=True)
    card_format = fields.Selection(
        [
            ('us_standard', 'US Standard 3.5"×2"'),
            ('eu_iso', 'EU / ISO 85×55mm'),
            ('square', 'Square 2.5"×2.5"'),
        ],
        default='us_standard',
        required=True,
    )
    layout_style = fields.Selection(
        [
            ('executive_split', 'Executive Split'),
            ('minimal_modern', 'Minimal Modern'),
            ('bold_accent', 'Bold Accent'),
            ('clean_band', 'Clean Band'),
        ],
        default='executive_split',
        required=True,
    )
    front_theme = fields.Selection(
        [('light', 'Light'), ('dark', 'Dark'), ('brand', 'Brand Color')],
        default='light',
        required=True,
    )
    back_theme = fields.Selection(
        [('brand', 'Brand Color'), ('dark', 'Dark'), ('light', 'Light')],
        default='brand',
        required=True,
    )
    accent_color = fields.Char(default='#059669', string='Accent HEX')
    logo_asset_id = fields.Many2one('brand.kit.asset', string='Default Logo Asset', ondelete='set null')
    default_person_name = fields.Char(string='Default Full Name')
    default_job_title = fields.Char(string='Default Job Title')
    default_company_name = fields.Char(string='Default Company Name')
    default_email = fields.Char(string='Default Email')
    default_phone = fields.Char(string='Default Phone')
    default_website = fields.Char(string='Default Website')
    default_address = fields.Text(string='Default Address')
    back_tagline = fields.Char(translate=True, string='Back Side Tagline')
    show_qr = fields.Boolean(default=True, string='Show QR Code')
    qr_target_mode = fields.Selection(
        [
            ('vcard', 'Digital vCard'),
            ('website', 'Company Website'),
            ('brand_kit', 'Brand Kit Portal'),
        ],
        default='vcard',
        required=True,
    )
    show_bleed_marks = fields.Boolean(default=False, string='Show Bleed & Crop Marks')
    design_mode = fields.Selection(
        [
            ('builder', 'Interactive Canvas Builder'),
            ('custom_upload', 'Custom Uploaded Artwork'),
        ],
        default='builder',
        required=True,
        string='Design Mode',
    )
    custom_front_image = fields.Binary(string='Custom Front Artwork (PNG/JPG/WebP)', attachment=True)
    custom_front_filename = fields.Char(string='Front Filename')
    custom_back_image = fields.Binary(string='Custom Back Artwork (PNG/JPG/WebP)', attachment=True)
    custom_back_filename = fields.Char(string='Back Filename')
    custom_print_pdf = fields.Binary(string='Print-Ready PDF (Optional)', attachment=True)
    custom_print_pdf_filename = fields.Char(string='Print PDF Filename')
    custom_artwork_note = fields.Char(string='Print Specs / Notes', translate=True)
    website_published = fields.Boolean(default=True, string='Show on Portal')

    def _custom_media_url(self, side, token=None, download=False):
        self.ensure_one()
        field_map = {
            'front': self.custom_front_image,
            'back': self.custom_back_image,
            'pdf': self.custom_print_pdf,
        }
        if side not in field_map or not field_map[side]:
            return ''
        url = f'/brand-kit/card/{self.id}/media/{side}'
        params = {}
        if token and self.kit_id.access_mode == 'token':
            params['token'] = token
        if download:
            params['download'] = '1'
        return f'{url}?{urlencode(params)}' if params else url

    @api.constrains('accent_color')
    def _check_accent_hex(self):
        for rec in self:
            if rec.accent_color and not _hex_to_rgb(rec.accent_color):
                raise ValidationError(_('Card accent color must be a valid HEX code like #059669.'))


class BrandKitLetterhead(models.Model):
    _name = 'brand.kit.letterhead'
    _description = 'Brand Kit Letterhead & Stationery Template'
    _order = 'sequence, id'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True, translate=True)
    paper_size = fields.Selection(
        [
            ('letter', 'US Letter 8.5×11 in'),
            ('a4', 'A4 210×297 mm'),
        ],
        default='letter',
        required=True,
    )
    doc_type = fields.Selection(
        [
            ('letterhead', 'Official Letterhead'),
            ('memo', 'Executive Memo'),
            ('proposal_cover', 'Proposal Cover'),
            ('press_release', 'Press Release'),
        ],
        default='letterhead',
        required=True,
    )
    layout_style = fields.Selection(
        [
            ('classic_top_bar', 'Classic Top Bar'),
            ('left_accent_stripe', 'Left Accent Stripe'),
            ('executive_split_header', 'Executive Split Header'),
            ('minimal_serif', 'Minimal Serif'),
        ],
        default='classic_top_bar',
        required=True,
    )
    accent_color = fields.Char(default='#059669', string='Accent HEX')
    logo_asset_id = fields.Many2one('brand.kit.asset', string='Header Logo Asset', ondelete='set null')
    company_display_name = fields.Char(string='Company Display Name')
    header_tagline = fields.Char(translate=True, string='Header Tagline')
    address_line = fields.Char(string='Address Line')
    phone = fields.Char(string='Phone')
    email = fields.Char(string='Email')
    website_url = fields.Char(string='Website URL')
    legal_footer = fields.Char(translate=True, string='Legal / Footer Line')
    default_recipient = fields.Char(string='Default Recipient')
    default_subject = fields.Char(translate=True, string='Default Subject / Title')
    default_body = fields.Text(translate=True, string='Default Body Text')
    show_watermark = fields.Boolean(default=False, string='Show Faint Watermark')
    design_mode = fields.Selection(
        [
            ('builder', 'Interactive Document Builder'),
            ('custom_upload', 'Custom Uploaded File (PDF/DOCX/PNG)'),
        ],
        default='builder',
        required=True,
        string='Design Mode',
    )
    custom_file = fields.Binary(string='Custom Letterhead File (PDF/DOCX/PNG)', attachment=True)
    custom_filename = fields.Char(string='Custom Filename')
    website_published = fields.Boolean(default=True, string='Show on Portal')

    def _custom_media_url(self, token=None, download=False):
        self.ensure_one()
        if not self.custom_file:
            return ''
        url = f'/brand-kit/letterhead/{self.id}/file'
        params = {}
        if token and self.kit_id.access_mode == 'token':
            params['token'] = token
        if download:
            params['download'] = '1'
        return f'{url}?{urlencode(params)}' if params else url

    @api.constrains('accent_color')
    def _check_accent_hex(self):
        for rec in self:
            if rec.accent_color and not _hex_to_rgb(rec.accent_color):
                raise ValidationError(_('Letterhead accent color must be a valid HEX code like #059669.'))

    def _resolve_logo_url(self, token=None):
        self.ensure_one()
        asset = self.logo_asset_id or self.kit_id._get_first_logo_asset()
        if not asset:
            return ''
        url = asset._portal_media_url(token=token)
        if url.startswith('/'):
            base = _icp_get_base_url(self.env)
            return f'{base}{url}' if base else url
        return url

    def render_letterhead_html(self, overrides=None, token=None):
        """Return a clean print- and Word (.doc)-compatible, fully HTML-escaped document."""
        self.ensure_one()
        ov = overrides or {}

        def val(key, default=''):
            raw = ov.get(key)
            if raw is not None and str(raw) != '':
                return str(raw)
            return str(default or '')

        paper = val('paper_size', self.paper_size)
        if paper not in ('letter', 'a4'):
            paper = 'letter'
        page_css_size = '8.5in 11in' if paper == 'letter' else '210mm 297mm'
        page_width = '8.5in' if paper == 'letter' else '210mm'
        page_min_height = '11in' if paper == 'letter' else '297mm'

        layout = val('layout_style', self.layout_style)
        if layout not in ('classic_top_bar', 'left_accent_stripe', 'executive_split_header', 'minimal_serif'):
            layout = 'classic_top_bar'

        raw_accent = val('accent_color', self.accent_color or self.kit_id.accent_color or '#059669').strip()
        accent = raw_accent if _hex_to_rgb(raw_accent) else '#059669'

        doc_type = val('doc_type', self.doc_type)
        type_labels = {
            'letterhead': 'OFFICIAL CORRESPONDENCE',
            'memo': 'EXECUTIVE MEMORANDUM',
            'proposal_cover': 'PROPOSAL & BRIEFING',
            'press_release': 'FOR IMMEDIATE RELEASE',
        }
        doc_badge = html.escape(type_labels.get(doc_type, 'OFFICIAL CORRESPONDENCE'))

        comp_name = html.escape(val('company_name', self.company_display_name or self.kit_id.company_id.name or ''))
        tagline = html.escape(val('tagline', self.header_tagline or self.kit_id.tagline or ''))
        address = html.escape(val('address', self.address_line or ''))
        phone = html.escape(val('phone', self.phone or self.kit_id.company_id.phone or ''))
        email = html.escape(val('email', self.email or self.kit_id.company_id.email or ''))
        web_raw = val('website_url', self.website_url or self.kit_id.company_id.website or '').strip()
        web_disp = html.escape(re.sub(r'^https?://', '', web_raw).rstrip('/'))
        web_href = _safe_href(web_raw) if web_raw else ''
        footer = html.escape(val('legal_footer', self.legal_footer or self.kit_id.footer_attribution or self.kit_id.company_id.name or ''))
        recipient = html.escape(val('recipient', self.default_recipient or ''))
        subject = html.escape(val('subject', self.default_subject or ''))
        body_raw = val('body', self.default_body or '')
        body_paras = [
            f'<p style="margin:0 0 12px 0;">{html.escape(p.strip()).replace(chr(10), "<br/>")}</p>'
            for p in re.split(r'\n\s*\n', body_raw.strip())
            if p.strip()
        ] or ['<p style="margin:0 0 12px 0;">&nbsp;</p>']

        show_wm = ov.get('show_watermark')
        use_watermark = self.show_watermark if show_wm is None else str(show_wm).lower() in ('1', 'true', 'yes', 'on')

        logo_src = _safe_href(self._resolve_logo_url(token=token))
        logo_img = (
            f'<img src="{logo_src}" alt="{comp_name}" style="max-height:48px;max-width:160px;height:auto;width:auto;display:block;border:0;" />'
            if logo_src else ''
        )

        contact_items = [x for x in (address, phone, email) if x]
        if web_disp:
            contact_items.append(
                f'<a href="{web_href}" style="color:{accent};text-decoration:none;">{web_disp}</a>'
                if web_href else web_disp
            )
        contact_line = ' &nbsp;&bull;&nbsp; '.join(contact_items)

        font_stack = 'Georgia, "Times New Roman", serif' if layout == 'minimal_serif' else '"Segoe UI", Arial, Helvetica, sans-serif'
        outer_accent_style = f'border-left:10px solid {accent};' if layout == 'left_accent_stripe' else ''
        top_bar_html = (
            f'<div style="height:8px;background:{accent};width:100%;font-size:0;line-height:0;">&nbsp;</div>'
            if layout == 'classic_top_bar' else ''
        )

        if layout == 'executive_split_header':
            header_html = (
                f'<table width="100%" cellpadding="0" cellspacing="0" border="0" style="border-bottom:2px solid {accent};padding-bottom:16px;margin-bottom:24px;">'
                '<tr>'
                f'<td valign="middle" style="padding:0 16px 14px 0;">{logo_img}'
                f'<div style="font-size:20px;font-weight:800;color:#0f172a;letter-spacing:-0.02em;margin-top:{6 if logo_img else 0}px;">{comp_name}</div>'
                + (f'<div style="font-size:12px;color:#475569;margin-top:2px;">{tagline}</div>' if tagline else '')
                + '</td>'
                f'<td valign="middle" align="right" style="padding:0 0 14px 16px;font-size:11px;color:#475569;line-height:1.5;">'
                f'<div style="display:inline-block;padding:3px 10px;background:{accent};color:#ffffff;font-size:10px;font-weight:700;letter-spacing:0.08em;border-radius:3px;margin-bottom:6px;">{doc_badge}</div>'
                + (f'<div>{address}</div>' if address else '')
                + (f'<div>{phone}</div>' if phone else '')
                + (f'<div>{email}</div>' if email else '')
                + (f'<div>{web_disp}</div>' if web_disp else '')
                + '</td></tr></table>'
            )
        elif layout == 'minimal_serif':
            header_html = (
                '<div style="text-align:center;border-bottom:1px solid #cbd5e1;padding-bottom:18px;margin-bottom:26px;">'
                + (f'<div style="margin:0 auto 10px auto;">{logo_img.replace("display:block;", "display:inline-block;")}</div>' if logo_img else '')
                + f'<div style="font-size:24px;font-weight:700;color:#0f172a;letter-spacing:0.04em;">{comp_name}</div>'
                + (f'<div style="font-size:12px;font-style:italic;color:#64748b;margin-top:4px;">{tagline}</div>' if tagline else '')
                + f'<div style="font-size:10px;font-weight:700;letter-spacing:0.16em;color:{accent};margin-top:10px;">{doc_badge}</div>'
                + '</div>'
            )
        else:
            header_html = (
                f'<table width="100%" cellpadding="0" cellspacing="0" border="0" style="border-bottom:2px solid #e2e8f0;padding-bottom:16px;margin-bottom:24px;">'
                '<tr>'
                f'<td valign="middle" style="padding:0 16px 12px 0;">{logo_img}'
                + (f'<div style="font-size:11px;color:#64748b;margin-top:6px;">{tagline}</div>' if (logo_img and tagline) else '')
                + (f'<div style="font-size:21px;font-weight:800;color:#0f172a;">{comp_name}</div>' if not logo_img else '')
                + (f'<div style="font-size:12px;color:#64748b;margin-top:2px;">{tagline}</div>' if (not logo_img and tagline) else '')
                + '</td>'
                f'<td valign="middle" align="right" style="padding:0 0 12px 16px;">'
                f'<div style="font-size:10px;font-weight:700;letter-spacing:0.12em;color:{accent};margin-bottom:4px;">{doc_badge}</div>'
                + (f'<div style="font-size:15px;font-weight:700;color:#0f172a;">{comp_name}</div>' if logo_img else '')
                + f'<div style="font-size:11px;color:#64748b;margin-top:2px;">{fields.Date.today().isoformat()}</div>'
                '</td></tr></table>'
            )

        wm_html = (
            f'<div style="position:fixed;top:42%;left:10%;right:10%;text-align:center;transform:rotate(-32deg);'
            f'font-size:64px;font-weight:800;letter-spacing:0.12em;color:#0f172a;opacity:0.04;pointer-events:none;z-index:0;">'
            f'{comp_name}</div>'
            if use_watermark else ''
        )

        meta_html = ''
        if recipient or subject:
            meta_rows = []
            if recipient:
                meta_rows.append(
                    f'<tr><td style="padding:2px 12px 2px 0;font-size:11px;font-weight:700;text-transform:uppercase;color:#64748b;width:96px;">To</td>'
                    f'<td style="padding:2px 0;font-size:13px;color:#0f172a;">{recipient}</td></tr>'
                )
            if subject:
                meta_rows.append(
                    f'<tr><td style="padding:2px 12px 2px 0;font-size:11px;font-weight:700;text-transform:uppercase;color:#64748b;width:96px;">Subject</td>'
                    f'<td style="padding:2px 0;font-size:14px;font-weight:700;color:#0f172a;">{subject}</td></tr>'
                )
            meta_html = (
                f'<table width="100%" cellpadding="0" cellspacing="0" border="0" '
                f'style="background:#f8fafc;border:1px solid #e2e8f0;border-left:4px solid {accent};padding:10px 14px;margin-bottom:22px;">'
                + ''.join(meta_rows) + '</table>'
            )

        return (
            '<!DOCTYPE html>'
            '<html lang="en" xmlns:o="urn:schemas-microsoft-com:office:office" '
            'xmlns:w="urn:schemas-microsoft-com:office:word">'
            '<head>'
            '<meta charset="utf-8"/>'
            f'<title>{comp_name} — {html.escape(self.name or "Letterhead")}</title>'
            '<style>'
            f'@page {{ size: {page_css_size}; margin: 0.6in; }}'
            'body { margin: 0; padding: 0; background: #f1f5f9; color: #1e293b; }'
            '@media print { body { background: #ffffff; } .sheet { box-shadow: none !important; margin: 0 !important; width: 100% !important; min-height: auto !important; } }'
            '</style>'
            '</head>'
            f'<body style="font-family:{font_stack};">'
            f'<div class="sheet" style="position:relative;max-width:{page_width};min-height:{page_min_height};margin:24px auto;background:#ffffff;'
            f'box-shadow:0 12px 32px rgba(15,23,42,0.12);{outer_accent_style}overflow:hidden;">'
            f'{top_bar_html}'
            f'{wm_html}'
            '<div style="position:relative;z-index:1;padding:42px 52px 36px 52px;">'
            f'{header_html}'
            f'{meta_html}'
            f'<div style="font-size:13.5px;line-height:1.68;color:#1e293b;min-height:460px;">{"".join(body_paras)}</div>'
            f'<div style="margin-top:42px;padding-top:14px;border-top:2px solid {accent};font-size:10.5px;color:#64748b;text-align:center;line-height:1.5;">'
            + (f'<div style="margin-bottom:4px;">{contact_line}</div>' if contact_line else '')
            + (f'<div>{footer}</div>' if footer else '')
            + '</div>'
            '</div>'
            '</div>'
            '</body></html>'
        )

    def action_apply_to_company_reports(self):
        self.ensure_one()
        company = self.kit_id.company_id.sudo()
        vals = {}
        updated = []
        primary_hex, secondary_hex = self.kit_id._get_brand_primary_secondary()
        if 'primary_color' in company._fields and (self.accent_color or primary_hex):
            vals['primary_color'] = self.accent_color or primary_hex
            updated.append('primary_color')
        if 'secondary_color' in company._fields and secondary_hex:
            vals['secondary_color'] = secondary_hex
            updated.append('secondary_color')
        footer_text = (self.legal_footer or '').strip()
        if not footer_text:
            parts = [p for p in (self.address_line, self.phone, self.email, self.website_url) if p]
            footer_text = ' | '.join(parts)
        if 'report_footer' in company._fields and footer_text:
            field_obj = company._fields['report_footer']
            if field_obj.type == 'html':
                vals['report_footer'] = Markup(f'<p>{html.escape(footer_text)}</p>')
            else:
                vals['report_footer'] = footer_text
            updated.append('report_footer')
        if vals:
            company.write(vals)
            self.kit_id.message_post(
                body=_('Applied letterhead "%(name)s" to company "%(company)s" (fields: %(fields)s).',
                       name=self.name, company=company.name, fields=', '.join(updated))
            )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Company Reports Updated'),
                'message': _('Updated %(fields)s on %(company)s.', fields=', '.join(updated) or _('no matching fields'), company=company.name),
                'type': 'success' if updated else 'warning',
                'sticky': False,
            },
        }


class BrandKitGuidelineRule(models.Model):
    _name = 'brand.kit.guideline.rule'
    _description = 'Brand Kit Guideline Rule'
    _order = 'category, rule_type, sequence, id'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    category = fields.Selection(
        [
            ('logo', 'Logo Usage'),
            ('color', 'Color Palette'),
            ('typography', 'Typography'),
            ('voice', 'Voice & Tone'),
            ('imagery', 'Imagery & Media'),
            ('social', 'Social & Channels'),
        ],
        default='logo',
        required=True,
    )
    rule_type = fields.Selection(
        [('do', 'Do'), ('dont', "Don't")],
        default='do',
        required=True,
    )
    title = fields.Char(required=True, translate=True)
    description = fields.Text(translate=True)
    example_text = fields.Char(translate=True)
    website_published = fields.Boolean(default=True, string='Show on Portal')
