# -*- coding: utf-8 -*-
from odoo import fields, models


def _icp_get(env, key, default=''):
    ICP = env['ir.config_parameter'].sudo()
    if hasattr(ICP, 'get_str'):
        val = ICP.get_param(key, default)
    else:
        val = ICP.get_param(key, default)
    return val if val not in (None, False) else default


def _icp_set(env, key, value):
    ICP = env['ir.config_parameter'].sudo()
    sval = '' if value is False or value is None else str(value)
    if hasattr(ICP, 'set_str'):
        ICP.set_param(key, sval)
    else:
        ICP.set_param(key, sval)


def _icp_bool(env, key, default=False):
    val = _icp_get(env, key, 'True' if default else 'False')
    return str(val).strip().lower() in ('1', 'true', 'yes', 'on')


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    brand_kit_public_enabled = fields.Boolean(
        string='Enable Public Web Display (/brand-kit)',
        default=True,
        help='Master switch. When OFF, /brand-kit returns 404 for public visitors while remaining accessible in Odoo backend.',
    )
    brand_kit_default_kit_id = fields.Many2one(
        'brand.kit',
        string='Default Brand Kit',
        help='Kit served when visitors open /brand-kit without specifying a slug.',
    )
    brand_kit_require_login = fields.Boolean(
        string='Require Login Globally',
        default=False,
        help='Forces visitors to sign in before viewing any Brand Kit page, overriding per-kit Public mode.',
    )
    brand_kit_allow_zip_bundle = fields.Boolean(
        string='Enable 1-Click Press Kit ZIP',
        default=True,
    )
    brand_kit_allow_json_api = fields.Boolean(
        string='Enable JSON Manifest API',
        default=True,
    )
    brand_kit_enable_analytics = fields.Boolean(
        string='Track Privacy-Safe Downloads & Copies',
        default=True,
    )
    brand_kit_allow_asset_requests = fields.Boolean(
        string='Show "Request Format" Form',
        default=True,
    )
    brand_kit_create_crm_lead = fields.Boolean(
        string='Create CRM Lead on Asset Request',
        default=False,
        help='When CRM is installed, automatically logs new asset requests as CRM opportunities.',
    )
    brand_kit_default_theme = fields.Selection(
        [
            ('executive_light', 'Day (Executive Light)'),
            ('dark_emerald', 'Night (Dark Emerald)'),
            ('midnight_slate', 'Night (Midnight Slate)'),
        ],
        string='Default Portal Theme',
        default='executive_light',
    )
    brand_kit_zip_max_mb = fields.Integer(
        string='Max Single Attachment in ZIP (MB)',
        default=25,
        help='Attachments larger than this threshold are linked inside BRAND_GUIDELINES.md instead of loaded into RAM.',
    )
    brand_kit_support_url = fields.Char(
        string='Support Helpdesk URL',
        default='https://coqui.cloud/helpdesk',
    )
    brand_kit_blog_url = fields.Char(
        string='Technical Blog URL',
        default='https://ramonrios.net/blog',
    )
    brand_kit_show_attribution = fields.Boolean(
        string='Show Attribution Footer Badge',
        default=True,
    )

    def get_values(self):
        res = super().get_values()
        def_kit_raw = _icp_get(self.env, 'brand_kit.default_kit_id', '')
        def_kit_id = int(def_kit_raw) if str(def_kit_raw).isdigit() else False
        if def_kit_id and not self.env['brand.kit'].sudo().browse(def_kit_id).exists():
            def_kit_id = False
        res.update(
            brand_kit_public_enabled=_icp_bool(self.env, 'brand_kit.public_enabled', True),
            brand_kit_default_kit_id=def_kit_id,
            brand_kit_require_login=_icp_bool(self.env, 'brand_kit.require_login', False),
            brand_kit_allow_zip_bundle=_icp_bool(self.env, 'brand_kit.allow_zip_bundle', True),
            brand_kit_allow_json_api=_icp_bool(self.env, 'brand_kit.allow_json_api', True),
            brand_kit_enable_analytics=_icp_bool(self.env, 'brand_kit.enable_analytics', True),
            brand_kit_allow_asset_requests=_icp_bool(self.env, 'brand_kit.allow_asset_requests', True),
            brand_kit_create_crm_lead=_icp_bool(self.env, 'brand_kit.create_crm_lead', False),
            brand_kit_default_theme=_icp_get(self.env, 'brand_kit.default_theme', 'executive_light'),
            brand_kit_zip_max_mb=int(_icp_get(self.env, 'brand_kit.zip_max_mb', '25') or 25),
            brand_kit_support_url=_icp_get(self.env, 'brand_kit.support_url', 'https://coqui.cloud/helpdesk'),
            brand_kit_blog_url=_icp_get(self.env, 'brand_kit.blog_url', 'https://ramonrios.net/blog'),
            brand_kit_show_attribution=_icp_bool(self.env, 'brand_kit.show_attribution', True),
        )
        return res

    def set_values(self):
        super().set_values()
        _icp_set(self.env, 'brand_kit.public_enabled', 'True' if self.brand_kit_public_enabled else 'False')
        _icp_set(self.env, 'brand_kit.default_kit_id', str(self.brand_kit_default_kit_id.id) if self.brand_kit_default_kit_id else '')
        _icp_set(self.env, 'brand_kit.require_login', 'True' if self.brand_kit_require_login else 'False')
        _icp_set(self.env, 'brand_kit.allow_zip_bundle', 'True' if self.brand_kit_allow_zip_bundle else 'False')
        _icp_set(self.env, 'brand_kit.allow_json_api', 'True' if self.brand_kit_allow_json_api else 'False')
        _icp_set(self.env, 'brand_kit.enable_analytics', 'True' if self.brand_kit_enable_analytics else 'False')
        _icp_set(self.env, 'brand_kit.allow_asset_requests', 'True' if self.brand_kit_allow_asset_requests else 'False')
        _icp_set(self.env, 'brand_kit.create_crm_lead', 'True' if self.brand_kit_create_crm_lead else 'False')
        _icp_set(self.env, 'brand_kit.default_theme', self.brand_kit_default_theme or 'executive_light')
        _icp_set(self.env, 'brand_kit.zip_max_mb', str(max(1, int(self.brand_kit_zip_max_mb or 25))))
        _icp_set(self.env, 'brand_kit.support_url', self.brand_kit_support_url or 'https://coqui.cloud/helpdesk')
        _icp_set(self.env, 'brand_kit.blog_url', self.brand_kit_blog_url or 'https://ramonrios.net/blog')
        _icp_set(self.env, 'brand_kit.show_attribution', 'True' if self.brand_kit_show_attribution else 'False')
