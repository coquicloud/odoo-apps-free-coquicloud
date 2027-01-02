# -*- coding: utf-8 -*-
import base64
import colorsys
import hmac
import html
import json
import os
import re
import uuid
from markupsafe import Markup

from odoo import api, fields, models, _
from odoo.exceptions import ValidationError


def _read_att_bytes(att):
    """Return raw bytes from an ir.attachment across Odoo 17/18/19/20 (incl. LocalBinaryFile)."""
    if not att:
        return b''
    raw = getattr(att, 'raw', None)
    if raw is not None:
        if hasattr(raw, 'content'):
            content = raw.content
            if isinstance(content, (bytes, bytearray, memoryview)) and len(content) > 0:
                return bytes(content)
        if hasattr(raw, 'open'):
            with raw.open() as fh:
                data = fh.read()
                if data:
                    return data
        if hasattr(raw, 'read'):
            data = raw.read()
            if data:
                return data
        if isinstance(raw, (bytes, bytearray, memoryview)) and len(raw) > 0:
            return bytes(raw)
    store_fname = getattr(att, 'store_fname', None)
    if store_fname and hasattr(att, '_full_path'):
        full_path = att._full_path(store_fname)
        if full_path and os.path.exists(full_path):
            with open(full_path, 'rb') as fh:
                return fh.read()
    datas = getattr(att, 'datas', False)
    if datas:
        return base64.b64decode(datas)
    return b''


def _rgb_to_cmyk(rgb):
    r, g, b = rgb
    rf, gf, bf = r / 255.0, g / 255.0, b / 255.0
    k = 1.0 - max(rf, gf, bf)
    if k >= 1.0:
        return 'C:0% M:0% Y:0% K:100%'
    c = (1.0 - rf - k) / (1.0 - k)
    m = (1.0 - gf - k) / (1.0 - k)
    y = (1.0 - bf - k) / (1.0 - k)
    return f'C:{int(round(c * 100))}% M:{int(round(m * 100))}% Y:{int(round(y * 100))}% K:{int(round(k * 100))}%'


def _slugify(value):
    s = (value or '').strip().lower()
    s = re.sub(r'[^a-z0-9]+', '-', s).strip('-')
    return s or 'brand-kit'


def _hex_to_rgb(hex_code):
    h = (hex_code or '').strip().lstrip('#')
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    if not re.match(r'^[0-9a-fA-F]{6}$', h):
        return None
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _relative_luminance(rgb):
    def chan(v):
        x = v / 255.0
        return x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * chan(r) + 0.7152 * chan(g) + 0.0722 * chan(b)


def _contrast_ratio(lum1, lum2):
    hi, lo = max(lum1, lum2), min(lum1, lum2)
    return round((hi + 0.05) / (lo + 0.05), 2)


def _safe_href(url):
    u = (url or '').strip()
    if u.startswith('//'):
        return ''
    if u.startswith(('https://', 'http://', 'mailto:', 'tel:')) or (u.startswith('/') and not u.startswith('//')):
        return html.escape(u, quote=True)
    return ''


def _safe_css_font_family(val):
    s = (val or '').strip()
    if not s:
        return "Inter, 'Segoe UI', system-ui, sans-serif"
    if re.search(r'(?i)(url\s*\(|expression\s*\(|javascript:|@import)', s):
        return "Inter, 'Segoe UI', system-ui, sans-serif"
    s = re.sub(r'[{};<>\\"]', '', s).strip()
    return s or "Inter, 'Segoe UI', system-ui, sans-serif"


def _safe_css_var_name(val, fallback_name='color'):
    raw = (val or '').strip()
    if not raw:
        raw = '--brand-' + _slugify(fallback_name)
    elif not raw.startswith('--'):
        raw = '--' + _slugify(raw)
    cleaned = re.sub(r'[^a-zA-Z0-9_-]', '', raw)
    if not cleaned.startswith('--'):
        cleaned = '--' + cleaned.lstrip('-')
    return cleaned if re.match(r'^--[a-zA-Z0-9_-]+$', cleaned) else ('--brand-' + _slugify(fallback_name))


def _clean_vcard_val(val):
    s = re.sub(r'[\x00-\x1f\x7f]+', ' ', str(val or ''))
    return s.replace(';', r'\;').strip()


class BrandKitCategory(models.Model):
    _name = 'brand.kit.category'
    _description = 'Brand Kit Asset Category'
    _order = 'sequence, name, id'

    name = fields.Char(required=True, translate=True)
    code = fields.Char(required=True, index=True, help='Unique lowercase identifier used for tab hashes and API filtering.')
    icon_emoji = fields.Char(default='📁', size=16)
    sequence = fields.Integer(default=10)
    description = fields.Char(translate=True)
    show_in_tabs = fields.Boolean(default=True, string='Show as Portal Tab')
    active = fields.Boolean(default=True)

    @api.constrains('code')
    def _check_unique_code(self):
        for rec in self:
            if not rec.code:
                continue
            dup = self.search([('code', '=', rec.code), ('id', '!=', rec.id)], limit=1)
            if dup:
                raise ValidationError(_('Category code "%s" must be unique.', rec.code))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('code'):
                vals['code'] = _slugify(vals['code'])
            elif vals.get('name'):
                vals['code'] = _slugify(vals['name'])
        return super().create(vals_list)


