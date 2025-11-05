from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from analytics.models import DataSource, Metric
from analytics.tasks import generate_sample_metrics
from datetime import timedelta
from django.utils import timezone
import random


class Command(BaseCommand):
    help = 'Generate sample data for testing the analytics dashboard'

    def add_arguments(self, parser):
        parser.add_argument(
            '--metrics',
            type=int,
            default=500,
            help='Number of metrics to generate'
        )
        parser.add_argument(
            '--sources',
            type=int,
            default=3,
            help='Number of data sources to create'
        )

    def handle(self, *args, **options):
        metrics_count = options['metrics']
        sources_count = options['sources']

        self.stdout.write('Generating sample data...')

        # Create a test user if doesn't exist
        user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@example.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            user.set_password('admin')
            user.save()
            self.stdout.write(self.style.SUCCESS('Created admin user (username: admin, password: admin)'))

        # Create data sources
        source_names = ['Website Analytics', 'Mobile App', 'API Services', 'Customer Portal', 'Admin Dashboard']
        data_sources = []
        
        for i in range(sources_count):
            name = source_names[i % len(source_names)]
            source, created = DataSource.objects.get_or_create(
                name=f"{name} {i+1}" if i > 0 else name,
                defaults={
                    'description': f'Sample data source for {name}',
                    'is_active': True
                }
            )
            data_sources.append(source)
            if created:
                self.stdout.write(f'Created data source: {source.name}')

        # Generate metrics for each data source
        metric_names = ['page_views', 'unique_visitors', 'bounce_rate', 'avg_session_duration', 
                        'conversion_rate', 'error_rate', 'response_time', 'api_calls']
        
        total_created = 0
        for source in data_sources:
            metrics_per_source = metrics_count // sources_count
            
            for i in range(metrics_per_source):
                metric_name = random.choice(metric_names)
                
                # Different value ranges for different metrics
                if 'rate' in metric_name:
                    value = random.uniform(0, 100)
                elif 'time' in metric_name or 'duration' in metric_name:
                    value = random.uniform(100, 5000)
                else:
                    value = random.uniform(10, 10000)
                
                Metric.objects.create(
                    data_source=source,
                    name=metric_name,
                    metric_type=random.choice(['counter', 'gauge', 'histogram']),
                    value=value,
                    timestamp=timezone.now() - timedelta(hours=random.randint(0, 720)),  # Last 30 days
                    tags={
                        'region': random.choice(['US', 'EU', 'ASIA', 'AU']),
                        'platform': random.choice(['web', 'mobile', 'api', 'desktop']),
                        'environment': random.choice(['production', 'staging'])
                    }
                )
                total_created += 1

        self.stdout.write(self.style.SUCCESS(
            f'\nSuccessfully generated:\n'
            f'  - {sources_count} data sources\n'
            f'  - {total_created} metrics\n'
            f'  - 1 admin user (if not existed)\n'
        ))
