# Architecture Overview

## System Architecture

```
┌─────────────────────────────────────────────────────────────────────┐
│                           Client Layer                               │
│  (Web Browser, Mobile App, API Consumers)                           │
└────────────────────────┬────────────────────────────────────────────┘
                         │ HTTPS/REST API
                         ▼
┌─────────────────────────────────────────────────────────────────────┐
│                      Django Application                              │
│  ┌──────────────────────────────────────────────────────────────┐  │
│  │  Django REST Framework + JWT Authentication                  │  │
│  └──────────────────────────────────────────────────────────────┘  │
│  ┌──────────────┐  ┌──────────────┐  ┌───────────────────────┐   │
│  │  Accounts    │  │  Analytics   │  │  Admin Interface      │   │
│  │  - Auth      │  │  - Models    │  │  - Data Management    │   │
│  │  - Users     │  │  - Views     │  │  - Monitoring         │   │
│  │  - Profile   │  │  - Tasks     │  │                       │   │
│  └──────────────┘  └──────────────┘  └───────────────────────┘   │
└────────┬────────────────────┬─────────────────────────────────────┘
         │                    │
         │ PostgreSQL         │ Redis
         ▼                    ▼
┌─────────────────┐  ┌──────────────────────────────────────────────┐
│   PostgreSQL    │  │              Redis                            │
│   Database      │  │  ┌──────────────┐  ┌─────────────────────┐  │
│                 │  │  │ Message      │  │ Cache               │  │
│  - DataSource   │  │  │ Broker       │  │ - Session Data      │  │
│  - Metric       │  │  │ - Tasks      │  │ - Query Results     │  │
│  - AnalyticsJob │  │  │ - Results    │  │                     │  │
│  - Report       │  │  └──────────────┘  └─────────────────────┘  │
│  - User         │  │                                              │
└─────────────────┘  └──────────────────────────────────────────────┘
                                 │
                                 │ Task Queue
                                 ▼
                     ┌───────────────────────────────┐
                     │      Celery Workers           │
                     │  ┌─────────────────────────┐  │
                     │  │ Background Tasks:       │  │
                     │  │ - Process Analytics     │  │
                     │  │ - Generate Metrics      │  │
                     │  │ - Create Reports        │  │
                     │  │ - Data Cleanup          │  │
                     │  └─────────────────────────┘  │
                     └───────────────────────────────┘
                                 │
                                 │ Results
                                 ▼
                     ┌───────────────────────────────┐
                     │     Plotly Visualization      │
                     │  - Line Charts                │
                     │  - Bar Charts                 │
                     │  - Pie Charts                 │
                     │  - Scatter Plots              │
                     └───────────────────────────────┘
```

## Component Breakdown

### 1. Django Application Layer

**Purpose**: Main application server handling HTTP requests and business logic

**Components**:
- **REST API**: Django REST Framework provides RESTful endpoints
- **Authentication**: JWT-based authentication for secure API access
- **Accounts App**: User management and authentication
- **Analytics App**: Core analytics functionality

**Key Features**:
- User registration and authentication
- CRUD operations for all models
- Real-time data querying with filters
- Chart generation and visualization
- Async job management

### 2. Database Layer (PostgreSQL)

**Purpose**: Persistent data storage

**Schema**:
- **User**: Django's built-in user model
- **DataSource**: Different sources of analytics data
- **Metric**: Individual data points with timestamps and tags
- **AnalyticsJob**: Async job tracking and status
- **Report**: Generated reports with chart configurations

**Features**:
- ACID compliance
- Complex queries support
- JSON field support for flexible data
- Full-text search capabilities
- Efficient indexing

### 3. Cache/Message Broker Layer (Redis)

**Purpose**: Caching and message brokering

**Uses**:
- **Message Broker**: Queue management for Celery tasks
- **Result Backend**: Store task results
- **Session Store**: User session data
- **Cache**: Query results and frequently accessed data

### 4. Task Queue Layer (Celery)

**Purpose**: Asynchronous task processing

**Tasks**:
1. **process_analytics_job**: Process analytics jobs with aggregations
2. **generate_sample_metrics**: Create sample data for testing
3. **generate_report**: Create reports with chart data
4. **cleanup_old_metrics**: Remove old metrics data

**Features**:
- Distributed task execution
- Retry mechanism for failed tasks
- Task scheduling with Celery Beat
- Real-time task monitoring

### 5. Visualization Layer (Plotly)

**Purpose**: Interactive data visualization

**Chart Types**:
- Line charts for time series
- Bar charts for comparisons
- Pie charts for distributions
- Scatter plots for correlations

**Features**:
- JSON serializable chart configs
- Interactive charts with zoom and pan
- Export capabilities

## Data Flow

### 1. User Registration & Authentication

