"""Fill the new admin-managed tables with the content the site already showed
(from the CV and base/profile.py), so nothing disappears after migrating.
Rows that already exist are never touched."""

from django.db import migrations

GROUP_MAP = {"frontend": "frontend", "backend": "backend", "concepts": "concepts", "design": "tools"}

NEW_SKILLS = [
    {
        "id": "auth", "name": "Authentication", "group": "backend", "icon": "fas fa-user-shield", "level": "Working With",
        "about": "Secure logins with Django's auth system: the custom admin login, sessions, permissions and email password reset on this site.",
        "builds": ["Admin areas only the owner can open", "Password reset by email"],
        "related": ["django", "python"], "match": [],
    },
    {
        "id": "api", "name": "REST API concepts", "group": "backend", "icon": "fas fa-plug", "level": "Working With",
        "about": "Building JSON endpoints in Django and using public APIs such as Open-Meteo and GitHub, with caching and error handling.",
        "builds": ["JSON endpoints for interactive pages", "Live data from third-party APIs"],
        "related": ["django", "js", "python"], "match": ["api"],
    },
    {
        "id": "vscode", "name": "VS Code", "group": "tools", "icon": "fas fa-code", "level": "Working With",
        "about": "My everyday editor for Python, Django and frontend work.",
        "builds": ["Clean, organised project code"],
        "related": ["git"], "match": [],
    },
]

SERVICES = [
    ("Website Design & Development", "fas fa-laptop-code",
     "Complete websites designed and built from scratch, from the first layout to a live, fast site.",
     ["Custom design", "Responsive build", "Launch & hosting setup"], "HTML, CSS, JavaScript, Django", "", "business"),
    ("Frontend Development", "fas fa-wand-magic-sparkles",
     "Responsive layouts, interactive interfaces, animations and modern website UI.",
     ["Pixel-perfect UI", "Smooth animations", "Fast, accessible pages"], "HTML, CSS, JavaScript, GSAP", "category=frontend", "landing"),
    ("Python Development", "fab fa-python",
     "Python programs and tools built with clean, object-oriented code.",
     ["Management systems", "Automation scripts", "Data handling"], "Python, OOP", "category=python", ""),
    ("Django Backend Development", "fas fa-server",
     "Database-driven web apps, admin panels, backend functionality and custom systems.",
     ["Database design", "Admin panel", "Secure forms & email"], "Python, Django, SQLite", "category=django", "webapp"),
    ("Business Website Development", "fas fa-store",
     "Modern websites for businesses and brands that build trust and bring in enquiries.",
     ["Contact form & WhatsApp", "Google Maps & socials", "Mobile-first layout"], "HTML, CSS, Bootstrap, Django", "kind=business", "business"),
    ("E-commerce Website Development", "fas fa-cart-shopping",
     "Online stores with product catalogues, cart systems and custom functionality.",
     ["Products & categories", "Cart & checkout", "Admin to manage stock"], "Django, Python, JavaScript", "q=e-commerce", "ecommerce"),
    ("Website Redesign", "fas fa-rotate",
     "Transform an outdated website into a modern, fast and professional experience.",
     ["Fresh modern design", "Better speed", "Mobile-friendly rebuild"], "HTML, CSS, JavaScript, Django", "", ""),
    ("Website Maintenance", "fas fa-screwdriver-wrench",
     "Updates, bug fixes and ongoing support after your site is live.",
     ["Content updates", "Bug fixing", "Security updates"], "Django, JavaScript, PythonAnywhere", "", ""),
    ("Website Optimization", "fas fa-gauge-high",
     "Make an existing website faster, easier to find on Google and smoother on phones.",
     ["Speed improvements", "SEO basics", "Mobile fixes"], "HTML, CSS, JavaScript", "", ""),
]


def seed(apps, schema_editor):
    from base import profile

    SiteSettings = apps.get_model("base", "SiteSettings")
    Skill = apps.get_model("base", "Skill")
    Service = apps.get_model("base", "Service")
    TimelineEntry = apps.get_model("base", "TimelineEntry")

    if not SiteSettings.objects.filter(pk=1).exists():
        SiteSettings.objects.create(
            pk=1,
            email=profile.EMAIL,
            whatsapp_number=profile.WHATSAPP_NUMBER,
            github_url=profile.GITHUB_URL,
            linkedin_url=profile.LINKEDIN_URL,
            tiktok_url=profile.TIKTOK_URL,
        )

    if not Skill.objects.exists():
        all_skills = []
        for s in profile.SKILLS:
            group = "database" if s["id"] == "sqlite" else GROUP_MAP.get(s["group"], s["group"])
            all_skills.append({**s, "group": group})
        all_skills += NEW_SKILLS
        created = {}
        for order, s in enumerate(all_skills):
            created[s["id"]] = Skill.objects.create(
                key=s["id"], name=s["name"], group=s["group"], icon=s["icon"], level=s["level"],
                about=s["about"], builds="\n".join(s["builds"]), match=", ".join(s["match"]), order=order,
            )
        for s in all_skills:
            created[s["id"]].related.set([created[r] for r in s["related"] if r in created])

    if not Service.objects.exists():
        for order, (name, icon, text, deliverables, tech, query, estimate) in enumerate(SERVICES):
            Service.objects.create(
                name=name, icon=icon, description=text, deliverables="\n".join(deliverables),
                technologies=tech, projects_query=query, estimate_type=estimate, order=order,
            )

    if not TimelineEntry.objects.exists():
        for order, e in enumerate(profile.EXPERIENCE):
            TimelineEntry.objects.create(kind="experience", title=e["role"], place=e["where"],
                                         period=e["when"], points="\n".join(e["points"]), order=order)
        for order, e in enumerate(profile.EDUCATION):
            TimelineEntry.objects.create(kind="education", title=e["title"], place=e["where"],
                                         period=e["when"], order=order)
        for order, course in enumerate(profile.COURSES):
            TimelineEntry.objects.create(kind="certification", title=course, order=order)


class Migration(migrations.Migration):

    dependencies = [
        ("base", "0023_cms_models_and_inquiry_fields"),
    ]

    operations = [
        migrations.RunPython(seed, migrations.RunPython.noop),
    ]
