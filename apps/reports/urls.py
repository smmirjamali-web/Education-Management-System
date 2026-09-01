from django.urls import include, path
from rest_framework.routers import DefaultRouter

from .views import ClassSessionViewSet, SessionReportViewSet

router = DefaultRouter()
router.register(r"session", ClassSessionViewSet, basename="session")
router.register(r"report", SessionReportViewSet, basename="report")

urlpatterns = [
    path("", include(router.urls)),
]
