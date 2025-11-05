from celery import shared_task
from django.utils import timezone
from django.db import models
from datetime import timedelta
import random
import time
from .models import AnalyticsJob, Metric, DataSource, Report


@shared_task(bind=True)
def process_analytics_job(self, job_id):
    """
    Process an analytics job asynchronously
    """
    try:
        job = AnalyticsJob.objects.get(id=job_id)
        job.status = 'processing'
        job.task_id = self.request.id
        job.started_at = timezone.now()
        job.save()

        # Simulate processing work
        time.sleep(2)

        # Get parameters
        data_source_id = job.parameters.get('data_source_id')
        metric_name = job.parameters.get('metric_name', 'default_metric')

        # Process data
        if data_source_id:
            metrics = Metric.objects.filter(
                data_source_id=data_source_id,
                name=metric_name
            )
            
            # Calculate aggregated results
            total_count = metrics.count()
            avg_value = metrics.aggregate(models.Avg('value'))['value__avg'] or 0
            max_value = metrics.aggregate(models.Max('value'))['value__max'] or 0
            min_value = metrics.aggregate(models.Min('value'))['value__min'] or 0

            job.result = {
                'total_count': total_count,
                'average_value': float(avg_value),
                'max_value': float(max_value),
                'min_value': float(min_value),
                'processed_at': timezone.now().isoformat(),
            }
        else:
            job.result = {'message': 'No data source specified'}

        job.status = 'completed'
        job.completed_at = timezone.now()
        job.save()

        return job.result

    except AnalyticsJob.DoesNotExist:
        return {'error': f'Job {job_id} not found'}
    except Exception as e:
        if 'job' in locals():
            job.status = 'failed'
            job.error_message = str(e)
            job.completed_at = timezone.now()
            job.save()
        raise


@shared_task
def generate_sample_metrics(data_source_id, count=100):
    """
    Generate sample metrics for testing
    """
    try:
        data_source = DataSource.objects.get(id=data_source_id)
        
        metric_names = ['page_views', 'unique_visitors', 'bounce_rate', 'avg_session_duration']
        
        for i in range(count):
            Metric.objects.create(
                data_source=data_source,
                name=random.choice(metric_names),
                metric_type='counter',
                value=random.uniform(10, 1000),
                timestamp=timezone.now() - timedelta(hours=random.randint(0, 168)),  # Last week
                tags={'region': random.choice(['US', 'EU', 'ASIA']), 'platform': random.choice(['web', 'mobile', 'api'])}
            )
        
        return {'created': count, 'data_source': data_source.name}
    
    except DataSource.DoesNotExist:
        return {'error': f'DataSource {data_source_id} not found'}
    except Exception as e:
        return {'error': str(e)}


@shared_task
def generate_report(report_id):
    """
    Generate a report with chart data
    """
    try:
        report = Report.objects.get(id=report_id)
        
        # Get metrics for the report period
        metrics = Metric.objects.filter(
            data_source=report.data_source,
            timestamp__gte=report.start_date,
            timestamp__lte=report.end_date
        )
        
        # Aggregate data for charts
        metric_groups = {}
        for metric in metrics:
            if metric.name not in metric_groups:
                metric_groups[metric.name] = []
            metric_groups[metric.name].append({
                'timestamp': metric.timestamp.isoformat(),
                'value': metric.value,
                'tags': metric.tags
            })
        
        report.data = {
            'metrics': metric_groups,
            'total_records': metrics.count(),
            'generated_at': timezone.now().isoformat(),
        }
        
        # Generate basic chart configuration
        report.chart_config = {
            'type': 'line',
            'data': {
                'labels': [m['timestamp'] for m in list(metric_groups.values())[0]] if metric_groups else [],
                'datasets': [
                    {
                        'label': name,
                        'data': [m['value'] for m in values]
                    } for name, values in metric_groups.items()
                ]
            }
        }
        
        report.save()
        
        return {'report_id': report_id, 'status': 'completed'}
    
    except Report.DoesNotExist:
        return {'error': f'Report {report_id} not found'}
    except Exception as e:
        return {'error': str(e)}


@shared_task
def cleanup_old_metrics(days=30):
    """
    Clean up old metrics data
    """
    cutoff_date = timezone.now() - timedelta(days=days)
    deleted_count, _ = Metric.objects.filter(timestamp__lt=cutoff_date).delete()
    
    return {'deleted_count': deleted_count, 'cutoff_date': cutoff_date.isoformat()}
