# -*- coding: utf-8 -*-
import json
import re
import urllib.request
from datetime import datetime, timezone
from pathlib import Path
from odoo import api, fields, models, release

_TECH_NAME = 'odoo_brand_kit_media_hub_coquicloud'
_DEFAULT_FEED_URL = "https://coqui.cloud/api/module-updates.json"
_GLOBAL_THROTTLE_SECONDS = 12 * 3600


def _chub_icp_get(env, key, default=""):
    icp = env["ir.config_parameter"].sudo()
    if hasattr(icp, "get_str"):
        val = icp.get_param(key)
        return val if val else default
    return icp.get_param(key, default)


def _chub_icp_set(env, key, value):
    icp = env["ir.config_parameter"].sudo()
    text = "" if value is None or value is False else str(value)
    if hasattr(icp, "set_str"):
        icp.set_param(key, text)
    else:
        icp.set_param(key, text)


def _chub_icp_bool(env, key, default=False):
    raw = _chub_icp_get(env, key, "True" if default else "False")
    return str(raw).strip().lower() in ("1", "true", "yes", "on")


def _parse_ver_tuple(ver_str):
    nums = [int(x) for x in re.findall(r"\d+", str(ver_str or ""))]
    return tuple(nums) if nums else (0,)


def _odoo_major_branch():
    try:
        return f"{int(release.version_info[0])}.0"
    except Exception:
        return "20.0"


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
    _name = 'coqui.hub.brand_kit_media_hub'
    _description = 'Brand Kit & Media Hub — Module Hub'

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

    latest_available_version = fields.Char(string="Latest Available Version", readonly=True)
    update_available = fields.Boolean(string="Update Available", readonly=True)
    update_highlights = fields.Text(string="What's New in Latest Release", readonly=True)
    update_release_date = fields.Char(string="Release Date", readonly=True)
    update_download_url = fields.Char(string="Update Download URL", readonly=True)
    update_last_checked = fields.Char(string="Last Checked", readonly=True)
    update_check_enabled = fields.Boolean(string="Automatic Update Checks Enabled", readonly=True)

    course_url = fields.Char(string="Course & Training URL")
    dev_notes_url = fields.Char(string="Developer's Notes URL")
    support_url = fields.Char(string="Support / Helpdesk URL")
    roadmap_url = fields.Char(string="Public Roadmap URL")
    backlog_notes = fields.Text(string="Backlog & Planned Improvements")

    @api.model
    def _compute_update_state(self, tech=_TECH_NAME):
        mod = self.env["ir.module.module"].sudo().search([("name", "=", tech)], limit=1)
        inst_ver = (mod.latest_version or mod.installed_version or "") if mod else ""
        latest = _chub_icp_get(self.env, f"coqui_hub.{tech}.latest_version", "")
        dismissed = _chub_icp_get(self.env, f"coqui_hub.{tech}.dismissed_version", "")
        highlights = _chub_icp_get(self.env, f"coqui_hub.{tech}.release_highlights", "")
        rel_date = _chub_icp_get(self.env, f"coqui_hub.{tech}.release_date", "")
        upd_url = _chub_icp_get(
            self.env,
            f"coqui_hub.{tech}.update_url",
            f"https://apps.odoo.com/apps/modules/{_odoo_major_branch()}/{tech}/",
        )
        last_chk = _chub_icp_get(self.env, f"coqui_hub.{tech}.last_checked", "")
        enabled = _chub_icp_bool(self.env, "coqui_hub.update_check_enabled", False)
        has_new = bool(
            latest
            and inst_ver
            and _parse_ver_tuple(latest) > _parse_ver_tuple(inst_ver)
            and latest != dismissed
        )
        return {
            "installed_version": inst_ver or "Not installed",
            "latest_available_version": latest,
            "update_available": has_new,
            "update_highlights": highlights,
            "update_release_date": rel_date,
            "update_download_url": upd_url,
            "update_last_checked": last_chk,
            "update_check_enabled": enabled,
        }

    @api.model
    def check_module_updates(self, force=False):
        """Read-only static JSON version check (R2/R4 compliant: opt-in, global 12h throttle, zero telemetry)."""
        if not force and not _chub_icp_bool(self.env, "coqui_hub.update_check_enabled", False):
            return False
        now_ts = int(datetime.now(timezone.utc).timestamp())
        if not force:
            last_global = _chub_icp_get(self.env, "coqui_hub.global_last_checked_ts", "0")
            try:
                if now_ts - int(last_global or 0) < _GLOBAL_THROTTLE_SECONDS:
                    return True
            except Exception:
                pass
        feed_url = (_chub_icp_get(self.env, "coqui_hub.update_feed_url", _DEFAULT_FEED_URL) or "").strip()
        if not feed_url.startswith(("https://", "http://")) or feed_url.startswith("//"):
            return False
        try:
            req = urllib.request.Request(
                feed_url,
                headers={"User-Agent": "Odoo-Module-Update-Check/1.0"},
                method="GET",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                raw = resp.read(2 * 1024 * 1024)
            data = json.loads(raw.decode("utf-8"))
        except Exception:
            return False

        mods_map = data.get("modules") or {}
        branch = _odoo_major_branch()
        now_str = fields.Datetime.now().strftime("%Y-%m-%d %H:%M UTC")
        _chub_icp_set(self.env, "coqui_hub.global_last_checked_ts", str(now_ts))

        installed = self.env["ir.module.module"].sudo().search([("state", "=", "installed")]).mapped("name")
        for mname in installed:
            entry = (mods_map.get(mname) or {}).get(branch) or {}
            if not entry or not entry.get("version"):
                continue
            _chub_icp_set(self.env, f"coqui_hub.{mname}.last_checked", now_str)
            _chub_icp_set(self.env, f"coqui_hub.{mname}.latest_version", str(entry["version"]).strip())
            _chub_icp_set(self.env, f"coqui_hub.{mname}.release_highlights", str(entry.get("highlights") or "")[:1200])
            _chub_icp_set(self.env, f"coqui_hub.{mname}.release_date", str(entry.get("released") or "")[:32])
            dl_url = str(entry.get("apps_url") or entry.get("shop_url") or "").strip()
            if dl_url.startswith(("https://", "http://")) and not dl_url.startswith("//"):
                _chub_icp_set(self.env, f"coqui_hub.{mname}.update_url", dl_url)
        return True

    @api.model
    def default_get(self, fields_list):
        vals = super().default_get(fields_list)
        tech = _TECH_NAME
        mod = self.env["ir.module.module"].sudo().search([("name", "=", tech)], limit=1)
        upd = self._compute_update_state(tech)
        inst_ver = upd["installed_version"]
        summary = (mod.summary or mod.shortdesc or 'Brand Kit & Media Hub') if mod else 'Brand Kit & Media Hub'
        lic = (mod.license or 'LGPL-3') if mod else 'LGPL-3'
        author = (mod.author or "Coqui Cloud Dev Co.") if mod else "Coqui Cloud Dev Co."
        coqui_cnt = self.env["ir.module.module"].sudo().search_count([
            ("state", "=", "installed"),
            "|", ("name", "like", "coqui"), ("name", "=", "toxicology_operations"),
        ])
        tab = self.env.context.get("default_tab") or vals.get("tab") or "about"
        c_url = _chub_icp_get(self.env, f"coqui_hub.{tech}.course_url", 'https://coqui.cloud/slides/101')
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
            f"Latest Available: {upd['latest_available_version'] or 'Not checked'}\n"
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
            "latest_available_version": upd["latest_available_version"],
            "update_available": upd["update_available"],
            "update_highlights": upd["update_highlights"],
            "update_release_date": upd["update_release_date"],
            "update_download_url": upd["update_download_url"],
            "update_last_checked": upd["update_last_checked"],
            "update_check_enabled": upd["update_check_enabled"],
        })
        return vals

    def action_check_updates_now(self):
        """Opens self._name (form, target=new)."""
        self.ensure_one()
        self.check_module_updates(force=True)
        return {
            "type": "ir.actions.act_window",
            "name": 'Brand Kit & Media Hub',
            "res_model": self._name,
            "view_mode": "form",
            "target": "new",
            "context": {"default_tab": self.tab},
        }

    def action_open_update_download(self):
        """Opens URL url."""
        self.ensure_one()
        url = (self.update_download_url or f"https://apps.odoo.com/apps/modules/{_odoo_major_branch()}/{_TECH_NAME}/").strip()
        return {"type": "ir.actions.act_url", "url": url, "target": "new"}

    def action_dismiss_update(self):
        """Client action 'display_notification'."""
        self.ensure_one()
        if self.latest_available_version:
            _chub_icp_set(self.env, f"coqui_hub.{_TECH_NAME}.dismissed_version", self.latest_available_version)
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {
                "title": "Update Notice Dismissed",
                "message": f"Dismissed notice for v{self.latest_available_version or ''}. You will be notified again on the next newer release.",
                "type": "success",
                "sticky": False,
            },
        }

    def action_save_hub_settings(self):
        """Client action 'display_notification'."""
        self.ensure_one()
        tech = _TECH_NAME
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
        """Opens URL (dynamic)."""
        self.ensure_one()
        return {"type": "ir.actions.act_url", "url": self.course_url or 'https://coqui.cloud/slides/101', "target": "new"}

    def action_open_dev_notes(self):
        """Opens URL (dynamic)."""
        self.ensure_one()
        return {"type": "ir.actions.act_url", "url": self.dev_notes_url or "https://ramonrios.net/blog", "target": "new"}

    def action_open_helpdesk(self):
        """Opens URL (dynamic)."""
        self.ensure_one()
        return {"type": "ir.actions.act_url", "url": self.support_url or "https://coqui.cloud/helpdesk", "target": "new"}

    def action_open_roadmap(self):
        """Opens URL (dynamic)."""
        self.ensure_one()
        return {"type": "ir.actions.act_url", "url": self.roadmap_url or "https://ramonrios.net/projects", "target": "new"}


