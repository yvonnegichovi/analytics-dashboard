from django.contrib import admin
from .models import DataSource, Metric, AnalyticsJob, Report


@admin.register(DataSource)
class DataSourceAdmin(admin.ModelAdmin):
    list_display = ['name', 'is_active', 'created_at', 'updated_at']
    list_filter = ['is_active', 'created_at']
    search_fields = ['name', 'description']
    ordering = ['-created_at']


@admin.register(Metric)
class MetricAdmin(admin.ModelAdmin):
    list_display = ['name', 'data_source', 'metric_type', 'value', 'timestamp']
    list_filter = ['metric_type', 'data_source', 'timestamp']
    search_fields = ['name', 'data_source__name']
    ordering = ['-timestamp']
    date_hierarchy = 'timestamp'


@admin.register(AnalyticsJob)
class AnalyticsJobAdmin(admin.ModelAdmin):
    list_display = ['name', 'status', 'data_source', 'created_by', 'created_at', 'completed_at']
    list_filter = ['status', 'created_at', 'data_source']
    search_fields = ['name', 'description', 'task_id']
    readonly_fields = ['task_id', 'result', 'error_message', 'created_at', 'started_at', 'completed_at']
    ordering = ['-created_at']


@admin.register(Report)
class ReportAdmin(admin.ModelAdmin):
    list_display = ['title', 'report_type', 'data_source', 'created_by', 'created_at']
    list_filter = ['report_type', 'data_source', 'created_at']
    search_fields = ['title', 'data_source__name']
    readonly_fields = ['created_at', 'updated_at']
    ordering = ['-created_at']
    date_hierarchy = 'created_at'

