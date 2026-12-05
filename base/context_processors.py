from .content import site_settings


def social_links(request):
    """Website settings (CV, availability, headline) and social links for every
    template, managed in the admin under "Website settings"."""

    # The admin has its own pages; skip the query there.
    if request.path.startswith("/admin/"):
        return {}

    site = site_settings()
    return {
        "site": site,
        "social": {
            "github": site["github"],
            "linkedin": site["linkedin"],
            "tiktok": site["tiktok"],
            "whatsapp": site["whatsapp"],
            "email": site["email"],
        },
    }
