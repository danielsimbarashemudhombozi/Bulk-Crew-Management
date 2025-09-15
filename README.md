# MMS Project - Bulk Crew Assignment Backend

A Django REST API backend for managing bulk crew assignments for events. This system allows you to manage crew members, roles, events, and assignments with a powerful bulk assignment feature.

## Features

- **Crew Management**: Manage crew members with contact information
- **Role Management**: Define roles with default slot allocations
- **Event Management**: Create and manage events with venues and schedules
- **Event Roles**: Configure specific role requirements for each event
- **Assignment Management**: Assign crew members to event roles
- **Bulk Assignment**: Efficiently assign multiple crew members at once
- **JWT Authentication**: Secure API access with JSON Web Tokens
- **Swagger Documentation**: Interactive API documentation
- **Admin Interface**: Django admin for easy data management

## Technology Stack

- **Django 4.2.7**: Web framework
- **Django REST Framework**: API framework
- **PostgreSQL**: Primary database (with SQLite option for development)
- **JWT Authentication**: djangorestframework-simplejwt
- **API Documentation**: drf-yasg (Swagger/OpenAPI)
- **CORS**: django-cors-headers

## Installation

### Prerequisites

- Python 3.10+
- PostgreSQL (or SQLite for local development)
- virtualenv or venv

### Setup

1. **Clone the repository and navigate to the project directory**

2. **Create and activate a virtual environment**
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Environment Configuration**
```bash
cp .env.example .env
# Edit .env file with your database settings
```

For quick local development with SQLite, set `USE_SQLITE=True` in your `.env` file.

5. **Database Migration**
```bash
python manage.py makemigrations
python manage.py migrate
```

6. **Create a superuser**
```bash
python manage.py createsuperuser
```

7. **Run the development server**
```bash
python manage.py runserver
```

The API will be available at `http://localhost:8000/`

## API Endpoints

### Authentication
- `POST /api/auth/token/` - Obtain JWT token
- `POST /api/auth/token/refresh/` - Refresh JWT token

### Core Resources
- `GET/POST /api/crew/` - Crew members
- `GET/POST /api/roles/` - Roles
- `GET/POST /api/events/` - Events
- `GET/POST /api/event-roles/` - Event roles
- `GET/POST /api/assignments/` - Assignments

### Bulk Operations
- `POST /api/assignments/bulk-assign/` - Bulk assign crew members

### Documentation
- `/swagger/` - Swagger UI
- `/redoc/` - ReDoc documentation
- `/admin/` - Django admin interface

## Sample API Requests

### 1. Obtain JWT Token
```bash
curl -X POST http://localhost:8000/api/auth/token/ \
  -H "Content-Type: application/json" \
  -d '{
    "username": "your_username",
    "password": "your_password"
  }'
```

Response:
```json
{
  "access": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9...",
  "refresh": "eyJ0eXAiOiJKV1QiLCJhbGciOiJIUzI1NiJ9..."
}
```

### 2. Create Event
```bash
curl -X POST http://localhost:8000/api/events/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "title": "Summer Concert",
    "venue": "Central Park",
    "start_datetime": "2024-07-15T19:00:00Z",
    "end_datetime": "2024-07-15T23:00:00Z",
    "notes": "Annual summer concert event"
  }'
```

### 3. Bulk Assign Crew Members
```bash
curl -X POST http://localhost:8000/api/assignments/bulk-assign/ \
  -H "Authorization: Bearer YOUR_ACCESS_TOKEN" \
  -H "Content-Type: application/json" \
  -d '{
    "assigned_by": "Event Manager",
    "assignments": [
      {
        "event_id": 1,
        "role_id": 1,
        "crew_member_id": 1
      },
      {
        "event_id": 1,
        "role_id": 2,
        "crew_member_id": 2
      }
    ]
  }'
```

Response:
```json
{
  "created": [
    {
      "id": 1,
      "event_role": 1,
      "crew_member": 1,
      "crew_member_name": "John Doe",
      "event_title": "Summer Concert",
      "role_name": "Sound Engineer",
      "assigned_at": "2024-01-15T10:30:00Z",
      "assigned_by": "Event Manager",
      "notes": ""
    }
  ],
  "errors": []
}
```

## Database Models

### CrewMember
- Personal information (first_name, last_name, email, phone)
- Active status for filtering
- Notes field for additional information

### Role
- Role definition (name, description)
- Default slot allocation
- Used across multiple events

### Event
- Event details (title, venue, dates)
- Timeline information
- Notes for special requirements

### EventRole
- Links events with roles
- Defines specific slot requirements per event
- Unique constraint on event + role combination

### Assignment
- Links crew members to event roles
- Tracks assignment metadata (assigned_by, assigned_at)
- Unique constraint prevents double-assignment

## Bulk Assignment Logic

The bulk assignment endpoint (`/api/assignments/bulk-assign/`) provides robust handling:

1. **EventRole Creation**: Automatically creates EventRole if it doesn't exist
2. **Slot Management**: Prevents over-assignment beyond defined slots
3. **Duplicate Prevention**: Checks for existing assignments
4. **Transaction Safety**: All operations within a database transaction
5. **Error Reporting**: Returns detailed errors for failed assignments
6. **Partial Success**: Processes valid assignments even if some fail

## Testing

Run the test suite:
```bash
python manage.py test
```

The test suite includes comprehensive tests for the bulk assignment functionality, covering:
- Successful bulk assignments
- Slot capacity limits
- Duplicate assignment prevention
- Invalid reference handling

## Admin Interface

Access the admin interface at `/admin/` to:
- Manage crew members, roles, and events
- View assignment statistics
- Monitor event role capacity
- Bulk edit data through Django's admin tools

## CORS Configuration

The API is configured to accept requests from `http://localhost:3000` by default, making it ready for frontend integration.

## Production Deployment

For production deployment:

1. Set `DEBUG=False` in your environment
2. Configure a proper SECRET_KEY
3. Set up PostgreSQL database
4. Configure static file serving
5. Use a production WSGI server (gunicorn, uWSGI)
6. Set up proper CORS origins
7. Configure logging and monitoring

## License

This project is licensed under the MIT License.