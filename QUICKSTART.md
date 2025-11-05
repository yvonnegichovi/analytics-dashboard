# Quick Start Guide

This guide will help you get started with the Analytics Dashboard in under 5 minutes.

## Prerequisites

- Docker and Docker Compose installed
- OR Python 3.12+, PostgreSQL 15+, and Redis 7+

## Option 1: Quick Start with Docker (Recommended)

1. **Clone the repository**
```bash
git clone https://github.com/yvonnegichovi/analytics-dashboard.git
cd analytics-dashboard
```

2. **Copy environment file**
```bash
cp .env.example .env
```

3. **Start all services**
```bash
docker-compose up -d
```

4. **Run migrations**
```bash
docker-compose exec web python manage.py migrate
```

5. **Create admin user**
```bash
docker-compose exec web python manage.py createsuperuser
```

6. **Generate sample data**
```bash
docker-compose exec web python manage.py generate_sample_data --metrics 1000 --sources 5
```

7. **Access the application**
- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/

That's it! 🎉

## Option 2: Manual Installation

1. **Clone and setup virtual environment**
```bash
git clone https://github.com/yvonnegichovi/analytics-dashboard.git
cd analytics-dashboard
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

2. **Install dependencies**
```bash
pip install -r requirements.txt
```

3. **Setup PostgreSQL**
```bash
createdb analytics_db
```

4. **Configure environment**
```bash
cp .env.example .env
# Edit .env with your PostgreSQL credentials
```

5. **Run migrations**
```bash
python manage.py migrate
```

6. **Create superuser**
```bash
python manage.py createsuperuser
```

7. **Generate sample data**
```bash
python manage.py generate_sample_data --metrics 1000 --sources 5
```

8. **Start services** (use separate terminals)

Terminal 1 - Redis:
```bash
redis-server
```

Terminal 2 - Celery Worker:
```bash
celery -A analytics_dashboard worker --loglevel=info
```

Terminal 3 - Django Server:
```bash
python manage.py runserver
```

9. **Access the application**
- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/

## First Steps

### 1. Get API Access Token

Register a user:
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "Test123Pass!",
    "password2": "Test123Pass!",
    "email": "test@example.com"
  }'
```

Login to get tokens:
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "Test123Pass!"
  }'
```

Save the `access` token from the response.

### 2. Create a Data Source

```bash
curl -X POST http://localhost:8000/api/analytics/data-sources/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "My Website",
    "description": "Main website analytics",
    "is_active": true
  }'
```

### 3. Generate Sample Metrics

```bash
curl -X POST http://localhost:8000/api/analytics/data-sources/1/generate_metrics/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{"count": 200}'
```

This will trigger a Celery task to generate 200 sample metrics.

### 4. View Metrics

```bash
curl -X GET "http://localhost:8000/api/analytics/metrics/?page_size=10" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 5. Create an Analytics Job

```bash
curl -X POST http://localhost:8000/api/analytics/jobs/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Daily Analytics",
    "description": "Process daily analytics",
    "data_source": 1,
    "parameters": {
      "data_source_id": 1,
      "metric_name": "page_views"
    }
  }'
```

The job will be processed asynchronously by Celery. Check the job status:

```bash
curl -X GET http://localhost:8000/api/analytics/jobs/1/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN"
```

### 6. Generate a Chart

```bash
curl -X POST http://localhost:8000/api/analytics/reports/generate_chart/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "data_source_id": 1,
    "metric_name": "page_views",
    "chart_type": "line"
  }'
```

### 7. Create a Report

```bash
curl -X POST http://localhost:8000/api/analytics/reports/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "title": "Weekly Report",
    "report_type": "weekly",
    "data_source": 1,
    "start_date": "2024-10-29T00:00:00Z",
    "end_date": "2024-11-05T23:59:59Z"
  }'
```

## Using the Admin Interface

1. Navigate to http://localhost:8000/admin/
2. Login with your superuser credentials
3. You can:
   - View and manage data sources
   - Browse metrics
   - Monitor analytics jobs
   - View reports
   - Manage users

## Monitoring Celery Tasks

Check Celery worker logs:
```bash
docker-compose logs -f celery
# Or for manual installation, check the terminal where celery is running
```

## Stopping the Application

With Docker:
```bash
docker-compose down
```

Manual installation:
- Press Ctrl+C in each terminal running Redis, Celery, and Django

## Common Issues

### Port already in use
Change the port in docker-compose.yml or when running `python manage.py runserver 0.0.0.0:8080`

### Database connection error
Check your PostgreSQL service is running and .env credentials are correct

### Celery tasks not executing
Ensure Redis is running and Celery worker is started

### ModuleNotFoundError
Ensure all dependencies are installed: `pip install -r requirements.txt`

## Next Steps

- Read the [API Documentation](API_DOCUMENTATION.md) for detailed endpoint information
- Check the [README](README.md) for advanced configuration
- Explore the Django admin interface
- Create custom metrics and reports
- Build integrations with your existing systems

## Support

For issues and questions, please open an issue on GitHub.
