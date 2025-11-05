from django.test import TestCase
from django.contrib.auth.models import User
from django.utils import timezone
from datetime import timedelta
from rest_framework.test import APITestCase
from rest_framework import status
from .models import DataSource, Metric, AnalyticsJob, Report


class DataSourceModelTest(TestCase):
    def setUp(self):
        self.data_source = DataSource.objects.create(
            name="Test Source",
            description="Test Description",
            is_active=True
        )

    def test_data_source_creation(self):
        self.assertEqual(self.data_source.name, "Test Source")
        self.assertTrue(self.data_source.is_active)
        self.assertIsNotNone(self.data_source.created_at)

    def test_data_source_str(self):
        self.assertEqual(str(self.data_source), "Test Source")


class MetricModelTest(TestCase):
    def setUp(self):
        self.data_source = DataSource.objects.create(name="Test Source")
        self.metric = Metric.objects.create(
            data_source=self.data_source,
            name="page_views",
            metric_type="counter",
            value=1234.5,
            tags={"region": "US"}
        )

    def test_metric_creation(self):
        self.assertEqual(self.metric.name, "page_views")
        self.assertEqual(self.metric.value, 1234.5)
        self.assertEqual(self.metric.tags["region"], "US")

    def test_metric_str(self):
        self.assertEqual(str(self.metric), "page_views - 1234.5")


class AnalyticsJobModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.data_source = DataSource.objects.create(name="Test Source")
        self.job = AnalyticsJob.objects.create(
            name="Test Job",
            description="Test Description",
            data_source=self.data_source,
            created_by=self.user,
            status="pending"
        )

    def test_job_creation(self):
        self.assertEqual(self.job.name, "Test Job")
        self.assertEqual(self.job.status, "pending")
        self.assertEqual(self.job.created_by, self.user)

    def test_job_str(self):
        self.assertEqual(str(self.job), "Test Job - pending")


class ReportModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user(username="testuser", password="testpass")
        self.data_source = DataSource.objects.create(name="Test Source")
        self.report = Report.objects.create(
            title="Test Report",
            report_type="daily",
            data_source=self.data_source,
            start_date=timezone.now() - timedelta(days=1),
            end_date=timezone.now(),
            created_by=self.user
        )

    def test_report_creation(self):
        self.assertEqual(self.report.title, "Test Report")
        self.assertEqual(self.report.report_type, "daily")

    def test_report_str(self):
        self.assertIn("Test Report", str(self.report))


class AuthAPITest(APITestCase):
    def test_user_registration(self):
        url = '/api/auth/register/'
        data = {
            'username': 'newuser',
            'password': 'NewPass123!',
            'password2': 'NewPass123!',
            'email': 'new@example.com'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertTrue(User.objects.filter(username='newuser').exists())

    def test_user_login(self):
        # Create a user first
        User.objects.create_user(username='testuser', password='TestPass123!')
        
        url = '/api/auth/login/'
        data = {
            'username': 'testuser',
            'password': 'TestPass123!'
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertIn('access', response.data)
        self.assertIn('refresh', response.data)


class DataSourceAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.force_authenticate(user=self.user)

    def test_create_data_source(self):
        url = '/api/analytics/data-sources/'
        data = {
            'name': 'New Source',
            'description': 'Test Description',
            'is_active': True
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(DataSource.objects.count(), 1)

    def test_list_data_sources(self):
        DataSource.objects.create(name='Source 1')
        DataSource.objects.create(name='Source 2')
        
        url = '/api/analytics/data-sources/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 2)


class MetricAPITest(APITestCase):
    def setUp(self):
        self.user = User.objects.create_user(username='testuser', password='testpass')
        self.client.force_authenticate(user=self.user)
        self.data_source = DataSource.objects.create(name='Test Source')

    def test_create_metric(self):
        url = '/api/analytics/metrics/'
        data = {
            'data_source': self.data_source.id,
            'name': 'page_views',
            'metric_type': 'counter',
            'value': 100.0
        }
        response = self.client.post(url, data, format='json')
        self.assertEqual(response.status_code, status.HTTP_201_CREATED)
        self.assertEqual(Metric.objects.count(), 1)

    def test_list_metrics(self):
        Metric.objects.create(
            data_source=self.data_source,
            name='test_metric',
            value=50.0
        )
        
        url = '/api/analytics/metrics/'
        response = self.client.get(url)
        self.assertEqual(response.status_code, status.HTTP_200_OK)
        self.assertEqual(len(response.data['results']), 1)

