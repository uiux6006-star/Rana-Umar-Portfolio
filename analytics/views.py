"""Receives small "something useful happened" pings from the site's own pages."""

import json
from urllib.parse import urlparse

from django.http import HttpResponse
from django.utils import timezone
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_POST

from .models import Event
from .tracking import BOT_RE, visitor_id

ALLOWED = {name for name, _ in Event.NAME_CHOICES} - {"inquiry_sent"}  # inquiries are counted on the server
MAX_PER_DAY = 40  # per visitor, so the counter can't be flooded


def record(request, name, path=""):
    """Save one event for this visitor (used by the endpoint and by views)."""
    today = timezone.localdate()
    visitor = visitor_id(request, today)
    if Event.objects.filter(day=today, visitor=visitor).count() >= MAX_PER_DAY:
        return
    Event.objects.create(day=today, name=name, path=path[:255], visitor=visitor)


@csrf_exempt  # sent with navigator.sendBeacon; checked against Origin/Referer instead
@require_POST
def event(request):
    host = request.get_host().split(":")[0].lower()
    origin = request.headers.get("Origin") or request.headers.get("Referer") or ""
    if (urlparse(origin).hostname or "").lower() != host:
        return HttpResponse(status=403)

    ua = request.headers.get("User-Agent", "")
    user = getattr(request, "user", None)
    if not ua or BOT_RE.search(ua) or (user and user.is_authenticated and user.is_staff):
        return HttpResponse(status=204)

    try:
        data = json.loads(request.body[:2000] or b"{}")
    except ValueError:
        return HttpResponse(status=400)
    name = str(data.get("name", ""))
    if name not in ALLOWED:
        return HttpResponse(status=400)

    record(request, name, urlparse(str(data.get("path", ""))).path)
    return HttpResponse(status=204)