class BrandKit(models.Model):
    _name = 'brand.kit'
    _description = 'Brand Kit'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'is_default desc, sequence, name, id'

    name = fields.Char(required=True, tracking=True, translate=True)
    slug = fields.Char(required=True, index=True, tracking=True, copy=False)
    sequence = fields.Integer(default=10)
    company_id = fields.Many2one('res.company', default=lambda self: self.env.company, required=True)
    tagline = fields.Char(translate=True)
    description = fields.Text(translate=True)
    active = fields.Boolean(default=True)
    is_default = fields.Boolean(default=False, tracking=True, help='Served at /brand-kit when no slug is specified.')
    website_published = fields.Boolean(default=True, tracking=True, string='Published on Web')

    access_mode = fields.Selection(
        [
            ('public', 'Public — Open to Anyone'),
            ('token', 'Share Token — Private Link Only'),
            ('portal', 'Portal Login — Registered Users & Staff'),
            ('internal', 'Internal Only — Back-Office Staff'),
        ],
        default='public',
        required=True,
        tracking=True,
    )
    share_token = fields.Char(default=lambda self: uuid.uuid4().hex, copy=False, tracking=True, groups='base.group_user')
    share_token_expiry = fields.Date(help='Optional expiry date for token-protected links.')

    theme = fields.Selection(
        [
            ('executive_light', 'Day (Executive Light)'),
            ('dark_emerald', 'Night (Dark Emerald)'),
            ('midnight_slate', 'Night (Midnight Slate)'),
            ('custom', 'Custom Accent'),
        ],
        default='executive_light',
        required=True,
    )
    accent_color = fields.Char(default='#10b981')
    allow_zip_bundle = fields.Boolean(default=True, string='Allow Press Kit ZIP Download')
    allow_json_api = fields.Boolean(default=True, string='Expose JSON Manifest API')
    allow_asset_requests = fields.Boolean(default=True, string='Allow Custom Format Requests')
    footer_attribution = fields.Char(
        default='',
        help='Optional custom footer line. Leave blank to use company name.',
    )

    # Buyer-editable portal labels & section controls (100% zero-hardcode)
    portal_eyebrow_label = fields.Char(default='Brand Kit & Media Hub', translate=True, string='Hero Eyebrow Label')
    show_day_night_toggle = fields.Boolean(default=True, string='Show Day / Night Switcher')
    show_search_bar = fields.Boolean(default=True, string='Show Live Search Bar')
    show_identity_tab = fields.Boolean(default=True, string='Show Identity & Guidelines Tab')
    identity_tab_label = fields.Char(default='Identity & Guidelines', translate=True)
    identity_heading = fields.Char(default='Identity, Swatches & Approved Copy', translate=True)
    identity_subtitle = fields.Char(
        default='Click any HEX code, CSS variable, or approved copy block to copy it straight to your clipboard.',
        translate=True,
    )
    show_signature_tab = fields.Boolean(default=True, string='Show Email Signature Studio Tab')
    signature_tab_label = fields.Char(default='Signature Builder', translate=True)
    signature_heading = fields.Char(default='Executive Email Signature Studio', translate=True)
    signature_subtitle = fields.Char(
        default='Outlook (MSO-safe), Gmail, Apple Mail & Odoo compatible HTML signatures — customize logos, layouts, toggles, and exports live.',
        translate=True,
    )
    sig_show_compat_note = fields.Boolean(default=True, string='Show Email Client Compatibility Note')
    sig_compat_note = fields.Text(
        default='Gmail and Outlook block JavaScript & CSS animations, so this studio uses MSO-safe tables with hosted animated GIFs & crisp images for reliable motion across every inbox.',
        translate=True,
        string='Compatibility Note Text',
    )
    sig_allow_custom_edit = fields.Boolean(default=True, string='Allow Visitors to Edit Signature Fields')
    sig_allow_rich_copy = fields.Boolean(default=True, string='Show Copy Visual (Rich Text) Button')
    sig_allow_html_copy = fields.Boolean(default=True, string='Show Copy HTML Code Button')
    sig_allow_html_download = fields.Boolean(default=True, string='Show Download .html Button')
    sig_allow_embed_code = fields.Boolean(default=True, string='Show Copy Embed Code Button')
    sig_allow_standalone_link = fields.Boolean(default=True, string='Show Copy Standalone Link Button')
    sig_allow_vcard = fields.Boolean(default=True, string='Show Save Contact (.vcf) Button')
    sig_show_raw_assets = fields.Boolean(default=True, string='Show Raw Identity Assets Bar')
    zip_button_label = fields.Char(default='Download Press Kit ZIP', translate=True)
    json_button_label = fields.Char(default='JSON API', translate=True)
    request_button_label = fields.Char(default='Request Format', translate=True)
    request_modal_title = fields.Char(default='Request a Custom Format or Asset', translate=True)
    request_modal_subtitle = fields.Char(
        default='Need a vector EPS, print-ready CMYK file, or co-branded graphic? Send us a quick note.',
        translate=True,
    )
    show_banners_tab = fields.Boolean(default=True, string='Show Social & Web Banners Tab')
    banners_tab_label = fields.Char(default='Social & Web Banners', translate=True)
    banners_heading = fields.Char(default='Social Media & Platform Banner Studio', translate=True)
    banners_subtitle = fields.Char(
        default='Generate pixel-perfect, high-resolution covers for Facebook, LinkedIn, X, YouTube, Instagram, Open Graph & Zoom — with live safe-zone guides.',
        translate=True,
    )
    show_cards_tab = fields.Boolean(default=True, string='Show Business Cards Tab')
    cards_tab_label = fields.Char(default='Business Cards', translate=True)
    cards_heading = fields.Char(default='Print & Digital Business Card Studio', translate=True)
    cards_subtitle = fields.Char(
        default='Design 300-DPI front & back business cards with instant QR vCards, bleed/crop marks, and printable PDF sheets.',
        translate=True,
    )
    show_letterheads_tab = fields.Boolean(default=True, string='Show Letterheads & Docs Tab')
    letterheads_tab_label = fields.Char(default='Letterheads & Docs', translate=True)
    letterheads_heading = fields.Char(default='Official Letterheads, Memos & Stationery', translate=True)
    letterheads_subtitle = fields.Char(
        default='Create branded letterheads, executive memos, and press releases — export to PDF, Word (.doc), or HTML in one click.',
        translate=True,
    )
    allow_design_tokens = fields.Boolean(default=True, string='Expose Design Tokens & Brand Book')

    # Complete zero-hardcode micro-label & portal copy fields (v3.4.0)
    search_placeholder = fields.Char(default='Search assets, tags, colors...', translate=True)
    brand_book_button_label = fields.Char(default='Brand Book', translate=True)
    tokens_css_button_label = fields.Char(default='Tokens CSS', translate=True)
    day_mode_label = fields.Char(default='Day Mode', translate=True)
    night_mode_label = fields.Char(default='Night Mode', translate=True)
    download_button_label = fields.Char(default='Download', translate=True)
    copy_url_button_label = fields.Char(default='Copy URL', translate=True)
    toggle_bg_button_label = fields.Char(default='Toggle Bg', translate=True)
    footer_badge_text = fields.Char(default='Open-Source Brand Kit & Media Hub (LGPL-3)', translate=True)
    access_denied_title = fields.Char(default='Private Brand Kit', translate=True)
    access_denied_message = fields.Text(
        default='This brand kit is protected. Please use the private share link provided by your contact or sign in with an authorized account.',
        translate=True,
    )
    palette_section_heading = fields.Char(default='Official Color Palette', translate=True)
    wcag_section_heading = fields.Char(default='Interactive WCAG 2.1 Contrast Pair Checker', translate=True)
    tokens_section_heading = fields.Char(default='Design Tokens & Printable Brand Book', translate=True)
    rules_section_heading = fields.Char(default="Brand Do's & Don'ts", translate=True)
    fonts_section_heading = fields.Char(default='Typography Rules', translate=True)
    copy_section_heading = fields.Char(default='Approved Brand Copy', translate=True)
    sig_preview_eyebrow = fields.Char(default='Live Inbox Preview', translate=True)
    sig_preview_hint = fields.Char(default='MSO-safe tables • Outlook, Gmail & Apple Mail ready', translate=True)
    ui_labels_json = fields.Text(
        default='{}',
        string='Advanced UI Label Overrides (JSON)',
        help='Optional JSON dictionary overriding any micro-label key (buttons, placeholders, modal copy, stat pills, or Brand Book headings). Example: {"submit_request": "Send Message", "stat_assets": "Files"}.',
    )

    def ui_label(self, key, default=''):
        self.ensure_one()
        raw = (self.ui_labels_json or '').strip()
        if raw and raw != '{}':
            try:
                data = json.loads(raw)
                if isinstance(data, dict):
                    val = data.get(key)
                    if isinstance(val, str) and val.strip():
                        return val.strip()
            except Exception:
                pass
        return default

    asset_ids = fields.One2many('brand.kit.asset', 'kit_id', string='Media Assets')
    color_ids = fields.One2many('brand.kit.color', 'kit_id', string='Color Swatches')
    font_ids = fields.One2many('brand.kit.font', 'kit_id', string='Typography Rules')
    copy_ids = fields.One2many('brand.kit.copy', 'kit_id', string='Approved Copy Blocks')
    signature_ids = fields.One2many('brand.kit.signature', 'kit_id', string='Email Signatures')
    banner_preset_ids = fields.One2many('brand.kit.banner.preset', 'kit_id', string='Banner Presets')
    card_template_ids = fields.One2many('brand.kit.card.template', 'kit_id', string='Business Card Templates')
    letterhead_ids = fields.One2many('brand.kit.letterhead', 'kit_id', string='Letterheads & Docs')
    guideline_rule_ids = fields.One2many('brand.kit.guideline.rule', 'kit_id', string='Brand Guideline Rules')
    request_ids = fields.One2many('brand.kit.request', 'kit_id', string='Asset Requests')
    log_ids = fields.One2many('brand.kit.download.log', 'kit_id', string='Usage Logs')

    asset_count = fields.Integer(compute='_compute_stats')
    published_asset_count = fields.Integer(compute='_compute_stats')
    total_downloads = fields.Integer(compute='_compute_stats')
    total_copies = fields.Integer(compute='_compute_stats')
    public_url = fields.Char(compute='_compute_public_url')
    manifest_url = fields.Char(compute='_compute_public_url')
    zip_url = fields.Char(compute='_compute_public_url')

    @api.depends('asset_ids', 'asset_ids.website_published', 'asset_ids.state', 'asset_ids.download_count', 'asset_ids.copy_count')
    def _compute_stats(self):
        for rec in self:
            rec.asset_count = len(rec.asset_ids)
            rec.published_asset_count = len(
                rec.asset_ids.filtered(lambda a: a.website_published and a.state == 'approved')
            )
            rec.total_downloads = sum(rec.asset_ids.mapped('download_count'))
            rec.total_copies = sum(rec.asset_ids.mapped('copy_count'))

    @api.depends('slug', 'access_mode', 'share_token')
    def _compute_public_url(self):
        base = ''
        if hasattr(self.env['ir.config_parameter'].sudo(), 'get_str'):
            base = (self.env['ir.config_parameter'].sudo().get_param('web.base.url', '') or '').rstrip('/')
        else:
            base = (self.env['ir.config_parameter'].sudo().get_param('web.base.url', '') or '').rstrip('/')
        for rec in self:
            slug = rec.slug or 'brand-kit'
            token_q = f'?token={rec.share_token}' if rec.access_mode == 'token' and rec.share_token else ''
            rec.public_url = f'{base}/brand-kit/{slug}{token_q}' if base else f'/brand-kit/{slug}{token_q}'
            rec.manifest_url = f'/brand-kit/{slug}/manifest.json{token_q}'
            rec.zip_url = f'/brand-kit/{slug}/press-kit.zip{token_q}'

    @api.constrains('slug')
    def _check_unique_slug(self):
        for rec in self:
            dup = self.search([('slug', '=', rec.slug), ('id', '!=', rec.id)], limit=1)
            if dup:
                raise ValidationError(_('Brand kit slug "%s" must be unique.', rec.slug))

    @api.constrains('accent_color')
    def _check_accent_hex(self):
        for rec in self:
            if rec.accent_color and not _hex_to_rgb(rec.accent_color):
                raise ValidationError(_('Accent color must be a valid HEX code like #10b981.'))

    @api.model_create_multi
    def create(self, vals_list):
        for vals in vals_list:
            if vals.get('slug'):
                vals['slug'] = _slugify(vals['slug'])
            elif vals.get('name'):
                vals['slug'] = _slugify(vals['name'])
            if not vals.get('share_token'):
                vals['share_token'] = uuid.uuid4().hex
        records = super().create(vals_list)
        for rec in records:
            if rec.is_default:
                self.search([('id', '!=', rec.id), ('is_default', '=', True)]).write({'is_default': False})
        return records

    def write(self, vals):
        if 'slug' in vals and vals['slug']:
            vals['slug'] = _slugify(vals['slug'])
        res = super().write(vals)
        if vals.get('is_default'):
            for rec in self:
                self.search([('id', '!=', rec.id), ('is_default', '=', True)]).write({'is_default': False})
        return res

    def action_regenerate_token(self):
        """Effects: message_post; Client action 'display_notification'."""
        for rec in self:
            rec.share_token = uuid.uuid4().hex
            rec.message_post(body=_('Rotated private share token. Previous tokenized links are now invalid.'))
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Share Token Rotated'),
                'message': _('A new private share link has been generated.'),
                'type': 'success',
                'sticky': False,
            },
        }

    def action_open_public_portal(self):
        """Opens URL /brand-kit/{...}{...}."""
        self.ensure_one()
        token_q = f'?token={self.share_token}' if self.access_mode == 'token' and self.share_token else ''
        return {'type': 'ir.actions.act_url', 'url': f'/brand-kit/{self.slug}{token_q}', 'target': 'new'}

    def action_open_json_manifest(self):
        """Opens URL /brand-kit/{...}/manifest.json{...}."""
        self.ensure_one()
        token_q = f'?token={self.share_token}' if self.access_mode == 'token' and self.share_token else ''
        return {'type': 'ir.actions.act_url', 'url': f'/brand-kit/{self.slug}/manifest.json{token_q}', 'target': 'new'}

    def action_open_zip_bundle(self):
        """Opens URL /brand-kit/{...}/press-kit.zip{...}."""
        self.ensure_one()
        token_q = f'?token={self.share_token}' if self.access_mode == 'token' and self.share_token else ''
        return {'type': 'ir.actions.act_url', 'url': f'/brand-kit/{self.slug}/press-kit.zip{token_q}', 'target': 'new'}

    def is_token_valid(self, supplied_token):
        self.ensure_one()
        if not supplied_token or not self.share_token:
            return False
        if not hmac.compare_digest(str(supplied_token), str(self.share_token)):
            return False
        if self.share_token_expiry and self.share_token_expiry < fields.Date.today():
            return False
        return True

    def _get_brand_primary_secondary(self):
        self.ensure_one()
        colors = self.color_ids.sorted(lambda x: (x.sequence, x.id))
        primary = colors.filtered(lambda c: c.role == 'primary')[:1]
        secondary = colors.filtered(lambda c: c.role in ('secondary', 'accent'))[:1]
        primary_hex = primary.hex_code if primary and _hex_to_rgb(primary.hex_code) else '#0f172a'
        fallback_sec = self.accent_color if _hex_to_rgb(self.accent_color) else '#059669'
        secondary_hex = secondary.hex_code if secondary and _hex_to_rgb(secondary.hex_code) else fallback_sec
        return primary_hex, secondary_hex

    def _get_first_logo_asset(self):
        self.ensure_one()
        approved = self.asset_ids.filtered(lambda a: a.website_published and a.state == 'approved').sorted(lambda a: (a.sequence, a.id))
        logo_cat = approved.filtered(lambda a: a.category_id.code == 'logos' and a.media_type in ('badge_alpha', 'image', 'svg', 'webp', 'gif'))
        if logo_cat:
            return logo_cat[0]
        any_img = approved.filtered(lambda a: a.media_type in ('badge_alpha', 'image', 'svg', 'webp', 'gif'))
        return any_img[0] if any_img else self.env['brand.kit.asset']

    def _format_company_address(self):
        self.ensure_one()
        partner = self.company_id.partner_id
        if not partner:
            return ''
        city_state = ', '.join(x for x in (partner.city or '', partner.state_id.code if partner.state_id else '') if x)
        zip_part = f'{city_state} {partner.zip}'.strip() if partner.zip else city_state
        parts = [partner.street or '', zip_part, partner.country_id.name if partner.country_id else '']
        return ', '.join(p for p in parts if p)

    def action_sync_to_company(self):
        """Effects: write, message_post; Client action 'display_notification'."""
        self.ensure_one()
        company = self.company_id.sudo()
        primary_hex, secondary_hex = self._get_brand_primary_secondary()
        vals = {}
        updated = []
        if 'primary_color' in company._fields and primary_hex:
            vals['primary_color'] = primary_hex
            updated.append('primary_color')
        if 'secondary_color' in company._fields and secondary_hex:
            vals['secondary_color'] = secondary_hex
            updated.append('secondary_color')

        # Update company logo from first approved PNG/JPG logo asset with attachment bytes
        if 'logo' in company._fields:
            logo_candidates = self.asset_ids.filtered(
                lambda a: a.state == 'approved' and a.storage_mode == 'attachment' and a.attachment_id
                and (a.category_id.code == 'logos' or a.media_type in ('badge_alpha', 'image'))
            ).sorted(lambda a: (0 if a.category_id.code == 'logos' else 1, a.sequence, a.id))
            for cand in logo_candidates:
                att = cand.attachment_id.sudo()
                mime = (att.mimetype or '').lower()
                fname = (att.name or '').lower()
                if mime in ('image/png', 'image/jpeg', 'image/jpg') or fname.endswith(('.png', '.jpg', '.jpeg')):
                    raw = _read_att_bytes(att)
                    if raw:
                        vals['logo'] = base64.b64encode(raw)
                        updated.append('logo')
                        break

        # Update report_footer from footer_attribution or legal entity copy block
        footer_text = (self.footer_attribution or '').strip()
        if not footer_text:
            legal_cp = self.copy_ids.filtered(lambda c: c.copy_type == 'legal_entity' and c.website_published)[:1]
            if legal_cp and legal_cp.content:
                footer_text = legal_cp.content.strip()
        if 'report_footer' in company._fields and footer_text:
            fobj = company._fields['report_footer']
            vals['report_footer'] = Markup(f'<p>{html.escape(footer_text)}</p>') if fobj.type == 'html' else footer_text
            updated.append('report_footer')

        if vals:
            company.write(vals)
            self.message_post(
                body=_('Synced Brand Kit "%(kit)s" to company "%(company)s" (updated: %(fields)s).',
                       kit=self.name, company=company.name, fields=', '.join(updated))
            )
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Company Brand Synced'),
                'message': _('Updated %(fields)s on %(company)s.', fields=', '.join(updated) or _('no matching fields'), company=company.name),
                'type': 'success' if updated else 'warning',
                'sticky': False,
            },
        }

    def action_seed_standard_presets(self):
        """Idempotently seed 10 banner presets, 2 business cards, 2 letterheads, and 6 guideline rules."""
        Banner = self.env['brand.kit.banner.preset']
        Card = self.env['brand.kit.card.template']
        Letterhead = self.env['brand.kit.letterhead']
        Rule = self.env['brand.kit.guideline.rule']
        total_created = 0

        for kit in self:
            comp_name = (kit.company_id.name or kit.name or 'Your Organization').strip()
            tagline = (kit.tagline or 'Built with clarity, precision, and craft.').strip()
            primary_hex, secondary_hex = kit._get_brand_primary_secondary()
            accent_hex = kit.accent_color if _hex_to_rgb(kit.accent_color) else secondary_hex
            logo_asset = kit._get_first_logo_asset()
            comp_email = (kit.company_id.email or 'hello@example.com').strip()
            comp_phone = (kit.company_id.phone or '+1 (555) 010-0100').strip()
            comp_web = (kit.company_id.website or 'https://example.com').strip()
            url_label = re.sub(r'^https?://', '', comp_web).rstrip('/') or 'example.com'
            comp_addr = kit._format_company_address() or '100 Main Street, Suite 200'

            # 10 Platform Banner Presets
            existing_platforms = set(kit.banner_preset_ids.mapped('platform'))
            banner_specs = [
                (10, 'Facebook Page Cover', 'facebook_cover', 820, 312, 640, 312, 'Keep text & logos inside center 640×312px for mobile crops.', 'split_hero', 'gradient'),
                (20, 'LinkedIn Company Banner', 'linkedin_company', 1128, 191, 920, 160, 'Avoid bottom-left logo overlap; keep copy centered-right.', 'minimal_bar', 'geometric_grid'),
                (30, 'LinkedIn Personal Cover', 'linkedin_personal', 1584, 396, 1200, 320, 'Leave bottom-left clear for profile avatar.', 'left_editorial', 'mesh_glow'),
                (40, 'X / Twitter Header', 'x_header', 1500, 500, 1200, 360, 'Profile photo overlaps bottom-left corner.', 'diagonal_tech', 'gradient'),
                (50, 'YouTube Channel Banner', 'youtube_banner', 2560, 1440, 1546, 423, '1546×423px center safe area is visible on all devices.', 'centered_badge', 'mesh_glow'),
                (60, 'Instagram / LinkedIn Square', 'instagram_square', 1080, 1080, 920, 920, 'Leave 80px breathing margin around edges.', 'centered_badge', 'geometric_grid'),
                (70, 'Story / Reel Vertical', 'story_vertical', 1080, 1920, 900, 1420, 'Keep top 250px and bottom 250px clear of platform UI.', 'centered_badge', 'gradient'),
                (80, 'Open Graph Social Share', 'og_share', 1200, 630, 1080, 540, 'Optimal link preview card for Slack, X, LinkedIn & Facebook.', 'split_hero', 'mesh_glow'),
                (90, 'Email Newsletter Header', 'email_header', 600, 200, 540, 160, 'Fits standard 600px inbox email templates cleanly.', 'minimal_bar', 'solid_dark'),
                (100, 'Zoom / Teams Background', 'zoom_bg', 1920, 1080, 1600, 900, 'Place logo in upper corner so speaker does not cover it.', 'left_editorial', 'geometric_grid'),
            ]
            for seq, nm, pf, w, h, sw, sh, note, ls, bg in banner_specs:
                if pf in existing_platforms:
                    continue
                Banner.create({
                    'kit_id': kit.id,
                    'sequence': seq,
                    'name': nm,
                    'platform': pf,
                    'width_px': w,
                    'height_px': h,
                    'safe_w_px': sw,
                    'safe_h_px': sh,
                    'safe_zone_note': note,
                    'layout_style': ls,
                    'bg_style': bg,
                    'primary_color': primary_hex,
                    'secondary_color': secondary_hex,
                    'text_color': '#ffffff',
                    'logo_asset_id': logo_asset.id if logo_asset else False,
                    'default_headline': comp_name,
                    'default_subheadline': tagline,
                    'default_cta': 'Learn More',
                    'default_url_label': url_label,
                })
                total_created += 1

            # 2 Business Card Templates
            existing_card_fmts = set(kit.card_template_ids.mapped('card_format'))
            card_specs = [
                (10, 'US Standard 3.5"×2" Executive', 'us_standard', 'executive_split', 'light', 'brand'),
                (20, 'EU / ISO 85×55mm Minimal', 'eu_iso', 'minimal_modern', 'dark', 'light'),
            ]
            for seq, nm, fmt, ls, f_theme, b_theme in card_specs:
                if fmt in existing_card_fmts:
                    continue
                Card.create({
                    'kit_id': kit.id,
                    'sequence': seq,
                    'name': nm,
                    'card_format': fmt,
                    'layout_style': ls,
                    'front_theme': f_theme,
                    'back_theme': b_theme,
                    'accent_color': accent_hex,
                    'logo_asset_id': logo_asset.id if logo_asset else False,
                    'default_person_name': 'Full Name',
                    'default_job_title': 'Title / Role',
                    'default_company_name': comp_name,
                    'default_email': comp_email,
                    'default_phone': comp_phone,
                    'default_website': comp_web,
                    'default_address': comp_addr,
                    'back_tagline': tagline,
                    'show_qr': True,
                    'qr_target_mode': 'vcard',
                })
                total_created += 1

            # 2 Document Letterheads
            existing_doc_types = set(kit.letterhead_ids.mapped('doc_type'))
            lh_specs = [
                (10, 'US Letter Official Letterhead', 'letter', 'letterhead', 'classic_top_bar'),
                (20, 'A4 Executive Memo / Proposal', 'a4', 'memo', 'executive_split_header'),
            ]
            for seq, nm, psize, dtype, ls in lh_specs:
                if dtype in existing_doc_types:
                    continue
                Letterhead.create({
                    'kit_id': kit.id,
                    'sequence': seq,
                    'name': nm,
                    'paper_size': psize,
                    'doc_type': dtype,
                    'layout_style': ls,
                    'accent_color': accent_hex,
                    'logo_asset_id': logo_asset.id if logo_asset else False,
                    'company_display_name': comp_name,
                    'header_tagline': tagline,
                    'address_line': comp_addr,
                    'phone': comp_phone,
                    'email': comp_email,
                    'website_url': comp_web,
                    'legal_footer': kit.footer_attribution or comp_name,
                    'default_recipient': 'Recipient Name, Organization',
                    'default_subject': 'Official Correspondence' if dtype == 'letterhead' else 'Executive Summary & Update',
                    'default_body': (
                        'Dear Recipient,\n\n'
                        'Replace this sample body text with your official message, memorandum, or project update. '
                        'Export directly to Print/PDF, Word (.doc), or clean HTML in one click.'
                    ),
                })
                total_created += 1

            # 6 Brand Guideline Rules (3 Do, 3 Don't)
            existing_rules = {(r.rule_type, (r.title or '').strip().lower()) for r in kit.guideline_rule_ids}
            rule_specs = [
                (10, 'logo', 'do', 'Preserve Logo Clearspace',
                 'Always maintain padding around the mark equal to at least the height of the primary symbol so it stays legible in every placement.',
                 'Minimum 1x clearspace on all four sides.'),
                (20, 'color', 'do', 'Meet WCAG AA Contrast Ratios',
                 'Pair text and backgrounds using swatches that achieve at least 4.5:1 contrast for body copy and 3:1 for large display headlines.',
                 'Verify contrast scores in the Color Swatches tab before publishing.'),
                (30, 'typography', 'do', 'Follow Typography Hierarchy',
                 'Use approved display/heading families for titles and clean body weights (400–600) for readable paragraphs and tables.',
                 'Limit pages to two font families plus monospace for code.'),
                (40, 'logo', 'dont', 'Never Stretch or Distort Logo',
                 'Do not warp, skew, rotate, or unevenly scale the logo mark or wordmark to fit tight banners or cards.',
                 'Always lock aspect ratio when resizing assets.'),
                (50, 'color', 'dont', 'Never Recolor Outside Palette',
                 'Avoid inventing ad-hoc neon, clashing, or unapproved hues for buttons, overlays, or social templates.',
                 'Stick strictly to approved primary, secondary, accent, and neutral tokens.'),
                (60, 'imagery', 'dont', 'Avoid Cluttered Low-Contrast Backdrops',
                 'Never place white text or light logos over busy photography or bright backgrounds without a contrast scrim or dark container.',
                 'Use an approved light/dark logo variant suited to the surface.'),
            ]
            for seq, cat, rtype, title, desc, ex in rule_specs:
                if (rtype, title.strip().lower()) in existing_rules:
                    continue
                Rule.create({
                    'kit_id': kit.id,
                    'sequence': seq,
                    'category': cat,
                    'rule_type': rtype,
                    'title': title,
                    'description': desc,
                    'example_text': ex,
                })
                total_created += 1

            if total_created:
                kit.message_post(body=_('Seeded standard Studio presets (%s new records added).', total_created))

        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Studio Presets Seeded'),
                'message': _('Added %s new preset(s) across banners, cards, letterheads, and guidelines (existing records preserved).', total_created),
                'type': 'success',
                'sticky': False,
            },
        }

    def get_design_tokens_css(self):
        self.ensure_one()
        primary_hex, secondary_hex = self._get_brand_primary_secondary()
        lines = [
            f'/* Design Tokens — {self.name} ({self.slug}) */',
            ':root {',
            f'  --brand-primary: {primary_hex};',
            f'  --brand-secondary: {secondary_hex};',
            f'  --brand-accent: {self.accent_color or secondary_hex};',
        ]
        for c in self.color_ids.sorted(lambda x: (x.sequence, x.id)):
            var_name = _safe_css_var_name(c.css_var, fallback_name=c.name)
            lines.append(f'  {var_name}: {c.hex_code};')
            rgb = _hex_to_rgb(c.hex_code)
            if rgb:
                lines.append(f'  {var_name}-rgb: {rgb[0]}, {rgb[1]}, {rgb[2]};')
        for f in self.font_ids.sorted(lambda x: (x.sequence, x.id)):
            role_slug = _slugify(f.role or f.name)
            lines.append(f'  --font-{role_slug}: {_safe_css_font_family(f.font_family_css)};')
        lines.append('}')
        return '\n'.join(lines) + '\n'

    def get_design_tokens_json(self):
        self.ensure_one()
        primary_hex, secondary_hex = self._get_brand_primary_secondary()
        colors_tok = {}
        for c in self.color_ids.sorted(lambda x: (x.sequence, x.id)):
            key = _slugify(c.name)
            colors_tok[key] = {
                '$type': 'color',
                '$value': c.hex_code,
                'role': c.role,
                'rgb': c.rgb_value,
                'hsl': c.hsl_value,
                'cmyk': c.cmyk_value or '',
                'pantone': c.pantone_code or '',
                'css_var': c.css_var or ('--brand-' + key),
                'contrast_white': c.contrast_white,
                'contrast_black': c.contrast_black,
                'usage': c.usage_notes or '',
            }
        fonts_tok = {}
        for f in self.font_ids.sorted(lambda x: (x.sequence, x.id)):
            key = _slugify(f.role or f.name)
            fonts_tok[key] = {
                '$type': 'fontFamily',
                '$value': f.font_family_css,
                'name': f.name,
                'weights': f.weights or '',
                'import_url': f.import_url or '',
            }
        return {
            '$schema': 'https://tr.designtokens.org/format/',
            'brand': {
                'name': self.name,
                'slug': self.slug,
                'company': self.company_id.name,
                'tagline': self.tagline or '',
                'primary': primary_hex,
                'secondary': secondary_hex,
                'accent': self.accent_color or secondary_hex,
            },
            'color': colors_tok,
            'typography': fonts_tok,
        }

    def get_public_manifest(self, token=None):
        self.ensure_one()
        token_q = f'?token={token}' if token else ''
        cats = []
        seen = set()
        published_assets = self.asset_ids.filtered(
            lambda a: a.website_published and a.state == 'approved' and a.category_id.active
        ).sorted(lambda a: (a.category_id.sequence, a.sequence, a.id))

        for asset in published_assets:
            c = asset.category_id
            if c.id not in seen:
                seen.add(c.id)
                cats.append({
                    'code': c.code,
                    'name': c.name,
                    'icon_emoji': c.icon_emoji or '📁',
                    'sequence': c.sequence,
                })

        assets_data = []
        for a in published_assets:
            url = a._portal_media_url(token=token)
            dl_url = a._portal_download_url(token=token)
            sec_url = a._portal_secondary_url(token=token)
            assets_data.append({
                'id': a.id,
                'name': a.name,
                'category': a.category_id.code,
                'category_name': a.category_id.name,
                'code_badge': a.code_badge or '',
                'media_type': a.media_type,
                'theme_hint': a.theme_hint,
                'description': a.description or '',
                'featured': bool(a.featured),
                'url': url,
                'download_url': dl_url,
                'secondary_label': a.secondary_label or '',
                'secondary_url': sec_url or '',
                'chips': a.chips_list,
                'resolution': a.resolution_label or '',
                'duration': a.duration_label or '',
                'license': a.license_note or '',
                'downloads': a.download_count,
                'copies': a.copy_count,
            })

        return {
            'brand_kit': {
                'name': self.name,
                'slug': self.slug,
                'company': self.company_id.name,
                'tagline': self.tagline or '',
                'description': self.description or '',
                'theme': self.theme,
                'accent_color': self.accent_color or '#10b981',
                'portal_url': f'/brand-kit/{self.slug}{token_q}',
                'press_kit_zip': f'/brand-kit/{self.slug}/press-kit.zip{token_q}' if self.allow_zip_bundle else '',
                'tokens_css_url': f'/brand-kit/{self.slug}/tokens.css{token_q}' if self.allow_design_tokens else '',
                'tokens_json_url': f'/brand-kit/{self.slug}/tokens.json{token_q}' if self.allow_design_tokens else '',
                'brand_book_url': f'/brand-kit/{self.slug}/brand-book{token_q}' if self.allow_design_tokens else '',
            },
            'categories': cats,
            'assets': assets_data,
            'colors': [
                {
                    'name': c.name,
                    'role': c.role,
                    'hex': c.hex_code,
                    'rgb': c.rgb_value,
                    'hsl': c.hsl_value,
                    'cmyk': c.cmyk_value or '',
                    'pantone': c.pantone_code or '',
                    'css_var': c.css_var or '',
                    'contrast_white': c.contrast_white,
                    'contrast_black': c.contrast_black,
                    'usage_notes': c.usage_notes or '',
                }
                for c in self.color_ids.sorted(lambda x: (x.sequence, x.id))
            ],
            'fonts': [
                {
                    'name': f.name,
                    'role': f.role,
                    'font_family_css': f.font_family_css,
                    'weights': f.weights or '',
                    'import_url': f.import_url or '',
                    'specimen_text': f.specimen_text or '',
                }
                for f in self.font_ids.sorted(lambda x: (x.sequence, x.id))
            ],
            'copy': [
                {
                    'title': cp.title,
                    'type': cp.copy_type,
                    'content': cp.content or '',
                }
                for cp in self.copy_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
            ],
            'signatures': [
                {
                    'id': s.id,
                    'name': s.name,
                    'theme': s.theme,
                    'asset_url': s.asset_id._portal_media_url(token=token) if s.asset_id else '',
                }
                for s in self.signature_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
            ],
            'banners': [
                {
                    'id': b.id,
                    'name': b.name,
                    'platform': b.platform,
                    'width_px': b.width_px,
                    'height_px': b.height_px,
                    'safe_w_px': b.safe_w_px,
                    'safe_h_px': b.safe_h_px,
                    'safe_zone_note': b.safe_zone_note or '',
                    'layout_style': b.layout_style,
                    'bg_style': b.bg_style,
                    'primary_color': b.primary_color or '',
                    'secondary_color': b.secondary_color or '',
                    'text_color': b.text_color or '#ffffff',
                }
                for b in self.banner_preset_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
            ],
            'cards': [
                {
                    'id': c.id,
                    'name': c.name,
                    'card_format': c.card_format,
                    'layout_style': c.layout_style,
                    'front_theme': c.front_theme,
                    'back_theme': c.back_theme,
                    'accent_color': c.accent_color or '',
                    'show_qr': bool(c.show_qr),
                    'qr_target_mode': c.qr_target_mode,
                }
                for c in self.card_template_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
            ],
            'letterheads': [
                {
                    'id': lh.id,
                    'name': lh.name,
                    'paper_size': lh.paper_size,
                    'doc_type': lh.doc_type,
                    'layout_style': lh.layout_style,
                    'download_html_url': f'/brand-kit/letterhead/{lh.id}/download?fmt=html' + (f'&token={token}' if token else ''),
                    'download_doc_url': f'/brand-kit/letterhead/{lh.id}/download?fmt=doc' + (f'&token={token}' if token else ''),
                }
                for lh in self.letterhead_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
            ],
            'guidelines': [
                {
                    'id': r.id,
                    'category': r.category,
                    'rule_type': r.rule_type,
                    'title': r.title,
                    'description': r.description or '',
                    'example_text': r.example_text or '',
                }
                for r in self.guideline_rule_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.category, x.rule_type, x.sequence, x.id))
            ],
        }


