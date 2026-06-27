from django.db import models
from django.contrib.auth.models import User
from django.core.validators import URLValidator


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
    company = models.CharField(max_length=255, blank=True)  # For job holders
    experience_years = models.IntegerField(default=0)  # For job holders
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
    video_url = models.URLField(blank=True, null=True, help_text="Optional: External video URL")
    duration = models.IntegerField(help_text="Duration in minutes")
    skill = models.ForeignKey(Skill, on_delete=models.CASCADE, related_name='videos')
    added_by = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='videos_uploaded')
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
    salary_min = models.IntegerField(null=True, blank=True)
    salary_max = models.IntegerField(null=True, blank=True)
    experience_required = models.IntegerField(help_text="Minimum years of experience")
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

    def __str__(self):
        return f"{self.title} - {self.company}"


class JobApplication(models.Model):
    """Model for job applications"""
    STATUS_CHOICES = [
        ('pending', 'Pending Review'),
        ('reviewed', 'Reviewed'),
        ('shortlisted', 'Shortlisted'),
        ('interviewed', 'Interviewed'),
        ('hired', 'Hired'),
        ('rejected', 'Rejected'),
    ]

    job = models.ForeignKey(Job, on_delete=models.CASCADE, related_name='applications')
    applicant = models.ForeignKey(UserProfile, on_delete=models.CASCADE, related_name='applications')
    cover_letter = models.TextField(blank=True)
    resume = models.FileField(upload_to='resumes/', blank=True, null=True)
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')
    applied_at = models.DateTimeField(auto_now_add=True)
    reviewed_at = models.DateTimeField(null=True, blank=True)
    reviewed_by = models.ForeignKey(
        UserProfile,
        on_delete=models.SET_NULL,
        null=True,
        blank=True,
        related_name='reviewed_applications'
    )
    notes = models.TextField(blank=True)

    class Meta:
        ordering = ['-applied_at']
        unique_together = ['job', 'applicant']

    def __str__(self):
        return f"{self.applicant.user.username} - {self.job.title}"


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