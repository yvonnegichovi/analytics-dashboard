# Deployment Guide

This guide covers deploying the Analytics Dashboard to production environments.

## Pre-deployment Checklist

- [ ] Review and update security settings
- [ ] Configure production database (PostgreSQL)
- [ ] Set up Redis instance
- [ ] Configure environment variables
- [ ] Set up SSL/TLS certificates
- [ ] Configure firewall rules
- [ ] Set up monitoring and logging
- [ ] Plan backup strategy

## Security Considerations

### 1. Update settings.py for Production

```python
# In production, ensure:
DEBUG = False
ALLOWED_HOSTS = ['yourdomain.com', 'www.yourdomain.com']

# Generate a strong secret key
SECRET_KEY = 'your-production-secret-key-min-50-chars'

# Use strong database passwords
```

### 2. Environment Variables

Never commit sensitive data. Use environment variables for:
- `SECRET_KEY`
- `DB_PASSWORD`
- `REDIS_URL`
- API keys and credentials

### 3. HTTPS Only

Configure your web server to redirect HTTP to HTTPS:

```python
# settings.py
SECURE_SSL_REDIRECT = True
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True
```

### 4. CORS Configuration

Update CORS settings for your frontend domain:

```python
CORS_ALLOWED_ORIGINS = [
    'https://yourdomain.com',
    'https://app.yourdomain.com',
]
```

## Deployment Options

### Option 1: Docker Deployment (Recommended)

#### 1. Build and Push Images

```bash
# Build the image
docker build -t analytics-dashboard:latest .

# Tag for your registry
docker tag analytics-dashboard:latest your-registry/analytics-dashboard:latest

# Push to registry
docker push your-registry/analytics-dashboard:latest
```

#### 2. Production Docker Compose

Create `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  db:
    image: postgres:15-alpine
    environment:
      POSTGRES_DB: ${DB_NAME}
      POSTGRES_USER: ${DB_USER}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
    volumes:
      - postgres_data:/var/lib/postgresql/data
    restart: always

  redis:
    image: redis:7-alpine
    restart: always

  web:
    image: your-registry/analytics-dashboard:latest
    command: gunicorn analytics_dashboard.wsgi:application --bind 0.0.0.0:8000 --workers 4
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media
    env_file:
      - .env.production
    depends_on:
      - db
      - redis
    restart: always

  celery:
    image: your-registry/analytics-dashboard:latest
    command: celery -A analytics_dashboard worker --loglevel=info --concurrency=4
    env_file:
      - .env.production
    depends_on:
      - db
      - redis
    restart: always

  celery-beat:
    image: your-registry/analytics-dashboard:latest
    command: celery -A analytics_dashboard beat --loglevel=info
    env_file:
      - .env.production
    depends_on:
      - db
      - redis
    restart: always

  nginx:
    image: nginx:alpine
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf
      - static_volume:/app/staticfiles
      - media_volume:/app/media
      - ./certs:/etc/nginx/certs
    depends_on:
      - web
    restart: always

volumes:
  postgres_data:
  static_volume:
  media_volume:
```

#### 3. Deploy

```bash
docker-compose -f docker-compose.prod.yml up -d
```

### Option 2: Traditional Server Deployment

#### 1. Server Setup

Install required packages:

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3.12 python3-pip postgresql redis-server nginx supervisor
```

#### 2. Application Setup

```bash
# Clone repository
git clone https://github.com/yvonnegichovi/analytics-dashboard.git
cd analytics-dashboard

# Create virtual environment
python3 -m venv venv
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
pip install gunicorn

# Configure environment
cp .env.example .env.production
# Edit .env.production with production values
```

#### 3. Database Setup

```bash
sudo -u postgres psql
CREATE DATABASE analytics_db;
CREATE USER analytics_user WITH PASSWORD 'secure_password';
GRANT ALL PRIVILEGES ON DATABASE analytics_db TO analytics_user;
\q

# Run migrations
python manage.py migrate
python manage.py collectstatic --noinput
```

#### 4. Gunicorn Configuration

Create `/etc/supervisor/conf.d/analytics-dashboard.conf`:

```ini
[program:analytics-dashboard]
command=/path/to/venv/bin/gunicorn analytics_dashboard.wsgi:application --bind 127.0.0.1:8000 --workers 4
directory=/path/to/analytics-dashboard
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/analytics-dashboard/gunicorn.log
```

#### 5. Celery Configuration

Create `/etc/supervisor/conf.d/celery-worker.conf`:

```ini
[program:celery-worker]
command=/path/to/venv/bin/celery -A analytics_dashboard worker --loglevel=info
directory=/path/to/analytics-dashboard
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/analytics-dashboard/celery-worker.log
```

Create `/etc/supervisor/conf.d/celery-beat.conf`:

```ini
[program:celery-beat]
command=/path/to/venv/bin/celery -A analytics_dashboard beat --loglevel=info
directory=/path/to/analytics-dashboard
user=www-data
autostart=true
autorestart=true
redirect_stderr=true
stdout_logfile=/var/log/analytics-dashboard/celery-beat.log
```

#### 6. Nginx Configuration

Create `/etc/nginx/sites-available/analytics-dashboard`:

```nginx
upstream analytics_dashboard {
    server 127.0.0.1:8000;
}

