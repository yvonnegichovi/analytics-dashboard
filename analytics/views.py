from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
import plotly.graph_objs as go
import json

from .models import DataSource, Metric, AnalyticsJob, Report
from .serializers import (
    DataSourceSerializer, MetricSerializer, AnalyticsJobSerializer,
    ReportSerializer, ChartDataSerializer
)
from .tasks import process_analytics_job, generate_sample_metrics, generate_report


class DataSourceViewSet(viewsets.ModelViewSet):
    """ViewSet for managing data sources"""
    queryset = DataSource.objects.all()
    serializer_class = DataSourceSerializer
    permission_classes = [IsAuthenticated]

    @action(detail=True, methods=['post'])
    def generate_metrics(self, request, pk=None):
        """Generate sample metrics for a data source"""
        data_source = self.get_object()
        count = request.data.get('count', 100)
        
        task = generate_sample_metrics.delay(data_source.id, count)
        
        return Response({
            'message': f'Generating {count} sample metrics',
            'task_id': task.id,
            'data_source': data_source.name
        })


class MetricViewSet(viewsets.ModelViewSet):
    """ViewSet for managing metrics"""
    queryset = Metric.objects.all()
    serializer_class = MetricSerializer
    permission_classes = [IsAuthenticated]
    
    def get_queryset(self):
        queryset = Metric.objects.all()
        
        # Manual filtering by query parameters
        data_source = self.request.query_params.get('data_source')
        name = self.request.query_params.get('name')
        metric_type = self.request.query_params.get('metric_type')
        start_date = self.request.query_params.get('start_date')
        end_date = self.request.query_params.get('end_date')
        
        if data_source:
            queryset = queryset.filter(data_source_id=data_source)
        if name:
            queryset = queryset.filter(name=name)
        if metric_type:
            queryset = queryset.filter(metric_type=metric_type)
        if start_date:
            queryset = queryset.filter(timestamp__gte=start_date)
        if end_date:
            queryset = queryset.filter(timestamp__lte=end_date)
            
        return queryset


class AnalyticsJobViewSet(viewsets.ModelViewSet):
    """ViewSet for managing analytics jobs"""
    queryset = AnalyticsJob.objects.all()
    serializer_class = AnalyticsJobSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        """Create a job and trigger async processing"""
        job = serializer.save(created_by=self.request.user)
        
        # Trigger async task
        task = process_analytics_job.delay(job.id)
        job.task_id = task.id
        job.save()

    @action(detail=True, methods=['post'])
    def retry(self, request, pk=None):
        """Retry a failed job"""
        job = self.get_object()
        
        if job.status != 'failed':
            return Response(
                {'error': 'Can only retry failed jobs'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Reset job status
        job.status = 'pending'
        job.error_message = ''
        job.save()
        
        # Trigger async task
        task = process_analytics_job.delay(job.id)
        job.task_id = task.id
        job.save()
        
        return Response({
            'message': 'Job retry initiated',
            'task_id': task.id
        })


class ReportViewSet(viewsets.ModelViewSet):
    """ViewSet for managing reports"""
    queryset = Report.objects.all()
    serializer_class = ReportSerializer
    permission_classes = [IsAuthenticated]

    def perform_create(self, serializer):
        """Create a report and trigger generation"""
        report = serializer.save(created_by=self.request.user)
        
        # Trigger async report generation
        task = generate_report.delay(report.id)
        
        return report

    @action(detail=False, methods=['post'])
    def generate_chart(self, request):
        """Generate chart data for visualization"""
        serializer = ChartDataSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)
        
        data_source_id = serializer.validated_data['data_source_id']
        metric_name = serializer.validated_data.get('metric_name')
        chart_type = serializer.validated_data.get('chart_type', 'line')
        
        # Get default date range (last 7 days)
        end_date = serializer.validated_data.get('end_date', timezone.now())
        start_date = serializer.validated_data.get('start_date', end_date - timedelta(days=7))
        
        # Query metrics
        metrics = Metric.objects.filter(
            data_source_id=data_source_id,
            timestamp__gte=start_date,
            timestamp__lte=end_date
        )
        
        if metric_name:
            metrics = metrics.filter(name=metric_name)
        
        # Prepare data for plotting
        timestamps = [m.timestamp for m in metrics]
        values = [m.value for m in metrics]
        names = [m.name for m in metrics]
        
        # Create chart based on type
        if chart_type == 'line':
            fig = go.Figure()
            for name in set(names):
                metric_data = [(t, v) for t, v, n in zip(timestamps, values, names) if n == name]
                if metric_data:
                    ts, vs = zip(*metric_data)
                    fig.add_trace(go.Scatter(x=ts, y=vs, mode='lines+markers', name=name))
            
            fig.update_layout(
                title='Metrics Over Time',
                xaxis_title='Time',
                yaxis_title='Value'
            )
        
        elif chart_type == 'bar':
            fig = go.Figure()
            for name in set(names):
                metric_data = [(t, v) for t, v, n in zip(timestamps, values, names) if n == name]
                if metric_data:
                    ts, vs = zip(*metric_data)
                    fig.add_trace(go.Bar(x=ts, y=vs, name=name))
            
            fig.update_layout(
                title='Metrics Bar Chart',
                xaxis_title='Time',
                yaxis_title='Value'
            )
        
        elif chart_type == 'pie':
            # Aggregate by metric name
            metric_sums = {}
            for name, value in zip(names, values):
                metric_sums[name] = metric_sums.get(name, 0) + value
            
            fig = go.Figure(data=[go.Pie(
                labels=list(metric_sums.keys()),
                values=list(metric_sums.values())
            )])
            fig.update_layout(title='Metrics Distribution')
        
        else:  # scatter
            fig = go.Figure(data=[go.Scatter(
                x=timestamps,
                y=values,
                mode='markers',
                text=names,
                marker=dict(size=10)
            )])
            fig.update_layout(
                title='Metrics Scatter Plot',
                xaxis_title='Time',
                yaxis_title='Value'
            )
        
        # Convert to JSON
        chart_json = json.loads(fig.to_json())
        
        return Response({
            'chart_data': chart_json,
            'total_metrics': len(metrics),
            'date_range': {
                'start': start_date.isoformat(),
                'end': end_date.isoformat()
            }
        })

    @action(detail=True, methods=['get'])
    def view_chart(self, request, pk=None):
        """Get chart visualization for a specific report"""
        report = self.get_object()
        
        return Response({
            'title': report.title,
            'chart_config': report.chart_config,
            'data': report.data
        })

