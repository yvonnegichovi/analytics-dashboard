from rest_framework import serializers
from django.contrib.auth.models import User
from .models import DataSource, Metric, AnalyticsJob, Report


class UserSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ['id', 'username', 'email', 'first_name', 'last_name']
        read_only_fields = ['id']


class DataSourceSerializer(serializers.ModelSerializer):
    metrics_count = serializers.SerializerMethodField()

    class Meta:
        model = DataSource
        fields = ['id', 'name', 'description', 'is_active', 'created_at', 'updated_at', 'metrics_count']
        read_only_fields = ['id', 'created_at', 'updated_at']

    def get_metrics_count(self, obj):
        return obj.metrics.count()


class MetricSerializer(serializers.ModelSerializer):
    data_source_name = serializers.CharField(source='data_source.name', read_only=True)

    class Meta:
        model = Metric
        fields = ['id', 'data_source', 'data_source_name', 'name', 'metric_type', 
                  'value', 'timestamp', 'tags', 'created_at']
        read_only_fields = ['id', 'created_at']


class AnalyticsJobSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    data_source_name = serializers.CharField(source='data_source.name', read_only=True)
    duration = serializers.SerializerMethodField()

    class Meta:
        model = AnalyticsJob
        fields = ['id', 'name', 'description', 'status', 'task_id', 'data_source', 
                  'data_source_name', 'parameters', 'result', 'error_message', 
                  'created_by', 'created_by_username', 'created_at', 'started_at', 
                  'completed_at', 'duration']
        read_only_fields = ['id', 'status', 'task_id', 'result', 'error_message', 
                            'created_at', 'started_at', 'completed_at']

    def get_duration(self, obj):
        if obj.started_at and obj.completed_at:
            duration = obj.completed_at - obj.started_at
            return duration.total_seconds()
        return None


class ReportSerializer(serializers.ModelSerializer):
    created_by_username = serializers.CharField(source='created_by.username', read_only=True)
    data_source_name = serializers.CharField(source='data_source.name', read_only=True)

    class Meta:
        model = Report
        fields = ['id', 'title', 'report_type', 'data_source', 'data_source_name', 
                  'start_date', 'end_date', 'data', 'chart_config', 'created_by', 
                  'created_by_username', 'created_at', 'updated_at']
        read_only_fields = ['id', 'created_at', 'updated_at']


class ChartDataSerializer(serializers.Serializer):
    """Serializer for chart data generation"""
    data_source_id = serializers.IntegerField()
    metric_name = serializers.CharField(required=False)
    start_date = serializers.DateTimeField(required=False)
    end_date = serializers.DateTimeField(required=False)
    chart_type = serializers.ChoiceField(
        choices=['line', 'bar', 'pie', 'scatter'],
        default='line'
    )
