# SkillHub - Learning & Job Recommendation Platform

A Django-based platform that connects learners with educational videos and job opportunities based on their skills.

## Features

### User Types
- **Students**: Learn from videos and get job recommendations based on their skills
- **Job Holders/Recruiters**: Upload educational videos and post job opportunities
- **Admins**: Approve registrations, videos, and job posts

### Core Features
- User registration with different roles (Student, Job Holder)
- Skill-based user profiles
- Admin approval workflow for users, videos, and jobs
- Video repository with skill categorization
- Job posting with skill requirements
- Skill-based recommendations
- Job matching based on user skills
- Video filtering by skill

## Technology Stack
- **Backend**: Django 4.2
- **Database**: SQLite3
- **Frontend**: HTML5, CSS3
- **Python Version**: 3.8+

## Installation & Setup

### 1. Clone the Repository
```bash
cd skillhub
```

### 2. Create Virtual Environment
```bash
# On Windows
python -m venv venv
venv\Scripts\activate

# On macOS/Linux
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

### 4. Apply Migrations
```bash
python manage.py makemigrations
python manage.py migrate
```

### 5. Create Skills (Required for the platform to work)
```bash
python manage.py shell
```

Then in the shell:
```python
from core.models import Skill

skills = ['Python', 'JavaScript', 'Django', 'React', 'Data Science', 'Machine Learning', 'HTML/CSS', 'PHP', 'Java', 'C++']

for skill_name in skills:
    Skill.objects.get_or_create(name=skill_name, defaults={'description': f'Learn {skill_name}'})

print("Skills created successfully!")
exit()
```

### 6. Create Superuser (Admin Account)
```bash
python manage.py createsuperuser
```

Follow the prompts to create your admin account.

### 7. Run Development Server
```bash
python manage.py runserver
```

Visit `http://127.0.0.1:8000/` in your browser.

## Usage Guide

### For Students
1. **Register**: Go to home page → "Register as Student"
   - Provide username, email, password, first name, last name
   - Select your interested skills
2. **Login**: Use your credentials to log in
3. **Dashboard**: View personalized videos and job recommendations based on your skills
4. **Browse**: 
   - Access all videos from "Videos" menu
   - Browse jobs from "Jobs" menu
   - Filter by skill

### For Job Holders
1. **Register**: Go to home page → "Register as Job Holder"
   - Provide username, email, password, first name, last name
   - Enter company name, years of experience
   - Select relevant skills
2. **Login**: Use your credentials to log in
3. **Dashboard**: Manage your content
4. **Upload Video**: Click "Upload Video" to share educational content
   - Provide title, description, video URL
   - Select skill category
   - Video will be pending admin approval
5. **Post Job**: Click "Post Job" to create job listings
   - Provide job details, location, salary range
   - Select required skills
   - Job will be pending admin approval

### For Admins
1. **Access Admin Panel**: 
   - Login with superuser account
   - Visit `/admin/` or click "Admin Panel" in navigation
   - Or use Admin Dashboard at `/dashboard/`
2. **Admin Dashboard**: 
   - Review pending user registrations
   - Review pending video uploads
   - Review pending job posts
   - Click "Approve" or "Reject" for each item
3. **Manage Content**:
   - Add/edit skills in Admin Panel
   - View all registered users
   - Monitor platform activity

## Project Structure

```
skillhub/
├── manage.py                 # Django management script
├── requirements.txt          # Project dependencies
├── db.sqlite3               # SQLite database
├── skillhub/                # Project configuration
│   ├── __init__.py
│   ├── settings.py          # Django settings
│   ├── urls.py              # URL routing
│   └── wsgi.py              # WSGI configuration
└── core/                    # Main application
    ├── migrations/          # Database migrations
    ├── static/              # Static files (CSS, JS, images)
    │   └── css/
    ├── templates/           # HTML templates
    ├── models.py            # Database models
    ├── views.py             # View logic
    ├── urls.py              # App URL routing
    ├── forms.py             # Django forms
    ├── admin.py             # Admin configuration
    └── apps.py              # App configuration
```

## Database Models

### Skill
- name: CharField
- description: TextField

### UserProfile
- user: OneToOneField (Django User)
- role: CharField (student, job_holder, admin)
- skills: ManyToManyField
- bio: TextField
- is_approved: BooleanField
- company: CharField (for job holders)
- experience_years: IntegerField

### Video
- title: CharField
- description: TextField
- video_url: URLField
- duration: IntegerField (in minutes)
- skill: ForeignKey
- added_by: ForeignKey (UserProfile)
- status: CharField (pending, approved, rejected)
- created_at: DateTimeField
- approved_by: ForeignKey (UserProfile)

### Job
- title: CharField
- description: TextField
- required_skills: ManyToManyField
- company: CharField
- location: CharField
- salary_min/max: IntegerField
- experience_required: IntegerField
- posted_by: ForeignKey (UserProfile)
- status: CharField

### ApprovalRequest
- request_type: CharField (user, video, job)
- status: CharField (pending, approved, rejected)
- created_at: DateTimeField

## API Endpoints

### Public
- `/` - Home page
- `/login/` - Login
- `/register/student/` - Student registration
- `/register/job-holder/` - Job holder registration
- `/videos/` - All approved videos
- `/jobs/` - All approved jobs
- `/video/<id>/` - Video details
- `/job/<id>/` - Job details

### Authenticated
- `/dashboard/` - User dashboard
- `/upload-video/` - Upload video (job holders)
- `/post-job/` - Post job (job holders)
- `/logout/` - Logout

### Admin
- `/admin/` - Django admin panel
- `/approve-user/<id>/` - Approve user
- `/reject-user/<id>/` - Reject user
- `/approve-video/<id>/` - Approve video
- `/reject-video/<id>/` - Reject video
- `/approve-job/<id>/` - Approve job
- `/reject-job/<id>/` - Reject job

## Key Features Explained

### Registration Flow
1. User selects role (Student or Job Holder)
2. Different registration forms based on role
3. Account created but marked as not approved
4. Admin must approve from admin dashboard
5. User notified when account is approved

### Content Approval Workflow
1. Job holders upload videos or post jobs
2. Content marked as "pending"
3. ApprovalRequest created
4. Admin reviews and approves/rejects
5. Content visible only if approved

### Skill-Based Recommendations
- Students select skills during registration
- Videos are matched using skill field
- Jobs are matched using required_skills
- Users see personalized recommendations on dashboard

## Troubleshooting

### No skills appearing
- Ensure you've created skills using the shell commands above
- Visit `/admin/` and add skills manually

### Videos not showing
- Check if videos have status='approved'
- Verify admin has approved via admin dashboard

### Jobs not showing
- Ensure job status='approved'
- Check if job has required_skills selected

### Login issues
- Ensure user account is approved (is_approved=True)
- Check UserProfile exists for the user

## Future Enhancements

- User comments/ratings on videos
- Email notifications
- Video upload to cloud storage
- Advanced job filtering
- User portfolios
- Progress tracking for videos
- Certificate generation
- Payment integration

## License

This project is open source and available under the MIT License.

## Support

For issues or questions, please create an issue in the repository.

---

**Made with ❤️ for learners and recruiters**
