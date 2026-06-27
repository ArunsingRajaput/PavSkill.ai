# QUICK START GUIDE - SkillHub

## ✨ What is SkillHub?

A Django-based skill learning and job recommendation platform that connects:
- **Students** who want to learn through videos
- **Job Holders/Recruiters** who want to share knowledge and hire talent
- **Admins** who manage platform content and approvals

## 🚀 Quick Start (5 minutes)

### Windows
1. Double-click `run_dev.bat`
2. Open http://127.0.0.1:8000/ in your browser

### macOS/Linux
```bash
bash run_dev.sh
```

## 📝 Test Accounts

| Role | Username | Password | Purpose |
|------|----------|----------|---------|
| Admin | admin | admin123 | Approve content & manage platform |
| Student | student1 | student123 | View videos & browse jobs |
| Job Holder | recruiter1 | recruiter123 | Upload videos & post jobs |

## 🎯 What You Can Do

### As a Student
```
1. Register → Select "Register as Student"
2. Login → Use credentials
3. View Dashboard → See personalized videos & jobs based on your skills
4. Browse Videos → Filter by skill
5. Browse Jobs → Find matching opportunities
```

### As a Job Holder
```
1. Register → Select "Register as Job Holder"
2. Login → Use credentials
3. Upload Video → Educational content for your skill
4. Post Job → Create job listings with skill requirements
5. Wait for Admin Approval → To make content visible
```

### As Admin
```
1. Login with admin account
2. Visit Dashboard or /admin/ panel
3. Review Pending Requests:
   - User Registrations
   - Video Uploads
   - Job Posts
4. Click Approve or Reject
```

## 📁 Project Structure

```
skillhub/
├── manage.py                 # Django CLI
├── requirements.txt          # Dependencies
├── db.sqlite3               # Database
├── run_dev.bat              # Windows startup
├── run_dev.sh               # Linux/Mac startup
├── README.md                # Full documentation
│
├── skillhub/                # Project config
│   ├── settings.py          # Django settings
│   ├── urls.py              # URL routing
│   └── wsgi.py
│
└── core/                    # Main app
    ├── models.py            # Database models
    ├── views.py             # Business logic
    ├── forms.py             # User forms
    ├── urls.py              # App routes
    ├── admin.py             # Admin config
    ├── templates/           # HTML pages
    │   ├── base.html        # Layout template
    │   ├── index.html       # Home page
    │   ├── login.html
    │   ├── register_student.html
    │   ├── register_job_holder.html
    │   ├── student_dashboard.html
    │   ├── job_holder_dashboard.html
    │   ├── admin_dashboard.html
    │   ├── all_videos.html
    │   ├── all_jobs.html
    │   ├── video_detail.html
    │   ├── job_detail.html
    │   ├── upload_video.html
    │   └── post_job.html
    ├── static/css/          # CSS files
    ├── migrations/          # Database migrations
    └── management/commands/
        └── populate_data.py # Sample data script
```

## 🗄️ Database Models

### Skill
```
- name: Python, JavaScript, Django, etc.
- description: What the skill is about
```

### UserProfile
```
- user: Django User (username, password, email)
- role: student, job_holder, or admin
- skills: Related skills
- is_approved: Admin approval status
- bio: User bio
- company: For job holders
- experience_years: For job holders
```

### Video
```
- title: Video title
- description: What the video covers
- video_url: YouTube/Vimeo URL
- duration: Minutes
- skill: Associated skill
- added_by: Job holder who uploaded
- status: pending → approved → visible
- approved_by: Admin who approved
```

### Job
```
- title: Job position
- description: Job details
- company: Company name
- location: Job location
- salary_min/max: Salary range
- experience_required: Min years needed
- required_skills: Needed skills
- posted_by: Job holder who posted
- status: pending → approved → visible
```

### ApprovalRequest
```
- request_type: user, video, or job
- status: pending, approved, or rejected
- created_at: When submitted
- reviewed_by: Admin who reviewed
- rejection_reason: If rejected
```

## 🔄 Workflow

### Registration & Approval
```
User fills form
    ↓
Account created (not approved)
    ↓
ApprovalRequest created
    ↓
Admin reviews in dashboard
    ↓
Admin clicks Approve/Reject
    ↓
User notified & can login (if approved)
```

### Video/Job Publishing
```
Job Holder uploads video/job
    ↓
Status = "pending"
    ↓
ApprovalRequest created
    ↓
Admin reviews in dashboard
    ↓
Admin approves
    ↓
Status = "approved"
    ↓
Visible to all users
```

### Skill-Based Recommendations
```
Student selects skills during registration
    ↓
Stored in UserProfile.skills
    ↓
Videos filtered by matching skill
    ↓
Jobs filtered by required_skills
    ↓
Shown on Student Dashboard
```

## 🔗 Key URLs

| URL | Purpose |
|-----|---------|
| / | Home page |
| /register/student/ | Student registration |
| /register/job-holder/ | Job holder registration |
| /login/ | User login |
| /dashboard/ | User dashboard |
| /videos/ | All approved videos |
| /jobs/ | All approved jobs |
| /video/<id>/ | Video details |
| /job/<id>/ | Job details |
| /upload-video/ | Upload video (job holders) |
| /post-job/ | Post job (job holders) |
| /admin/ | Django admin panel |

## 🛠️ Customization

### Add More Skills
```python
python manage.py shell
from core.models import Skill
Skill.objects.create(name='Go', description='Go programming language')
exit()
```

### Create Additional Admin
```python
python manage.py shell
from django.contrib.auth.models import User
from core.models import UserProfile
user = User.objects.create_superuser('admin2', 'admin2@example.com', 'password')
UserProfile.objects.create(user=user, role='admin')
exit()
```

## ❓ Troubleshooting

**Videos not showing?**
- Check Status in Admin Panel
- Ensure videos are approved

**Jobs not showing?**
- Verify job status = "approved"
- Check if skills are selected

**Can't login?**
- Check user is approved (is_approved=True)
- Verify UserProfile exists

**Admin panel not working?**
- Ensure user is staff/superuser
- Try accessing /admin/ directly

## 📱 Features Overview

✅ User registration with different roles
✅ Admin approval workflow
✅ Video upload & management
✅ Job posting & management
✅ Skill-based recommendations
✅ Video filtering by skill
✅ Job filtering by skill
✅ Role-based dashboards
✅ Admin panel
✅ Responsive design

## 🎓 Learning Path

1. **Understand the Flow**: Read this Quick Start
2. **Run the Project**: Use run_dev.bat or run_dev.sh
3. **Test as Student**: Register and explore
4. **Test as Job Holder**: Upload content
5. **Test as Admin**: Approve content
6. **Explore Code**: Check models.py, views.py in core/
7. **Customize**: Add features as needed

## 📚 Learn More

See **README.md** for:
- Detailed installation steps
- Complete API documentation
- Database schema details
- Advanced customization
- Future enhancement ideas

## 🆘 Need Help?

1. Check README.md for detailed guides
2. Review Django documentation: https://docs.djangoproject.com/
3. Check template files for HTML/CSS structure
4. Review views.py for business logic
5. Examine models.py for data structure

---

**Enjoy building with SkillHub! 🚀**