class BrandKitAsset(models.Model):
    _name = 'brand.kit.asset'
    _description = 'Brand Kit Media Asset'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'featured desc, sequence, id'

    name = fields.Char(required=True, tracking=True, translate=True)
    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    category_id = fields.Many2one('brand.kit.category', required=True, ondelete='restrict', index=True)
    code_badge = fields.Char(help='Short badge label displayed over media card, e.g. V0 • ORIGINAL or I1 • DARK.')
    badge_style = fields.Selection(
        [('emerald', 'Emerald'), ('amber', 'Amber'), ('sky', 'Sky Blue'), ('slate', 'Slate')],
        default='emerald',
        required=True,
    )
    description = fields.Text(translate=True)
    sequence = fields.Integer(default=10)
    featured = fields.Boolean(default=False, tracking=True)
    state = fields.Selection(
        [('draft', 'Draft'), ('approved', 'Approved'), ('archived', 'Archived')],
        default='approved',
        required=True,
        tracking=True,
    )
    website_published = fields.Boolean(default=True, tracking=True, string='Show on Portal')

    media_type = fields.Selection(
        [
            ('video', 'Video (MP4 / WebM)'),
            ('audio', 'Audio (MP3 / WAV)'),
            ('image', 'Image (PNG / JPG)'),
            ('gif', 'Animated GIF'),
            ('webp', 'Animated WebP'),
            ('svg', 'Vector SVG'),
            ('badge_alpha', 'Transparent Badge / Logo'),
            ('document', 'Document / PDF'),
            ('archive', 'Archive / ZIP'),
        ],
        default='image',
        required=True,
    )
    theme_hint = fields.Selection(
        [('dark', 'Dark Backdrop'), ('light', 'Light Backdrop'), ('transparent', 'Transparent Checkerboard')],
        default='dark',
        required=True,
    )

    storage_mode = fields.Selection(
        [('attachment', 'Upload in Odoo (Attachment)'), ('external_url', 'External CDN / Static URL')],
        default='attachment',
        required=True,
    )
    attachment_id = fields.Many2one('ir.attachment', string='Primary Attachment', ondelete='set null')
    file_data = fields.Binary(string='Upload File', attachment=False)
    file_name = fields.Char(string='File Name')
    external_url = fields.Char(string='External Media URL', help='HTTPS or relative URL hosted on your CDN or static host.')
    cache_version = fields.Char(string='Cache Version Tag', help='Optional query tag like 20261227b appended as ?v=...')

    secondary_label = fields.Char(string='Secondary Format Label', help='Example: Download WAV or Download SVG.')
    secondary_url = fields.Char(string='Secondary External URL')
    secondary_attachment_id = fields.Many2one('ir.attachment', string='Secondary Attachment', ondelete='set null')
    secondary_file_data = fields.Binary(string='Upload Secondary File', attachment=False)
    secondary_file_name = fields.Char(string='Secondary File Name')

    chips_csv = fields.Char(string='Metadata Pills (comma-separated)', help='Example: 1080p • 6.5s, Clean Audio, Primary Default')
    resolution_label = fields.Char(string='Resolution / Size Label')
    duration_label = fields.Char(string='Duration Label')
    license_note = fields.Char(string='Usage / License Note')

    download_count = fields.Integer(default=0, readonly=True)
    copy_count = fields.Integer(default=0, readonly=True)
    last_accessed_at = fields.Datetime(readonly=True)

    resolved_url = fields.Char(compute='_compute_urls', string='Live Media URL')
    resolved_download_url = fields.Char(compute='_compute_urls', string='Download URL')
    resolved_secondary_url = fields.Char(compute='_compute_urls', string='Secondary Download URL')
    chips_list = fields.Json(compute='_compute_chips_list')

    @api.constrains('external_url', 'secondary_url')
    def _check_safe_urls(self):
        for rec in self:
            for field_name in ('external_url', 'secondary_url'):
                val = (getattr(rec, field_name) or '').strip()
                if not val:
                    continue
                if val.startswith('//') or not (val.startswith(('https://', 'http://')) or (val.startswith('/') and not val.startswith('//'))):
                    raise ValidationError(_('Media URLs must start with https://, http://, or a single leading / (got "%s").', val))

    def _append_cache_ver(self, url):
        if not url or not self.cache_version:
            return url or ''
        sep = '&' if '?' in url else '?'
        return f'{url}{sep}v={self.cache_version.strip()}'

    def _portal_media_url(self, token=None):
        self.ensure_one()
        if self.storage_mode == 'external_url' and self.external_url:
            return self._append_cache_ver(self.external_url.strip())
        if self.attachment_id:
            token_q = f'?token={token}' if token else ''
            return f'/brand-kit/asset/{self.id}/media{token_q}'
        return ''

    def _portal_download_url(self, token=None):
        self.ensure_one()
        token_q = f'?token={token}' if token else ''
        return f'/brand-kit/asset/{self.id}/download{token_q}'

    def _portal_secondary_url(self, token=None):
        self.ensure_one()
        if not self.secondary_url and not self.secondary_attachment_id:
            return ''
        parts = ['variant=secondary']
        if token:
            parts.append(f'token={token}')
        return f'/brand-kit/asset/{self.id}/download?' + '&'.join(parts)

    @api.depends('storage_mode', 'external_url', 'attachment_id', 'secondary_url', 'secondary_attachment_id', 'cache_version')
    def _compute_urls(self):
        for rec in self:
            rec.resolved_url = rec._portal_media_url()
            rec.resolved_download_url = rec._portal_download_url()
            rec.resolved_secondary_url = rec._portal_secondary_url()

    @api.depends('chips_csv')
    def _compute_chips_list(self):
        for rec in self:
            rec.chips_list = [c.strip() for c in (rec.chips_csv or '').split(',') if c.strip()]

    def _sync_uploaded_binary(self, vals, data_key, name_key, att_field):
        file_data = vals.get(data_key)
        if not file_data:
            return
        file_name = vals.get(name_key) or getattr(self, name_key) or self.name or 'brand-asset'
        existing_att = getattr(self, att_field)
        att_vals = {
            'name': file_name,
            'res_model': self._name,
            'res_id': self.id,
            'public': False,
        }
        raw_bytes = base64.b64decode(file_data) if isinstance(file_data, (bytes, str)) else file_data
        att_vals['raw'] = raw_bytes
        if existing_att:
            existing_att.sudo().write(att_vals)
        else:
            att = self.env['ir.attachment'].sudo().create(att_vals)
            super(BrandKitAsset, self).write({att_field: att.id})

    @api.model_create_multi
    def create(self, vals_list):
        pending_uploads = []
        for vals in vals_list:
            pending_uploads.append({
                'file_data': vals.pop('file_data', False),
                'file_name': vals.get('file_name'),
                'secondary_file_data': vals.pop('secondary_file_data', False),
                'secondary_file_name': vals.get('secondary_file_name'),
            })
        records = super().create(vals_list)
        for rec, up in zip(records, pending_uploads):
            if up['file_data']:
                rec._sync_uploaded_binary(up, 'file_data', 'file_name', 'attachment_id')
            if up['secondary_file_data']:
                rec._sync_uploaded_binary(up, 'secondary_file_data', 'secondary_file_name', 'secondary_attachment_id')
        return records

    def write(self, vals):
        up = {
            'file_data': vals.pop('file_data', False),
            'file_name': vals.get('file_name'),
            'secondary_file_data': vals.pop('secondary_file_data', False),
            'secondary_file_name': vals.get('secondary_file_name'),
        }
        res = super().write(vals)
        if up['file_data'] or up['secondary_file_data']:
            for rec in self:
                if up['file_data']:
                    rec._sync_uploaded_binary(up, 'file_data', 'file_name', 'attachment_id')
                if up['secondary_file_data']:
                    rec._sync_uploaded_binary(up, 'secondary_file_data', 'secondary_file_name', 'secondary_attachment_id')
        return res

    def action_open_media(self):
        """Opens URL (dynamic)."""
        self.ensure_one()
        return {'type': 'ir.actions.act_url', 'url': self.resolved_url or '/', 'target': 'new'}


