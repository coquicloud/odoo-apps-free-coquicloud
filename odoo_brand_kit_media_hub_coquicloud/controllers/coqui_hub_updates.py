# -*- coding: utf-8 -*-
import json
import re
from odoo import http
from odoo.http import request, Response


def _parse_ver_t(ver_str):
    nums = [int(x) for x in re.findall(r"\d+", str(ver_str or ""))]
    return tuple(nums) if nums else (0,)


def _icp_val(env, key, default=""):
    icp = env["ir.config_parameter"].sudo()
    if hasattr(icp, "get_str"):
        v = icp.get_param(key)
        return v if v else default
    return icp.get_param(key, default)


class CoquiHubUpdatesController_brand_kit_media_hub(http.Controller):

    @http.route("/coqui-hub/api/update-status", type="http", auth="user", methods=["GET"], sitemap=False)
    def coqui_hub_update_status(self, **kw):
        """Cached read-only update status across ALL installed Coqui Cloud modules (zero outbound HTTP)."""
        env = request.env
        installed = env["ir.module.module"].sudo().search([("state", "=", "installed")])
        modules_out = {}
        for mod in installed:
            name = mod.name or ""
            latest = _icp_val(env, f"coqui_hub.{name}.latest_version", "")
            if not latest:
                continue
            inst_ver = mod.latest_version or mod.installed_version or ""
            dismissed = _icp_val(env, f"coqui_hub.{name}.dismissed_version", "")
            has_new = bool(inst_ver and _parse_ver_t(latest) > _parse_ver_t(inst_ver) and latest != dismissed)
            if not has_new:
                continue
            menus = env["ir.model.data"].sudo().search([
                ("module", "=", name),
                ("model", "=", "ir.ui.menu"),
            ])
            cfg_xmlids = [f"{name}.{m.name}" for m in menus if "config" in (m.name or "").lower()]
            item_xmlids = [
                f"{name}.{m.name}"
                for m in menus
                if any(tok in (m.name or "").lower() for tok in ("about", "next", "roadmap", "backlog"))
            ]
            modules_out[name] = {
                "config_menu_xmlids": cfg_xmlids,
                "item_menu_xmlids": item_xmlids,
                "installed_version": inst_ver,
                "latest_version": latest,
                "update_available": True,
                "release_date": _icp_val(env, f"coqui_hub.{name}.release_date", ""),
            }
        raw = json.dumps({"modules": modules_out}).encode("utf-8")
        return Response(raw, headers=[
            ("Content-Type", "application/json; charset=utf-8"),
            ("Cache-Control", "private, no-store"),
            ("X-Content-Type-Options", "nosniff"),
            ("Content-Length", str(len(raw))),
        ])