class ResConfigSettingsHubBrandKitMediaHub(models.TransientModel):
    _inherit = "res.config.settings"

    chub_brand_kit_media_hub_course_url = fields.Char(
        string='Brand Kit & Media Hub — Course URL',
        config_parameter="coqui_hub.odoo_brand_kit_media_hub_coquicloud.course_url",
        default='https://coqui.cloud/slides/101',
    )
    chub_brand_kit_media_hub_dev_notes_url = fields.Char(
        string='Brand Kit & Media Hub — Developer Notes URL',
        config_parameter="coqui_hub.odoo_brand_kit_media_hub_coquicloud.dev_notes_url",
        default="https://ramonrios.net/blog",
    )
    chub_brand_kit_media_hub_support_url = fields.Char(
        string='Brand Kit & Media Hub — Helpdesk URL',
        config_parameter="coqui_hub.odoo_brand_kit_media_hub_coquicloud.support_url",
        default="https://coqui.cloud/helpdesk",
    )
    chub_brand_kit_media_hub_roadmap_url = fields.Char(
        string='Brand Kit & Media Hub — Roadmap URL',
        config_parameter="coqui_hub.odoo_brand_kit_media_hub_coquicloud.roadmap_url",
        default="https://ramonrios.net/projects",
    )
    chub_update_check_enabled = fields.Boolean(
        string="Enable Daily Read-Only Update Checks (Opt-In)",
        config_parameter="coqui_hub.update_check_enabled",
        default=False,
        help="Optional opt-in check: performs one anonymous read-only GET to the public JSON release feed per day. Sends zero telemetry or database data and never downloads code.",
    )
    chub_update_feed_url = fields.Char(
        string="Release Feed JSON URL",
        config_parameter="coqui_hub.update_feed_url",
        default=_DEFAULT_FEED_URL,
    )

    def _open_chub_brand_kit_media_hub_modal(self, tab):
        return {
            "type": "ir.actions.act_window",
            "name": 'Brand Kit & Media Hub',
            "res_model": 'coqui.hub.brand_kit_media_hub',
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

    def action_chub_brand_kit_media_hub_check_updates(self):
        hub = self.env['coqui.hub.brand_kit_media_hub']
        ok = hub.check_module_updates(force=True)
        upd = hub._compute_update_state(_TECH_NAME)
        if not ok:
            msg, ntype = "Could not fetch the release feed URL right now.", "warning"
        elif upd["update_available"]:
            msg, ntype = f"Update available: v{upd['latest_available_version']} (installed: v{upd['installed_version']}).", "info"
        else:
            msg, ntype = f"Up to date on v{upd['installed_version']}.", "success"
        return {
            "type": "ir.actions.client",
            "tag": "display_notification",
            "params": {"title": "Update Check", "message": msg, "type": ntype, "sticky": False},
        }
