#!/bin/bash
# Startup script for RailYatriX

set -e

echo "Starting RailYatriX..."

# Wait for database
echo "Waiting for PostgreSQL..."
while ! pg_isready -h db -p 5432 > /dev/null 2>&1; do
    sleep 1
done

echo "Database is ready"

# Run migrations (if using Alembic)
# alembic upgrade head

# Seed database
echo "Seeding database..."
python scripts/seed_db.py

# Start application
echo "Starting FastAPI server..."
exec uvicorn app.main:app --host 0.0.0.0 --port 8000
