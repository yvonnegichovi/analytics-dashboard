# Analytics Dashboard

A comprehensive analytics dashboard built with Django, PostgreSQL, Celery, and Redis. This application provides real-time data analytics, async job processing, interactive charts, and user authentication.

## Features

- **Django Framework**: Robust web framework with REST API support
- **PostgreSQL Database**: Reliable and scalable data storage
- **Celery**: Asynchronous task queue for background job processing
- **Redis**: Message broker and caching layer
- **JWT Authentication**: Secure user authentication and authorization
- **Interactive Charts**: Data visualization with Plotly
- **RESTful API**: Complete API for all operations
- **Admin Interface**: Django admin for data management

## Tech Stack

- Python 3.12
- Django 4.2.7
- Django REST Framework 3.14.0
- PostgreSQL 15
- Redis 7
- Celery 5.3.4
- Plotly 5.18.0

## Prerequisites

- Python 3.12+
- PostgreSQL 15+
- Redis 7+
- Docker & Docker Compose (optional)

## Quick Start with Docker

1. Clone the repository:
```bash
git clone https://github.com/yvonnegichovi/analytics-dashboard.git
cd analytics-dashboard
```

2. Copy the environment file:
```bash
cp .env.example .env
```

3. Start all services with Docker Compose:
```bash
docker-compose up -d
```

4. Run migrations:
```bash
docker-compose exec web python manage.py migrate
```

5. Create a superuser:
```bash
docker-compose exec web python manage.py createsuperuser
```

6. Generate sample data (optional):
```bash
docker-compose exec web python manage.py generate_sample_data --metrics 1000 --sources 5
```

7. Access the application:
- API: http://localhost:8000/api/
- Admin: http://localhost:8000/admin/

## Manual Installation

1. Clone the repository:
```bash
git clone https://github.com/yvonnegichovi/analytics-dashboard.git
cd analytics-dashboard
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

4. Set up PostgreSQL database:
```bash
createdb analytics_db
```

5. Copy and configure environment variables:
```bash
cp .env.example .env
# Edit .env with your database and Redis credentials
```

6. Run migrations:
```bash
python manage.py migrate
```

7. Create a superuser:
```bash
python manage.py createsuperuser
```

8. Generate sample data (optional):
```bash
python manage.py generate_sample_data --metrics 1000 --sources 5
```

9. Start Redis (in a separate terminal):
```bash
redis-server
```

10. Start Celery worker (in a separate terminal):
```bash
celery -A analytics_dashboard worker --loglevel=info
```

11. Start Celery beat (in a separate terminal, optional):
```bash
celery -A analytics_dashboard beat --loglevel=info
```

12. Start the development server:
```bash
python manage.py runserver
```

## API Endpoints

### Authentication
- `POST /api/auth/register/` - Register a new user
- `POST /api/auth/login/` - Login and get JWT tokens
- `POST /api/auth/token/refresh/` - Refresh access token
- `GET /api/auth/profile/` - Get user profile
- `PUT /api/auth/profile/` - Update user profile
- `POST /api/auth/change-password/` - Change password
- `GET /api/auth/stats/` - Get user statistics

### Analytics
- `GET /api/analytics/data-sources/` - List all data sources
- `POST /api/analytics/data-sources/` - Create a data source
- `GET /api/analytics/data-sources/{id}/` - Get data source details
- `PUT /api/analytics/data-sources/{id}/` - Update data source
- `DELETE /api/analytics/data-sources/{id}/` - Delete data source
- `POST /api/analytics/data-sources/{id}/generate_metrics/` - Generate sample metrics

### Metrics
- `GET /api/analytics/metrics/` - List all metrics (supports filtering)
- `POST /api/analytics/metrics/` - Create a metric
- `GET /api/analytics/metrics/{id}/` - Get metric details

### Jobs
- `GET /api/analytics/jobs/` - List all analytics jobs
- `POST /api/analytics/jobs/` - Create and start a new job
- `GET /api/analytics/jobs/{id}/` - Get job details
- `POST /api/analytics/jobs/{id}/retry/` - Retry a failed job

### Reports
- `GET /api/analytics/reports/` - List all reports
- `POST /api/analytics/reports/` - Create a new report
- `GET /api/analytics/reports/{id}/` - Get report details
- `GET /api/analytics/reports/{id}/view_chart/` - Get chart visualization
- `POST /api/analytics/reports/generate_chart/` - Generate chart data

## Usage Examples

### 1. Register a User
```bash
curl -X POST http://localhost:8000/api/auth/register/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "SecurePass123!",
    "password2": "SecurePass123!",
    "email": "test@example.com"
  }'
