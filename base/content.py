"""
Admin-managed content (Website settings, Skills, Services, Experience &
education) in the shapes the templates, the terminal and the CV centre use.

If a table is empty, the built-in defaults from base/profile.py are used, so
the site never shows an empty section.
"""

from django.templatetags.static import static

from . import profile
from .models import Service, SiteSettings, Skill, TimelineEntry

GROUP_ICONS = {
    "frontend": "fa-palette",
    "backend": "fa-server",
    "database": "fa-database",
    "concepts": "fa-cubes",
    "tools": "fa-pen-ruler",
}


# ---------- Website settings ----------

def site_settings():
    s = SiteSettings.load()
    return {
        "available": s.available_for_work,
        "availability_text": s.availability_text,
        "hero_headline": s.hero_headline,
        "cv_url": s.cv_file.url if s.cv_file else static(profile.CV_PATH),
        "email": s.email,
        "whatsapp_number": s.whatsapp_number,
        "whatsapp": f"https://wa.me/{s.whatsapp_number}",
        "github": s.github_url,
        "linkedin": s.linkedin_url,
        "tiktok": s.tiktok_url,
    }


# ---------- Skills ----------

def skill_groups():
    return [{"id": key, "label": label, "icon": GROUP_ICONS.get(key, "fa-code")} for key, label in Skill.GROUP_CHOICES]


def skills():
    """Published skills as dicts: id, name, group, icon, level, about, builds, related, match."""
    rows = list(Skill.objects.filter(is_published=True).prefetch_related("related"))
    if not rows:
        return [{**s, "group": "tools" if s["group"] == "design" else s["group"]} for s in profile.SKILLS]
    published = {r.key for r in rows}
    return [
        {
            "id": r.key,
            "name": r.name,
            "group": r.group,
            "icon": r.icon,
            "level": r.level,
            "about": r.about,
            "builds": r.build_list,
            "related": [x.key for x in r.related.all() if x.key in published],
            "match": r.match_list,
        }
        for r in rows
    ]


def projects_for_skill(skill, projects):
    """Real projects whose technologies mention one of the skill's keywords."""
    words = [w.lower() for w in skill.get("match", [])]
    if not words:
        return []
    return [p for p in projects if any(w in " | ".join(t.lower() for t in p.tech_list) for w in words)]


# ---------- Services ----------

def services():
    rows = list(Service.objects.filter(is_published=True))
    if rows:
        return [
            {
                "name": r.name, "icon": r.icon, "text": r.description, "deliverables": r.deliverable_list,
                "tech": r.tech_list, "projects": r.projects_query, "estimate": r.estimate_type,
            }
            for r in rows
        ]
    return [
        {**s, "icon": "fas " + s["icon"], "estimate": s.get("estimate", "")}
        for s in profile.SERVICES
    ]


# ---------- Experience, education, courses ----------

def timeline():
    rows = list(TimelineEntry.objects.filter(is_published=True))
    if not rows:
        return {
            "experience": profile.EXPERIENCE,
            "education": profile.EDUCATION,
            "courses": profile.COURSES,
        }
    return {
        "experience": [
            {"role": r.title, "where": r.place, "when": r.period, "points": r.point_list}
            for r in rows if r.kind == "experience"
        ],
        "education": [
            {"title": r.title, "where": r.place, "when": r.period}
            for r in rows if r.kind == "education"
        ],
        "courses": [r.title for r in rows if r.kind == "certification"],
    }
