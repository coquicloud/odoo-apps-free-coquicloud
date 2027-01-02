# -*- coding: utf-8 -*-
from pathlib import Path
from odoo import api, fields, models, release


def _chub_icp_get(env, key, default=""):
    icp = env["ir.config_parameter"].sudo()
    if hasattr(icp, "get_str"):
        val = icp.get_param(key)
        return val if val else default
    return icp.get_param(key, default)


def _chub_icp_set(env, key, value):
    icp = env["ir.config_parameter"].sudo()
    text = value or ""
    if hasattr(icp, "set_str"):
        icp.set_param(key, text)
    else:
        icp.set_param(key, text)


def _chub_read_changelog(tech_name):
    try:
        addon_dir = Path(__file__).resolve().parent.parent
        cl = addon_dir / "CHANGELOG.md"
        if cl.exists():
            return cl.read_text(encoding="utf-8", errors="ignore")[:3500]
    except Exception:
        pass
    return f"{tech_name} — Actively maintained by Coqui Cloud Dev Co."


class CoquiHubBrandKitMediaHub(models.TransientModel):
    _name = "coqui.hub.brand_kit_media_hub"
    _description = "Brand Kit & Media Hub — Module Hub"

    tab = fields.Selection(
        [
            ("about", "About & Developer Notes"),
            ("training", "Course & Training"),
            ("support", "Support & Helpdesk"),
            ("next", "What's Next & Backlog"),
        ],
        default="about",
        required=True,
    )
    module_title = fields.Char(string="Module", readonly=True)
    technical_name = fields.Char(string="Technical Name", readonly=True)
    installed_version = fields.Char(string="Installed Version", readonly=True)
    odoo_version = fields.Char(string="Odoo Platform", readonly=True)
    author_name = fields.Char(string="Publisher", readonly=True)
    license_name = fields.Char(string="License", readonly=True)
    module_summary = fields.Text(string="Overview", readonly=True)
    changelog_notes = fields.Text(string="Release Notes & Changelog", readonly=True)
    diagnostics_text = fields.Text(string="Zero-Secret Support Diagnostics", readonly=True)

    course_url = fields.Char(string="Course & Training URL")
    dev_notes_url = fields.Char(string="Developer's Notes URL")
    support_url = fields.Char(string="Support / Helpdesk URL")
    roadmap_url = fields.Char(string="Public Roadmap URL")
    backlog_notes = fields.Text(string="Backlog & Planned Improvements")

    @api.model
    def default_get(self, fields_list):
        vals = super().default_get(fields_list)
        tech = "odoo_brand_kit_media_hub_coquicloud"
        mod = self.env["ir.module.module"].sudo().search([("name", "=", tech)], limit=1)
        inst_ver = (mod.latest_version or mod.installed_version or "Not installed") if mod else "Unknown"
        summary = (mod.summary or mod.shortdesc or 'Brand Kit & Media Hub') if mod else 'Brand Kit & Media Hub'
        lic = (mod.license or "OPL-1") if mod else "OPL-1"
        author = (mod.author or "Coqui Cloud Dev Co.") if mod else "Coqui Cloud Dev Co."
        coqui_cnt = self.env["ir.module.module"].sudo().search_count([
            ("state", "=", "installed"),
            "|", ("name", "like", "coqui"), ("name", "=", "toxicology_operations"),
        ])
        tab = self.env.context.get("default_tab") or vals.get("tab") or "about"
        c_url = _chub_icp_get(self.env, f"coqui_hub.{tech}.course_url", "https://coqui.cloud/slides/101")
        d_url = _chub_icp_get(self.env, f"coqui_hub.{tech}.dev_notes_url", "https://ramonrios.net/blog")
        s_url = _chub_icp_get(self.env, f"coqui_hub.{tech}.support_url", "https://coqui.cloud/helpdesk")
        r_url = _chub_icp_get(self.env, f"coqui_hub.{tech}.roadmap_url", "https://ramonrios.net/projects")
        b_notes = _chub_icp_get(
            self.env,
            f"coqui_hub.{tech}.backlog_notes",
            "• Ongoing compatibility QA across Odoo 17, 18, 19 & 20\n"
            "• Expanded eLearning lessons & bilingual EN/ES walkthroughs\n"
            "• Customer-requested automation & reporting enhancements\n"
            "Submit feature requests anytime via Support & Helpdesk.",
        )
        diag = (
            f"Module: {tech}\n"
            f"Installed Version: {inst_ver}\n"
            f"Odoo Version: {release.version}\n"
            f"Database: {self.env.cr.dbname}\n"
            f"Company: {self.env.company.name}\n"
            f"Installed Coqui Modules: {coqui_cnt}\n"
            f"Course URL: {c_url}\n"
            f"Support URL: {s_url}"
        )
        vals.update({
            "tab": tab,
            "module_title": (mod.shortdesc or 'Brand Kit & Media Hub') if mod else 'Brand Kit & Media Hub',
            "technical_name": tech,
            "installed_version": inst_ver,
            "odoo_version": release.version,
            "author_name": author,
            "license_name": lic,
            "module_summary": summary,
            "changelog_notes": _chub_read_changelog(tech),
            "diagnostics_text": diag,
            "course_url": c_url,
            "dev_notes_url": d_url,
            "support_url": s_url,
            "roadmap_url": r_url,
            "backlog_notes": b_notes,
        })
        return vals

    def action_save_hub_settings(self):
        self.ensure_one()
        tech = "odoo_brand_kit_media_hub_coquicloud"
        _chub_icp_set(self.env, f"coqui_hub.{tech}.course_url", self.course_url)
        _chub_icp_set(self.env, f"coqui_hub.{tech}.dev_notes_url", self.dev_notes_url)
        _chub_icp_set(self.env, f"coqui_hub.{tech}.support_url", self.support_url)
        _chub_icp_set(self.env, f"coqui_hub.{tech}.roadmap_url", self.roadmap_url)
        _chub_icp_set(self.env, f"coqui_hub.{tech}.backlog_notes", self.backlog_notes)
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Module Hub Saved",
                "message": "Links and backlog notes saved cleanly.",
                "type": "success",
                "sticky": False,
            },
        }

    def action_open_course(self):
        self.ensure_one()
        return {"type": "ir.actions.act_url", "url": self.course_url or "https://coqui.cloud/slides/101", "target": "new"}

    def action_open_dev_notes(self):
        self.ensure_one()
        return {"type": "ir.actions.act_url", "url": self.dev_notes_url or "https://ramonrios.net/blog", "target": "new"}

    def action_open_helpdesk(self):
        self.ensure_one()
        return {"type": "ir.actions.act_url", "url": self.support_url or "https://coqui.cloud/helpdesk", "target": "new"}

    def action_open_roadmap(self):
        self.ensure_one()
        return {"type": "ir.actions.act_url", "url": self.roadmap_url or "https://ramonrios.net/projects", "target": "new"}


