# -*- coding: utf-8 -*-
import re
from . import models
from . import controllers


def _slugify_company(name):
    s = re.sub(r'[^a-z0-9]+', '-', (name or '').strip().lower()).strip('-')
    return s or 'official-brand'


def _post_init_seed_starter_kit(env):
    """Auto-populate a complete, company-branded starter Brand Kit on fresh client installs.
    Never overwrites existing Brand Kits (e.g., an already-populated production portal)."""
    if not hasattr(env, 'registry'):
        # Odoo 16 compatibility fallback if (cr, registry) were passed
        from odoo import api, SUPERUSER_ID
        env = api.Environment(env, SUPERUSER_ID, {})

    Kit = env['brand.kit'].sudo()
    if Kit.search_count([]) > 0:
        return

    company = env.company
    comp_name = company.name or 'Your Company'
    primary = (getattr(company, 'primary_color', False) or '#059669').strip()
    if not re.match(r'^#[0-9a-fA-F]{6}$', primary):
        primary = '#059669'
    secondary = (getattr(company, 'secondary_color', False) or '#0f172a').strip()
    if not re.match(r'^#[0-9a-fA-F]{6}$', secondary):
        secondary = '#0f172a'
    email = getattr(company, 'email', False) or 'hello@example.com'
    phone = getattr(company, 'phone', False) or ''
    website = getattr(company, 'website', False) or ''

    slug = _slugify_company(comp_name)
    if Kit.search([('slug', '=', slug)], limit=1):
        slug = f'{slug}-brand'

    kit = Kit.create({
        'name': f'{comp_name} — Official Brand Kit',
        'slug': slug,
        'company_id': company.id,
        'tagline': f'Official logos, colors, typography, banners, business cards & email signatures for {comp_name}.',
        'description': 'Ready-to-use brand center. Customize every label, asset, swatch, preset, and toggle right inside Odoo.',
        'is_default': True,
        'website_published': True,
        'access_mode': 'public',
        'theme': 'executive_light',
        'accent_color': primary,
    })

    for seq, name, role, hx, cv, note in [
        (10, 'Primary Brand', 'primary', primary, '--brand-primary', 'Primary buttons, highlights & active accents.'),
        (20, 'Deep Slate Ink', 'neutral', secondary, '--brand-ink', 'Headlines and high-contrast body text.'),
        (30, 'Ocean Accent', 'accent', '#0284c7', '--brand-accent', 'Links, info callouts & visual highlights.'),
        (40, 'Clean Surface', 'surface', '#f8fafc', '--brand-surface', 'Crisp light page background.'),
    ]:
        env['brand.kit.color'].sudo().create({
            'kit_id': kit.id, 'sequence': seq, 'name': name, 'role': role,
            'hex_code': hx, 'css_var': cv, 'usage_notes': note,
        })

    for seq, name, role, fam, wt, notes in [
        (10, 'Inter', 'heading', 'Inter, "Segoe UI", system-ui, sans-serif', '600, 700, 800', 'Hero headlines, titles & buttons.'),
        (20, 'System UI Sans', 'body', '"Segoe UI", Roboto, system-ui, sans-serif', '400, 500, 600', 'Body copy, docs & web pages.'),
    ]:
        env['brand.kit.font'].sudo().create({
            'kit_id': kit.id, 'sequence': seq, 'name': name, 'role': role,
            'font_family_css': fam, 'weights': wt, 'usage_notes': notes,
        })

    for seq, title, ct, content in [
        (10, 'Short Elevator Pitch', 'bio_short', f'{comp_name} delivers reliable solutions and thoughtful customer experiences tailored to modern teams.'),
        (20, 'Press Boilerplate', 'boilerplate', f'{comp_name} maintains this official brand center so partners, media, and team members always have approved assets, colors, stationery, and email signatures.'),
    ]:
        env['brand.kit.copy'].sudo().create({
            'kit_id': kit.id, 'sequence': seq, 'title': title, 'copy_type': ct, 'content': content,
        })

    for seq, sname, layout, theme, pname, jtitle in [
        (10, 'Executive Light (Default)', 'classic_split', 'light', 'Alex Morgan', 'Director of Operations'),
        (20, 'Compact Team Bar', 'compact_bar', 'light', f'{comp_name} Team', 'Customer Success'),
    ]:
        env['brand.kit.signature'].sudo().create({
            'kit_id': kit.id, 'sequence': seq, 'name': sname, 'layout_style': layout, 'theme': theme,
            'default_person_name': pname, 'default_job_title': jtitle, 'default_company_name': comp_name,
            'default_email': email, 'default_phone': phone, 'default_website_url': website,
            'accent_color': primary,
            'show_avatar': False, 'show_logo': False, 'show_badge': False, 'show_phone': bool(phone),
            'show_socials': True, 'show_vcard': True, 'show_ctas': False, 'show_vision': False, 'show_legal': False,
        })

    # Seed 10 social banners, 2 business cards, 2 letterheads, and 6 brand rules
    kit.action_seed_standard_presets()
