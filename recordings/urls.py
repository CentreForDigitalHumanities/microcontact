from django.urls import include, path
from rest_framework import routers

from recordings import views

router = routers.DefaultRouter()
router.register(r'dialects', views.DialectViewSet)
router.register(r'languages', views.LanguageViewSet)
router.register(r'countries', views.CountryViewSet)
router.register(r'places', views.PlaceViewSet)
router.register(r'age-categories', views.AgeCategoryViewSet)
router.register(r'recordings', views.RecordingViewSet)

urlpatterns = [
    path('', include(router.urls)),
    path('api-auth/', include('rest_framework.urls', namespace='rest_framework')),
]
