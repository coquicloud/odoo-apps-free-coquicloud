# -*- coding: utf-8 -*-
import ast
import os
import sys

from odoo import fields, models
from .res_config_settings import _icp_get, _icp_bool


class BrandKitInfoWizard(models.TransientModel):
    _name = 'brand.kit.info.wizard'
    _description = 'Brand Kit About, Support & Roadmap'

    tab = fields.Selection(
        [('about', 'About'), ('support', 'Support'), ('next', "What's Next?")],
        default='about',
    )
    module_version = fields.Char(compute='_compute_info', readonly=True)
    changelog_text = fields.Text(compute='_compute_info', readonly=True)
    diagnostics_text = fields.Text(compute='_compute_info', readonly=True)
    support_url = fields.Char(compute='_compute_info', readonly=True)
    blog_url = fields.Char(compute='_compute_info', readonly=True)

    def _compute_info(self):
        addon_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
        ver = '20.0.1.0.0'
        mpath = os.path.join(addon_dir, '__manifest__.py')
        if os.path.exists(mpath):
            try:
                with open(mpath, 'r', encoding='utf-8') as fh:
                    meta = ast.literal_eval(fh.read())
                    ver = meta.get('version', ver)
            except Exception:
                pass
        changelog = ''
        cpath = os.path.join(addon_dir, 'CHANGELOG.md')
        if os.path.exists(cpath):
            try:
                with open(cpath, 'r', encoding='utf-8') as fh:
                    changelog = fh.read()
            except Exception:
                pass
        s_url = _icp_get(self.env, 'brand_kit.support_url', 'https://coqui.cloud/helpdesk')
        b_url = _icp_get(self.env, 'brand_kit.blog_url', 'https://ramonrios.net/blog')
        kit_cnt = self.env['brand.kit'].sudo().search_count([])
        asset_cnt = self.env['brand.kit.asset'].sudo().search_count([])
        color_cnt = self.env['brand.kit.color'].sudo().search_count([])
        sig_cnt = self.env['brand.kit.signature'].sudo().search_count([])
        banner_cnt = self.env['brand.kit.banner.preset'].sudo().search_count([])
        card_cnt = self.env['brand.kit.card.template'].sudo().search_count([])
        lh_cnt = self.env['brand.kit.letterhead'].sudo().search_count([])
        rule_cnt = self.env['brand.kit.guideline.rule'].sudo().search_count([])
        pub_on = _icp_bool(self.env, 'brand_kit.public_enabled', True)
        diag = (
            f"Module: odoo_brand_kit_media_hub_coquicloud v{ver} (LGPL-3 Open Source)\n"
            f"Python: {sys.version.split()[0]}\n"
            f"Database: {self.env.cr.dbname}\n"
            f"Public Web Display: {'ON' if pub_on else 'OFF'}\n"
            f"Brand Kits: {kit_cnt} | Assets: {asset_cnt} | Colors: {color_cnt} | Signatures: {sig_cnt}\n"
            f"Banner Presets: {banner_cnt} | Card Templates: {card_cnt} | Letterheads: {lh_cnt} | Guidelines: {rule_cnt}\n"
            f"Vendor: Coqui Cloud Dev Co. (support@coqui.cloud)\n"
        )
        for rec in self:
            rec.module_version = ver
            rec.changelog_text = changelog
            rec.diagnostics_text = diag
            rec.support_url = s_url
            rec.blog_url = b_url

    def action_open_support_ticket(self):
        """Opens URL (dynamic)."""
        self.ensure_one()
        return {'type': 'ir.actions.act_url', 'url': self.support_url or 'https://coqui.cloud/helpdesk', 'target': 'new'}

    def action_open_blog(self):
        """Opens URL (dynamic)."""
        self.ensure_one()
        return {'type': 'ir.actions.act_url', 'url': self.blog_url or 'https://ramonrios.net/blog', 'target': 'new'}