class ResConfigSettingsHubBrandKitMediaHub(models.TransientModel):
    _inherit = "res.config.settings"

    chub_brand_kit_media_hub_course_url = fields.Char(
        string="Brand Kit & Media Hub — Course URL",
        config_parameter="coqui_hub.odoo_brand_kit_media_hub_coquicloud.course_url",
        default="https://coqui.cloud/slides/101",
    )
    chub_brand_kit_media_hub_dev_notes_url = fields.Char(
        string="Brand Kit & Media Hub — Developer Notes URL",
        config_parameter="coqui_hub.odoo_brand_kit_media_hub_coquicloud.dev_notes_url",
        default="https://ramonrios.net/blog",
    )
    chub_brand_kit_media_hub_support_url = fields.Char(
        string="Brand Kit & Media Hub — Helpdesk URL",
        config_parameter="coqui_hub.odoo_brand_kit_media_hub_coquicloud.support_url",
        default="https://coqui.cloud/helpdesk",
    )
    chub_brand_kit_media_hub_roadmap_url = fields.Char(
        string="Brand Kit & Media Hub — Roadmap URL",
        config_parameter="coqui_hub.odoo_brand_kit_media_hub_coquicloud.roadmap_url",
        default="https://ramonrios.net/projects",
    )

    def _open_chub_brand_kit_media_hub_modal(self, tab):
        return {
            "type": "ir.actions.act_window",
            "name": 'Brand Kit & Media Hub',
            "res_model": "coqui.hub.brand_kit_media_hub",
            "view_mode": "form",
            "target": "new",
            "context": {"default_tab": tab},
        }

    def action_chub_brand_kit_media_hub_about(self):
        return self._open_chub_brand_kit_media_hub_modal("about")

    def action_chub_brand_kit_media_hub_training(self):
        return self._open_chub_brand_kit_media_hub_modal("training")

    def action_chub_brand_kit_media_hub_support(self):
        return self._open_chub_brand_kit_media_hub_modal("support")

    def action_chub_brand_kit_media_hub_next(self):
        return self._open_chub_brand_kit_media_hub_modal("next")
