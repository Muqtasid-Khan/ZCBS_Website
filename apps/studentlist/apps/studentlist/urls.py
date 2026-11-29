from django.urls import path

from . import sync_views

app_name = "studentlist"
urlpatterns = [
    path("", sync_views.sheet_sync, name="sheet_sync"),
]
