# ClassPlay Backend

A gamified attendance and curriculum activity platform for schools and colleges.

## Setup Instructions

1. Clone the repository
2. Navigate to the backend directory: `cd backend`
3. Create a virtual environment: `python3 -m venv venv`
4. Activate the virtual environment:
   - On Windows: `venv\Scripts\activate`
   - On macOS/Linux: `source venv/bin/activate`
5. Install dependencies: `pip install -r requirements.txt`
6. Set environment variables:
   - `export FLASK_APP=app.py`
   - `export FLASK_ENV=development`
   - `export SECRET_KEY=your-secret-key`
   - `export JWT_SECRET_KEY=your-jwt-secret`
7. Initialize the database: `flask db upgrade`
8. Run the application: `flask run`

The backend will be available at http://127.0.0.1:5000

## API Documentation

### Authentication Endpoints
- `POST /api/auth/register` - Register a new user
- `POST /api/auth/login` - Login user
- `POST /api/auth/refresh` - Refresh JWT token

### User Management Endpoints
- `GET /api/users` - List all users (Admin only)
- `GET /api/users/:id` - Get user profile
- `PUT /api/users/:id` - Update user profile

### Attendance Endpoints
- `POST /api/classes/:class_id/attendance` - Mark attendance (Teacher only)
- `GET /api/classes/:class_id/attendance` - Get attendance records
- `PUT /api/attendance/:attendance_id` - Update attendance record

### Activity Endpoints
- `POST /api/activities` - Create activity (Teacher only)
- `GET /api/activities/:id` - Get activity details
- `POST /api/activities/:id/submit` - Submit activity (Student only)
- `PUT /api/activities/submissions/:id/grade` - Grade submission (Teacher only)

### Report Endpoints
- `GET /api/reports/attendance-export` - Export attendance data
- `GET /api/reports/activity-participation` - Get activity participation stats

## Database Schema

The application uses SQLite by default with the following main tables:
- users: User information and authentication
- classes: Class information
- attendance: Attendance records
- activities: Learning activities
- submissions: Student submissions
- points_log: Points history
- badges: Available badges
- student_badges: Badges awarded to students

## Gamification Rules

- Present: +2 points
- Absent: -1 point
- Late: +1 point
- Assignment submitted on time: +5 points
- Assignment submitted late: +2 points
- Monthly full attendance: Monthly Star badge
- 7 consecutive present days: 7-Day Streak badge
- Top 3 in class monthly: Top Performer badge