class BrandKitColor(models.Model):
    _name = 'brand.kit.color'
    _description = 'Brand Color Swatch'
    _order = 'sequence, id'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True, translate=True)
    role = fields.Selection(
        [
            ('primary', 'Primary Brand'),
            ('secondary', 'Secondary Brand'),
            ('accent', 'Accent / Highlight'),
            ('surface', 'Background / Surface'),
            ('neutral', 'Neutral / Text'),
            ('semantic', 'Status / Semantic'),
        ],
        default='primary',
        required=True,
    )
    hex_code = fields.Char(required=True, default='#10b981', help='Format: #RRGGBB')
    css_var = fields.Char(help='Example: --brand-emerald')
    pantone_code = fields.Char(string='Pantone / Spot Code', help='Example: PMS 3395 C')
    usage_notes = fields.Char(translate=True)

    rgb_value = fields.Char(compute='_compute_color_metrics', store=True)
    hsl_value = fields.Char(compute='_compute_color_metrics', store=True)
    cmyk_value = fields.Char(compute='_compute_color_metrics', store=True, string='CMYK')
    contrast_white = fields.Float(compute='_compute_color_metrics', digits=(5, 2), store=True, string='WCAG vs White')
    contrast_black = fields.Float(compute='_compute_color_metrics', digits=(5, 2), store=True, string='WCAG vs Black')

    @api.constrains('hex_code')
    def _check_hex_code(self):
        for rec in self:
            if not _hex_to_rgb(rec.hex_code):
                raise ValidationError(_('Color HEX "%s" must be valid (#RRGGBB).', rec.hex_code))

    @api.depends('hex_code')
    def _compute_color_metrics(self):
        for rec in self:
            rgb = _hex_to_rgb(rec.hex_code)
            if not rgb:
                rec.rgb_value = ''
                rec.hsl_value = ''
                rec.cmyk_value = ''
                rec.contrast_white = 0.0
                rec.contrast_black = 0.0
                continue
            r, g, b = rgb
            rec.rgb_value = f'rgb({r}, {g}, {b})'
            h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
            rec.hsl_value = f'hsl({int(round(h * 360))}, {int(round(s * 100))}%, {int(round(l * 100))}%)'
            rec.cmyk_value = _rgb_to_cmyk(rgb)
            lum = _relative_luminance(rgb)
            rec.contrast_white = _contrast_ratio(lum, 1.0)
            rec.contrast_black = _contrast_ratio(lum, 0.0)


