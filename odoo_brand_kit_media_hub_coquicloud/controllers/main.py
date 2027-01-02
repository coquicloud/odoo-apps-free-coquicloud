# -*- coding: utf-8 -*-
import base64
import hashlib
import io
import json
import mimetypes
import re
import zipfile
from datetime import timedelta
from urllib.parse import urlencode, urlparse

from odoo import fields, http, _
from odoo.http import request, Response
from werkzeug.utils import redirect

from ..models.brand_kit import _read_att_bytes
from ..models.res_config_settings import _icp_bool, _icp_get

_EMAIL_RX = re.compile(r'^[^@\s]+@[^@\s]+\.[^@\s]+$')


def _read_binary_field_bytes(val):
    """Return raw bytes from a fields.Binary value across Odoo 17/18/19/20 (incl. BinaryValue)."""
    if not val:
        return b''
    content = getattr(val, 'content', None)
    if content is not None:
        return content if isinstance(content, bytes) else bytes(content)
    if isinstance(val, (bytes, bytearray)):
        try:
            return base64.b64decode(val)
        except Exception:
            return bytes(val)
    if isinstance(val, str):
        return base64.b64decode(val.encode('ascii'))
    return b''


def _ip_hash(httprequest):
    ip = (httprequest.headers.get('CF-Connecting-IP') or httprequest.remote_addr or 'unknown').encode('utf-8')
    return hashlib.sha256(b'coquibrand-v1:' + ip).hexdigest()[:16]


def _referer_host(httprequest):
    ref = httprequest.headers.get('Referer') or ''
    if not ref:
        return ''
    try:
        return (urlparse(ref).hostname or '')[:120]
    except Exception:
        return ''


def _safe_filename(name, fallback='asset'):
    s = re.sub(r'[^A-Za-z0-9._-]+', '_', (name or fallback)).strip('_')
    return s or fallback


_DANGEROUS_INLINE_MIMES = {
    'text/html',
    'application/xhtml+xml',
    'text/javascript',
    'application/javascript',
    'text/xml',
    'application/xml',
}
_MAX_JSON_BODY_BYTES = 16384


def _is_safe_redirect_url(url):
    u = (url or '').strip()
    if not u or u.startswith('//'):
        return False
    return bool(u.startswith(('https://', 'http://')) or (u.startswith('/') and not u.startswith('//')))


def _cache_header(kit, max_age=3600):
    if kit and kit.access_mode == 'public':
        return f'public, max-age={int(max_age)}'
    return 'private, no-store'


def _login_redirect():
    target = request.httprequest.full_path.rstrip('?')
    return request.redirect('/web/login?' + urlencode({'redirect': target}))


def _build_qr_svg(data_text, fg='#0f172a', bg='#ffffff'):
    """Generate a pure-Python SVG QR code without any external API calls."""
    payload = (data_text or '').strip()[:600]
    if not payload:
        return ''
    safe_fg = fg if re.match(r'^#[0-9a-fA-F]{3,6}$', fg or '') else '#0f172a'
    safe_bg = bg if re.match(r'^#[0-9a-fA-F]{3,6}$', bg or '') else '#ffffff'

    # 1) Try `qrcode` library if installed
    try:
        import qrcode
        qr = qrcode.QRCode(
            version=None,
            error_correction=qrcode.constants.ERROR_CORRECT_M,
            box_size=1,
            border=2,
        )
        qr.add_data(payload)
        qr.make(fit=True)
        matrix = qr.get_matrix()
        size = len(matrix)
        rects = []
        for r_idx, row in enumerate(matrix):
            for c_idx, cell in enumerate(row):
                if cell:
                    rects.append(f'<rect x="{c_idx}" y="{r_idx}" width="1" height="1"/>')
        return (
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" shape-rendering="crispEdges">'
            f'<rect width="{size}" height="{size}" fill="{safe_bg}"/>'
            f'<g fill="{safe_fg}">{"".join(rects)}</g>'
            '</svg>'
        )
    except Exception:
        pass

    # 2) Fallback: reportlab QrCodeWidget (bundled with Odoo)
    try:
        from reportlab.graphics.barcode import qr as rl_qr
        widget = rl_qr.QrCodeWidget(payload, barLevel='M')
        bounds = widget.getBounds()
        bw = float(bounds[2] - bounds[0]) or 1.0
        bh = float(bounds[3] - bounds[1]) or 1.0
        qrw = widget.qr
        matrix = None
        if hasattr(qrw, 'modules') and qrw.modules:
            matrix = qrw.modules
        if matrix:
            border = 2
            n = len(matrix)
            size = n + border * 2
            rects = []
            for r_idx, row in enumerate(matrix):
                for c_idx, cell in enumerate(row):
                    if cell:
                        rects.append(f'<rect x="{c_idx + border}" y="{r_idx + border}" width="1" height="1"/>')
            return (
                f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {size} {size}" shape-rendering="crispEdges">'
                f'<rect width="{size}" height="{size}" fill="{safe_bg}"/>'
                f'<g fill="{safe_fg}">{"".join(rects)}</g>'
                '</svg>'
            )
        # Generic ReportLab shape draw fallback
        from reportlab.graphics.shapes import Drawing
        from reportlab.graphics import renderSVG
        d = Drawing(180, 180, transform=[180.0 / bw, 0, 0, 180.0 / bh, 0, 0])
        d.add(widget)
        raw_svg = renderSVG.drawToString(d)
        return raw_svg.decode('utf-8') if isinstance(raw_svg, bytes) else str(raw_svg)
    except Exception:
        return ''


def _sitemap_brand_kits(env, rule, qs):
    """Dynamically publish /brand-kit and public published kits to sitemap.xml.
    Token-protected, portal-only, and internal kits are strictly excluded."""
    try:
        if not _icp_bool(env, 'brand_kit.public_enabled', True):
            return
        if _icp_bool(env, 'brand_kit.require_login', False):
            return
        kits = env['brand.kit'].sudo().search([
            ('active', '=', True),
            ('website_published', '=', True),
            ('access_mode', '=', 'public'),
        ])
        if not kits:
            return
        if not qs or '/brand-kit'.startswith(qs) or qs in '/brand-kit':
            yield {'loc': '/brand-kit'}
        for kit in kits:
            loc = f'/brand-kit/{kit.slug}'
            if not qs or qs in loc:
                yield {
                    'loc': loc,
                    'lastmod': kit.write_date.date() if kit.write_date else None,
                }
    except Exception:
        return


