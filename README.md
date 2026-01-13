# TaskScope - Multi-User Task & Analytics Management System

A production-ready Django REST API for task management with role-based access control, comprehensive analytics, and enterprise-grade security features.

## 🚀 Features

### Core Functionality
- **User Management**: Role-based authentication (Admin, Manager, User)
- **Task Management**: Complete CRUD operations with status tracking
- **Analytics Engine**: Comprehensive reporting and insights
- **Real-time Monitoring**: Logging, metrics, and health checks

### Security & Performance
- **JWT Authentication**: Secure token-based authentication
- **Role-Based Access Control**: Granular permissions by user role
- **Rate Limiting**: API protection against abuse
- **Security Headers**: OWASP-compliant security measures
- **Input Validation**: Comprehensive data sanitization
- **Logging & Monitoring**: Detailed audit trails

### API Documentation
- **OpenAPI/Swagger**: Interactive API documentation
- **ReDoc**: Alternative documentation view
- **Auto-generated**: Always up-to-date API specs

## 📋 Architecture

```
TaskScope/
├── TaskScope/           # Core Django configuration
│   ├── settings.py      # Environment-aware settings
│   ├── urls.py         # URL routing
│   ├── exceptions.py   # Global error handling
│   ├── middleware.py   # Custom middleware
│   ├── security.py     # Security utilities
│   └── logging_config.py # Logging configuration
├── users/              # User management app
├── tasks/              # Task management app
├── analytics/          # Analytics engine
├── nginx/              # Nginx configuration
├── scripts/            # Deployment and utility scripts
└── tests.py            # Base test utilities
```

## 🛠️ Technology Stack

### Backend
- **Backend**: Django 6.0.1, Django REST Framework 3.16.1
- **Database**: PostgreSQL 15
- **Authentication**: JWT (djangorestframework-simplejwt)
- **Documentation**: drf-spectacular (OpenAPI 3.0)
- **Security**: django-cors-headers, custom security middleware
- **Deployment**: Docker, Docker Compose, Nginx
- **Testing**: Django Test Framework, pytest

## 🚀 Quick Start

### Option 1: Docker (Recommended)

```bash
# Clone the repository
git clone <repository-url>
cd TaskScope

# Create environment file
cp .env.example .env
# Edit .env with your configuration

# Deploy with Docker Compose
chmod +x scripts/deploy.sh
./scripts/deploy.sh
```

### Option 2: Local Development

```bash
# Clone the repository
git clone <repository-url>
cd TaskScope

# Create virtual environment
python -m venv venv
source venv/bin/activate  # Linux/Mac
# or venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt

# Set up PostgreSQL
# Create database: taskscope_db

# Configure environment variables
cp .env.example .env
# Edit .env with your database credentials

# Run migrations
python manage.py migrate

# Create superuser
python manage.py createsuperuser

# Start development server
python manage.py runserver
```

## ⚙️ Configuration

### Backend Environment Variables

Create a `.env` file in the root directory:

```bash
# Core Settings
DEBUG=False                                    # Set to False in production
SECRET_KEY=your-secret-key-here               # Generate with: openssl rand -base64 50
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com

# Database Configuration
DB_NAME=taskscope_db
DB_USER=postgres
DB_PASSWORD=your-secure-password
DB_HOST=localhost                              # Use 'db' for Docker
DB_PORT=5432

# JWT Configuration
JWT_SECRET_KEY=your-jwt-secret-key            # Generate with: openssl rand -base64 50
```

### Production Settings

For production deployment, ensure:

1. **DEBUG=False** in environment variables
2. **Secure SECRET_KEY** and **JWT_SECRET_KEY**
3. **Database credentials** are properly configured
4. **ALLOWED_HOSTS** includes your domain
5. **HTTPS** is enabled (recommended)
6. **Firewall** rules are configured

## 📚 API Documentation

Once running, access the interactive API documentation:

- **Swagger UI**: http://localhost:8000/api/docs/
- **ReDoc**: http://localhost:8000/api/redoc/
- **OpenAPI Schema**: http://localhost:8000/api/schema/

### API Endpoints

#### Authentication
- `POST /api/auth/register/` - User registration
- `POST /api/auth/login/` - User login
- `POST /api/auth/logout/` - User logout
- `GET/PUT /api/auth/profile/` - User profile
- `GET /api/auth/users/` - User management (Admin/Manager)

#### Task Management
- `POST /api/tasks/` - Create task (Admin/Manager)
- `GET /api/tasks/` - List tasks (role-filtered)
- `GET /api/tasks/<id>/` - Retrieve task
- `PUT /api/tasks/<id>/` - Update task
- `DELETE /api/tasks/<id>/` - Delete task (Admin only)
- `PUT /api/tasks/<id>/assign/` - Assign task (Admin/Manager)
- `POST /api/tasks/<id>/update-status/` - Update status
- `GET /api/tasks/statistics/` - Task statistics

#### Analytics
- `GET /api/analytics/overview/` - Overview analytics
- `GET /api/analytics/user-performance/` - User performance
- `GET /api/analytics/task-distribution/` - Task distribution
- `GET /api/analytics/overdue-tasks/` - Overdue tasks
- `GET /api/analytics/productivity-metrics/` - Productivity metrics
- `GET /api/analytics/personal/` - Personal analytics

## 🔐 Security Features