class BrandKitFont(models.Model):
    _name = 'brand.kit.font'
    _description = 'Brand Typography Rule'
    _order = 'sequence, id'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True, translate=True)
    role = fields.Selection(
        [
            ('display', 'Display / Hero'),
            ('heading', 'Headings'),
            ('body', 'Body Copy'),
            ('mono', 'Code / Monospace'),
        ],
        default='body',
        required=True,
    )
    font_family_css = fields.Char(required=True, default='Inter, "Segoe UI", system-ui, sans-serif')
    weights = fields.Char(default='400, 600, 700')
    import_url = fields.Char(string='Stylesheet / Google Fonts URL')
    specimen_text = fields.Char(default='The quick brown fox jumps over the lazy dog — 0123456789')
    usage_notes = fields.Char(translate=True)
    safe_font_family_css = fields.Char(compute='_compute_safe_font_family_css')

    @api.depends('font_family_css')
    def _compute_safe_font_family_css(self):
        for rec in self:
            rec.safe_font_family_css = _safe_css_font_family(rec.font_family_css)

    @api.constrains('import_url')
    def _check_import_url(self):
        for rec in self:
            val = (rec.import_url or '').strip()
            if val and (val.startswith('//') or not val.startswith(('https://', 'http://'))):
                raise ValidationError(_('Font stylesheet URL must start with https:// or http:// (got "%s").', val))


