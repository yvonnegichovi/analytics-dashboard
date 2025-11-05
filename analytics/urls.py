from django.urls import path, include
from rest_framework.routers import DefaultRouter
from .views import DataSourceViewSet, MetricViewSet, AnalyticsJobViewSet, ReportViewSet

router = DefaultRouter()
router.register(r'data-sources', DataSourceViewSet, basename='datasource')
router.register(r'metrics', MetricViewSet, basename='metric')
router.register(r'jobs', AnalyticsJobViewSet, basename='analyticsjob')
router.register(r'reports', ReportViewSet, basename='report')

urlpatterns = [
    path('', include(router.urls)),
]
