from django.urls import path
from core import views

urlpatterns = [
    path('', views.index, name='index'),
    path('choose-role/', views.choose_role, name='choose_role'),
    path('register/student/', views.register_student, name='register_student'),
    path('register/job-holder/', views.register_job_holder, name='register_job_holder'),
    path('login/', views.login_view, name='login'),
    path('forgot-password/', views.forgot_password, name='forgot_password'),
    path('verify-dob-reset/', views.verify_dob_reset, name='verify_dob_reset'),
    path('reset-password/<str:token>/', views.reset_password, name='reset_password'),
    path('logout/', views.logout_view, name='logout'),
    path('dashboard/', views.dashboard, name='dashboard'),
    path('student/home/', views.student_home, name='student_home'),
    path('job-holder/home/', views.job_holder_home, name='job_holder_home'),
    path('student/aptitude/', views.student_aptitude, name='student_aptitude'),
    path('student/search/', views.student_search, name='student_search'),
    path('student/career/', views.student_career, name='student_career'),
    path('student/profile/', views.student_profile, name='student_profile'),
    path('student/profile/edit/', views.edit_student_profile, name='edit_student_profile'),
    path('student/notifications/', views.student_notifications, name='student_notifications'),
    path('job-holder/profile/', views.job_holder_profile, name='job_holder_profile'),
    path('job-holder/profile/edit/', views.edit_job_holder_profile, name='edit_job_holder_profile'),
    path('job-holder/profile/opportunities/', views.job_holder_skill_opportunities, name='job_holder_skill_opportunities'),
    path('job-holder/manage-jobs/', views.job_holder_manage_jobs, name='job_holder_manage_jobs'),
    path('job/<int:job_id>/apply/', views.apply_for_job, name='apply_for_job'),
    path('job-applications/', views.view_job_applications, name='view_job_applications'),
    path('application/<int:application_id>/update/', views.update_application_status, name='update_application_status'),
    
    # HR URLs
    path('hr/home/', views.hr_home, name='hr_home'),
    path('hr/search/', views.hr_search, name='hr_search'),
    path('hr/profile/', views.hr_profile, name='hr_profile'),
    path('hr/post-job/', views.hr_post_job, name='hr_post_job'),
    path('hr/candidates/', views.hr_candidates, name='hr_candidates'),
    path('hr/jobs/', views.hr_jobs, name='hr_jobs'),
    path('hr/close-job/<int:job_id>/', views.hr_close_job, name='hr_close_job'),
    
    # Video URLs
    path('upload-video/', views.upload_video, name='upload_video'),
    path('videos/', views.all_videos, name='all_videos'),
    path('video/<int:video_id>/', views.video_detail, name='video_detail'),
    path('video/<int:video_id>/progress/', views.update_video_progress, name='update_video_progress'),
    
    # Job URLs
    path('post-job/', views.post_job, name='post_job'),
    path('jobs/', views.all_jobs, name='all_jobs'),
    path('job/<int:job_id>/', views.job_detail, name='job_detail'),
    
    # Admin URLs
    path('approve-user/<int:profile_id>/', views.approve_user, name='approve_user'),
    path('reject-user/<int:profile_id>/', views.reject_user, name='reject_user'),
    path('approve-video/<int:video_id>/', views.approve_video, name='approve_video'),
    path('reject-video/<int:video_id>/', views.reject_video, name='reject_video'),
    path('approve-job/<int:job_id>/', views.approve_job, name='approve_job'),
    path('reject-job/<int:job_id>/', views.reject_job, name='reject_job'),
    
    # Admin Management URLs
    path('admin-panel/', views.admin_panel, name='admin_panel'),
    path('manage-skills/', views.manage_skills, name='manage_skills'),
    path('delete-skill/<int:skill_id>/', views.delete_skill, name='delete_skill'),
    path('manage-videos/', views.manage_videos, name='manage_videos'),
    path('add-video/', views.add_video_admin, name='add_video_admin'),
    path('edit-video/<int:video_id>/', views.edit_video_admin, name='edit_video_admin'),
    path('delete-video/<int:video_id>/', views.delete_video_admin, name='delete_video_admin'),
    path('manage-jobs/', views.manage_jobs, name='manage_jobs'),
    path('add-job/', views.add_job_admin, name='add_job_admin'),
    path('edit-job/<int:job_id>/', views.edit_job_admin, name='edit_job_admin'),
    path('delete-job/<int:job_id>/', views.delete_job_admin, name='delete_job_admin'),
    path('manage-users/', views.manage_users, name='manage_users'),
    path('admin-reports/', views.admin_reports, name='admin_reports'),
    path('add-hr/', views.add_hr_admin, name='add_hr_admin'),
    path('block-user/<int:user_id>/', views.block_user, name='block_user'),
    path('unblock-user/<int:user_id>/', views.unblock_user, name='unblock_user'),
    path('delete-user/<int:user_id>/', views.delete_user, name='delete_user'),
    path('issue-certificate/<int:user_id>/', views.issue_certificate, name='issue_certificate'),
]