class BrandKitCopy(models.Model):
    _name = 'brand.kit.copy'
    _description = 'Approved Brand Copy Block'
    _order = 'sequence, id'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    title = fields.Char(required=True, translate=True)
    copy_type = fields.Selection(
        [
            ('legal_entity', 'Official Legal Entity'),
            ('tagline', 'Tagline / Slogan'),
            ('bio_short', 'Short Bio / Elevator Pitch'),
            ('bio_long', 'Long Bio / About'),
            ('boilerplate', 'Press Release Boilerplate'),
            ('dos_donts', "Brand Do's & Don'ts"),
            ('social_links', 'Official Social Links'),
        ],
        default='boilerplate',
        required=True,
    )
    content = fields.Text(required=True, translate=True)
    website_published = fields.Boolean(default=True, string='Show on Portal')


class BrandKitSignature(models.Model):
    _name = 'brand.kit.signature'
    _description = 'Executive Dynamic HTML Email Signature Template'
    _order = 'sequence, id'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    sequence = fields.Integer(default=10)
    name = fields.Char(required=True, translate=True)
    layout_style = fields.Selection(
        [
            ('classic_split', 'Classic Split-Column (MSO Safe)'),
            ('modern_card', 'Modern Card'),
            ('compact_bar', 'Compact Horizontal Bar'),
            ('minimal_clean', 'Minimalist Text-First'),
        ],
        default='classic_split',
        required=True,
    )
    theme = fields.Selection([('light', 'Light Background'), ('dark', 'Dark Background')], default='light', required=True)
    asset_id = fields.Many2one('brand.kit.asset', string='Default Logo / Animated GIF Asset')
    avatar_asset_id = fields.Many2one('brand.kit.asset', string='Profile Photo / Avatar Asset')
    avatar_url = fields.Char(string='External Profile Photo URL')
    badge_asset_id = fields.Many2one('brand.kit.asset', string='Trust / Certification Badge Asset')
    badge_url = fields.Char(string='External Badge Image URL')
    badge_verify_url = fields.Char(string='Badge Verification URL')
    badge_title = fields.Char(string='Badge Title / Tooltip')

    default_person_name = fields.Char(string='Default Full Name')
    default_job_title = fields.Char(string='Default Job Title')
    default_company_name = fields.Char(string='Default Company Name')
    default_email = fields.Char(string='Default Email')
    default_phone = fields.Char(string='Default Phone')
    default_website_url = fields.Char(string='Default Website URL')
    accent_color = fields.Char(default='#10b981')
    links_csv = fields.Char(
        string='Header Quick Links (Label|URL, ...)',
        help='Example: Shop|https://example.com/shop, Support|https://example.com/helpdesk',
    )
    social_links_csv = fields.Char(
        string='Social Badges (Platform|URL|Hex, ...)',
        help='Example: LinkedIn|https://linkedin.com/...|0A66C2, GitHub|https://github.com/...|181717, YouTube|https://youtube.com/...|FF0000',
    )
    cta_links_csv = fields.Char(
        string='Action CTA Links (Label|URL|Hex, ...)',
        help='Example: Schedule Briefing|https://...|059669, Explore Shop|https://...|10b981',
    )
    vision_label = fields.Char(default='Mission')
    vision_text = fields.Text(string='Mission / Tagline / Specializations')
    legal_notice = fields.Text(string='Confidentiality / Legal Notice')
    utm_campaign = fields.Char(string='UTM Campaign Slug', help='Example: coquicloud_sig')
    enable_utm = fields.Boolean(default=True, string='Append UTM Tracking')

    # Per-preset toggle defaults
    show_avatar = fields.Boolean(default=True, string='Show Profile Photo')
    show_logo = fields.Boolean(default=True, string='Show Brand / Animated Logo')
    show_badge = fields.Boolean(default=True, string='Show Trust Badge')
    show_phone = fields.Boolean(default=True, string='Show Phone')
    show_socials = fields.Boolean(default=True, string='Show Social Badges')
    show_vcard = fields.Boolean(default=True, string='Show Save Contact (.vcf)')
    show_ctas = fields.Boolean(default=True, string='Show Action CTAs')
    show_vision = fields.Boolean(default=True, string='Show Vision / Mission')
    show_legal = fields.Boolean(default=True, string='Show Confidentiality Notice')

    website_published = fields.Boolean(default=True, string='Show on Portal')
    standalone_url = fields.Char(compute='_compute_preview_html', string='Standalone Link')
    vcard_url = fields.Char(compute='_compute_preview_html', string='vCard URL')
    preview_html = fields.Html(compute='_compute_preview_html', sanitize=False)

    def _base_url(self):
        ICP = self.env['ir.config_parameter'].sudo()
        if hasattr(ICP, 'get_str'):
            return (ICP.get_param('web.base.url', '') or '').rstrip('/')
        return (ICP.get_param('web.base.url', '') or '').rstrip('/')

    def _resolve_asset_abs(self, asset, ext_url='', token=None):
        u = ''
        if asset:
            u = asset._portal_media_url(token=token)
        elif ext_url:
            u = ext_url.strip()
        if u.startswith('/'):
            base = self._base_url()
            u = f'{base}{u}' if base else u
        return u

    def _with_utm(self, url, enable_utm=None):
        u = (url or '').strip()
        if not u or not u.startswith(('http://', 'https://')):
            return u
        use_utm = self.enable_utm if enable_utm is None else enable_utm
        camp = (self.utm_campaign or '').strip()
        if not use_utm or not camp or 'utm_source=' in u:
            return u
        sep = '&' if '?' in u else '?'
        return f'{u}{sep}utm_source=email_signature&utm_medium=email&utm_campaign={re.sub(r"[^a-zA-Z0-9_-]+", "_", camp)}'

    @api.depends(
        'theme', 'layout_style', 'asset_id', 'avatar_asset_id', 'avatar_url',
        'badge_asset_id', 'badge_url', 'badge_verify_url', 'badge_title',
        'default_person_name', 'default_job_title', 'default_company_name',
        'default_email', 'default_phone', 'default_website_url', 'accent_color',
        'links_csv', 'social_links_csv', 'cta_links_csv', 'vision_label', 'vision_text',
        'legal_notice', 'utm_campaign', 'enable_utm',
        'show_avatar', 'show_logo', 'show_badge', 'show_phone', 'show_socials',
        'show_vcard', 'show_ctas', 'show_vision', 'show_legal',
    )
    def _compute_preview_html(self):
        for rec in self:
            rec.standalone_url = f'/brand-kit/signature/{rec.id}/view' if rec.id else ''
            rec.vcard_url = f'/brand-kit/signature/{rec.id}/vcard.vcf' if rec.id else ''
            rec.preview_html = Markup(rec.render_signature_html())

    def action_open_standalone_view(self):
        """Opens URL /brand-kit/signature/{...}/view."""
        self.ensure_one()
        return {'type': 'ir.actions.act_url', 'url': f'/brand-kit/signature/{self.id}/view', 'target': 'new'}

    def render_vcard_text(self, person=None, title=None, company=None, email=None, phone=None, website=None):
        self.ensure_one()
        fn = _clean_vcard_val((person if person is not None else self.default_person_name) or self.env.user.name or 'Contact')
        jt = _clean_vcard_val((title if title is not None else self.default_job_title) or '')
        org = _clean_vcard_val((company if company is not None else self.default_company_name) or self.kit_id.company_id.name or '')
        em = _clean_vcard_val((email if email is not None else self.default_email) or '')
        ph = _clean_vcard_val((phone if phone is not None else self.default_phone) or '')
        wb = _clean_vcard_val((website if website is not None else self.default_website_url) or '')
        lines = [
            'BEGIN:VCARD',
            'VERSION:3.0',
            f'FN:{fn}',
            f'N:{fn};;;;',
        ]
        if org:
            lines.append(f'ORG:{org}')
        if jt:
            lines.append(f'TITLE:{jt}')
        if ph:
            lines.append(f'TEL;TYPE=CELL:{ph}')
        if em:
            lines.append(f'EMAIL;TYPE=WORK,INTERNET:{em}')
        if wb:
            lines.append(f'URL:{wb}')
        lines.append('END:VCARD')
        return '\r\n'.join(lines) + '\r\n'

    def render_signature_html(
        self, person=None, title=None, company=None, email=None, phone=None, website=None,
        token=None, logo_url_override=None, layout_override=None, theme_override=None, flags=None,
    ):
        self.ensure_one()
        f = flags or {}
        def flag(k):
            return bool(f[k]) if k in f else bool(getattr(self, k, False))

        theme = theme_override or self.theme
        layout = layout_override or self.layout_style or 'classic_split'
        is_dark = theme == 'dark'
        bg = '#061c17' if is_dark else '#ffffff'
        fg = '#f8fafc' if is_dark else '#0f172a'
        sub = '#cbd5e1' if is_dark else '#334155'
        muted = '#94a3b8' if is_dark else '#64748b'
        accent = self.accent_color if _hex_to_rgb(self.accent_color) else ('#34d399' if is_dark else '#059669')
        border = accent if is_dark else '#cbd5e1'
        use_utm = flag('enable_utm')

        p_name = html.escape((person if person is not None else self.default_person_name) or self.env.user.name or '')
        p_title = html.escape((title if title is not None else self.default_job_title) or '')
        p_comp = html.escape((company if company is not None else self.default_company_name) or self.kit_id.company_id.name or '')
        p_email = ((email if email is not None else self.default_email) or '').strip()
        p_phone = ((phone if phone is not None else self.default_phone) or '').strip()
        p_web = ((website if website is not None else self.default_website_url) or '').strip()

        avatar_src = _safe_href(self._resolve_asset_abs(self.avatar_asset_id, self.avatar_url, token=token)) if flag('show_avatar') else ''
        raw_logo = logo_url_override if logo_url_override is not None else self._resolve_asset_abs(self.asset_id, '', token=token)
        logo_src = _safe_href(raw_logo) if flag('show_logo') else ''
        badge_src = _safe_href(self._resolve_asset_abs(self.badge_asset_id, self.badge_url, token=token)) if flag('show_badge') else ''
        badge_link = _safe_href(self._with_utm(self.badge_verify_url, use_utm)) if self.badge_verify_url else ''
        badge_alt = html.escape(self.badge_title or 'Verified Badge')

        left_parts = []
        if avatar_src:
            left_parts.append(f'<img src="{avatar_src}" alt="{p_name}" width="76" height="76" style="display:block;margin:0 auto 10px auto;border-radius:50%;border:3px solid {accent};object-fit:cover;" />')
        if logo_src:
            safe_w = _safe_href(self._with_utm(p_web, use_utm)) or '#'
            left_parts.append(f'<a href="{safe_w}" style="text-decoration:none;"><img src="{logo_src}" alt="{p_comp}" width="110" style="display:block;margin:0 auto 10px auto;border:0;border-radius:6px;" /></a>')
        if badge_src:
            b_img = f'<img src="{badge_src}" alt="{badge_alt}" width="64" height="64" style="display:block;margin:0 auto;border:0;" />'
            left_parts.append(f'<a href="{badge_link}" target="_blank" style="display:inline-block;text-decoration:none;">{b_img}</a>' if badge_link else b_img)

        contact_parts = []
        if p_phone and flag('show_phone'):
            tel = re.sub(r'[^0-9+]', '', p_phone)
            contact_parts.append(f'<strong style="color:{fg};">M:</strong> <a href="tel:{html.escape(tel, quote=True)}" style="color:{sub};text-decoration:none;">{html.escape(p_phone)}</a>')
        if p_email:
            contact_parts.append(f'<strong style="color:{fg};">E:</strong> <a href="mailto:{html.escape(p_email, quote=True)}" style="color:{accent};text-decoration:none;">{html.escape(p_email)}</a>')

        link_parts = []
        if p_web:
            safe_w = _safe_href(self._with_utm(p_web, use_utm))
            disp_w = html.escape(re.sub(r'^https?://', '', p_web).rstrip('/'))
            if safe_w:
                link_parts.append(f'<strong style="color:{fg};">W:</strong> <a href="{safe_w}" style="color:{accent};text-decoration:none;font-weight:600;">{disp_w}</a>')
        for item in (self.links_csv or '').split(','):
            item = item.strip()
            if '|' not in item:
                continue
            lbl, url = item.split('|', 1)
            safe_u = _safe_href(self._with_utm(url, use_utm))
            if lbl.strip() and safe_u:
                link_parts.append(f'<a href="{safe_u}" style="color:{accent};text-decoration:none;font-weight:600;">{html.escape(lbl.strip())}</a>')

        badge_pills = []
        if flag('show_socials'):
            for item in (self.social_links_csv or '').split(','):
                parts = [x.strip() for x in item.split('|')]
                if len(parts) >= 2:
                    lbl, url = parts[0], parts[1]
                    bhex = (parts[2] if len(parts) >= 3 else '10b981').lstrip('#')
                    if not re.match(r'^[0-9a-fA-F]{6}$', bhex):
                        bhex = '10b981'
                    safe_u = _safe_href(self._with_utm(url, use_utm))
                    if lbl and safe_u:
                        badge_pills.append(
                            f'<a href="{safe_u}" target="_blank" style="display:inline-block;margin:0 6px 4px 0;padding:3px 9px;border-radius:999px;background:#{bhex};color:#ffffff;font-size:11px;font-weight:700;text-decoration:none;">{html.escape(lbl)}</a>'
                        )
        if flag('show_vcard') and self.id:
            vc_href = _safe_href(f'{self._base_url()}/brand-kit/signature/{self.id}/vcard.vcf' if self._base_url() else f'/brand-kit/signature/{self.id}/vcard.vcf')
            badge_pills.append(
                f'<a href="{vc_href}" style="display:inline-block;margin:0 6px 4px 0;padding:3px 9px;border-radius:999px;background:#6366f1;color:#ffffff;font-size:11px;font-weight:700;text-decoration:none;">Save Contact (.vcf)</a>'
            )

        cta_lines = []
        if flag('show_ctas'):
            for item in (self.cta_links_csv or '').split(','):
                parts = [x.strip() for x in item.split('|')]
                if len(parts) >= 2:
                    lbl, url = parts[0], parts[1]
                    chex = parts[2] if len(parts) >= 3 and _hex_to_rgb(parts[2]) else accent
                    safe_u = _safe_href(self._with_utm(url, use_utm))
                    if lbl and safe_u:
                        cta_lines.append(f'<div style="margin-bottom:3px;"><a href="{safe_u}" target="_blank" style="font-size:12px;font-weight:700;color:{chex};text-decoration:none;">{html.escape(lbl)} &rarr;</a></div>')

        extra_blocks = []
        if (flag('show_vision') and self.vision_text) or (flag('show_legal') and self.legal_notice):
            eb = [f'<div style="border-top:1px solid {border};padding-top:8px;margin-top:8px;">']
            if flag('show_vision') and self.vision_text:
                eb.append(f'<p style="margin:0 0 4px 0;font-size:11px;line-height:1.4;color:{sub};"><strong style="color:{accent};">{html.escape(self.vision_label or "Mission")}:</strong> {html.escape(self.vision_text)}</p>')
            if flag('show_legal') and self.legal_notice:
                eb.append(f'<p style="margin:0;font-size:10px;line-height:1.3;color:{muted};">{html.escape(self.legal_notice)}</p>')
            eb.append('</div>')
            extra_blocks.append(''.join(eb))

        right_html = (
            f'<div style="margin:0 0 2px 0;font-size:17px;font-weight:800;color:{fg};">{p_name}</div>'
            + (f'<div style="margin:0 0 8px 0;font-size:13px;font-weight:600;color:{accent};">{p_title}{(" &bull; " + p_comp) if p_comp else ""}</div>' if p_title else f'<div style="margin:0 0 8px 0;font-size:13px;font-weight:600;color:{accent};">{p_comp}</div>')
            + (f'<div style="margin:0 0 3px 0;font-size:12px;color:{sub};">{" &nbsp;|&nbsp; ".join(contact_parts)}</div>' if contact_parts else '')
            + (f'<div style="margin:0 0 8px 0;font-size:12px;color:{sub};">{" &nbsp;|&nbsp; ".join(link_parts)}</div>' if link_parts else '')
            + (f'<div style="margin:0 0 8px 0;">{"".join(badge_pills)}</div>' if badge_pills else '')
            + (f'<div style="margin:0 0 4px 0;">{"".join(cta_lines)}</div>' if cta_lines else '')
            + ''.join(extra_blocks)
        )

        if layout == 'minimal_clean':
            inner = f'<tr><td style="padding:10px 14px;border-left:3px solid {accent};color:{fg};">{right_html}</td></tr>'
        elif layout == 'compact_bar':
            img_tag = f'<td valign="middle" style="padding:10px 12px 10px 14px;"><img src="{logo_src or avatar_src}" alt="{p_comp}" width="92" style="display:block;border:0;border-radius:6px;" /></td>' if (logo_src or avatar_src) else ''
            inner = f'<tr>{img_tag}<td valign="middle" style="padding:10px 14px;border-left:2px solid {accent};color:{fg};">{right_html}</td></tr>'
        else:
            # classic_split / modern_card
            left_td = (
                f'<td valign="top" align="center" width="128" style="width:128px;min-width:128px;padding:12px 16px 12px 12px;border-right:2px solid {accent};">'
                f'{"".join(left_parts)}</td>'
            ) if left_parts else ''
            inner = f'<tr>{left_td}<td valign="top" style="padding:12px 16px 12px 18px;color:{fg};">{right_html}</td></tr>'

        card_border = f'border:1px solid {border};border-radius:12px;' if layout == 'modern_card' or is_dark else ''
        return (
            '<!--[if mso]><table cellpadding="0" cellspacing="0" border="0" width="600" style="width:600px;"><tr><td><![endif]-->'
            f'<table cellpadding="0" cellspacing="0" border="0" width="100%" '
            f'style="font-family:Segoe UI,Arial,sans-serif;width:100%;max-width:600px;background:{bg};{card_border}'
            f'line-height:1.4;font-size:13px;color:{fg};mso-table-lspace:0pt;mso-table-rspace:0pt;">'
            f'{inner}</table>'
            '<!--[if mso]></td></tr></table><![endif]-->'
        )

    def action_apply_to_my_odoo_signature(self):
        """Effects: write; Client action 'display_notification'."""
        self.ensure_one()
        sig_html = self.render_signature_html(
            person=self.env.user.name,
            email=self.env.user.email or self.default_email,
        )
        self.env.user.sudo().write({'signature': Markup(sig_html)})
        return {
            'type': 'ir.actions.client',
            'tag': 'display_notification',
            'params': {
                'title': _('Email Signature Updated'),
                'message': _('Applied "%s" directly to your Odoo user signature.', self.name),
                'type': 'success',
                'sticky': False,
            },
        }


