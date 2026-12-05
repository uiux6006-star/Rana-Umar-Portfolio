"""Add the newest TikTok videos from @legend765463 and put the latest first.

Titles come from the captions; where a caption was empty, from the text on
the video's own thumbnail. They can be edited in the admin. Older videos stay
in the admin (still published), just further down the order.
"""

from django.db import migrations

NEW_VIDEOS = [
    ("7715317230224821524", "Proposal website — building it in code"),
    ("7714979824523054357", "DreamyDeveloper — built with HTML, CSS and JavaScript"),
    ("7714296896436702485", "Full Stack Web Developer — frontend in code"),
    ("7714180834068073748", "AURELIS — The Art of Fine Fragrance"),
]


def add_and_reorder(apps, schema_editor):
    TikTokVideo = apps.get_model("base", "TikTokVideo")
    for video_id, title in NEW_VIDEOS:
        if not TikTokVideo.objects.filter(video_id=video_id).exists():
            TikTokVideo.objects.create(
                url=f"https://www.tiktok.com/@legend765463/video/{video_id}",
                video_id=video_id,
                title=title,
                thumbnail=f"tiktok/{video_id}.jpg",
                is_published=True,
            )
    # Newest first: TikTok ids grow over time
    videos = sorted(TikTokVideo.objects.all(), key=lambda v: int(v.video_id or 0), reverse=True)
    for order, video in enumerate(videos):
        if video.order != order:
            video.order = order
            video.save(update_fields=["order"])


def remove(apps, schema_editor):
    apps.get_model("base", "TikTokVideo").objects.filter(video_id__in=[v for v, _ in NEW_VIDEOS]).delete()


class Migration(migrations.Migration):

    dependencies = [
        ("base", "0025_make_skill_links_two_way"),
    ]

    operations = [
        migrations.RunPython(add_and_reorder, remove),
    ]
