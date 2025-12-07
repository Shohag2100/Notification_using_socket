#!/bin/bash

# Notification System Startup Script

echo "================================"
echo "Notification System Startup"
echo "================================"

# Activate virtual environment
source env/bin/activate

# Apply migrations
echo "Applying migrations..."
python manage.py migrate

# Run migrations
echo "Creating superuser if needed..."
python manage.py shell << END
from django.contrib.auth import get_user_model
User = get_user_model()
if not User.objects.filter(username='admin').exists():
    User.objects.create_superuser('admin', 'admin@example.com', 'admin123')
    print("Superuser created: admin / admin123")
else:
    print("Superuser already exists")
END

echo ""
echo "================================"
echo "Services Available:"
echo "================================"
echo ""
echo "1. Start Django Development Server (WSGI - REST only):"
echo "   python manage.py runserver"
echo ""
echo "2. Start Django with Daphne (ASGI - WebSocket support):"
echo "   daphne -b 0.0.0.0 -p 8000 core.asgi:application"
echo ""
echo "3. Start Celery Worker (Async tasks):"
echo "   celery -A core worker -l info"
echo ""
echo "4. Start Celery Beat (Scheduled tasks):"
echo "   celery -A core beat -l info"
echo ""
echo "================================"
echo "Admin Panel:"
echo "================================"
echo "URL: http://localhost:8000/admin/"
echo "Username: admin"
echo "Password: admin123"
echo ""
echo "================================"
echo "API Documentation:"
echo "================================"
echo "Check README.md for API endpoints"
echo "Import Postman_Collection.json to Postman"
echo ""