```
User → POST /api/auth/register/ → Django → PostgreSQL
                                         ↓
User ← JWT Tokens ←──────────────────────┘

User → POST /api/auth/login/ → Django → Verify → JWT Tokens
```

### 2. Creating a Data Source

```
User → POST /api/analytics/data-sources/ → Django → PostgreSQL
                                                   ↓
User ← Data Source Created ←───────────────────────┘
```

### 3. Generating Metrics (Async)

```
User → POST /api/analytics/data-sources/{id}/generate_metrics/
    ↓
Django → Create Celery Task → Redis (Task Queue)
    ↓                              ↓
User ← Task ID                 Celery Worker
                                   ↓
                           Generate Metrics → PostgreSQL
                                   ↓
                           Update Task Status → Redis
```

### 4. Creating an Analytics Job (Async)

```
User → POST /api/analytics/jobs/ → Django → Create Job → PostgreSQL
                                         ↓
                                    Celery Task → Redis Queue
                                                     ↓
User ← Job Created with Task ID              Celery Worker
                                                     ↓
                                            Process Data → PostgreSQL
                                                     ↓
                                            Update Job Status
```

### 5. Generating a Chart

```
User → POST /api/analytics/reports/generate_chart/
    ↓
Django → Query Metrics → PostgreSQL
    ↓                        ↓
Plotly ← Metrics Data ←──────┘
    ↓
Generate Chart JSON
    ↓
User ← Chart Data
```

## Security Architecture

### Authentication Flow

```
1. User registers → Password hashed (Django's PBKDF2)
2. User logs in → Verify password → Generate JWT tokens
3. Access API → Include JWT in header → Validate token → Process request
```

### Security Layers

1. **Transport Security**: HTTPS in production
2. **Authentication**: JWT tokens with expiration
3. **Authorization**: Permission classes on API endpoints
4. **Database**: Parameterized queries (SQL injection prevention)
5. **CORS**: Configured allowed origins
6. **CSRF**: Django's CSRF protection
7. **Password**: Strong password validation

## Scalability Considerations

### Horizontal Scaling

```
                    Load Balancer
                         │
        ┌────────────────┼────────────────┐
        ▼                ▼                ▼
    Django App 1    Django App 2    Django App 3
        │                │                │
        └────────────────┼────────────────┘
                         ▼
                  PostgreSQL Primary
                         │
        ┌────────────────┴────────────────┐
        ▼                                 ▼
    Read Replica 1                  Read Replica 2
```

### Celery Workers

```
Redis Queue → Worker 1
          ├→ Worker 2
          ├→ Worker 3
          └→ Worker N
```

### Caching Strategy

```
Request → Check Cache → Hit? → Return Cached Data
              │
              └→ Miss → Query DB → Cache Result → Return Data
```

## Technology Stack Summary

| Layer | Technology | Version | Purpose |
|-------|-----------|---------|---------|
| Backend | Django | 4.2.7 | Web framework |
| API | Django REST Framework | 3.14.0 | REST API |
| Database | PostgreSQL | 15+ | Data persistence |
| Cache/Queue | Redis | 7+ | Caching & messaging |
| Task Queue | Celery | 5.3.4 | Async processing |
| Visualization | Plotly | 5.18.0 | Charts |
| Auth | JWT | - | Authentication |
| Container | Docker | - | Deployment |

## Deployment Architecture

### Development

```
Local Machine
├── Django Dev Server (port 8000)
├── PostgreSQL (port 5432)
├── Redis (port 6379)
└── Celery Worker (background)
```

### Production (Docker)

```
Docker Host
├── Nginx (ports 80, 443) → Reverse proxy & static files
├── Django + Gunicorn (port 8000) → Application server
├── PostgreSQL (port 5432) → Database
├── Redis (port 6379) → Cache & queue
├── Celery Workers (multiple) → Task processing
└── Celery Beat → Scheduled tasks
```

## Monitoring & Observability

### Logs
- Application logs (Django)
- Celery task logs
- Nginx access/error logs
- Database query logs

### Metrics
- Request rate and latency
- Task queue depth
- Database connection pool
- Cache hit rate
- Error rate

### Alerts
- High error rate
- Long-running tasks
- Database connection issues
- Disk space warnings

## Future Enhancements

1. **Real-time Updates**: WebSocket support for live dashboards
2. **Advanced Analytics**: Machine learning models for predictions
3. **Data Export**: CSV, Excel, PDF export capabilities
4. **Custom Dashboards**: User-defined dashboard configurations
5. **API Rate Limiting**: Throttling for API endpoints
6. **Audit Logging**: Track all data modifications
7. **Multi-tenancy**: Support for multiple organizations
8. **Advanced Caching**: Query result caching with invalidation