server {
    listen 80;
    server_name yourdomain.com www.yourdomain.com;
    return 301 https://$server_name$request_uri;
}

server {
    listen 443 ssl http2;
    server_name yourdomain.com www.yourdomain.com;

    ssl_certificate /etc/ssl/certs/your_cert.pem;
    ssl_certificate_key /etc/ssl/private/your_key.pem;

    location /static/ {
        alias /path/to/analytics-dashboard/staticfiles/;
    }

    location /media/ {
        alias /path/to/analytics-dashboard/media/;
    }

    location / {
        proxy_pass http://analytics_dashboard;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

Enable the site:

```bash
sudo ln -s /etc/nginx/sites-available/analytics-dashboard /etc/nginx/sites-enabled/
sudo nginx -t
sudo systemctl restart nginx
```

#### 7. Start Services

```bash
sudo supervisorctl reread
sudo supervisorctl update
sudo supervisorctl start all
```

### Option 3: Cloud Platform Deployment

#### Heroku

1. Install Heroku CLI
2. Create Heroku app:

```bash
heroku create analytics-dashboard
heroku addons:create heroku-postgresql:hobby-dev
heroku addons:create heroku-redis:hobby-dev
```

3. Create `Procfile`:

```
web: gunicorn analytics_dashboard.wsgi --log-file -
worker: celery -A analytics_dashboard worker --loglevel=info
beat: celery -A analytics_dashboard beat --loglevel=info
```

4. Deploy:

```bash
git push heroku main
heroku run python manage.py migrate
heroku run python manage.py createsuperuser
```

#### AWS

Use AWS Elastic Beanstalk, ECS, or EC2 with the traditional deployment method.

#### Google Cloud Platform

Use Google Cloud Run, App Engine, or Compute Engine.

## Post-Deployment

### 1. Run Migrations

```bash
python manage.py migrate
```

### 2. Collect Static Files

```bash
python manage.py collectstatic --noinput
```

### 3. Create Superuser

```bash
python manage.py createsuperuser
```

### 4. Test the Deployment

- Check if the website loads
- Test API endpoints
- Verify Celery tasks are processing
- Check database connections
- Test authentication

## Monitoring

### Application Monitoring

Consider using:
- Sentry for error tracking
- New Relic or DataDog for performance monitoring
- ELK stack for log aggregation

### Database Monitoring

- Monitor connection pool usage
- Set up query performance monitoring
- Configure automated backups

### Celery Monitoring

Use Flower for Celery monitoring:

```bash
pip install flower
celery -A analytics_dashboard flower
```

## Backup Strategy

### Database Backups

```bash
# PostgreSQL backup
pg_dump analytics_db > backup_$(date +%Y%m%d_%H%M%S).sql

# Automated daily backups with cron
0 2 * * * /usr/bin/pg_dump analytics_db > /backups/analytics_db_$(date +\%Y\%m\%d).sql
```

### Media Files Backup

```bash
# Backup media files
tar -czf media_backup_$(date +%Y%m%d).tar.gz /path/to/media/
```

## Scaling

### Horizontal Scaling

- Add more Gunicorn workers
- Add more Celery workers
- Use load balancer for multiple app servers

### Database Scaling

- Use PostgreSQL read replicas
- Implement connection pooling with PgBouncer
- Consider database sharding for large datasets

### Redis Scaling

- Use Redis Cluster for high availability
- Implement Redis Sentinel for automatic failover

## Maintenance

### Updates

```bash
# Pull latest code
git pull origin main

# Update dependencies
pip install -r requirements.txt

# Run migrations
python manage.py migrate

# Collect static files
python manage.py collectstatic --noinput

# Restart services
sudo supervisorctl restart all
```

### Log Rotation

Configure logrotate for application logs:

```bash
/var/log/analytics-dashboard/*.log {
    daily
    rotate 14
    compress
    delaycompress
    notifempty
    create 0640 www-data www-data
    sharedscripts
    postrotate
        supervisorctl restart analytics-dashboard
    endscript
}
```

## Troubleshooting

### Common Issues

1. **502 Bad Gateway**: Check Gunicorn is running
2. **Database connection errors**: Verify PostgreSQL credentials
3. **Celery tasks not executing**: Check Redis connection
4. **Static files not loading**: Run collectstatic and check Nginx config

### Debug Mode

Never run with DEBUG=True in production. Use proper logging instead.

## Support

For deployment issues, please open an issue on GitHub.