class BrandKitDownloadLog(models.Model):
    _name = 'brand.kit.download.log'
    _description = 'Brand Kit Privacy-Safe Usage Log'
    _order = 'create_date desc, id desc'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    asset_id = fields.Many2one('brand.kit.asset', ondelete='set null', index=True)
    action_type = fields.Selection(
        [
            ('page_view', 'Portal View'),
            ('download', 'Asset Download'),
            ('copy_url', 'Copy URL'),
            ('copy_html', 'Copy Signature HTML'),
            ('zip_bundle', 'Press Kit ZIP'),
            ('json_api', 'JSON Manifest'),
        ],
        required=True,
        default='download',
        index=True,
    )
    visitor_ip_hash = fields.Char(size=24, help='Truncated SHA-256 hash — zero raw IP PII stored.')
    referer_host = fields.Char()


class BrandKitRequest(models.Model):
    _name = 'brand.kit.request'
    _description = 'Brand Asset / Custom Format Request'
    _inherit = ['mail.thread', 'mail.activity.mixin']
    _order = 'create_date desc, id desc'

    kit_id = fields.Many2one('brand.kit', required=True, ondelete='cascade', index=True)
    requester_name = fields.Char(required=True, tracking=True)
    requester_email = fields.Char(required=True, tracking=True)
    requester_company = fields.Char()
    asset_needed = fields.Char(required=True, tracking=True)
    notes = fields.Text()
    state = fields.Selection(
        [('new', 'New'), ('in_progress', 'In Progress'), ('done', 'Delivered')],
        default='new',
        required=True,
        tracking=True,
    )
    crm_lead_id = fields.Integer(string='Linked CRM Lead ID', readonly=True)
    requester_ip_hash = fields.Char(size=24, index=True, readonly=True)

    def action_mark_in_progress(self):
        """Sets status to in_progress; effects: write."""
        self.write({'state': 'in_progress'})

    def action_mark_done(self):
        """Sets status to done; effects: write."""
        self.write({'state': 'done'})
