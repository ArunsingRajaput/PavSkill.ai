# SkillHub - Project Documentation

## Project Overview
SkillHub is a Django-based skill learning and job recommendation platform that connects:
- Students seeking to learn through videos
- Job holders/recruiters sharing knowledge and hiring talent
- Admins managing platform content and approvals

## Architecture

### Technology Stack
- **Backend**: Django 4.2
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3
- **Language**: Python 3.8+

### Key Components

#### Database Models
1. **Skill**: Skill categories (Python, JavaScript, etc.)
2. **UserProfile**: Extended user profile with role and skills
3. **Video**: Learning videos with approval workflow
4. **Job**: Job posts with skill requirements
5. **ApprovalRequest**: Tracks pending approvals

#### User Roles
- **Student**: Can view videos and jobs matching their skills
- **Job Holder**: Can upload videos and post jobs
- **Admin**: Can approve/reject user registrations, videos, and jobs

#### Views & URLs
- Public pages: index, login, register, all videos, all jobs
- Authenticated: dashboard, upload video, post job, logout
- Admin: approve/reject endpoints

## Setup Instructions

### Prerequisites
- Python 3.8 or higher
- pip package manager

### Installation Steps

1. **Navigate to project**
   ```bash
   cd skillhub
   ```

2. **Create Virtual Environment**
   ```bash
   python -m venv venv
   source venv/bin/activate  # macOS/Linux
   venv\Scripts\activate     # Windows
   ```

3. **Install Dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run Migrations**
   ```bash
   python manage.py makemigrations
   python manage.py migrate
   ```

5. **Load Sample Data**
   ```bash
   python manage.py populate_data
   ```

6. **Start Server**
   ```bash
   python manage.py runserver
   ```

## Quick Start
- Windows: Double-click `run_dev.bat`
- macOS/Linux: `bash run_dev.sh`

## Test Accounts
- Admin: admin / admin123
- Student: student1 / student123
- Job Holder: recruiter1 / recruiter123

## Project Structure
```
skillhub/
├── core/                    # Main Django app
│   ├── models.py           # Database models
│   ├── views.py            # Business logic
│   ├── forms.py            # User forms
│   ├── urls.py             # URL routing
│   ├── admin.py            # Admin configuration
│   ├── templates/          # HTML templates
│   ├── static/css/         # CSS files
│   └── migrations/         # Database migrations
├── skillhub/               # Project settings
│   ├── settings.py         # Django configuration
│   ├── urls.py             # Main URL routing
│   └── wsgi.py             # WSGI configuration
├── manage.py              # Django CLI
├── requirements.txt       # Dependencies
├── db.sqlite3            # SQLite database
├── README.md             # Full documentation
├── QUICKSTART.md         # Quick start guide
└── run_dev.bat/sh        # Startup scripts
```

## Key Features

### For Students
- Register with skill interests
- Wait for admin approval
- View personalized video recommendations
- Browse all videos with skill filtering
- See job recommendations matching skills
- Browse all jobs with skill filtering

### For Job Holders
- Register with company and experience info
- Wait for admin approval
- Upload educational videos
- Post job listings
- Manage posted content
- Content becomes visible after admin approval

### For Admins
- Review pending user registrations
- Review pending video uploads
- Review pending job posts
- Approve or reject content
- Full admin panel access

## Approval Workflow
1. User fills form
2. Content/registration marked as pending
3. Admin Dashboard shows pending items
4. Admin clicks Approve/Reject
5. User notified of status
6. Content visible only if approved

## Testing the Platform

### As Student
1. Register as student
2. Select skills
3. Wait for admin approval
4. Login and view dashboard
5. Check recommended videos and jobs

### As Job Holder
1. Register as job holder
2. Specify company and experience
3. Wait for admin approval
4. Upload video or post job
5. Admin approves content
6. Content is now visible

### As Admin
1. Login with admin account
2. Visit /admin/ or dashboard
3. Review pending items
4. Test approve functionality
5. Test reject functionality

## Common Tasks

### Add a New Skill
```python
python manage.py shell
from core.models import Skill
Skill.objects.create(name='Skill Name', description='Description')
```

### Create Admin User
```bash
python manage.py createsuperuser
```

### Reset Database
```bash
rm db.sqlite3
python manage.py migrate
python manage.py populate_data
```

### Run Tests
```bash
python manage.py test
```

## API Endpoints
- GET / - Home
- GET /login/ - Login page
- POST /login/ - Process login
- GET /register/student/ - Student registration
- POST /register/student/ - Process registration
- GET /register/job-holder/ - Job holder registration
- POST /register/job-holder/ - Process registration
- GET /dashboard/ - User dashboard
- GET /videos/ - All videos
- GET /jobs/ - All jobs
- GET /video/<id>/ - Video details
- GET /job/<id>/ - Job details
- POST /upload-video/ - Upload video
- POST /post-job/ - Post job
- GET /approve-user/<id>/ - Approve user (admin)
- GET /reject-user/<id>/ - Reject user (admin)
- GET /approve-video/<id>/ - Approve video (admin)
- GET /reject-video/<id>/ - Reject video (admin)
- GET /approve-job/<id>/ - Approve job (admin)
- GET /reject-job/<id>/ - Reject job (admin)

## Security Considerations
- User passwords are hashed with Django's default hasher
- CSRF protection enabled on forms
- Login required for authenticated views
- Admin-only views check for staff status
- SQL injection prevented through ORM
- XSS protection through template escaping

## Future Enhancements
- Email notifications
- Video ratings/comments
- User certificates
- Advanced job filtering
- Portfolio system
- Progress tracking
- Payment integration
- Video hosting integration
- Mobile app

## Troubleshooting

### Port Already in Use
```bash
python manage.py runserver 8001
```

### Database Errors
```bash
rm db.sqlite3
python manage.py migrate
python manage.py populate_data
```

### Import Errors
```bash
pip install -r requirements.txt
```

### Permission Errors
Ensure you have proper file permissions and run with appropriate privileges.

## Development Guidelines

### Adding New Features
1. Create model in models.py
2. Create form in forms.py
3. Create view in views.py
4. Add URL to urls.py
5. Create template in templates/
6. Write tests in tests.py
7. Run migrations

### Code Style
- Follow PEP 8
- Use meaningful variable names
- Comment complex logic
- Write docstrings for functions

## Deployment

### Before Deploying to Production
1. Set DEBUG = False in settings.py
2. Change SECRET_KEY to a secure value
3. Update ALLOWED_HOSTS
4. Use a production database (PostgreSQL)
5. Configure static files serving
6. Set up HTTPS
7. Configure email backend
8. Use a production WSGI server (Gunicorn)

## Support & Documentation
- Full Documentation: README.md
- Quick Start: QUICKSTART.md
- Django Docs: https://docs.djangoproject.com/
- Django Models: https://docs.djangoproject.com/en/4.2/topics/db/models/
- Django Forms: https://docs.djangoproject.com/en/4.2/topics/forms/
- Django Views: https://docs.djangoproject.com/en/4.2/topics/http/views/

---

**SkillHub - Connecting Learners with Opportunities**
