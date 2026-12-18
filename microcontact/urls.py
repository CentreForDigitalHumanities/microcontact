"""microcontact URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.conf import settings
from django.contrib import admin
from django.urls import include, path, re_path

from recordings.permissions import can_access_media

from .index import index
from .views import proxy_maps, serve_media

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('recordings.urls')),
    path('', index),
    re_path(r'^proxymaps', proxy_maps),
    path(
        settings.MEDIA_URL.lstrip('/') + '<path:path>',
        serve_media,
        {'can_access': can_access_media},
    ),
]
