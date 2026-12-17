"""microcontact URL Configuration

The `urlpatterns` list routes URLs to views. For more information please see:
    https://docs.djangoproject.com/en/5.2/topics/http/urls/
"""
from django.conf import settings
from django.conf.urls.static import static
from django.contrib import admin
from django.urls import include, path, re_path

from .index import index
from .views import proxy_maps

urlpatterns = [
    path('admin/', admin.site.urls),
    path('api/', include('recordings.urls')),
    path('', index),
    re_path(r'^proxymaps', proxy_maps),
] + static(settings.MEDIA_URL, document_root=settings.MEDIA_ROOT)