### Authentication & Authorization
- **JWT Tokens**: Secure, time-limited access tokens
- **Role-Based Access**: Admin, Manager, User roles with specific permissions
- **Token Refresh**: Automatic token rotation for enhanced security

### API Security
- **Rate Limiting**: 100 requests per hour per IP
- **Input Validation**: Comprehensive data sanitization
- **Security Headers**: XSS, CSRF, and clickjacking protection
- **Request Logging**: Detailed audit trails

### Data Protection
- **Password Strength**: Enforced complexity requirements
- **Email Validation**: Secure email format checking
- **SQL Injection Prevention**: ORM-based queries
- **XSS Protection**: Output encoding and input sanitization

## 📊 Analytics & Reporting

### Overview Analytics
- **Task Statistics**: Total, completed, pending tasks
- **Completion Rates**: Percentage-based metrics
- **Priority Distribution**: Task breakdown by priority
- **Recent Activity**: Last 30/90 days trends

### Performance Analytics
- **User Performance**: Individual completion metrics
- **Team Analytics**: Manager-level team insights
- **Productivity Metrics**: Time-based performance analysis
- **Trend Analysis**: Growth and efficiency patterns

### Advanced Features
- **Overdue Task Tracking**: Automatic identification and alerts
- **Workload Distribution**: Balanced task assignment analysis
- **Completion Time Analysis**: Average time to completion
- **Historical Trends**: Long-term performance patterns

## 🧪 Testing

### Backend Tests

```bash
# Using the test script (recommended)
chmod +x scripts/run-tests.sh
./scripts/run-tests.sh

# Or manually
python manage.py test
```

### Test Coverage

The test suite covers:
- **User Authentication**: Registration, login, profile management
- **Task Management**: CRUD operations, permissions, validation
- **Analytics**: Data aggregation, role-based access
- **Security**: Input validation, authorization checks

### Test Structure

```
tests/
├── users/tests.py          # User authentication tests
├── tasks/tests.py          # Task management tests
├── analytics/tests.py      # Analytics engine tests
└── tests.py               # Base test utilities
```

## 🐳 Docker Deployment

### Development Environment

```bash
# Start development services
docker-compose -f docker-compose.dev.yml up -d

# View logs
docker-compose -f docker-compose.dev.yml logs -f

# Stop services
docker-compose -f docker-compose.dev.yml down
```

### Production Environment

```bash
# Deploy with production configuration
chmod +x scripts/deploy.sh
./scripts/deploy.sh

# Scale services (if needed)
docker-compose up -d --scale web=3

# View logs
docker-compose logs -f web

# Backup database
docker-compose exec db pg_dump -U postgres taskscope_db > backup.sql
```

### Service Architecture

```
┌─────────────┐    ┌─────────────┐    ┌─────────────┐
│   Nginx     │────│  Django     │────│ PostgreSQL  │
│  (Port 80)  │    │ (Port 8000) │    │ (Port 5432) │
└─────────────┘    └─────────────┘    └─────────────┘
```

## 📝 Monitoring & Logging

### Log Files

- **Application Logs**: `logs/django.log`
- **Error Logs**: `logs/error.log`
- **Security Logs**: `logs/security.log`
- **Analytics Logs**: Integrated with application logs

### Health Checks

- **API Health**: `GET /health/`
- **Database Health**: Automatic connection validation
- **Service Health**: Docker health checks

### Monitoring Endpoints

```bash
# Check API health
curl http://localhost:8000/health/

# View service status
docker-compose ps

# Monitor resource usage
docker stats
```

## 🔧 Maintenance

### Database Maintenance

```bash
# Create database backup
docker-compose exec db pg_dump -U postgres taskscope_db > backup.sql

# Restore database
docker-compose exec -T db psql -U postgres taskscope_db < backup.sql

# Run database migrations
docker-compose exec web python manage.py migrate

# Collect static files
docker-compose exec web python manage.py collectstatic --noinput
```

### Log Management

```bash
# Rotate logs (logrotate recommended)
# View recent logs
docker-compose exec web tail -f logs/django.log

# Clear old logs
docker-compose exec web find logs/ -name "*.log" -mtime +30 -delete
```

### Performance Optimization

- **Database Indexes**: Automatically created by migrations
- **Query Optimization**: Uses `select_related` and `prefetch_related`
- **Caching**: Redis can be added for session/data caching
- **Static Files**: Served by Nginx with gzip compression

## 🚨 Troubleshooting

### Common Issues

1. **Database Connection Errors**
   - Check PostgreSQL is running
   - Verify database credentials in `.env`
   - Ensure database exists

2. **Permission Denied Errors**
   - Check user roles and permissions
   - Verify JWT token is valid
   - Review API endpoint requirements

3. **Docker Issues**
   - Check Docker is running
   - Verify port availability
   - Review container logs: `docker-compose logs`

### Debug Mode

Enable debug mode for development:

```bash
# Set DEBUG=True in .env
# Restart services
docker-compose restart web

# View detailed error logs
docker-compose logs -f web
```

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests for new functionality
5. Ensure all tests pass
6. Submit a pull request

### Code Quality

- Follow PEP 8 style guidelines
- Add docstrings to functions and classes
- Write meaningful tests
- Keep security in mind

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

## 📞 Support

For support and questions:

- **Documentation**: Check the API docs at `/api/docs/`
- **Issues**: Create an issue on GitHub
- **Email**: support@taskscope.com

---

**TaskScope** - Built with ❤️ for efficient task management and analytics.