class BrandKitController(http.Controller):

    def _is_internal_user(self):
        user = request.env.user
        return bool(user and not user._is_public() and user.has_group('base.group_user'))

    def _is_logged_in(self):
        user = request.env.user
        return bool(user and not user._is_public())

    def _base_url(self):
        ICP = request.env['ir.config_parameter'].sudo()
        if hasattr(ICP, 'get_str'):
            return (ICP.get_param('web.base.url', '') or '').rstrip('/')
        return (ICP.get_param('web.base.url', '') or '').rstrip('/')

    def _log_event(self, kit, action_type, asset=None):
        if not _icp_bool(request.env, 'brand_kit.enable_analytics', True):
            return
        try:
            request.env['brand.kit.download.log'].sudo().create({
                'kit_id': kit.id,
                'asset_id': asset.id if asset else False,
                'action_type': action_type,
                'visitor_ip_hash': _ip_hash(request.httprequest),
                'referer_host': _referer_host(request.httprequest),
            })
            if asset:
                now = fields.Datetime.now()
                if action_type == 'download':
                    asset.sudo().write({'download_count': asset.download_count + 1, 'last_accessed_at': now})
                elif action_type in ('copy_url', 'copy_html'):
                    asset.sudo().write({'copy_count': asset.copy_count + 1, 'last_accessed_at': now})
        except Exception:
            pass

    def _resolve_kit(self, slug=None):
        Kit = request.env['brand.kit'].sudo()
        if slug:
            return Kit.search([('slug', '=', slug), ('active', '=', True)], limit=1)
        def_id_raw = _icp_get(request.env, 'brand_kit.default_kit_id', '')
        if str(def_id_raw).isdigit():
            kit = Kit.browse(int(def_id_raw))
            if kit.exists() and kit.active:
                return kit
        return Kit.search([('is_default', '=', True), ('active', '=', True)], limit=1) or Kit.search([('active', '=', True)], limit=1)

    def _check_access(self, kit, token=None):
        """Returns tuple (allowed: bool, status_code: int, admin_notice: str)."""
        is_internal = self._is_internal_user()
        public_enabled = _icp_bool(request.env, 'brand_kit.public_enabled', True)
        global_login = _icp_bool(request.env, 'brand_kit.require_login', False)

        if not kit:
            return False, 404, ''

        if not public_enabled:
            if is_internal:
                return True, 200, _('Public Web Display is currently OFF in Settings. Only internal staff can preview this portal.')
            return False, 404, ''

        if not kit.website_published:
            if is_internal:
                return True, 200, _('This Brand Kit is unpublished. Only internal staff can preview it.')
            return False, 404, ''

        if global_login and not self._is_logged_in():
            return False, 401, ''

        mode = kit.access_mode
        if mode == 'public':
            return True, 200, ''
        if mode == 'token':
            if is_internal or kit.is_token_valid(token):
                return True, 200, '' if kit.is_token_valid(token) else _('Previewing token-protected kit as internal staff.')
            return False, 403, ''
        if mode == 'portal':
            if self._is_logged_in():
                return True, 200, ''
            return False, 401, ''
        if mode == 'internal':
            if is_internal:
                return True, 200, _('Internal-only kit — visible to back-office staff only.')
            return False, 403, ''
        return False, 403, ''

    @http.route(['/brand-kit', '/brand-kit/<string:slug>'], type='http', auth='public', website=True, sitemap=_sitemap_brand_kits)
    def portal_view(self, slug=None, token=None, **kw):
        kit = self._resolve_kit(slug)
        allowed, code, admin_notice = self._check_access(kit, token=token)
        if not allowed:
            if code == 401:
                return _login_redirect()
            if code == 403:
                return request.render('odoo_brand_kit_media_hub_coquicloud.brand_kit_access_denied', {'kit': kit}, status=403)
            return request.not_found()

        self._log_event(kit, 'page_view')

        published_assets = kit.asset_ids.filtered(
            lambda a: a.website_published and a.state == 'approved' and a.category_id.active
        ).sorted(lambda a: (a.category_id.sequence, a.sequence, a.id))

        # Group into ordered category tabs (only categories with published assets)
        tab_map = {}
        tab_order = []
        for asset in published_assets:
            cat = asset.category_id
            if not cat.show_in_tabs:
                continue
            if cat.id not in tab_map:
                tab_map[cat.id] = {'category': cat, 'assets': []}
                tab_order.append(cat.id)
            tab_map[cat.id]['assets'].append(asset)

        asset_tabs = [tab_map[cid] for cid in tab_order]
        colors = kit.color_ids.sorted(lambda x: (x.sequence, x.id))
        fonts = kit.font_ids.sorted(lambda x: (x.sequence, x.id))
        copies = kit.copy_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
        signatures = kit.signature_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
        banner_presets = kit.banner_preset_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
        card_templates = kit.card_template_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
        letterheads = kit.letterhead_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
        guideline_rules = kit.guideline_rule_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.category, x.rule_type, x.sequence, x.id))
        do_rules = guideline_rules.filtered(lambda r: r.rule_type == 'do')
        dont_rules = guideline_rules.filtered(lambda r: r.rule_type == 'dont')
        primary_hex, secondary_hex = kit._get_brand_primary_secondary()

        has_identity_tab = bool(kit.show_identity_tab and (colors or fonts or copies or guideline_rules))
        has_signatures_tab = bool(kit.show_signature_tab and signatures)
        has_banners_tab = bool(kit.show_banners_tab and banner_presets)
        has_cards_tab = bool(kit.show_cards_tab and card_templates)
        has_letterheads_tab = bool(kit.show_letterheads_tab and letterheads)
        design_tokens_enabled = bool(kit.allow_design_tokens)

        # Pick default active tab
        default_tab = ''
        if asset_tabs:
            default_tab = f"cat-{asset_tabs[0]['category'].code}"
        elif has_identity_tab:
            default_tab = 'identity'
        elif has_banners_tab:
            default_tab = 'banners'
        elif has_cards_tab:
            default_tab = 'cards'
        elif has_letterheads_tab:
            default_tab = 'letterheads'
        elif has_signatures_tab:
            default_tab = 'signatures'

        zip_enabled = kit.allow_zip_bundle and _icp_bool(request.env, 'brand_kit.allow_zip_bundle', True)
        json_enabled = kit.allow_json_api and _icp_bool(request.env, 'brand_kit.allow_json_api', True)
        req_enabled = kit.allow_asset_requests and _icp_bool(request.env, 'brand_kit.allow_asset_requests', True)
        show_attr = _icp_bool(request.env, 'brand_kit.show_attribution', True)
        token_q = f'?token={token}' if (token and kit.access_mode == 'token') else ''

        # Public multi-kit switcher
        public_kits = request.env['brand.kit'].sudo().search([
            ('active', '=', True),
            ('website_published', '=', True),
            ('access_mode', '=', 'public'),
        ]).sorted(lambda k: (0 if k.is_default else 1, k.sequence, k.name or ''))

        # Theme & Day/Night initial state
        selected_theme = kit.theme or _icp_get(request.env, 'brand_kit.default_theme', 'executive_light')
        initial_mode = 'day' if selected_theme == 'executive_light' else 'night'

        # SEO: canonical URL & Open Graph image
        base = self._base_url()
        canonical_url = f'{base}/brand-kit/{kit.slug}' if base else f'/brand-kit/{kit.slug}'
        og_asset = published_assets.filtered(lambda a: a.media_type in ('image', 'badge_alpha', 'svg', 'webp', 'gif'))[:1]
        og_image = ''
        if og_asset:
            raw_og = og_asset._portal_media_url(token=token if kit.access_mode == 'token' else None)
            if raw_og.startswith('/'):
                og_image = f'{base}{raw_og}' if base else raw_og
            elif raw_og.startswith(('https://', 'http://')):
                og_image = raw_og

        font_imports = [f.import_url for f in fonts if f.import_url and f.import_url.startswith(('https://', 'http://'))]
        logo_candidates = published_assets.filtered(lambda a: a.media_type in ('image', 'gif', 'webp', 'svg', 'badge_alpha'))

        resp = request.render('odoo_brand_kit_media_hub_coquicloud.brand_kit_portal_page', {
            'kit': kit,
            'public_kits': public_kits,
            'asset_tabs': asset_tabs,
            'logo_candidates': logo_candidates,
            'logo_assets_for_studio': logo_candidates,
            'total_assets': len(published_assets),
            'colors': colors,
            'fonts': fonts,
            'font_imports': font_imports,
            'copies': copies,
            'signatures': signatures,
            'banner_presets': banner_presets,
            'card_templates': card_templates,
            'letterheads': letterheads,
            'guideline_rules': guideline_rules,
            'do_rules': do_rules,
            'dont_rules': dont_rules,
            'primary_hex': primary_hex,
            'secondary_hex': secondary_hex,
            'has_identity_tab': has_identity_tab,
            'has_signatures_tab': has_signatures_tab,
            'has_banners_tab': has_banners_tab,
            'has_cards_tab': has_cards_tab,
            'has_letterheads_tab': has_letterheads_tab,
            'design_tokens_enabled': design_tokens_enabled,
            'default_company_email': kit.company_id.email or '',
            'default_company_phone': kit.company_id.phone or '',
            'default_company_website': kit.company_id.website or '',
            'default_company_address': kit._format_company_address(),
            'default_tab': default_tab,
            'zip_enabled': zip_enabled,
            'json_enabled': json_enabled,
            'req_enabled': req_enabled,
            'show_attr': show_attr,
            'admin_notice': admin_notice,
            'token': token or '',
            'token_q': token_q,
            'theme_class': f'bk-theme-{selected_theme}',
            'initial_mode': initial_mode,
            'canonical_url': canonical_url,
            'og_image': og_image,
        })
        if kit.access_mode == 'token':
            resp.headers['Referrer-Policy'] = 'no-referrer'
            resp.headers['Cache-Control'] = 'private, no-store'
        return resp

    @http.route('/brand-kit/asset/<int:asset_id>/media', type='http', auth='public', website=True, sitemap=False)
    def asset_media(self, asset_id, token=None, **kw):
        asset = request.env['brand.kit.asset'].sudo().browse(asset_id)
        if not asset.exists():
            return request.not_found()
        allowed, code, _notice = self._check_access(asset.kit_id, token=token)
        if not allowed or (not asset.website_published and not self._is_internal_user()):
            return Response(status=403 if code == 403 else 404)
        if asset.storage_mode == 'external_url' and asset.external_url:
            target = asset._append_cache_ver(asset.external_url.strip())
            if not _is_safe_redirect_url(target):
                return request.not_found()
            return redirect(target, code=302)
        if not asset.attachment_id:
            return request.not_found()
        att = asset.attachment_id.sudo()
        raw = _read_att_bytes(att)
        total = len(raw)
        ctype = att.mimetype or mimetypes.guess_type(att.name or '')[0] or 'application/octet-stream'
        base_ctype = ctype.split(';', 1)[0].strip().lower()
        cache_ctl = _cache_header(asset.kit_id, 3600)
        extra_headers = [('X-Content-Type-Options', 'nosniff')]
        if base_ctype in _DANGEROUS_INLINE_MIMES:
            fname = _safe_filename(att.name or asset.file_name or asset.name)
            return Response(raw, headers=[
                ('Content-Type', 'application/octet-stream'),
                ('Content-Disposition', f'attachment; filename="{fname}"'),
                ('Content-Length', str(total)),
                ('Cache-Control', cache_ctl),
                ('X-Content-Type-Options', 'nosniff'),
            ])
        if base_ctype == 'image/svg+xml':
            extra_headers.append(('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; sandbox"))
        range_hdr = request.httprequest.headers.get('Range') or ''
        if range_hdr.startswith('bytes='):
            try:
                spec = range_hdr.split('=', 1)[1].split(',', 1)[0].strip()
                s_part, e_part = spec.split('-', 1)
                if s_part == '':
                    length = int(e_part)
                    start = max(0, total - length)
                    end = total - 1
                else:
                    start = int(s_part)
                    end = int(e_part) if e_part != '' else total - 1
                start = max(0, start)
                end = min(total - 1, end)
                if start <= end and total > 0:
                    chunk = raw[start:end + 1]
                    return Response(chunk, status=206, headers=[
                        ('Content-Type', ctype),
                        ('Content-Length', str(len(chunk))),
                        ('Content-Range', f'bytes {start}-{end}/{total}'),
                        ('Accept-Ranges', 'bytes'),
                        ('Cache-Control', cache_ctl),
                    ] + extra_headers)
                return Response(status=416, headers=[('Content-Range', f'bytes */{total}'), ('X-Content-Type-Options', 'nosniff')])
            except Exception:
                pass
        return Response(raw, headers=[
            ('Content-Type', ctype),
            ('Content-Length', str(total)),
            ('Accept-Ranges', 'bytes'),
            ('Cache-Control', cache_ctl),
        ] + extra_headers)

    @http.route('/brand-kit/asset/<int:asset_id>/download', type='http', auth='public', website=True, sitemap=False)
    def asset_download(self, asset_id, variant='primary', token=None, **kw):
        asset = request.env['brand.kit.asset'].sudo().browse(asset_id)
        if not asset.exists():
            return request.not_found()
        allowed, code, _notice = self._check_access(asset.kit_id, token=token)
        if not allowed or (not asset.website_published and not self._is_internal_user()):
            return Response(status=403 if code == 403 else 404)

        self._log_event(asset.kit_id, 'download', asset=asset)

        if variant == 'secondary':
            if asset.secondary_attachment_id:
                att = asset.secondary_attachment_id.sudo()
                raw = _read_att_bytes(att)
                fname = _safe_filename(att.name or asset.secondary_file_name or f'{asset.name}_alt')
                return Response(raw, headers=[
                    ('Content-Type', att.mimetype or 'application/octet-stream'),
                    ('Content-Disposition', f'attachment; filename="{fname}"'),
                    ('Content-Length', str(len(raw))),
                    ('Cache-Control', _cache_header(asset.kit_id, 3600)),
                    ('X-Content-Type-Options', 'nosniff'),
                ])
            if asset.secondary_url:
                target = asset._append_cache_ver(asset.secondary_url.strip())
                if not _is_safe_redirect_url(target):
                    return request.not_found()
                return redirect(target, code=302)
            return request.not_found()

        if asset.storage_mode == 'external_url' and asset.external_url:
            target = asset._append_cache_ver(asset.external_url.strip())
            if not _is_safe_redirect_url(target):
                return request.not_found()
            return redirect(target, code=302)
        if not asset.attachment_id:
            return request.not_found()
        att = asset.attachment_id.sudo()
        raw = _read_att_bytes(att)
        fname = _safe_filename(att.name or asset.file_name or asset.name)
        return Response(raw, headers=[
            ('Content-Type', att.mimetype or 'application/octet-stream'),
            ('Content-Disposition', f'attachment; filename="{fname}"'),
            ('Content-Length', str(len(raw))),
            ('Cache-Control', _cache_header(asset.kit_id, 3600)),
            ('X-Content-Type-Options', 'nosniff'),
        ])

    @http.route('/brand-kit/<string:slug>/manifest.json', type='http', auth='public', website=True, sitemap=False)
    def manifest_json(self, slug, token=None, **kw):
        if not _icp_bool(request.env, 'brand_kit.allow_json_api', True):
            return request.not_found()
        kit = self._resolve_kit(slug)
        allowed, code, _notice = self._check_access(kit, token=token)
        if not allowed or not kit.allow_json_api:
            return Response(json.dumps({'error': 'access_denied' if code == 403 else 'not_found'}),
                            status=403 if code == 403 else 404,
                            content_type='application/json')
        self._log_event(kit, 'json_api')
        payload = kit.get_public_manifest(token=token if kit.access_mode == 'token' else None)
        return Response(json.dumps(payload, indent=2), headers=[
            ('Content-Type', 'application/json; charset=utf-8'),
            ('Cache-Control', _cache_header(kit, 300)),
            ('X-Content-Type-Options', 'nosniff'),
        ])

    @http.route('/brand-kit/<string:slug>/press-kit.zip', type='http', auth='public', website=True, sitemap=False)
    def press_kit_zip(self, slug, token=None, **kw):
        if not _icp_bool(request.env, 'brand_kit.allow_zip_bundle', True):
            return request.not_found()
        kit = self._resolve_kit(slug)
        allowed, code, _notice = self._check_access(kit, token=token)
        if not allowed or not kit.allow_zip_bundle:
            return Response(status=403 if code == 403 else 404)

        self._log_event(kit, 'zip_bundle')
        try:
            max_mb = max(1, int(_icp_get(request.env, 'brand_kit.zip_max_mb', '25') or 25))
        except Exception:
            max_mb = 25
        max_bytes = max_mb * 1024 * 1024
        base = self._base_url()

        buf = io.BytesIO()
        md_lines = [
            f'# {kit.name}',
            '',
            f'**Organization:** {kit.company_id.name}',
        ]
        if kit.tagline:
            md_lines.append(f'**Tagline:** {kit.tagline}')
        if kit.description:
            md_lines.extend(['', kit.description])

        if kit.color_ids:
            md_lines.extend(['', '## Color Palette', ''])
            for c in kit.color_ids.sorted(lambda x: (x.sequence, x.id)):
                cmyk_part = f' | `{c.cmyk_value}`' if c.cmyk_value else ''
                pms_part = f' | {c.pantone_code}' if c.pantone_code else ''
                md_lines.append(f'- **{c.name}** ({c.role}): `{c.hex_code}` | `{c.rgb_value}`{cmyk_part}{pms_part} | WCAG vs White: {c.contrast_white}:1 | vs Black: {c.contrast_black}:1')

        if kit.font_ids:
            md_lines.extend(['', '## Typography', ''])
            for f in kit.font_ids.sorted(lambda x: (x.sequence, x.id)):
                md_lines.append(f'- **{f.name}** ({f.role}): `{f.font_family_css}` (weights: {f.weights or "400"})')

        pub_rules = kit.guideline_rule_ids.filtered(lambda r: r.website_published).sorted(lambda x: (x.category, x.rule_type, x.sequence, x.id))
        if pub_rules:
            md_lines.extend(['', "## Brand Guidelines (Do's & Don'ts)", ''])
            for r in pub_rules:
                prefix = 'DO' if r.rule_type == 'do' else "DON'T"
                md_lines.append(f'- **[{prefix} • {r.category.title()}] {r.title}:** {r.description or ""}')

        if kit.copy_ids:
            md_lines.extend(['', '## Approved Copy', ''])
            for cp in kit.copy_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id)):
                md_lines.extend([f'### {cp.title}', '', cp.content or '', ''])

        published_assets = kit.asset_ids.filtered(lambda a: a.website_published and a.state == 'approved')
        ext_lines = []
        large_lines = []
        tok_param = token if kit.access_mode == 'token' else None
        with zipfile.ZipFile(buf, 'w', zipfile.ZIP_DEFLATED) as zf:
            for a in published_assets:
                folder = _safe_filename(a.category_id.code or 'assets')
                if a.storage_mode == 'attachment' and a.attachment_id:
                    att = a.attachment_id.sudo()
                    if (att.file_size or 0) > max_bytes:
                        dl_rel = a._portal_download_url(token=tok_param)
                        full_dl = f'{base}{dl_rel}' if (base and dl_rel.startswith('/')) else dl_rel
                        large_lines.append(f'- **{a.name}** ({a.category_id.name}, {round((att.file_size or 0) / (1024 * 1024), 1)} MB): {full_dl}')
                        continue
                    raw = _read_att_bytes(att)
                    if len(raw) > max_bytes:
                        dl_rel = a._portal_download_url(token=tok_param)
                        full_dl = f'{base}{dl_rel}' if (base and dl_rel.startswith('/')) else dl_rel
                        large_lines.append(f'- **{a.name}** ({a.category_id.name}, {round(len(raw) / (1024 * 1024), 1)} MB): {full_dl}')
                        continue
                    fname = _safe_filename(att.name or a.file_name or a.name)
                    zf.writestr(f'{folder}/{fname}', raw)
                elif a.external_url:
                    ext_lines.append(f'- **{a.name}** ({a.category_id.name}): {a._append_cache_ver(a.external_url.strip())}')
                    if a.secondary_url:
                        ext_lines.append(f'  - {a.secondary_label or "Alternate"}: {a._append_cache_ver(a.secondary_url.strip())}')
            if kit.allow_design_tokens:
                zf.writestr('design_tokens.css', kit.get_design_tokens_css().encode('utf-8'))
                zf.writestr('design_tokens.json', json.dumps(kit.get_design_tokens_json(), indent=2).encode('utf-8'))
            for lh in kit.letterhead_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id)):
                if lh.design_mode == 'custom_upload' and lh.custom_file:
                    raw_lh = _read_binary_field_bytes(lh.custom_file)
                    if raw_lh and len(raw_lh) <= max_bytes:
                        lh_fname = _safe_filename(lh.custom_filename or f'{lh.name}.pdf', fallback=f'letterhead_{lh.id}.pdf')
                        zf.writestr(f'letterheads/{lh_fname}', raw_lh)
                    continue
                lh_fname = _safe_filename(lh.name or f'letterhead_{lh.id}', fallback=f'letterhead_{lh.id}')
                if not lh_fname.lower().endswith('.html'):
                    lh_fname += '.html'
                zf.writestr(f'letterheads/{lh_fname}', lh.render_letterhead_html(token=tok_param).encode('utf-8'))
            for ct in kit.card_template_ids.filtered(lambda x: x.website_published and x.design_mode == 'custom_upload').sorted(lambda x: (x.sequence, x.id)):
                for side_field, fname_field, fallback_ext in (
                    ('custom_front_image', 'custom_front_filename', 'front.png'),
                    ('custom_back_image', 'custom_back_filename', 'back.png'),
                    ('custom_print_pdf', 'custom_print_pdf_filename', 'print.pdf'),
                ):
                    b_val = getattr(ct, side_field, False)
                    if b_val:
                        raw_ct = _read_binary_field_bytes(b_val)
                        if raw_ct and len(raw_ct) <= max_bytes:
                            ct_fname = _safe_filename(getattr(ct, fname_field, '') or f'{ct.name}_{fallback_ext}', fallback=f'card_{ct.id}_{fallback_ext}')
                            zf.writestr(f'cards/{ct_fname}', raw_ct)
            for bn in kit.banner_preset_ids.filtered(lambda x: x.website_published and x.design_mode == 'custom_upload').sorted(lambda x: (x.sequence, x.id)):
                if bn.custom_banner_image:
                    raw_bn = _read_binary_field_bytes(bn.custom_banner_image)
                    if raw_bn and len(raw_bn) <= max_bytes:
                        bn_fname = _safe_filename(bn.custom_banner_filename or f'{bn.name}.png', fallback=f'banner_{bn.id}.png')
                        zf.writestr(f'banners/{bn_fname}', raw_bn)
            if ext_lines:
                md_lines.extend(['', '## Hosted / CDN Media Links', ''] + ext_lines)
            if large_lines:
                md_lines.extend(['', f'## Large / Hosted Media Links (> {max_mb} MB — Direct Download)', ''] + large_lines)
            zf.writestr('BRAND_GUIDELINES.md', '\n'.join(md_lines).encode('utf-8'))

        data = buf.getvalue()
        zname = _safe_filename(f'{kit.slug}_press_kit.zip')
        return Response(data, headers=[
            ('Content-Type', 'application/zip'),
            ('Content-Disposition', f'attachment; filename="{zname}"'),
            ('Content-Length', str(len(data))),
            ('Cache-Control', _cache_header(kit, 300)),
            ('X-Content-Type-Options', 'nosniff'),
        ])

    @http.route('/brand-kit/api/track', type='http', auth='public', website=True, csrf=False, methods=['POST'])
    def api_track(self, **kw):
        raw_data = request.httprequest.data or b'{}'
        if len(raw_data) > _MAX_JSON_BODY_BYTES:
            return Response(json.dumps({'ok': False, 'error': 'Payload too large.'}), status=413, content_type='application/json')
        try:
            body = json.loads(raw_data.decode('utf-8'))
        except Exception:
            return Response(json.dumps({'ok': False}), status=400, content_type='application/json')
        kit_id = body.get('kit_id')
        asset_id = body.get('asset_id')
        action = body.get('action')
        if action not in ('copy_url', 'copy_html', 'download'):
            return Response(json.dumps({'ok': False}), status=400, content_type='application/json')
        kit = request.env['brand.kit'].sudo().browse(int(kit_id)) if str(kit_id).isdigit() else request.env['brand.kit']
        asset = request.env['brand.kit.asset'].sudo().browse(int(asset_id)) if str(asset_id).isdigit() else None
        if kit.exists():
            allowed, _code, _n = self._check_access(kit, token=body.get('token'))
            if allowed:
                ip_h = _ip_hash(request.httprequest)
                window_start = fields.Datetime.now() - timedelta(seconds=60)
                recent = request.env['brand.kit.download.log'].sudo().search_count([
                    ('visitor_ip_hash', '=', ip_h),
                    ('create_date', '>=', window_start),
                ])
                if recent >= 60:
                    return Response(json.dumps({'ok': True, 'throttled': True}), content_type='application/json')
                self._log_event(kit, action, asset=(asset if asset and asset.exists() and asset.kit_id.id == kit.id else None))
                return Response(json.dumps({'ok': True}), content_type='application/json')
        return Response(json.dumps({'ok': False}), status=403, content_type='application/json')

    @http.route('/brand-kit/api/request', type='http', auth='public', website=True, csrf=False, methods=['POST'])
    def api_request(self, **kw):
        if not _icp_bool(request.env, 'brand_kit.allow_asset_requests', True):
            return Response(json.dumps({'ok': False, 'error': 'Requests are disabled.'}), status=403, content_type='application/json')
        raw_data = request.httprequest.data or b'{}'
        if len(raw_data) > _MAX_JSON_BODY_BYTES:
            return Response(json.dumps({'ok': False, 'error': 'Payload too large.'}), status=413, content_type='application/json')
        try:
            body = json.loads(raw_data.decode('utf-8'))
        except Exception:
            return Response(json.dumps({'ok': False, 'error': 'Invalid JSON payload.'}), status=400, content_type='application/json')

        # Silent honeypot drop for bots
        if (body.get('website_hp') or '').strip():
            return Response(json.dumps({'ok': True}), content_type='application/json')

        kit_id = body.get('kit_id')
        kit = request.env['brand.kit'].sudo().browse(int(kit_id)) if str(kit_id).isdigit() else None
        if not kit or not kit.exists() or not kit.allow_asset_requests:
            return Response(json.dumps({'ok': False, 'error': 'Brand kit not found or requests disabled.'}), status=404, content_type='application/json')
        allowed, _code, _n = self._check_access(kit, token=body.get('token'))
        if not allowed:
            return Response(json.dumps({'ok': False, 'error': 'Access denied.'}), status=403, content_type='application/json')

        ip_h = _ip_hash(request.httprequest)
        window_start = fields.Datetime.now() - timedelta(minutes=60)
        recent_count = request.env['brand.kit.request'].sudo().search_count([
            ('requester_ip_hash', '=', ip_h),
            ('create_date', '>=', window_start),
        ])
        if recent_count >= 5:
            return Response(json.dumps({'ok': False, 'error': 'Too many requests. Please try again later.'}), status=429, content_type='application/json')

        name = (body.get('name') or '').strip()
        email = (body.get('email') or '').strip()
        company = (body.get('company') or '').strip()
        asset_needed = (body.get('asset_needed') or '').strip()
        notes = (body.get('notes') or '').strip()
        if not name or not email or not asset_needed:
            return Response(json.dumps({'ok': False, 'error': 'Name, email, and requested asset are required.'}), status=400, content_type='application/json')
        if not _EMAIL_RX.match(email):
            return Response(json.dumps({'ok': False, 'error': 'Please enter a valid email address.'}), status=400, content_type='application/json')

        req_rec = request.env['brand.kit.request'].sudo().create({
            'kit_id': kit.id,
            'requester_name': name[:160],
            'requester_email': email[:160],
            'requester_company': company[:160],
            'asset_needed': asset_needed[:240],
            'notes': notes[:2000],
            'requester_ip_hash': ip_h,
        })
        if _icp_bool(request.env, 'brand_kit.create_crm_lead', False) and 'crm.lead' in request.env:
            try:
                lead = request.env['crm.lead'].sudo().create({
                    'name': f'[Brand Kit Request] {asset_needed[:120]} — {name}',
                    'contact_name': name,
                    'email_from': email,
                    'partner_name': company or False,
                    'description': f'Brand Kit: {kit.name}\nAsset Needed: {asset_needed}\n\n{notes}',
                })
                req_rec.write({'crm_lead_id': lead.id})
            except Exception:
                pass
        return Response(json.dumps({'ok': True, 'id': req_rec.id}), content_type='application/json')

    @http.route('/brand-kit/signature/<int:sig_id>/view', type='http', auth='public', website=True, sitemap=False)
    def signature_standalone_view(self, sig_id, token=None, **kw):
        sig = request.env['brand.kit.signature'].sudo().browse(sig_id)
        if not sig.exists() or not sig.website_published:
            return request.not_found()
        allowed, code, _notice = self._check_access(sig.kit_id, token=token)
        if not allowed:
            if code == 401:
                return _login_redirect()
            return request.render('odoo_brand_kit_media_hub_coquicloud.brand_kit_access_denied', {'kit': sig.kit_id}, status=403)
        self._log_event(sig.kit_id, 'page_view')
        resp = request.render('odoo_brand_kit_media_hub_coquicloud.brand_kit_signature_standalone', {
            'sig': sig,
            'kit': sig.kit_id,
            'rendered_sig': sig.render_signature_html(token=token if sig.kit_id.access_mode == 'token' else None),
            'token': token or '',
        })
        if sig.kit_id.access_mode == 'token':
            resp.headers['Referrer-Policy'] = 'no-referrer'
            resp.headers['Cache-Control'] = 'private, no-store'
        return resp

    @http.route('/brand-kit/signature/<int:sig_id>/vcard.vcf', type='http', auth='public', website=True, sitemap=False)
    def signature_vcard(self, sig_id, token=None, name=None, title=None, company=None, email=None, phone=None, website=None, **kw):
        sig = request.env['brand.kit.signature'].sudo().browse(sig_id)
        if not sig.exists() or not sig.website_published:
            return request.not_found()
        allowed, code, _notice = self._check_access(sig.kit_id, token=token)
        if not allowed:
            return Response(status=403 if code == 403 else 404)
        vcf = sig.render_vcard_text(
            person=name, title=title, company=company, email=email, phone=phone, website=website,
        ).encode('utf-8')
        fname = _safe_filename((name or sig.default_person_name or 'contact') + '.vcf', fallback='contact.vcf')
        return Response(vcf, headers=[
            ('Content-Type', 'text/vcard; charset=utf-8'),
            ('Content-Disposition', f'attachment; filename="{fname}"'),
            ('Content-Length', str(len(vcf))),
            ('Cache-Control', _cache_header(sig.kit_id, 300)),
            ('X-Content-Type-Options', 'nosniff'),
        ])

    @http.route('/brand-kit/<string:slug>/tokens.css', type='http', auth='public', website=True, sitemap=False)
    def design_tokens_css(self, slug, token=None, **kw):
        kit = self._resolve_kit(slug)
        allowed, code, _notice = self._check_access(kit, token=token)
        if not allowed or not kit.allow_design_tokens:
            return Response(status=403 if code == 403 else 404)
        css_body = kit.get_design_tokens_css().encode('utf-8')
        return Response(css_body, headers=[
            ('Content-Type', 'text/css; charset=utf-8'),
            ('Cache-Control', _cache_header(kit, 300)),
            ('X-Content-Type-Options', 'nosniff'),
            ('Content-Length', str(len(css_body))),
        ])

    @http.route('/brand-kit/<string:slug>/tokens.json', type='http', auth='public', website=True, sitemap=False)
    def design_tokens_json(self, slug, token=None, **kw):
        kit = self._resolve_kit(slug)
        allowed, code, _notice = self._check_access(kit, token=token)
        if not allowed or not kit.allow_design_tokens:
            return Response(json.dumps({'error': 'access_denied' if code == 403 else 'not_found'}),
                            status=403 if code == 403 else 404,
                            content_type='application/json')
        payload = json.dumps(kit.get_design_tokens_json(), indent=2).encode('utf-8')
        return Response(payload, headers=[
            ('Content-Type', 'application/json; charset=utf-8'),
            ('Cache-Control', _cache_header(kit, 300)),
            ('X-Content-Type-Options', 'nosniff'),
            ('Content-Length', str(len(payload))),
        ])

    @http.route('/brand-kit/<string:slug>/brand-book', type='http', auth='public', website=True, sitemap=False)
    def brand_book_view(self, slug, token=None, **kw):
        kit = self._resolve_kit(slug)
        allowed, code, _notice = self._check_access(kit, token=token)
        if not allowed or not kit.allow_design_tokens:
            if code == 401:
                return _login_redirect()
            if code == 403:
                return request.render('odoo_brand_kit_media_hub_coquicloud.brand_kit_access_denied', {'kit': kit}, status=403)
            return request.not_found()
        self._log_event(kit, 'page_view')
        colors = kit.color_ids.sorted(lambda x: (x.sequence, x.id))
        fonts = kit.font_ids.sorted(lambda x: (x.sequence, x.id))
        copies = kit.copy_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id))
        rules = kit.guideline_rule_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.category, x.rule_type, x.sequence, x.id))
        published_assets = kit.asset_ids.filtered(
            lambda a: a.website_published and a.state == 'approved' and a.category_id.active
        ).sorted(lambda a: (a.category_id.sequence, a.sequence, a.id))
        logo_assets = published_assets.filtered(lambda a: a.category_id.code == 'logos' or a.media_type in ('badge_alpha', 'svg', 'image'))
        primary_hex, secondary_hex = kit._get_brand_primary_secondary()
        font_imports = [f.import_url for f in fonts if f.import_url and f.import_url.startswith(('https://', 'http://'))]
        token_q = f'?token={token}' if (token and kit.access_mode == 'token') else ''
        resp = request.render('odoo_brand_kit_media_hub_coquicloud.brand_kit_brand_book', {
            'kit': kit,
            'colors': colors,
            'fonts': fonts,
            'font_imports': font_imports,
            'copies': copies,
            'guideline_rules': rules,
            'do_rules': rules.filtered(lambda r: r.rule_type == 'do'),
            'dont_rules': rules.filtered(lambda r: r.rule_type == 'dont'),
            'logo_assets': logo_assets,
            'banner_presets': kit.banner_preset_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id)),
            'card_templates': kit.card_template_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id)),
            'letterheads': kit.letterhead_ids.filtered(lambda x: x.website_published).sorted(lambda x: (x.sequence, x.id)),
            'primary_hex': primary_hex,
            'secondary_hex': secondary_hex,
            'tokens_css_url': f'/brand-kit/{kit.slug}/tokens.css{token_q}',
            'tokens_json_url': f'/brand-kit/{kit.slug}/tokens.json{token_q}',
            'portal_url': f'/brand-kit/{kit.slug}{token_q}',
            'token': token or '',
            'token_q': token_q,
            'generated_date': fields.Date.today().isoformat(),
        })
        if kit.access_mode == 'token':
            resp.headers['Referrer-Policy'] = 'no-referrer'
            resp.headers['Cache-Control'] = 'private, no-store'
        return resp

    @http.route('/brand-kit/letterhead/<int:lh_id>/download', type='http', auth='public', website=True, sitemap=False)
    def letterhead_download(self, lh_id, fmt='html', token=None, **kw):
        lh = request.env['brand.kit.letterhead'].sudo().browse(lh_id)
        if not lh.exists() or (not lh.website_published and not self._is_internal_user()):
            return request.not_found()
        allowed, code, _notice = self._check_access(lh.kit_id, token=token)
        if not allowed:
            return Response(status=403 if code == 403 else 404)
        self._log_event(lh.kit_id, 'download')
        override_keys = (
            'paper_size', 'doc_type', 'layout_style', 'accent_color',
            'company_name', 'tagline', 'address', 'phone', 'email',
            'website_url', 'legal_footer', 'recipient', 'subject', 'body',
            'show_watermark', 'sender_name', 'sender_title',
        )
        overrides = {}
        for k in override_keys:
            if k in kw:
                limit = 20000 if k == 'body' else 300
                overrides[k] = str(kw[k] or '')[:limit]
        doc_html = lh.render_letterhead_html(
            overrides=overrides,
            token=token if lh.kit_id.access_mode == 'token' else None,
        ).encode('utf-8')
        ext = 'doc' if (fmt or '').lower() == 'doc' else 'html'
        ctype = 'application/msword; charset=utf-8' if ext == 'doc' else 'text/html; charset=utf-8'
        fname = _safe_filename(f'{lh.kit_id.slug}_{lh.name}', fallback='letterhead') + f'.{ext}'
        return Response(doc_html, headers=[
            ('Content-Type', ctype),
            ('Content-Disposition', f'attachment; filename="{fname}"'),
            ('Content-Length', str(len(doc_html))),
            ('Cache-Control', _cache_header(lh.kit_id, 300)),
            ('X-Content-Type-Options', 'nosniff'),
        ])

    def _serve_binary_field(self, rec, b_val, filename, fallback_name, fallback_mime, download=False):
        if not b_val:
            return request.not_found()
        raw = _read_binary_field_bytes(b_val)
        if not raw:
            return request.not_found()
        fname = _safe_filename(filename or fallback_name, fallback=fallback_name)
        ctype = mimetypes.guess_type(fname)[0] or fallback_mime
        base_ctype = ctype.split(';', 1)[0].strip().lower()
        force_dl = download or (base_ctype in _DANGEROUS_INLINE_MIMES)
        if base_ctype in _DANGEROUS_INLINE_MIMES:
            ctype = 'application/octet-stream'
        headers = [
            ('Content-Type', ctype),
            ('Content-Length', str(len(raw))),
            ('Cache-Control', _cache_header(rec.kit_id, 3600)),
            ('X-Content-Type-Options', 'nosniff'),
        ]
        if base_ctype == 'image/svg+xml':
            headers.append(('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; sandbox"))
        if force_dl:
            if download:
                self._log_event(rec.kit_id, 'download')
            headers.append(('Content-Disposition', f'attachment; filename="{fname}"'))
        else:
            headers.append(('Content-Disposition', f'inline; filename="{fname}"'))
        return Response(raw, headers=headers)

    @http.route('/brand-kit/card/<int:card_id>/media/<string:side>', type='http', auth='public', website=True, sitemap=False)
    def card_custom_media(self, card_id, side, token=None, download=None, **kw):
        if side not in ('front', 'back', 'pdf'):
            return request.not_found()
        card = request.env['brand.kit.card.template'].sudo().browse(card_id)
        if not card.exists() or (not card.website_published and not self._is_internal_user()):
            return request.not_found()
        allowed, code, _notice = self._check_access(card.kit_id, token=token)
        if not allowed:
            return Response(status=403 if code == 403 else 404)
        mapping = {
            'front': (card.custom_front_image, card.custom_front_filename, f'card_{card.id}_front.png', 'image/png'),
            'back': (card.custom_back_image, card.custom_back_filename, f'card_{card.id}_back.png', 'image/png'),
            'pdf': (card.custom_print_pdf, card.custom_print_pdf_filename, f'card_{card.id}_print.pdf', 'application/pdf'),
        }
        b64_val, fn, fb_fn, fb_mime = mapping[side]
        is_dl = str(download or '').lower() in ('1', 'true', 'yes')
        return self._serve_binary_field(card, b64_val, fn, fb_fn, fb_mime, download=is_dl)

    @http.route('/brand-kit/banner/<int:banner_id>/media', type='http', auth='public', website=True, sitemap=False)
    def banner_custom_media(self, banner_id, token=None, download=None, **kw):
        banner = request.env['brand.kit.banner.preset'].sudo().browse(banner_id)
        if not banner.exists() or (not banner.website_published and not self._is_internal_user()):
            return request.not_found()
        allowed, code, _notice = self._check_access(banner.kit_id, token=token)
        if not allowed:
            return Response(status=403 if code == 403 else 404)
        is_dl = str(download or '').lower() in ('1', 'true', 'yes')
        return self._serve_binary_field(
            banner, banner.custom_banner_image, banner.custom_banner_filename,
            f'banner_{banner.id}.png', 'image/png', download=is_dl,
        )

    @http.route('/brand-kit/letterhead/<int:lh_id>/file', type='http', auth='public', website=True, sitemap=False)
    def letterhead_custom_file(self, lh_id, token=None, download=None, **kw):
        lh = request.env['brand.kit.letterhead'].sudo().browse(lh_id)
        if not lh.exists() or (not lh.website_published and not self._is_internal_user()):
            return request.not_found()
        allowed, code, _notice = self._check_access(lh.kit_id, token=token)
        if not allowed:
            return Response(status=403 if code == 403 else 404)
        is_dl = str(download or '').lower() in ('1', 'true', 'yes')
        return self._serve_binary_field(
            lh, lh.custom_file, lh.custom_filename,
            f'letterhead_{lh.id}.pdf', 'application/octet-stream', download=is_dl,
        )

    @http.route('/brand-kit/qr.svg', type='http', auth='public', website=True, sitemap=False)
    def qr_svg(self, data='', fg='#0f172a', bg='#ffffff', **kw):
        if not _icp_bool(request.env, 'brand_kit.public_enabled', True) and not self._is_internal_user():
            return request.not_found()
        payload = re.sub(r'[\x00-\x1f\x7f]+', ' ', (data or '')).strip()[:600]
        if not payload:
            return Response('Missing data parameter', status=400, content_type='text/plain', headers=[('X-Content-Type-Options', 'nosniff')])
        svg = _build_qr_svg(payload, fg=fg, bg=bg)
        if not svg:
            return Response('QR generation unavailable', status=503, content_type='text/plain', headers=[('X-Content-Type-Options', 'nosniff')])
        svg_bytes = svg.encode('utf-8')
        return Response(svg_bytes, headers=[
            ('Content-Type', 'image/svg+xml; charset=utf-8'),
            ('Cache-Control', 'public, max-age=86400'),
            ('Content-Length', str(len(svg_bytes))),
            ('X-Content-Type-Options', 'nosniff'),
            ('Content-Security-Policy', "default-src 'none'; style-src 'unsafe-inline'; sandbox"),
        ])

    @http.route('/coqui-hub/api/update-status', type='http', auth='user', methods=['GET'], sitemap=False)
    def coqui_hub_update_status(self, **kw):
        """Cached read-only update status for backend red-dot indicator (zero outbound HTTP)."""
        hub = request.env['coqui.hub.brand_kit_media_hub']
        upd = hub._compute_update_state('odoo_brand_kit_media_hub_coquicloud')
        payload = {
            'modules': {
                'odoo_brand_kit_media_hub_coquicloud': {
                    'config_menu_xmlid': 'odoo_brand_kit_media_hub_coquicloud.menu_brand_kit_config',
                    'about_menu_xmlid': 'odoo_brand_kit_media_hub_coquicloud.menu_brand_kit_about',
                    'next_menu_xmlid': 'odoo_brand_kit_media_hub_coquicloud.menu_brand_kit_next',
                    'installed_version': upd['installed_version'],
                    'latest_version': upd['latest_available_version'],
                    'update_available': bool(upd['update_available']),
                    'release_date': upd['update_release_date'],
                }
            }
        }
        raw = json.dumps(payload).encode('utf-8')
        return Response(raw, headers=[
            ('Content-Type', 'application/json; charset=utf-8'),
            ('Cache-Control', 'private, no-store'),
            ('X-Content-Type-Options', 'nosniff'),
            ('Content-Length', str(len(raw))),
        ])
