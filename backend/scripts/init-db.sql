-- Database initialization script for TaskScope
-- This script runs when the PostgreSQL container starts

-- Create database if it doesn't exist
-- This is handled by POSTGRES_DB environment variable

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes for better performance
-- These will be created by Django migrations, but we can add them here for reference

-- Example indexes (will be created by Django):
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_users_email ON users(email);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_tasks_status ON tasks(status);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_tasks_priority ON tasks(priority);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_tasks_assigned_to ON tasks(assigned_to_id);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_tasks_created_by ON tasks(created_by_id);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_tasks_due_date ON tasks(due_date);
-- CREATE INDEX CONCURRENTLY IF NOT EXISTS idx_tasks_created_at ON tasks(created_at);

-- Set timezone to UTC
SET timezone = 'UTC';

-- Grant permissions (if needed)
-- GRANT ALL PRIVILEGES ON DATABASE taskscope_db TO postgres;