```

### 2. Login
```bash
curl -X POST http://localhost:8000/api/auth/login/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "testuser",
    "password": "SecurePass123!"
  }'
```

### 3. Create a Data Source
```bash
curl -X POST http://localhost:8000/api/analytics/data-sources/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Website Analytics",
    "description": "Analytics for main website",
    "is_active": true
  }'
```

### 4. Generate Sample Metrics
```bash
curl -X POST http://localhost:8000/api/analytics/data-sources/1/generate_metrics/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "count": 100
  }'
```

### 5. Create an Analytics Job
```bash
curl -X POST http://localhost:8000/api/analytics/jobs/ \
  -H "Content-Type: application/json" \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -d '{
    "name": "Daily Analytics",
    "description": "Process daily analytics data",
    "data_source": 1,
    "parameters": {
      "data_source_id": 1,
      "metric_name": "page_views"
    }
  }'
```

### 6. Generate Chart Data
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

## Project Structure

```
analytics-dashboard/
├── analytics/                  # Analytics app
│   ├── management/
│   │   └── commands/
│   │       └── generate_sample_data.py
│   ├── migrations/
│   ├── admin.py               # Admin interface
│   ├── models.py              # Data models
│   ├── serializers.py         # API serializers
│   ├── tasks.py               # Celery tasks
│   ├── urls.py                # App URLs
│   └── views.py               # API views
├── accounts/                   # Authentication app
│   ├── migrations/
│   ├── serializers.py
│   ├── urls.py
│   └── views.py
├── analytics_dashboard/        # Project settings
│   ├── __init__.py
│   ├── celery.py              # Celery configuration
│   ├── settings.py            # Django settings
│   ├── urls.py                # Main URLs
│   └── wsgi.py
├── .env.example               # Environment variables template
├── .gitignore
├── docker-compose.yml         # Docker Compose configuration
├── Dockerfile                 # Docker image
├── manage.py                  # Django management script
├── README.md
└── requirements.txt           # Python dependencies
```

## Models

### DataSource
- Represents different data sources for analytics
- Fields: name, description, is_active, timestamps

### Metric
- Stores individual metric measurements
- Fields: data_source, name, metric_type, value, timestamp, tags
- Types: counter, gauge, histogram

### AnalyticsJob
- Tracks async analytics processing jobs
- Fields: name, description, status, task_id, parameters, result
- Status: pending, processing, completed, failed

### Report
- Stores generated reports with chart configurations
- Fields: title, report_type, data_source, date range, data, chart_config
- Types: daily, weekly, monthly, custom

## Celery Tasks

- `process_analytics_job` - Process analytics jobs asynchronously
- `generate_sample_metrics` - Generate sample metrics for testing
- `generate_report` - Generate reports with chart data
- `cleanup_old_metrics` - Clean up old metric data

## Configuration

Key settings in `.env`:

- `SECRET_KEY` - Django secret key
- `DEBUG` - Debug mode (True/False)
- `DB_NAME`, `DB_USER`, `DB_PASSWORD`, `DB_HOST`, `DB_PORT` - PostgreSQL settings
- `REDIS_URL` - Redis connection URL
- `CELERY_BROKER_URL` - Celery broker URL
- `CELERY_RESULT_BACKEND` - Celery result backend URL
- `CORS_ALLOWED_ORIGINS` - CORS allowed origins

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## License

This project is open source and available under the MIT License.

## Support

For issues and questions, please open an issue on GitHub.
