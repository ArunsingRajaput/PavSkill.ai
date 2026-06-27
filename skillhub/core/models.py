from django.db import models
from django.contrib.auth.models import User
from django.core.validators import URLValidator, MinValueValidator, EmailValidator
from django.utils import timezone


class Skill(models.Model):
    """Model for skills"""
    name = models.CharField(max_length=100, unique=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return self.name


class UserProfile(models.Model):
    """Extended user profile with role and skills"""
    ROLE_CHOICES = [
        ('student', 'Student'),
        ('job_holder', 'Job Holder'),
        ('hr', 'HR'),
        ('admin', 'Admin'),
    ]

    user = models.OneToOneField(User, on_delete=models.CASCADE)
    role = models.CharField(max_length=20, choices=ROLE_CHOICES)
    skills = models.ManyToManyField(Skill, blank=True)
    bio = models.TextField(blank=True)
    is_approved = models.BooleanField(default=False)
    is_blocked = models.BooleanField(default=False, help_text="Block user from accessing the platform")
    blocked_reason = models.TextField(blank=True, help_text="Reason for blocking the user")
    
    # Profile Picture
    profile_picture = models.ImageField(upload_to='profile_pictures/', blank=True, null=True)
    
    # Job Holder Fields
    company = models.CharField(max_length=255, blank=True)  # For job holders
    job_title = models.CharField(max_length=255, blank=True)  # Current position
    experience_years = models.IntegerField(default=0)  # For job holders
    
    # Professional Links
    github_url = models.URLField(blank=True, null=True)
    leetcode_url = models.URLField(blank=True, null=True)
    linkedin_url = models.URLField(blank=True, null=True)
    
    # Resume
    resume_file = models.FileField(upload_to='resumes/', blank=True, null=True)
    
    # Date of Birth
    date_of_birth = models.DateField(null=True, blank=True, help_text="Required for password recovery verification")
    
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.user.username} - {self.role}"


class Video(models.Model):
    """Model for learning videos"""
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    video_file = models.FileField(upload_to='videos/', blank=True, null=True, help_text="Upload video file (MP4, WebM, etc.)")
    duration = models.IntegerField(help_text="Duration in minutes")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='videos')
    added_by = models.ForeignKey(
        UserProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='videos_uploaded'
    )
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        UserProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='videos_approved'
    )

    class Meta:
        ordering = ['-created_at']

    def __str__(self):
        return self.title


class VideoCompletion(models.Model):
    """Model to track video completion progress by students"""
    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='video_completions')
    video = models.ForeignKey(Video, on_delete=models.CASCADE, related_name='completions')
    completion_percentage = models.IntegerField(default=0)  # 0-100
    certificate_generated = models.BooleanField(default=False)
    last_watched_at = models.DateTimeField(auto_now=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        unique_together = ('student', 'video')
        ordering = ['-last_watched_at']
    
    def __str__(self):
        return f"{self.student.user.username} - {self.video.title} ({self.completion_percentage}%)"
    
    def check_and_generate_certificate(self):
        """Auto-generate certificate if completion reaches 90%"""
        if self.completion_percentage >= 90 and not self.certificate_generated:
            from django.core.files.base import ContentFile
            from core.views import generate_certificate_pdf
            
            # Get skills from video if available
            skills_str = ""
            if hasattr(self.video, 'required_skills'):
                skills = self.video.required_skills.all()
                if skills.exists():
                    skills_str = ", ".join([s.name for s in skills])
            
            certificate = Certificate.objects.create(
                profile=self.student,
                title=f"{self.video.title}",
                issuer="PavSkill.ai",
                certificate_type='video_completion',
                issue_date=timezone.now().date(),
                skills_completed=skills_str or self.video.title,
                director_name="Director, PavSkill.ai",
                description=f"Successfully completed {self.video.title} with {self.completion_percentage}% completion"
            )
            
            # Generate PDF
            pdf_content = generate_certificate_pdf(certificate)
            if pdf_content:
                filename = f"certificate_{certificate.id}.pdf"
                certificate.certificate_file.save(filename, ContentFile(pdf_content), save=True)
            
            self.certificate_generated = True
            self.save()
            return certificate
        return None


class Job(models.Model):
    """Model for job posts"""
    STATUS_CHOICES = [
        ('pending', 'Pending Approval'),
        ('approved', 'Approved'),
        ('rejected', 'Rejected'),
        ('closed', 'Closed'),
    ]

    title = models.CharField(max_length=200)
    description = models.TextField()
    required_skills = models.ManyToManyField(Skill)
    company = models.CharField(max_length=255)
    location = models.CharField(max_length=255)
    salary_min = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(10000, message="Minimum salary must be at least 10,000")])
    salary_max = models.IntegerField(null=True, blank=True, validators=[MinValueValidator(10001, message="Maximum salary must be greater than 10,000")])
    experience_required = models.IntegerField(help_text="Minimum years of experience", validators=[MinValueValidator(0, message="Experience cannot be negative")])
    posted_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='jobs_posted')
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    approved_at = models.DateTimeField(null=True, blank=True)
    approved_by = models.ForeignKey(
        UserProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='jobs_approved'
    )

    class Meta:
        ordering = ['-created_at']

    @property
    def salary_range(self):
        """Return formatted salary range in INR"""
        if self.salary_min and self.salary_max:
            min_inr = self.salary_min * 83
            max_inr = self.salary_max * 83
            return f"₹{min_inr:,} - ₹{max_inr:,}"
        return "Competitive"
    
    def __str__(self):
        return f"{self.title} - {self.company}"


