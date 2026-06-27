from django.contrib import admin
from core.models import Skill, UserProfile, Video, Job, ApprovalRequest


@admin.register(Skill)
class SkillAdmin(admin.ModelAdmin):
    list_display = ['name', 'created_at']
    search_fields = ['name']


@admin.register(UserProfile)
class UserProfileAdmin(admin.ModelAdmin):
    list_display = ['user', 'role', 'is_approved', 'created_at']
    list_filter = ['role', 'is_approved']
    search_fields = ['user__username', 'user__email']
    readonly_fields = ['created_at', 'approved_at']


@admin.register(Video)
class VideoAdmin(admin.ModelAdmin):
    list_display = ['title', 'skill', 'added_by', 'status', 'created_at']
    list_filter = ['status', 'skill', 'created_at']
    search_fields = ['title', 'description']
    readonly_fields = ['created_at', 'approved_at']


@admin.register(Job)
class JobAdmin(admin.ModelAdmin):
    list_display = ['title', 'company', 'posted_by', 'status', 'created_at']
    list_filter = ['status', 'created_at']
    search_fields = ['title', 'description', 'company']
    readonly_fields = ['created_at', 'approved_at']


@admin.register(ApprovalRequest)
class ApprovalRequestAdmin(admin.ModelAdmin):
    list_display = ['request_type', 'status', 'created_at']
    list_filter = ['request_type', 'status']
    readonly_fields = ['created_at', 'reviewed_at']
