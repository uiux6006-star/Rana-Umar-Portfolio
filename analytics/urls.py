from django.urls import path

from . import views

urlpatterns = [
    path("stats/event/", views.event, name="analytics_event"),
]
