#!/bin/bash

# Deployment script for TaskScope
# This script handles the deployment process

set -e

echo "🚀 Deploying TaskScope"
echo "===================="

# Check if Docker is installed
if ! command -v docker &> /dev/null; then
    echo "❌ Docker is not installed"
    exit 1
fi

# Check if Docker Compose is installed
if ! command -v docker-compose &> /dev/null; then
    echo "❌ Docker Compose is not installed"
    exit 1
fi

# Set environment variables
export COMPOSE_PROJECT_NAME=taskscope

# Check if .env file exists
if [ ! -f .env ]; then
    echo "⚠️  .env file not found. Creating from template..."
    cat > .env << EOF
# Production Environment Variables
DEBUG=False
SECRET_KEY=$(openssl rand -base64 50)
DB_NAME=taskscope_db
DB_USER=postgres
DB_PASSWORD=$(openssl rand -base64 32)
DB_HOST=db
DB_PORT=5432
ALLOWED_HOSTS=localhost,127.0.0.1,your-domain.com
JWT_SECRET_KEY=$(openssl rand -base64 50)
EOF
    echo "📝 .env file created. Please review and update the values."
    echo "⚠️  Update ALLOWED_HOSTS with your actual domain name."
    read -p "Press Enter to continue or Ctrl+C to abort..."
fi

# Build and start services
echo "🔨 Building Docker images..."
docker-compose build

echo "🚀 Starting services..."
docker-compose up -d

# Wait for database to be ready
echo "⏳ Waiting for database to be ready..."
sleep 10

# Run database migrations
echo "🔄 Running database migrations..."
docker-compose exec web python manage.py migrate

# Create superuser
echo "👤 Creating superuser..."
docker-compose exec web python manage.py shell << EOF
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(email='admin@taskscope.com').exists():
    User.objects.create_superuser(
        email='admin@taskscope.com',
        username='admin',
        password='Admin123!',
        first_name='System',
        last_name='Administrator'
    )
    print("✅ Superuser created: admin@taskscope.com / Admin123!")
else:
    print("ℹ️  Superuser already exists")
EOF

# Collect static files
echo "📦 Collecting static files..."
docker-compose exec web python manage.py collectstatic --noinput

# Check service health
echo "🏥 Checking service health..."
sleep 5

if curl -f http://localhost:8000/api/schema/ > /dev/null 2>&1; then
    echo "✅ Application is running successfully!"
else
    echo "❌ Application health check failed"
    echo "📋 Check logs with: docker-compose logs web"
    exit 1
fi

echo "🎉 Deployment completed successfully!"
echo ""
echo "📋 Service URLs:"
echo "   🌐 API: http://localhost:8000/api/"
echo "   📚 Documentation: http://localhost:8000/api/docs/"
echo "   🗄️  Admin: http://localhost:8000/admin/"
echo ""
echo "👤 Admin Login:"
echo "   Email: admin@taskscope.com"
echo "   Password: Admin123!"
echo ""
echo "📋 Useful commands:"
echo "   View logs: docker-compose logs -f"
echo "   Stop services: docker-compose down"
echo "   Restart services: docker-compose restart"
echo "   Access database: docker-compose exec db psql -U postgres -d taskscope_db"
