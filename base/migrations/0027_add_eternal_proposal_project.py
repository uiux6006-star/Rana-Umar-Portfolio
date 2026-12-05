from django.db import migrations

SLUG = "eternal-royal-proposal"


def add_project(apps, schema_editor):
    Project = apps.get_model("base", "Project")
    if Project.objects.filter(slug=SLUG).exists():
        return
    Project.objects.create(
        title="ETERNAL — Royal Proposal Experience",
        slug=SLUG,
        description=(
            "A cinematic proposal experience built as a reusable React app. Guests enter through royal "
            "palace doors, open a personal invitation, travel through four story chapters with photos, "
            "touch an interactive rose, open a sealed love letter and reach the big question: Will You Be "
            "Mine? with Yes and Let me think answers and a celebration at the end. Background music, "
            "smooth Framer Motion animations and a burgundy and gold theme set the mood, and every name, "
            "date, photo and colour comes from one config so it can be made for any couple."
        ),
        image="projects/eternal-proposal.jpg",
        category="frontend",
        kind="experience",
        technologies="React, Framer Motion, Vite, JavaScript, CSS3, Responsive Design",
        github_link="",
        live_demo="https://joyful-snickerdoodle-f71582.netlify.app/",
        featured=True,
        is_published=True,
        client="Concept project",
        duration="",
        features="\n".join([
            "Royal palace entrance and invitation card",
            "Four story chapters with photos",
            "Interactive rose garden",
            "Sealed love letter",
            "Proposal with Yes and Let me think answers",
            "Celebration screen",
            "Background music player",
            "Names, dates, photos and colours from one config",
        ]),
        problem=(
            "Every couple's story is different, but building a custom proposal website from scratch for "
            "each one takes a lot of time."
        ),
        solution=(
            "A component-based React app where the whole story lives in one config: the couple's names, "
            "chapter texts and photos, the letter, the music and the theme colours. Framer Motion handles "
            "page transitions and reveals, and Vite builds a fast, lightweight site ready to share as a link."
        ),
        result=(
            "A premium, mobile-friendly proposal experience that can be personalised for a new couple in "
            "minutes by editing the config, without touching the components."
        ),
    )


def remove_project(apps, schema_editor):
    apps.get_model("base", "Project").objects.filter(slug=SLUG).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("base", "0026_add_newer_tiktok_videos"),
    ]

    operations = [
        migrations.RunPython(add_project, remove_project),
    ]