class ApprovalRequest(models.Model):
    """Model to track pending approval requests"""
    REQUEST_TYPE_CHOICES = [
        ('user', 'User Registration'),
        ('video', 'Video Upload'),
        ('job', 'Job Post'),
    ]

    request_type = models.CharField(max_length=20, choices=REQUEST_TYPE_CHOICES)
    user_profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, null=True, blank=True)
    video = models.ForeignKey(Video, on_delete=models.CASCADE, null=True, blank=True)
    job = models.ForeignKey(Job, on_delete=models.CASCADE, null=True, blank=True)
    status = models.CharField(max_length=20, choices=[('pending', 'Pending'), ('approved', 'Approved'), ('rejected', 'Rejected')], default='pending')
    created_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(User, on_delete=models.SET_NULL, null=True, blank=True)
    rejection_reason = models.TextField(blank=True)

    class Meta:
        ordering = ['status', '-created_at']

    def __str__(self):
        return f"{self.request_type} - {self.status}"


class JobApplication(models.Model):
    """Model to track student job applications"""
    STATUS_CHOICES = [
        ('applied', 'Applied'),
        ('reviewed', 'Reviewed'),
        ('accepted', 'Accepted'),
        ('rejected', 'Rejected'),
    ]

    student = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='job_applications')
    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    resume_text = models.TextField(blank=True, help_text="Brief introduction or cover letter")
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='applied')
    applied_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)

    class Meta:
        unique_together = ('student', 'job')
        ordering = ['-applied_at']

    def __str__(self):
        return f"{self.student.user.username} - {self.job.title}"


class CareerTimeline(models.Model):
    """Model for career events and milestones"""
    EVENT_TYPE_CHOICES = [
        ('job_change', 'Job Change'),
        ('certification', 'Certification Earned'),
        ('skill_upgrade', 'Skill Upgrade'),
        ('project_milestone', 'Project Milestone'),
        ('promotion', 'Promotion'),
        ('achievement', 'Achievement'),
    ]
    
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='career_timeline')
    event_type = models.CharField(max_length=20, choices=EVENT_TYPE_CHOICES)
    title = models.CharField(max_length=255)
    description = models.TextField()
    date = models.DateField()
    icon = models.CharField(max_length=50, default='📌', help_text="Emoji icon for timeline")
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-date']
    
    def __str__(self):
        return f"{self.profile.user.username} - {self.title}"


class Certificate(models.Model):
    """Model for professional certificates"""
    CERTIFICATE_TYPE_CHOICES = [
        ('video_completion', 'Video Completion'),
        ('skill_mastery', 'Skill Mastery'),
        ('achievement', 'Achievement'),
    ]
    
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='certificates')
    title = models.CharField(max_length=255)
    issuer = models.CharField(max_length=255, default='PavSkill.ai')
    certificate_type = models.CharField(max_length=50, choices=CERTIFICATE_TYPE_CHOICES, default='video_completion')
    issue_date = models.DateField()
    expiry_date = models.DateField(null=True, blank=True)
    skills_completed = models.CharField(max_length=500, blank=True, help_text="Comma-separated skills")
    director_name = models.CharField(max_length=255, blank=True, help_text="Director/Admin name for signature")
    credential_url = models.URLField(blank=True, null=True)
    certificate_file = models.FileField(upload_to='certificates/', blank=True, null=True)
    description = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-issue_date']
    
    def __str__(self):
        return f"{self.profile.user.username} - {self.title}"


class Project(models.Model):
    """Model for personal or professional projects"""
    profile = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='projects')
    title = models.CharField(max_length=255)
    description = models.TextField()
    start_date = models.DateField()
    end_date = models.DateField(null=True, blank=True)
    technologies = models.CharField(max_length=500, help_text="Technologies/skills used (comma separated)")
    project_url = models.URLField(blank=True, null=True, help_text="Link to project or GitHub repo")
    image = models.ImageField(upload_to='project_images/', blank=True, null=True)
    is_featured = models.BooleanField(default=False)
    created_at = models.DateTimeField(auto_now_add=True)
    
    class Meta:
        ordering = ['-start_date']
    
    def __str__(self):
        return f"{self.profile.user.username} - {self.title}"


class PasswordResetToken(models.Model):
    """Model to store password reset tokens"""
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='password_reset_token')
    token = models.CharField(max_length=100, unique=True)
    created_at = models.DateTimeField(auto_now_add=True)
    expires_at = models.DateTimeField()
    is_used = models.BooleanField(default=False)
    
    def __str__(self):
        return f"Password reset token for {self.user.username}"
    
    def is_expired(self):
        """Check if token has expired"""
        return timezone.now() > self.expires_at
    
    def mark_as_used(self):
        """Mark token as used"""
        self.is_used = True
        self.save()

