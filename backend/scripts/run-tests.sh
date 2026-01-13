#!/bin/bash

# Test runner script for TaskScope
# This script runs all tests and generates coverage reports

set -e

echo "🧪 Running TaskScope Test Suite"
echo "================================"

# Check if virtual environment is activated
if [[ "$VIRTUAL_ENV" == "" ]]; then
    echo "❌ Virtual environment is not activated"
    echo "Please activate your virtual environment first:"
    echo "  source venv/bin/activate  # Linux/Mac"
    echo "  venv\\Scripts\\activate   # Windows"
    exit 1
fi

# Install test dependencies if not already installed
echo "📦 Installing test dependencies..."
pip install pytest pytest-django pytest-cov coverage

# Set environment variables for testing
export DJANGO_SETTINGS_MODULE=TaskScope.settings
export DEBUG=True
export DB_NAME=test_taskscope_db
export DB_USER=postgres
export DB_PASSWORD=testpass123
export DB_HOST=localhost
export DB_PORT=5432

# Create test database
echo "🗄️  Creating test database..."
createdb test_taskscope_db 2>/dev/null || echo "Test database already exists"

# Run database migrations
echo "🔄 Running migrations..."
python manage.py migrate --settings=TaskScope.settings

# Run tests with coverage
echo "🧪 Running tests with coverage..."
python -m pytest \
    --verbosity=2 \
    --tb=short \
    --cov=users \
    --cov=tasks \
    --cov=analytics \
    --cov=TaskScope \
    --cov-report=html \
    --cov-report=term \
    --cov-report=xml \
    --cov-fail-under=80 \
    users/ tasks/ analytics/ tests.py

# Generate coverage report
echo "📊 Generating coverage report..."
coverage html

# Check test results
if [ $? -eq 0 ]; then
    echo "✅ All tests passed!"
    echo "📈 Coverage report generated in htmlcov/"
    echo "🔗 Open htmlcov/index.html in your browser to view the report"
else
    echo "❌ Some tests failed"
    exit 1
fi

# Clean up test database
echo "🧹 Cleaning up test database..."
dropdb test_taskscope_db 2>/dev/null || echo "Test database cleanup completed"

echo "🎉 Test suite completed successfully!"
