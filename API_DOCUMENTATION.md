# API Documentation

## Base URL
```
http://localhost:8000/api/
```

## Authentication

All endpoints except registration and login require JWT authentication.

Include the token in the Authorization header:
```
Authorization: Bearer <your_access_token>
```

---

## Authentication Endpoints

### Register a New User
**POST** `/api/auth/register/`

Request:
```json
{
  "username": "johndoe",
  "password": "SecurePassword123!",
  "password2": "SecurePassword123!",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe"
}
```

Response:
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe"
}
```

### Login
**POST** `/api/auth/login/`

Request:
```json
{
  "username": "johndoe",
  "password": "SecurePassword123!"
}
```

Response:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc...",
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Refresh Token
**POST** `/api/auth/token/refresh/`

Request:
```json
{
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGc..."
}
```

### Get User Profile
**GET** `/api/auth/profile/`

Response:
```json
{
  "id": 1,
  "username": "johndoe",
  "email": "john@example.com",
  "first_name": "John",
  "last_name": "Doe",
  "date_joined": "2024-11-05T14:00:00Z"
}
```

### Update User Profile
**PUT** `/api/auth/profile/`

Request:
```json
{
  "email": "newemail@example.com",
  "first_name": "Johnny"
}
```

### Change Password
**POST** `/api/auth/change-password/`

Request:
```json
{
  "old_password": "SecurePassword123!",
  "new_password": "NewSecurePassword456!"
}
```

### Get User Statistics
**GET** `/api/auth/stats/`

Response:
```json
{
  "username": "johndoe",
  "email": "john@example.com",
  "jobs_created": 15,
  "reports_created": 8,
  "date_joined": "2024-11-05T14:00:00Z"
}
```

---

## Data Sources

### List Data Sources
**GET** `/api/analytics/data-sources/`

Response:
```json
{
  "count": 2,
  "next": null,
  "previous": null,
  "results": [
    {
      "id": 1,
      "name": "Website Analytics",
      "description": "Main website analytics",
      "is_active": true,
      "created_at": "2024-11-05T14:00:00Z",
      "updated_at": "2024-11-05T14:00:00Z",
      "metrics_count": 150
    }
  ]
}
```

### Create Data Source
**POST** `/api/analytics/data-sources/`

Request:
```json
{
  "name": "Mobile App",
  "description": "iOS and Android app analytics",
  "is_active": true
}
```

### Get Data Source
**GET** `/api/analytics/data-sources/{id}/`

### Update Data Source
**PUT** `/api/analytics/data-sources/{id}/`

### Delete Data Source
**DELETE** `/api/analytics/data-sources/{id}/`

### Generate Sample Metrics
**POST** `/api/analytics/data-sources/{id}/generate_metrics/`

Request:
```json
{
  "count": 500
}
```

Response:
```json
{
  "message": "Generating 500 sample metrics",
  "task_id": "abc123-task-id",
  "data_source": "Website Analytics"
}
```

---

## Metrics

### List Metrics
**GET** `/api/analytics/metrics/`

Query Parameters:
- `data_source` - Filter by data source ID
- `name` - Filter by metric name
- `metric_type` - Filter by type (counter, gauge, histogram)
- `start_date` - Filter by start date (ISO 8601)
- `end_date` - Filter by end date (ISO 8601)
- `page` - Page number
- `page_size` - Results per page

Response:
```json
{
  "count": 150,
  "next": "http://localhost:8000/api/analytics/metrics/?page=2",
  "previous": null,
  "results": [
    {
      "id": 1,
      "data_source": 1,
      "data_source_name": "Website Analytics",
      "name": "page_views",
      "metric_type": "counter",
      "value": 1250.5,
      "timestamp": "2024-11-05T14:00:00Z",
      "tags": {
        "region": "US",
        "platform": "web"
      },
      "created_at": "2024-11-05T14:00:00Z"
    }
  ]
}
```

### Create Metric
**POST** `/api/analytics/metrics/`

Request:
```json
{
  "data_source": 1,
  "name": "unique_visitors",
  "metric_type": "gauge",
  "value": 523.0,
  "tags": {
    "region": "EU",
    "platform": "mobile"
  }
}
```

---

## Analytics Jobs

### List Jobs
**GET** `/api/analytics/jobs/`

Response:
```json
{
  "count": 5,
  "results": [
    {
      "id": 1,
      "name": "Daily Analytics Processing",
      "description": "Process daily analytics data",
      "status": "completed",
      "task_id": "abc123-task-id",
      "data_source": 1,
      "data_source_name": "Website Analytics",
      "parameters": {
        "data_source_id": 1,
        "metric_name": "page_views"
      },
      "result": {
        "total_count": 150,
        "average_value": 1234.56,
        "max_value": 5000.0,
        "min_value": 10.0
      },
      "error_message": "",
      "created_by": 1,
      "created_by_username": "johndoe",
      "created_at": "2024-11-05T14:00:00Z",
      "started_at": "2024-11-05T14:00:05Z",
      "completed_at": "2024-11-05T14:00:10Z",
      "duration": 5.0
    }
  ]
}
```

### Create Job (Auto-starts async processing)
**POST** `/api/analytics/jobs/`

Request:
```json
{
  "name": "Hourly Metrics Processing",
  "description": "Process hourly metrics",
  "data_source": 1,
  "parameters": {
    "data_source_id": 1,
    "metric_name": "page_views"
  }
}
```

Response:
```json
{
  "id": 2,
  "name": "Hourly Metrics Processing",
  "status": "pending",
  "task_id": "xyz789-task-id",
  ...
}
```

### Get Job Details
**GET** `/api/analytics/jobs/{id}/`

### Retry Failed Job
**POST** `/api/analytics/jobs/{id}/retry/`

Response:
```json
{
  "message": "Job retry initiated",
  "task_id": "new-task-id"
}
```

---

## Reports

### List Reports
**GET** `/api/analytics/reports/`

Response:
```json
{
  "count": 3,
  "results": [
    {
      "id": 1,
      "title": "Weekly Traffic Report",
      "report_type": "weekly",
      "data_source": 1,
      "data_source_name": "Website Analytics",
      "start_date": "2024-10-29T00:00:00Z",
      "end_date": "2024-11-05T23:59:59Z",
      "data": {
        "metrics": {...},
        "total_records": 1050
      },
      "chart_config": {
        "type": "line",
        "data": {...}
      },
      "created_by": 1,
      "created_by_username": "johndoe",
      "created_at": "2024-11-05T14:00:00Z",
      "updated_at": "2024-11-05T14:00:00Z"
    }
  ]
}
```

### Create Report (Auto-generates report async)
**POST** `/api/analytics/reports/`

Request:
```json
{
  "title": "Monthly Performance Report",
  "report_type": "monthly",
  "data_source": 1,
  "start_date": "2024-10-01T00:00:00Z",
  "end_date": "2024-10-31T23:59:59Z"
}
```

### Get Report
**GET** `/api/analytics/reports/{id}/`

### View Report Chart
**GET** `/api/analytics/reports/{id}/view_chart/`

Response:
```json
{
  "title": "Monthly Performance Report",
  "chart_config": {
    "type": "line",
    "data": {...}
  },
  "data": {...}
}
```

### Generate Chart
**POST** `/api/analytics/reports/generate_chart/`

Request:
```json
{
  "data_source_id": 1,
  "metric_name": "page_views",
  "start_date": "2024-10-29T00:00:00Z",
  "end_date": "2024-11-05T23:59:59Z",
  "chart_type": "line"
}
```

Chart Types:
- `line` - Line chart
- `bar` - Bar chart
- `pie` - Pie chart
- `scatter` - Scatter plot

Response:
```json
{
  "chart_data": {
    "data": [...],
    "layout": {...}
  },
  "total_metrics": 150,
  "date_range": {
    "start": "2024-10-29T00:00:00Z",
    "end": "2024-11-05T23:59:59Z"
  }
}
```

---

## Error Responses

All endpoints return standard error responses:

### 400 Bad Request
```json
{
  "field_name": ["Error message"]
}
```

### 401 Unauthorized
```json
{
  "detail": "Authentication credentials were not provided."
}
```

### 404 Not Found
```json
{
  "detail": "Not found."
}
```

### 500 Internal Server Error
```json
{
  "detail": "Internal server error."
}
```

---

## Rate Limiting

No rate limiting is currently implemented. Consider implementing rate limiting for production use.

## Pagination

List endpoints support pagination:
- `page` - Page number (default: 1)
- `page_size` - Results per page (default: 50, max: 100)

## Filtering

Many list endpoints support filtering via query parameters. Check individual endpoint documentation for available filters.
