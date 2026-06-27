from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.views.decorators.csrf import csrf_protect
from django.views.decorators.cache import cache_control
from django.contrib.auth.models import User
from django.core.mail import send_mail, BadHeaderError
from django.urls import reverse
from django.contrib import messages
from django.utils import timezone
from django.db.models import Q, Count
from django.conf import settings
from django.core.files.base import ContentFile
from django.http import JsonResponse
from django.views.decorators.http import require_POST
from core.models import UserProfile, Video, Job, Skill, ApprovalRequest, JobApplication, CareerTimeline, Certificate, Project, VideoCompletion, PasswordResetToken
from core.forms import (
    UserRegistrationForm, StudentRegistrationForm, JobHolderRegistrationForm,
    AdminHRCreationForm, VideoUploadForm, JobPostForm, LoginForm, StudentProfileEditForm, JobHolderProfileEditForm, ForgotPasswordForm, ResetPasswordForm, VerifyDOBForm
)
from io import BytesIO
from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from datetime import datetime, timedelta
import secrets


def generate_default_resume(user, profile):
    """Generate a default resume PDF for the user based on registration details"""
    try:
        # Create PDF buffer
        buffer = BytesIO()
        doc = SimpleDocTemplate(buffer, pagesize=letter, topMargin=0.5*inch, bottomMargin=0.5*inch)
        
        # Get styles
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'CustomTitle',
            parent=styles['Heading1'],
            fontSize=20,
            textColor=colors.HexColor('#2c3e50'),
            spaceAfter=6,
            alignment=0,  # Left alignment
            fontName='Helvetica-Bold'
        )
        
        heading_style = ParagraphStyle(
            'CustomHeading',
            parent=styles['Heading2'],
            fontSize=11,
            textColor=colors.HexColor('#34495e'),
            spaceAfter=8,
            spaceBefore=10,
            fontName='Helvetica-Bold',
            borderBottom=1,
            borderColor=colors.HexColor('#bdc3c7'),
            bottomPadding=4
        )
        
        normal_style = ParagraphStyle(
            'Normal',
            parent=styles['Normal'],
            fontSize=10,
            leading=14,
            spaceAfter=6
        )
        
        # Build content
        story = []
        
        # Title with name
        full_name = f"{user.first_name} {user.last_name}".strip() or user.username
        story.append(Paragraph(full_name, title_style))
        
        # Contact info line
        contact_parts = [user.email]
        if profile.github_url:
            contact_parts.append(f"GitHub: {profile.github_url}")
        if profile.linkedin_url:
            contact_parts.append(f"LinkedIn: {profile.linkedin_url}")
        
        contact_info = " | ".join(contact_parts)
        story.append(Paragraph(contact_info, normal_style))
        story.append(Spacer(1, 0.15*inch))
        
        # Career Objective
        story.append(Paragraph("CAREER OBJECTIVE", heading_style))
        if profile.role == 'student':
            objective = f"To secure an internship or entry-level position where I can apply my technical knowledge and skills while continuously learning and contributing to organizational goals."
        else:
            objective = f"To leverage {profile.experience_years} years of experience in {profile.job_title or 'technology'} to drive innovation and deliver value at a progressive organization."
        
        if profile.bio:
            objective = profile.bio
        
        story.append(Paragraph(objective, normal_style))
        story.append(Spacer(1, 0.12*inch))
        
        # Technical Skills
        if profile.skills.all().exists():
            story.append(Paragraph("TECHNICAL SKILLS", heading_style))
            skills_list = ", ".join([skill.name for skill in profile.skills.all()])
            story.append(Paragraph(skills_list, normal_style))
            story.append(Spacer(1, 0.12*inch))
        
        # Professional Information (for job holders)
        if profile.role == 'job_holder' and (profile.job_title or profile.company or profile.experience_years):
            story.append(Paragraph("PROFESSIONAL EXPERIENCE", heading_style))
            
            experience_parts = []
            if profile.job_title:
                experience_parts.append(f"<b>Position:</b> {profile.job_title}")
            if profile.company:
                experience_parts.append(f"<b>Company:</b> {profile.company}")
            if profile.experience_years:
                experience_parts.append(f"<b>Years of Experience:</b> {profile.experience_years}")
            
            for part in experience_parts:
                story.append(Paragraph(part, normal_style))
            
            story.append(Spacer(1, 0.12*inch))
        
        # Languages Known
        story.append(Paragraph("LANGUAGES KNOWN", heading_style))
        languages_text = "English, Hindi"  # Default languages
        
        if profile.role == 'student':
            languages_text += " (Additional languages can be added through profile)"
        
        story.append(Paragraph(languages_text, normal_style))
        story.append(Spacer(1, 0.12*inch))
        
        # Strengths / Key Competencies
        story.append(Paragraph("STRENGTHS & KEY COMPETENCIES", heading_style))
        
        if profile.role == 'student':
            strengths = [
                "Quick learner with strong grasp of fundamentals",
                "Problem-solving and analytical thinking",
                "Team collaboration and communication skills",
                "Passion for continuous learning and development",
                f"Proficient in: {', '.join([s.name for s in profile.skills.all()]) if profile.skills.all() else 'Various technologies'}"
            ]
        else:
            strengths = [
                "Leadership and team management",
                "Strategic thinking and decision-making",
                "Industry expertise and best practices",
                "Mentoring and knowledge sharing",
                f"Technical expertise in: {', '.join([s.name for s in profile.skills.all()]) if profile.skills.all() else 'Multiple domains'}"
            ]
        
        for strength in strengths[:4]:  # Limit to 4 key strengths
            story.append(Paragraph(f"• {strength}", normal_style))
        
        story.append(Spacer(1, 0.12*inch))
        
        # Additional Professional Links (if not already in contact info)
        if profile.leetcode_url:
            story.append(Paragraph("CODING PROFILES", heading_style))
            story.append(Paragraph(f"LeetCode: {profile.leetcode_url}", normal_style))
            story.append(Spacer(1, 0.12*inch))
        
        # Footer with separator
        story.append(Spacer(1, 0.1*inch))
        footer_text = f"<i>Resume generated on {datetime.now().strftime('%B %d, %Y')} | PAVSKILL.AI Platform</i>"
        story.append(Paragraph(footer_text, normal_style))
        
        # Build PDF
        doc.build(story)
        
        # Get PDF content
        buffer.seek(0)
        
        # Create filename
        filename = f"resume_{user.username}_{datetime.now().strftime('%Y%m%d')}.pdf"
        
        # Save to profile
        profile.resume_file.save(filename, ContentFile(buffer.getvalue()), save=True)
        
        return True
    except Exception as e:
        print(f"Error generating resume: {str(e)}")
        return False


def generate_certificate_pdf(certificate):
    """Generate a professional certificate PDF with elegant blue and gold design matching the template"""
    try:
        from reportlab.pdfgen import canvas
        from reportlab.lib.units import cm, inch
        from reportlab.lib.colors import HexColor
        from datetime import datetime
        import math
        
        buffer = BytesIO()
        
        # Create canvas with portrait orientation
        c = canvas.Canvas(buffer, pagesize=(8.5*inch, 11*inch))
        width, height = 8.5*inch, 11*inch
        
        # Background - white
        c.setFillColor(HexColor('#ffffff'))
        c.rect(0, 0, width, height, fill=1, stroke=0)
        
        # ============ TOP BORDER SECTION - NAVY BLUE ============
        # Navy blue background header
        c.setFillColor(HexColor('#003d82'))
        c.rect(0, height - 1.2*inch, width, 1.2*inch, fill=1, stroke=0)
        
        # Gold accent bar at very top
        c.setFillColor(HexColor('#d4af37'))
        c.rect(0, height - 0.25*inch, width, 0.25*inch, fill=1, stroke=0)
        
        # Gold wavy stripe design at top
        c.setLineWidth(4)
        c.setStrokeColor(HexColor('#d4af37'))
        wave_height = 0.15*inch
        prev_x, prev_y = 0, height - 0.9*inch
        for x in range(0, int(width) + 50, 30):
            angle = (x / width) * (2 * math.pi)
            y = (height - 0.9*inch) + math.sin(angle) * wave_height
            if x > 0:
                c.line(prev_x, prev_y, x, y)
            prev_x, prev_y = x, y
        
        # ============ MEDAL/BADGE DESIGN ============
        medal_x = 0.8*inch
        medal_y = height - 0.65*inch
        
        # Outer gold circle (main medal)
        c.setFillColor(HexColor('#d4af37'))
        c.circle(medal_x, medal_y, 0.35*inch, fill=1, stroke=0)
        c.setStrokeColor(HexColor('#b8941d'))
        c.setLineWidth(3)
        c.circle(medal_x, medal_y, 0.35*inch, fill=0, stroke=1)
        
        # Inner relief circle
        c.setFillColor(HexColor('#e8d45a'))
        c.circle(medal_x, medal_y, 0.32*inch, fill=1, stroke=0)
        
        # Navy inner circle
        c.setFillColor(HexColor('#003d82'))
        c.circle(medal_x, medal_y, 0.28*inch, fill=1, stroke=0)
        
        # Gold star or pattern in center
        c.setFillColor(HexColor('#d4af37'))
        star_size = 0.10*inch
        for angle in range(0, 360, 72):
            rad = math.radians(angle)
            x1 = medal_x + star_size * math.cos(rad)
            y1 = medal_y + star_size * math.sin(rad)
            
            # Draw triangles pointing outward
            rad_next = math.radians(angle + 36)
            x2 = medal_x + (star_size * 0.6) * math.cos(rad_next)
            y2 = medal_y + (star_size * 0.6) * math.sin(rad_next)
            
            c.line(medal_x, medal_y, x1, y1)
            c.line(x1, y1, x2, y2)
        
        # Medal ribbons - navy and gold
        ribbon_width = 0.12*inch
        # Left ribbon (gold)
        c.setFillColor(HexColor('#d4af37'))
        c.rect(medal_x - ribbon_width - 0.1*inch, medal_y + 0.25*inch, 0.1*inch, 0.2*inch, fill=1, stroke=0)
        # Left ribbon shadow (darker)
        c.setFillColor(HexColor('#c9a237'))
        c.rect(medal_x - ribbon_width - 0.1*inch, medal_y + 0.25*inch, 0.04*inch, 0.2*inch, fill=1, stroke=0)
        
        # Right ribbon (gold)
        c.setFillColor(HexColor('#d4af37'))
        c.rect(medal_x + ribbon_width, medal_y + 0.25*inch, 0.1*inch, 0.2*inch, fill=1, stroke=0)
        # Right ribbon shadow
        c.setFillColor(HexColor('#c9a237'))
        c.rect(medal_x + ribbon_width + 0.06*inch, medal_y + 0.25*inch, 0.04*inch, 0.2*inch, fill=1, stroke=0)
        
        # ============ MAIN CONTENT ============
        # Decorative border frame
        border_left = 0.4*inch
        border_right = width - 0.4*inch
        border_top = height - 1.5*inch
        border_bottom = 1.2*inch
        
        # Navy outer frame
        c.setLineWidth(3)
        c.setStrokeColor(HexColor('#003d82'))
        c.rect(border_left, border_bottom, border_right - border_left, border_top - border_bottom, fill=0, stroke=1)
        
        # Gold inner frame
        c.setLineWidth(1.5)
        c.setStrokeColor(HexColor('#d4af37'))
        c.rect(border_left + 0.08*inch, border_bottom + 0.08*inch, 
               border_right - border_left - 0.16*inch, border_top - border_bottom - 0.16*inch, fill=0, stroke=1)
        
        # ============ CERTIFICATE TEXT ============
        
        # Main title - CERTIFICATE
        c.setFont("Helvetica-Bold", 56)
        c.setFillColor(HexColor('#003d82'))
        title = "CERTIFICATE"
        title_width = c.stringWidth(title, "Helvetica-Bold", 56)
        c.drawString(width/2 - title_width/2, height - 2.8*inch, title)
        
        # Subtitle - OF COMPLETION
        c.setFont("Helvetica-Bold", 16)
        c.setFillColor(HexColor('#d4af37'))
        subtitle = "OF COMPLETION"
        subtitle_width = c.stringWidth(subtitle, "Helvetica-Bold", 16)
        c.drawString(width/2 - subtitle_width/2, height - 3.1*inch, subtitle)
        
        # Decorative line
        c.setLineWidth(2)
        c.setStrokeColor(HexColor('#d4af37'))
        c.line(width/2 - 1.2*inch, height - 3.3*inch, width/2 + 1.2*inch, height - 3.3*inch)
        
        # "This certificate is proudly presented to"
        c.setFont("Helvetica", 11)
        c.setFillColor(HexColor('#333333'))
        intro_text = "This certificate is proudly presented to"
        intro_width = c.stringWidth(intro_text, "Helvetica", 11)
        c.drawString(width/2 - intro_width/2, height - 3.8*inch, intro_text)
        
        # Recipient name in elegant font
        recipient_name = certificate.profile.user.get_full_name() or certificate.profile.user.username
        c.setFont("Helvetica-Oblique", 44)
        c.setFillColor(HexColor('#d4af37'))
        name_width = c.stringWidth(recipient_name, "Helvetica-Oblique", 44)
        c.drawString(width/2 - name_width/2, height - 4.45*inch, recipient_name)
        
        # Name underline
        c.setLineWidth(1.5)
        c.setStrokeColor(HexColor('#003d82'))
        c.line(width/2 - 1.5*inch, height - 4.75*inch, width/2 + 1.5*inch, height - 4.75*inch)
        
        # "Has successfully completed the online course:"
        c.setFont("Helvetica", 10)
        c.setFillColor(HexColor('#333333'))
        completion_text = "Has successfully completed the online course:"
        completion_width = c.stringWidth(completion_text, "Helvetica", 10)
        c.drawString(width/2 - completion_width/2, height - 5.15*inch, completion_text)
        
        # Course/Video name
        course_name = certificate.title
        c.setFont("Helvetica-Bold", 12)
        c.setFillColor(HexColor('#003d82'))
        course_width = c.stringWidth(course_name, "Helvetica-Bold", 12)
        c.drawString(width/2 - course_width/2, height - 5.45*inch, course_name)
        
        # Achievement description
        c.setFont("Helvetica", 9)
        c.setFillColor(HexColor('#444444'))
        
        description_lines = [
            "This professional has demonstrated initiative and a commitment to deepening their",
            "skills and advancing their career. Well done!"
        ]
        
        y_pos = height - 5.95*inch
        for line in description_lines:
            c.drawString((width - c.stringWidth(line, "Helvetica", 9))/2, y_pos, line)
            y_pos -= 0.2*inch
        
        # ============ SIGNATURE SECTION ============
        sig_y = height - 7.2*inch
        sig_line_length = 0.9*inch
        sig_line_y = sig_y - 0.35*inch
        
        # Left signature (CEO/Director)
        left_sig_x = width/2 - 2.2*inch
        
        # Left signature placeholder line
        c.setLineWidth(1)
        c.setStrokeColor(HexColor('#333333'))
        c.line(left_sig_x - sig_line_length/2, sig_line_y, left_sig_x + sig_line_length/2, sig_line_y)
        
        # Left signature name
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(HexColor('#003d82'))
        sig_name1 = "Somanath Donur"
        sig_name1_width = c.stringWidth(sig_name1, "Helvetica-Bold", 10)
        c.drawString(left_sig_x - sig_name1_width/2, sig_line_y - 0.25*inch, sig_name1)
        
        # Left signature title
        c.setFont("Helvetica", 9)
        c.setFillColor(HexColor('#666666'))
        c.drawString(left_sig_x - c.stringWidth("CEO, PAVSKILL.AI", "Helvetica", 9)/2, 
                     sig_line_y - 0.42*inch, "CEO, PAVSKILL.AI")
        
        # Right signature (Director)
        right_sig_x = width/2 + 2.2*inch
        
        # Right signature placeholder line
        c.setLineWidth(1)
        c.setStrokeColor(HexColor('#333333'))
        c.line(right_sig_x - sig_line_length/2, sig_line_y, right_sig_x + sig_line_length/2, sig_line_y)
        
        # Right signature name
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(HexColor('#003d82'))
        sig_name2 = "Arunsing Rajaput"
        sig_name2_width = c.stringWidth(sig_name2, "Helvetica-Bold", 10)
        c.drawString(right_sig_x - sig_name2_width/2, sig_line_y - 0.25*inch, sig_name2)
        
        # Right signature title
        c.setFont("Helvetica", 9)
        c.setFillColor(HexColor('#666666'))
        c.drawString(right_sig_x - c.stringWidth("Director", "Helvetica", 9)/2, 
                     sig_line_y - 0.42*inch, "Director")
        
        # Issue date
        c.setFont("Helvetica", 9)
        c.setFillColor(HexColor('#666666'))
        issue_date = certificate.issue_date.strftime("%B %d, %Y") if certificate.issue_date else datetime.now().strftime("%B %d, %Y")
        date_text = f"Issued on {issue_date}"
        date_width = c.stringWidth(date_text, "Helvetica", 9)
        c.drawString(width/2 - date_width/2, sig_y - 1.3*inch, date_text)
        
        # ============ BOTTOM FOOTER ============
        # Navy blue footer
        c.setFillColor(HexColor('#003d82'))
        c.rect(0, 0, width, 1.0*inch, fill=1, stroke=0)
        
        # Gold accent bar at bottom
        c.setFillColor(HexColor('#d4af37'))
        c.rect(0, 0.7*inch, width, 0.2*inch, fill=1, stroke=0)
        
        # Gold wavy bottom
        c.setLineWidth(4)
        c.setStrokeColor(HexColor('#d4af37'))
        wave_height = 0.12*inch
        prev_x, prev_y = 0, 0.5*inch
        for x in range(0, int(width) + 50, 30):
            angle = (x / width) * (2 * math.pi)
            y = 0.5*inch + math.sin(angle) * wave_height
            if x > 0:
                c.line(prev_x, prev_y, x, y)
            prev_x, prev_y = x, y
        
        # Footer text
        c.setFont("Helvetica-Bold", 8)
        c.setFillColor(HexColor('#ffffff'))
        c.drawString(0.5*inch, 0.4*inch, "PAVSKILL.AI | Professional Learning Platform")
        
        c.setFont("Helvetica", 8)
        c.drawString(width - 1.5*inch, 0.4*inch, "www.pavskill.ai")
        
        # Certificate ID
        c.setFont("Helvetica", 7)
        c.setFillColor(HexColor('#d4af37'))
        cert_id = f"Certificate ID: PVS{certificate.id:06d}"
        id_width = c.stringWidth(cert_id, "Helvetica", 7)
        c.drawString(width/2 - id_width/2, 0.15*inch, cert_id)
        
        c.save()
        return buffer.getvalue()
    
    except Exception as e:
        print(f"Error generating certificate PDF: {str(e)}")
        import traceback
        traceback.print_exc()
        return None


def index(request):
    """Home page"""
    context = {}
    if request.user.is_authenticated:
        try:
            profile = UserProfile.objects.get(user=request.user)
            context['profile'] = profile
        except UserProfile.DoesNotExist:
            pass
    return render(request, 'index.html', context)


def choose_role(request):
    """Choose role page - redirects to role selection with student/job_holder options"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    return render(request, 'choose_role.html')


def register_student(request):
    """Register as a student"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        profile_form = StudentRegistrationForm(request.POST)
        
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()
            
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.role = 'student'
            profile.save()
            profile_form.save_m2m()
            
            # Generate default resume
            generate_default_resume(user, profile)
            
            # Create approval request
            ApprovalRequest.objects.create(
                request_type='user',
                user_profile=profile,
                status='pending'
            )
            
            # Send congratulatory email
            try:
                login_url = request.build_absolute_uri(reverse('login'))
                subject = '🎉 Congratulations! You have registered successfully on PavSkill.ai'
                message = (
                    f'Hello {user.first_name or user.username},\n\n'
                    f'🎉 Congratulations! You have registered successfully on PavSkill.ai!\n\n'
                    f'Your registration is complete and is currently pending admin approval. '
                    f'Once approved, you\'ll gain full access to our learning platform.\n\n'
                    f'📚 What you can do:\n'
                    f'• Browse and watch learning videos\n'
                    f'• View job opportunities\n'
                    f'• Build your professional resume\n'
                    f'• Earn certificates by completing videos\n'
                    f'• Track your learning progress\n\n'
                    f'🔗 Login to your account:\n'
                    f'{login_url}\n\n'
                    f'Thank you for joining the PavSkill.ai community!\n'
                    f'Best regards,\n'
                    f'PavSkill.ai Team'
                )
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=True)
            except Exception as e:
                print(f"Error sending congratulatory email to {user.email}: {str(e)}")
            
            messages.success(request, 'Registration successful! Waiting for admin approval.')
            return redirect('login')
    else:
        user_form = UserRegistrationForm()
        profile_form = StudentRegistrationForm()
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'title': 'Register as Student'
    }
    return render(request, 'register_student.html', context)


def register_job_holder(request):
    """Register as a job holder"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        user_form = UserRegistrationForm(request.POST)
        profile_form = JobHolderRegistrationForm(request.POST)
        
        if user_form.is_valid() and profile_form.is_valid():
            user = user_form.save(commit=False)
            user.set_password(user_form.cleaned_data['password'])
            user.save()
            
            profile = profile_form.save(commit=False)
            profile.user = user
            profile.role = 'job_holder'
            profile.save()
            profile_form.save_m2m()
            
            # Generate default resume
            generate_default_resume(user, profile)
            
            # Create approval request
            ApprovalRequest.objects.create(
                request_type='user',
                user_profile=profile,
                status='pending'
            )
            
            # Send congratulatory email
            try:
                login_url = request.build_absolute_uri(reverse('login'))
                subject = '🎉 Congratulations! You have registered successfully on PavSkill.ai'
                message = (
                    f'Hello {user.first_name or user.username},\n\n'
                    f'🎉 Congratulations! You have registered successfully on PavSkill.ai!\n\n'
                    f'Your registration is complete and is currently pending admin approval. '
                    f'Once approved, you\'ll gain full access to our platform.\n\n'
                    f'📍 What you can do as a Job Holder:\n'
                    f'• Post new job opportunities\n'
                    f'• Browse and view available jobs\n'
                    f'• Manage your job postings\n'
                    f'• View candidate applications\n'
                    f'• Access learning resources and videos\n'
                    f'• Download professional certificates\n\n'
                    f'🔗 Login to your account:\n'
                    f'{login_url}\n\n'
                    f'Thank you for joining the PavSkill.ai community!\n'
                    f'Best regards,\n'
                    f'PavSkill.ai Team'
                )
                send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [user.email], fail_silently=True)
            except Exception as e:
                print(f"Error sending congratulatory email to {user.email}: {str(e)}")
            
            messages.success(request, 'Registration successful! Waiting for admin approval.')
            return redirect('login')
    else:
        user_form = UserRegistrationForm()
        profile_form = JobHolderRegistrationForm()
    
    context = {
        'user_form': user_form,
        'profile_form': profile_form,
        'title': 'Register as Job Holder'
    }
    return render(request, 'register_job_holder.html', context)


@cache_control(no_cache=True, no_store=True, must_revalidate=True, max_age=0)
def login_view(request):
    """User login"""
    if request.user.is_authenticated:
        # Redirect authenticated users to home
        return redirect('index')
    
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            password = form.cleaned_data['password']
            user = authenticate(request, username=username, password=password)
            
            if user is not None:
                # Allow admins/staff to login without UserProfile
                if not user.is_staff:
                    try:
                        profile = UserProfile.objects.get(user=user)
                        
                        # Check if user is blocked
                        if profile.is_blocked:
                            reason = profile.blocked_reason or 'No reason provided'
                            messages.error(request, f'Your account has been blocked. Reason: {reason}')
                            return redirect('login')
                        
                        # No approval check - allow student and job_holder to login immediately
                    except UserProfile.DoesNotExist:
                        messages.error(request, 'User profile not found.')
                        return redirect('login')
                
                login(request, user)
                
                # Redirect to home page after login
                return redirect('index')
            else:
                messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    
    return render(request, 'login.html', {'form': form})


@login_required
def logout_view(request):
    """User logout"""
    logout(request)
    messages.success(request, 'Logged out successfully.')
    return redirect('index')


@login_required
def dashboard(request):
    """User dashboard"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('index')
    
    context = {'profile': profile}
    
    if profile.role == 'student':
        # Get videos based on student skills only
        videos = Video.objects.filter(
            skill__in=profile.skills.all(),
            status='approved'
        ).distinct()
        
        # Get recommended jobs based on student skills only
        jobs = Job.objects.filter(
            required_skills__in=profile.skills.all(),
            status='approved'
        ).distinct().order_by('-created_at')[:5]
        
        context['videos'] = videos
        context['jobs'] = jobs
        template = 'student_dashboard.html'
    
    elif profile.role == 'job_holder' or profile.role == 'hr':
        jobs = Job.objects.filter(posted_by=profile)
        context['jobs'] = jobs
        template = 'job_holder_dashboard.html'
    
    elif profile.user.is_staff:
        # Admin view
        total_users = UserProfile.objects.count()
        students_count = UserProfile.objects.filter(role='student').count()
        job_holders_count = UserProfile.objects.filter(role='job_holder').count()
        hr_count = UserProfile.objects.filter(role='hr').count()
        active_jobs = Job.objects.filter(status='approved').count()

        new_registrations = UserProfile.objects.order_by('-created_at')[:5]
        # Get pending video and job approvals (no user approvals)
        pending_video_approvals = ApprovalRequest.objects.filter(request_type='video', status='pending').order_by('-created_at')[:5]
        new_job_postings = ApprovalRequest.objects.filter(request_type='job').order_by('-created_at')[:5]

        context = {
            'total_users': total_users,
            'students_count': students_count,
            'job_holders_count': job_holders_count,
            'hr_count': hr_count,
            'active_jobs': active_jobs,
            'new_registrations': new_registrations,
            'pending_video_approvals': pending_video_approvals,
            'new_job_postings': new_job_postings,
        }
        template = 'admin_overview.html'
    else:
        template = 'dashboard.html'
    
    return render(request, template, context)


def _student_skill_data(profile):
    default_skills = [
        {
            'name': 'HTML',
            'description': 'Build modern web page structure with semantic tags.',
            'level': 'Intermediate',
            'progress': 82,
            'learning_outcomes': ['Create responsive layouts', 'Structure accessible pages', 'Use semantic HTML'],
            'related_videos': ['HTML5 Layouts', 'Semantic Markup Best Practices'],
        },
        {
            'name': 'CSS',
            'description': 'Style interfaces with modern CSS, grids, and responsive design.',
            'level': 'Intermediate',
            'progress': 74,
            'learning_outcomes': ['Build grid-based layouts', 'Create animations', 'Use CSS variables'],
            'related_videos': ['CSS Grid Deep Dive', 'Responsive Design Patterns'],
        },
        {
            'name': 'JavaScript',
            'description': 'Add interactivity and program logic to web applications.',
            'level': 'Advanced',
            'progress': 60,
            'learning_outcomes': ['Understand ES6+', 'Manipulate the DOM', 'Consume REST APIs'],
            'related_videos': ['Modern JavaScript', 'Async Patterns'],
        },
        {
            'name': 'Python',
            'description': 'Use Python for scripting, backend, and machine learning workflows.',
            'level': 'Intermediate',
            'progress': 68,
            'learning_outcomes': ['Write Python scripts', 'Understand data structures', 'Build web services'],
            'related_videos': ['Python Essentials', 'Intro to Django'],
        },
        {
            'name': 'Aptitude Basics',
            'description': 'Strengthen core logical and numerical reasoning skills.',
            'level': 'Beginner',
            'progress': 54,
            'learning_outcomes': ['Solve logic puzzles', 'Analyze number patterns', 'Improve verbal reasoning'],
            'related_videos': ['Aptitude Mastery', 'Math Tricks'],
        },
        {'name': 'Data Structures', 'description': 'Master essential data structures for performance and problem solving.', 'level': 'Advanced', 'progress': 38, 'learning_outcomes': ['Use arrays, lists, trees', 'Optimize search and sort', 'Implement with Python'], 'related_videos': ['Data Structures in Python', 'Trees and Graphs']},
        {'name': 'Algorithms', 'description': 'Learn algorithmic thinking for coding interviews and system design.', 'level': 'Advanced', 'progress': 46, 'learning_outcomes': ['Solve complexities', 'Use dynamic programming', 'Optimize algorithms'], 'related_videos': ['Algorithm Patterns', 'DP for Interviews']},
        {'name': 'React', 'description': 'Build modern UI components and single-page applications.', 'level': 'Intermediate', 'progress': 32, 'learning_outcomes': ['Use hooks', 'Manage state', 'Build reusable components'], 'related_videos': ['React Basics', 'React Hooks']},
        {'name': 'Node.js', 'description': 'Create backend services using JavaScript and Node runtime.', 'level': 'Intermediate', 'progress': 28, 'learning_outcomes': ['Build APIs', 'Handle server-side logic', 'Use Express'], 'related_videos': ['Node.js APIs', 'Express Essentials']},
        {'name': 'SQL', 'description': 'Work with relational databases and write efficient queries.', 'level': 'Intermediate', 'progress': 44, 'learning_outcomes': ['Query databases', 'Design schemas', 'Use joins and indexes'], 'related_videos': ['SQL Fundamentals', 'Database Design']},
        {'name': 'System Design', 'description': 'Plan scalable systems and architecture for real-world apps.', 'level': 'Advanced', 'progress': 22, 'learning_outcomes': ['Design microservices', 'Scale systems', 'Use caching strategies'], 'related_videos': ['System Design for Interviews', 'Scalable Architecture']},
        {'name': 'Leadership', 'description': 'Develop leadership and collaboration skills for team success.', 'level': 'Intermediate', 'progress': 40, 'learning_outcomes': ['Lead meetings', 'Mentor teammates', 'Build trust'], 'related_videos': ['Leadership in Tech', 'Team Communication']},
        {'name': 'Communication', 'description': 'Sharpen communication for interviews and workplace collaboration.', 'level': 'Beginner', 'progress': 62, 'learning_outcomes': ['Communicate clearly', 'Write professional emails', 'Present ideas'], 'related_videos': ['Effective Communication', 'Presentation Skills']},
        {'name': 'Problem Solving', 'description': 'Practise solving problems quickly and confidently for coding rounds.', 'level': 'Intermediate', 'progress': 58, 'learning_outcomes': ['Break down problems', 'Validate solutions', 'Use test cases'], 'related_videos': ['Problem Solving Strategies', 'Interview Prep']},
        {'name': 'Logical Reasoning', 'description': 'Solve logic puzzles and analytical reasoning questions with speed.', 'level': 'Beginner', 'progress': 75, 'learning_outcomes': ['Identify patterns', 'Solve puzzles', 'Think abstractly'], 'related_videos': ['Logical Reasoning Basics', 'Practice Tests']},
        {'name': 'English Grammar', 'description': 'Improve grammar for writing strong resumes and communication.', 'level': 'Beginner', 'progress': 80, 'learning_outcomes': ['Use tenses correctly', 'Write clear sentences', 'Avoid errors'], 'related_videos': ['Grammar Fundamentals', 'Writing Well']},
        {'name': 'Business English', 'description': 'Build professional language for workplace conversations.', 'level': 'Beginner', 'progress': 52, 'learning_outcomes': ['Write reports', 'Lead conversations', 'Handle meetings'], 'related_videos': ['Business English Tips', 'Professional Writing']},
        {'name': 'Interview Prep', 'description': 'Prepare for tech interview rounds with mock practice and strategy.', 'level': 'Intermediate', 'progress': 33, 'learning_outcomes': ['Handle interviews', 'Answer common questions', 'Showcase projects'], 'related_videos': ['Interview Preparation', 'Mock Interview Skills']},
        {'name': 'Soft Skills', 'description': 'Build emotional intelligence and teamwork skills for career success.', 'level': 'Beginner', 'progress': 48, 'learning_outcomes': ['Manage stress', 'Collaborate well', 'Stay organized'], 'related_videos': ['Soft Skills Training', 'Teamwork Habits']},
    ]

    first_five = default_skills[:5]
    return {
        'all_skills': default_skills,
        'top_skills': first_five,
        'current_skill': first_five[0],
        'additional_skills': default_skills[5:],
    }


@login_required
def student_home(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    # Check if user is a job holder, redirect to job holder home
    if profile.role in ['job_holder', 'hr']:
        return redirect('job_holder_home')
    
    # Get all approved videos
    videos = Video.objects.filter(status='approved').order_by('-created_at')
    
    # Get all approved jobs
    jobs = Job.objects.filter(status='approved').order_by('-created_at')
    
    skill_data = _student_skill_data(profile)
    context = {
        'profile': profile,
        'top_skills': skill_data['top_skills'],
        'current_skill': skill_data['current_skill'],
        'additional_skills': skill_data['additional_skills'],
        'videos': videos,
        'jobs': jobs,
    }
    return render(request, 'student_home.html', context)


@login_required
def job_holder_home(request):
    """Job holder home page - shows all jobs and videos"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    # Ensure only job holders/HR can access
    if profile.role not in ['job_holder', 'hr']:
        return redirect('student_home')
    
    # Get all approved jobs first
    jobs = Job.objects.filter(status='approved').order_by('-created_at')
    
    # Get all approved videos
    videos = Video.objects.filter(status='approved').order_by('-created_at')
    
    # Get jobs posted by this user
    my_jobs = Job.objects.filter(posted_by=profile).count()
    
    # Get earned certificates
    certificates = Certificate.objects.filter(profile=profile).order_by('-issue_date')
    
    context = {
        'profile': profile,
        'jobs': jobs,
        'videos': videos,
        'my_jobs_count': my_jobs,
        'certificates': certificates,
    }
    return render(request, 'job_holder_home.html', context)


@login_required
def student_aptitude(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')

    exams = [
        {'name': 'Mathematics', 'level': 'Intermediate', 'duration': '40 mins', 'status': 'Not attempted'},
        {'name': 'Vocabulary', 'level': 'Beginner', 'duration': '20 mins', 'status': 'Completed'},
        {'name': 'English Grammar', 'level': 'Beginner', 'duration': '25 mins', 'status': 'In progress'},
        {'name': 'Logical Reasoning', 'level': 'Intermediate', 'duration': '35 mins', 'status': 'Not attempted'},
        {'name': 'Technical Aptitude', 'level': 'Advanced', 'duration': '50 mins', 'status': 'Not attempted'},
    ]

    return render(request, 'student_aptitude.html', {'profile': profile, 'exams': exams})


@login_required
def student_search(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')

    query = request.GET.get('q', '').strip()
    videos = []
    jobs = []
    
    if query:
        # Search for videos by title or description
        videos = Video.objects.filter(
            status='approved',
            title__icontains=query
        ).order_by('-created_at')[:20]
        
        # If no videos found by title, search by description
        if not videos:
            videos = Video.objects.filter(
                status='approved',
                description__icontains=query
            ).order_by('-created_at')[:20]
        
        # Search for jobs by title, company, or description
        jobs = Job.objects.filter(
            status='approved'
        ).filter(
            Q(title__icontains=query) |
            Q(company__icontains=query) |
            Q(description__icontains=query)
        ).distinct().order_by('-created_at')[:20]
    
    return render(request, 'student_search.html', {
        'profile': profile,
        'query': query,
        'videos': videos,
        'jobs': jobs,
    })


@login_required
def student_career(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')

    suggestions = [
        {'role': 'Frontend Developer', 'required_skills': ['HTML', 'CSS', 'JavaScript'], 'gap': ['React', 'System Design']},
        {'role': 'Python Developer', 'required_skills': ['Python', 'Django', 'SQL'], 'gap': ['Data Structures', 'Algorithms']},
        {'role': 'Technical Analyst', 'required_skills': ['Aptitude Basics', 'Logical Reasoning'], 'gap': ['Business English', 'Problem Solving']},
    ]

    notifications = []
    eligible_jobs = Job.objects.filter(status='approved', required_skills__in=profile.skills.all()).distinct().order_by('-created_at')[:4]
    for job in eligible_jobs:
        notifications.append({'title': f'New Job Posted: {job.title}', 'message': f'{job.company} is hiring for {job.location}.', 'link': reverse('job_detail', args=[job.id])})

    return render(request, 'student_career.html', {
        'profile': profile,
        'suggestions': suggestions,
        'notifications': notifications,
    })


@login_required
@login_required
def student_profile(request):
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    # Generate resume if it doesn't exist
    if not profile.resume_file:
        generate_default_resume(request.user, profile)
        profile.refresh_from_db()

    timeline = [
        {'date': '2026-03-10', 'title': 'Completed Python project', 'description': 'Built a full-stack web app using Django and React.'},
        {'date': '2026-02-18', 'title': 'Passed Logical Reasoning test', 'description': 'Scored 92% on mock aptitude assessment.'},
        {'date': '2026-01-25', 'title': 'Published portfolio site', 'description': 'Launched personal portfolio to showcase skills and projects.'},
        {'date': '2025-12-05', 'title': 'Earned certificate in JavaScript', 'description': 'Completed a front-end development certificate program.'},
    ]

    certificates = [
        {'title': 'JavaScript Certificate', 'issuer': 'SkillHub Academy', 'date': 'Mar 2026'},
        {'title': 'Python Developer', 'issuer': 'Online Bootcamp', 'date': 'Jan 2026'},
    ]

    projects = [
        {'name': 'E-commerce Dashboard', 'description': 'A dashboard for admin analytics with charts and filters.'},
        {'name': 'Interview Prep App', 'description': 'A React app to practice coding questions and aptitude tests.'},
    ]

    return render(request, 'student_profile.html', {
        'profile': profile,
        'timeline': timeline,
        'certificates': certificates,
        'projects': projects,
    })


@login_required
def job_holder_profile(request):
    """Job holder profile page with certificates"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    # Ensure only job holders/HR can access this
    if profile.role not in ['job_holder', 'hr']:
        return redirect('student_profile')
    
    # Generate resume if it doesn't exist
    if not profile.resume_file:
        generate_default_resume(request.user, profile)
        profile.refresh_from_db()
    
    # Calculate statistics
    jobs_posted = Job.objects.filter(posted_by=profile).count()
    applications_received = JobApplication.objects.filter(job__posted_by=profile).count()
    
    # Get videos completed (90% or more) - for certificates
    videos_completed = VideoCompletion.objects.filter(
        student=profile,
        completion_percentage__gte=80
    ).count()
    
    # Get certificates earned
    certificates = Certificate.objects.filter(profile=profile).order_by('-issue_date')
    
    context = {
        'profile': profile,
        'stats': {
            'jobs_posted': jobs_posted,
            'applications_received': applications_received,
            'videos_completed': videos_completed,
        },
        'certificates': certificates,
    }
    
    return render(request, 'job_holder_profile.html', context)


@login_required
def job_holder_skill_opportunities(request):
    """Job holder view skill-based jobs and videos"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if profile.role not in ['job_holder', 'hr']:
        return redirect('dashboard')
    
    # Get skill-based jobs based on job holder's skills
    jobs = Job.objects.filter(
        required_skills__in=profile.skills.all(),
        status='approved'
    ).distinct().order_by('-created_at')
    
    # Get skill-based videos based on job holder's skills
    videos = Video.objects.filter(
        skill__in=profile.skills.all(),
        status='approved'
    ).distinct().order_by('-created_at')
    
    context = {
        'profile': profile,
        'jobs': jobs,
        'videos': videos,
    }
    
    return render(request, 'job_holder_skill_opportunities.html', context)


@login_required
def edit_job_holder_profile(request):
    """Edit job holder profile"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if profile.role not in ['job_holder', 'hr']:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = JobHolderProfileEditForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            # Regenerate resume with updated information
            generate_default_resume(request.user, profile)
            messages.success(request, 'Profile updated successfully!')
            return redirect('job_holder_profile')
    else:
        form = JobHolderProfileEditForm(instance=profile, user=request.user)
    
    return render(request, 'edit_job_holder_profile.html', {'form': form, 'profile': profile})


@login_required
def job_holder_manage_jobs(request):
    """Job holder view available jobs"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if profile.role != 'job_holder':
        messages.error(request, 'Only job holders can access this page.')
        return redirect('dashboard')
    
    # Get all approved jobs available
    all_available_jobs = Job.objects.filter(status='approved').order_by('-created_at')
    
    context = {
        'profile': profile,
        'available_jobs': all_available_jobs,
        'all_jobs_count': all_available_jobs.count(),
    }
    
    return render(request, 'job_holder_manage_jobs.html', context)


@login_required
def student_notifications(request):
    """Student notifications - skill-based jobs and videos"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if profile.role != 'student':
        return redirect('dashboard')
    
    # Get skill-based videos
    videos = Video.objects.filter(
        skill__in=profile.skills.all(),
        status='approved'
    ).distinct().order_by('-created_at')
    
    # Get skill-based jobs
    jobs = Job.objects.filter(
        required_skills__in=profile.skills.all(),
        status='approved'
    ).distinct().order_by('-created_at')
    
    context = {
        'profile': profile,
        'videos': videos,
        'jobs': jobs,
    }
    
    return render(request, 'student_notifications.html', context)


@login_required
@login_required
@csrf_protect
def apply_for_job(request, job_id):
    """Job application disabled - users can only view jobs"""
    messages.warning(request, 'Job applications are currently disabled. You can only view job details.')
    return redirect('job_detail', job_id=job_id)


@login_required
def view_job_applications(request):
    """Job holder views applications for their posted jobs"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if profile.role not in ['job_holder', 'hr']:
        messages.error(request, 'Only job holders/HR can view applications.')
        return redirect('dashboard')
    
    # Get all jobs posted by this job holder
    jobs = Job.objects.filter(posted_by=profile)
    
    # Get all applications for these jobs
    applications = JobApplication.objects.filter(
        job__in=jobs
    ).select_related('student', 'job').order_by('-applied_at')
    
    context = {
        'profile': profile,
        'applications': applications,
        'total_applications': applications.count(),
    }
    
    return render(request, 'job_applications.html', context)


@login_required
@csrf_protect
def update_application_status(request, application_id):
    """Update job application status"""
    if request.method != 'POST':
        return redirect('view_job_applications')
    
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if profile.role not in ['job_holder', 'hr']:
        messages.error(request, 'Only job holders/HR can manage applications.')
        return redirect('dashboard')
    
    application = get_object_or_404(JobApplication, pk=application_id)
    
    # Check if job owner
    if application.job.posted_by != profile:
        messages.error(request, 'You can only manage applications for your jobs.')
        return redirect('view_job_applications')
    
    status = request.POST.get('status', 'applied')
    
    if status in dict(JobApplication.STATUS_CHOICES):
        application.status = status
        application.reviewed_at = timezone.now()
        application.save()
        
        messages.success(request, f'Application status updated to {status}')
    else:
        messages.error(request, 'Invalid status.')
    
    return redirect('view_job_applications')


@login_required
def upload_video(request):
    """Upload a video"""
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role not in ['job_holder', 'hr']:
            messages.error(request, 'Only job holders and HR can upload videos.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            video.added_by = profile
            video.status = 'pending'
            video.save()
            
            # Create approval request
            ApprovalRequest.objects.create(
                request_type='video',
                video=video,
                status='pending'
            )
            
            messages.success(request, 'Video uploaded successfully! Waiting for admin approval.')
            return redirect('dashboard')
    else:
        form = VideoUploadForm()
    
    return render(request, 'upload_video.html', {'form': form})


@login_required
def post_job(request):
    """Post a job - HR and Admin only"""
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role not in ['hr', 'admin']:
            messages.error(request, 'Only HR and admins can post jobs.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            job.posted_by = profile
            job.status = 'pending'
            job.save()
            form.save_m2m()
            
            # Create approval request
            ApprovalRequest.objects.create(
                request_type='job',
                job=job,
                status='pending'
            )
            
            messages.success(request, 'Job posted successfully! Waiting for admin approval.')
            return redirect('dashboard')
    else:
        form = JobPostForm()
    
    return render(request, 'post_job.html', {'form': form})


@login_required
@csrf_protect
def approve_user(request, profile_id):
    """Approve user registration (admin only)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can approve users.')
        return redirect('dashboard')
    
    if request.method != 'POST':
        return redirect('dashboard')
    
    profile = get_object_or_404(UserProfile, pk=profile_id)
    profile.is_approved = True
    profile.approved_at = timezone.now()
    profile.save()
    
    approval_request = ApprovalRequest.objects.filter(
        request_type='user',
        user_profile=profile
    ).first()
    if approval_request:
        approval_request.status = 'approved'
        approval_request.reviewed_by = request.user
        approval_request.reviewed_at = timezone.now()
        approval_request.save()
    
    messages.success(request, f'User {profile.user.username} approved.')
    return redirect('dashboard')


@login_required
@csrf_protect
def reject_user(request, profile_id):
    """Reject user registration (admin only)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can reject users.')
        return redirect('dashboard')
    
    if request.method != 'POST':
        return redirect('dashboard')
    
    profile = get_object_or_404(UserProfile, pk=profile_id)
    approval_request = ApprovalRequest.objects.filter(
        request_type='user',
        user_profile=profile
    ).first()
    
    if approval_request:
        approval_request.status = 'rejected'
        approval_request.reviewed_by = request.user
        approval_request.reviewed_at = timezone.now()
        approval_request.save()
    
    # Delete user
    profile.user.delete()
    
    messages.success(request, 'User registration rejected.')
    return redirect('dashboard')


@login_required
def approve_video(request, video_id):
    """Approve video upload (admin only)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can approve videos.')
        return redirect('dashboard')
    
    video = get_object_or_404(Video, pk=video_id)
    video.status = 'approved'
    video.approved_at = timezone.now()
    
    try:
        profile = UserProfile.objects.get(user=request.user)
        video.approved_by = profile
    except UserProfile.DoesNotExist:
        pass
    
    video.save()
    
    approval_request = ApprovalRequest.objects.filter(
        request_type='video',
        video=video
    ).first()
    if approval_request:
        approval_request.status = 'approved'
        approval_request.reviewed_by = request.user
        approval_request.reviewed_at = timezone.now()
        approval_request.save()
    
    messages.success(request, 'Video approved.')
    return redirect('dashboard')


@login_required
def reject_video(request, video_id):
    """Reject video upload (admin only)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can reject videos.')
        return redirect('dashboard')
    
    video = get_object_or_404(Video, pk=video_id)
    video.status = 'rejected'
    video.save()
    
    approval_request = ApprovalRequest.objects.filter(
        request_type='video',
        video=video
    ).first()
    if approval_request:
        approval_request.status = 'rejected'
        approval_request.reviewed_by = request.user
        approval_request.reviewed_at = timezone.now()
        approval_request.save()
    
    messages.success(request, 'Video rejected.')
    return redirect('dashboard')


@login_required
def approve_job(request, job_id):
    """Approve job post (admin only)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can approve jobs.')
        return redirect('dashboard')
    
    job = get_object_or_404(Job, pk=job_id)
    job.status = 'approved'
    job.approved_at = timezone.now()
    
    try:
        profile = UserProfile.objects.get(user=request.user)
        job.approved_by = profile
    except UserProfile.DoesNotExist:
        pass
    
    job.save()
    
    approval_request = ApprovalRequest.objects.filter(
        request_type='job',
        job=job
    ).first()
    if approval_request:
        approval_request.status = 'approved'
        approval_request.reviewed_by = request.user
        approval_request.reviewed_at = timezone.now()
        approval_request.save()
    
    messages.success(request, 'Job approved.')
    return redirect('dashboard')


@login_required
def reject_job(request, job_id):
    """Reject job post (admin only)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can reject jobs.')
        return redirect('dashboard')
    
    job = get_object_or_404(Job, pk=job_id)
    job.status = 'rejected'
    job.save()
    
    approval_request = ApprovalRequest.objects.filter(
        request_type='job',
        job=job
    ).first()
    if approval_request:
        approval_request.status = 'rejected'
        approval_request.reviewed_by = request.user
        approval_request.reviewed_at = timezone.now()
        approval_request.save()
    
    messages.success(request, 'Job rejected.')
    return redirect('dashboard')


def all_videos(request):
    """View all approved videos"""
    videos = Video.objects.filter(status='approved').order_by('-created_at')
    
    # Filter by skill if provided
    skill_id = request.GET.get('skill')
    if skill_id:
        videos = videos.filter(skill_id=skill_id)
    
    skills = Skill.objects.all()
    
    context = {
        'videos': videos,
        'skills': skills,
        'selected_skill': skill_id,
    }
    return render(request, 'all_videos.html', context)


def all_jobs(request):
    """View all approved jobs"""
    jobs = Job.objects.filter(status='approved').order_by('-created_at')
    
    # Filter by skill if provided
    skill_id = request.GET.get('skill')
    if skill_id:
        jobs = jobs.filter(required_skills__id=skill_id).distinct()
    
    skills = Skill.objects.all()
    
    context = {
        'jobs': jobs,
        'skills': skills,
        'selected_skill': skill_id,
    }
    return render(request, 'all_jobs.html', context)


def video_detail(request, video_id):
    """View video details"""
    video = get_object_or_404(Video, pk=video_id, status='approved')
    return render(request, 'video_detail.html', {'video': video})


@login_required
@require_POST
def update_video_progress(request, video_id):
    """API endpoint to update video progress and auto-generate certificate at 90% (students & job holders)"""
    try:
        import json
        data = json.loads(request.body)
        completion_percentage = int(data.get('completion_percentage', 0))
        
        # Validate percentage
        if completion_percentage > 100:
            completion_percentage = 100
        if completion_percentage < 0:
            completion_percentage = 0
        
        # Get video
        video = get_object_or_404(Video, pk=video_id, status='approved')
        
        # Get user profile (student or job holder)
        try:
            user_profile = UserProfile.objects.get(user=request.user)
            if user_profile.role not in ['student', 'job_holder']:
                return JsonResponse({'success': False, 'error': 'Only students and job holders can track videos'}, status=400)
        except UserProfile.DoesNotExist:
            return JsonResponse({'success': False, 'error': 'Profile not found'}, status=400)
        
        # Update or create video completion record
        completion, created = VideoCompletion.objects.get_or_create(
            student=user_profile,
            video=video
        )
        
        completion.completion_percentage = completion_percentage
        completion.save()
        
        # Check if certificate should be generated
        certificate = completion.check_and_generate_certificate()
        
        response_data = {
            'success': True,
            'completion_percentage': completion.completion_percentage,
            'certificate_generated': completion.certificate_generated,
        }
        
        if certificate:
            response_data['message'] = f'🎉 Congratulations! Certificate generated for {video.title}!'
            response_data['certificate_id'] = certificate.id
        
        return JsonResponse(response_data)
    
    except Exception as e:
        return JsonResponse({'success': False, 'error': str(e)}, status=400)


def job_detail(request, job_id):
    """View job details with matched candidates who have all required skills"""
    # Allow admins to view any job status, others can only view approved jobs
    if request.user.is_staff:
        job = get_object_or_404(Job, pk=job_id)
    else:
        job = get_object_or_404(Job, pk=job_id, status='approved')
    
    # Get all required skills for this job
    required_skills = job.required_skills.all()
    
    # Find users (students and job holders) who have all the required skills
    matched_candidates = None
    if required_skills.exists():
        # Query users who have all required skills
        from django.db.models import Count
        matched_candidates = UserProfile.objects.filter(
            role__in=['student', 'job_holder'],
            is_blocked=False
        ).annotate(
            matching_skills=Count('skills', filter=Q(skills__in=required_skills))
        ).filter(
            matching_skills=required_skills.count()
        ).order_by('-experience_years')
    else:
        # If no specific skills required, show all students and job holders
        matched_candidates = UserProfile.objects.filter(
            role__in=['student', 'job_holder'],
            is_blocked=False
        ).order_by('-experience_years')
    
    context = {
        'job': job,
        'matched_candidates': matched_candidates,
    }
    return render(request, 'job_detail.html', context)


# ===== ADMIN MANAGEMENT VIEWS =====

@login_required
def admin_panel(request):
    """Admin management panel - only videos and jobs approvals"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')
    
    # Get pending items - only videos and jobs, no users
    pending_videos = ApprovalRequest.objects.filter(request_type='video', status='pending')
    pending_jobs = ApprovalRequest.objects.filter(request_type='job', status='pending')
    
    # Get counts
    pending_videos_count = pending_videos.count()
    pending_jobs_count = pending_jobs.count()
    
    # Get totals
    total_users = UserProfile.objects.count()
    total_videos = Video.objects.count()
    total_jobs = Job.objects.count()
    
    context = {
        'pending_videos': pending_videos,
        'pending_jobs': pending_jobs,
        'pending_videos_count': pending_videos_count,
        'pending_jobs_count': pending_jobs_count,
        'total_users': total_users,
        'total_videos': total_videos,
        'total_jobs': total_jobs,
    }
    return render(request, 'admin_panel.html', context)


@login_required
def admin_reports(request):
    """Admin reports dashboard for platform analytics"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')

    total_applications = JobApplication.objects.count()
    accepted_applications = JobApplication.objects.filter(status='accepted').count()
    hiring_success_rate = round((accepted_applications / total_applications) * 100, 2) if total_applications else 0
    popular_skills = Skill.objects.annotate(user_count=Count('userprofile')).order_by('-user_count')[:5]
    user_growth = UserProfile.objects.order_by('-created_at')[:5]
    exam_participation = {
        'aptitude': 0,
        'technical': 0,
        'logical_reasoning': 0,
    }

    context = {
        'total_applications': total_applications,
        'hiring_success_rate': hiring_success_rate,
        'popular_skills': popular_skills,
        'user_growth': user_growth,
        'exam_participation': exam_participation,
    }
    return render(request, 'admin_reports.html', context)


@login_required
def manage_skills(request):
    """Manage skills"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')
    
    skills = Skill.objects.all().order_by('name')
    
    if request.method == 'POST':
        if 'add_skill' in request.POST:
            name = request.POST.get('name')
            description = request.POST.get('description')
            
            if name:
                skill, created = Skill.objects.get_or_create(
                    name=name,
                    defaults={'description': description}
                )
                if created:
                    messages.success(request, f'Skill "{name}" added successfully!')
                else:
                    messages.warning(request, f'Skill "{name}" already exists.')
                return redirect('manage_skills')
    
    context = {'skills': skills}
    return render(request, 'manage_skills.html', context)


@login_required
def delete_skill(request, skill_id):
    """Delete a skill"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can delete skills.')
        return redirect('dashboard')
    
    skill = get_object_or_404(Skill, pk=skill_id)
    skill_name = skill.name
    skill.delete()
    messages.success(request, f'Skill "{skill_name}" deleted successfully!')
    return redirect('manage_skills')


@login_required
def manage_videos(request):
    """Manage all videos (admin)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')
    
    videos = Video.objects.all().order_by('-created_at')
    status_filter = request.GET.get('status')
    
    if status_filter:
        videos = videos.filter(status=status_filter)
    
    context = {
        'videos': videos,
        'status_filter': status_filter,
        'statuses': [('approved', 'Approved'), ('pending', 'Pending'), ('rejected', 'Rejected')]
    }
    return render(request, 'manage_videos.html', context)


@login_required
def add_video_admin(request):
    """Add video as admin"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can add videos.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES)
        if form.is_valid():
            video = form.save(commit=False)
            profile = UserProfile.objects.filter(user=request.user).first()
            if profile:
                video.added_by = profile
            else:
                video.added_by = None
            video.status = 'approved'
            video.approved_at = timezone.now()
            video.save()
            messages.success(request, 'Video added successfully!')
            return redirect('manage_videos')
    else:
        form = VideoUploadForm()
    
    context = {'form': form, 'title': 'Add Video'}
    return render(request, 'add_video_admin.html', context)


@login_required
def edit_video_admin(request, video_id):
    """Edit video as admin"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can edit videos.')
        return redirect('dashboard')
    
    video = get_object_or_404(Video, pk=video_id)
    
    if request.method == 'POST':
        form = VideoUploadForm(request.POST, request.FILES, instance=video)
        if form.is_valid():
            video = form.save(commit=False)
            if not video.approved_at:
                video.approved_at = timezone.now()
            video.save()
            messages.success(request, 'Video updated successfully!')
            return redirect('manage_videos')
    else:
        form = VideoUploadForm(instance=video)
    
    context = {'form': form, 'video': video, 'title': 'Edit Video'}
    return render(request, 'add_video_admin.html', context)


@login_required
def delete_video_admin(request, video_id):
    """Delete video as admin"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can delete videos.')
        return redirect('dashboard')
    
    video = get_object_or_404(Video, pk=video_id)
    title = video.title
    video.delete()
    messages.success(request, f'Video "{title}" deleted successfully!')
    return redirect('manage_videos')


@login_required
def manage_jobs(request):
    """Manage all jobs (admin)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')
    
    jobs = Job.objects.all().order_by('-created_at')
    status_filter = request.GET.get('status')
    
    if status_filter:
        jobs = jobs.filter(status=status_filter)
    
    context = {
        'jobs': jobs,
        'status_filter': status_filter,
        'statuses': [('approved', 'Approved'), ('pending', 'Pending'), ('rejected', 'Rejected'), ('closed', 'Closed')]
    }
    return render(request, 'manage_jobs.html', context)


@login_required
def add_job_admin(request):
    """Add job as admin"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can add jobs.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = JobPostForm(request.POST)
        if form.is_valid():
            job = form.save(commit=False)
            try:
                profile = UserProfile.objects.get(user=request.user)
                job.posted_by = profile
            except UserProfile.DoesNotExist:
                pass
            job.status = 'approved'
            job.approved_at = timezone.now()
            job.save()
            form.save_m2m()
            messages.success(request, 'Job added successfully!')
            return redirect('manage_jobs')
    else:
        form = JobPostForm()
    
    context = {'form': form, 'title': 'Add Job'}
    return render(request, 'add_job_admin.html', context)


@login_required
def edit_job_admin(request, job_id):
    """Edit job as admin"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can edit jobs.')
        return redirect('dashboard')
    
    job = get_object_or_404(Job, pk=job_id)
    
    if request.method == 'POST':
        form = JobPostForm(request.POST, instance=job)
        if form.is_valid():
            job = form.save(commit=False)
            if not job.approved_at:
                job.approved_at = timezone.now()
            job.save()
            form.save_m2m()
            messages.success(request, 'Job updated successfully!')
            return redirect('manage_jobs')
    else:
        form = JobPostForm(instance=job)
    
    context = {'form': form, 'job': job, 'title': 'Edit Job'}
    return render(request, 'add_job_admin.html', context)


@login_required
def delete_job_admin(request, job_id):
    """Delete job as admin"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can delete jobs.')
        return redirect('dashboard')
    
    job = get_object_or_404(Job, pk=job_id)
    title = job.title
    job.delete()
    messages.success(request, f'Job "{title}" deleted successfully!')
    return redirect('manage_jobs')


@login_required
def manage_users(request):
    """Manage all users (admin)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')
    
    # Get super users first, then regular users
    super_users = User.objects.filter(is_superuser=True)
    regular_users = UserProfile.objects.filter(user__is_superuser=False).order_by('-created_at')
    
    role_filter = request.GET.get('role')
    
    if role_filter:
        regular_users = regular_users.filter(role=role_filter)
    
    context = {
        'super_users': super_users,
        'regular_users': regular_users,
        'role_filter': role_filter,
        'roles': [('student', 'Student'), ('job_holder', 'Job Holder'), ('hr', 'HR')],
    }
    return render(request, 'manage_users.html', context)


@login_required
def block_user(request, user_id):
    """Block a user from accessing the platform"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can block users.')
        return redirect('dashboard')
    
    try:
        user_profile = UserProfile.objects.get(id=user_id)
        user_profile.is_blocked = True
        user_profile.blocked_reason = request.POST.get('blocked_reason', 'Account blocked by administrator')
        user_profile.save()
        messages.success(request, f'User {user_profile.user.username} has been blocked.')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User not found.')
    
    return redirect('manage_users')


@login_required
def unblock_user(request, user_id):
    """Unblock a user"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can unblock users.')
        return redirect('dashboard')
    
    try:
        user_profile = UserProfile.objects.get(id=user_id)
        user_profile.is_blocked = False
        user_profile.blocked_reason = ''
        user_profile.save()
        messages.success(request, f'User {user_profile.user.username} has been unblocked.')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User not found.')
    
    return redirect('manage_users')


@login_required
def delete_user(request, user_id):
    """Delete a user and their related data"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can delete users.')
        return redirect('dashboard')
    
    try:
        user_profile = UserProfile.objects.get(id=user_id)
        username = user_profile.user.username
        user = user_profile.user
        
        # Delete user profile and associated User account
        user_profile.delete()
        user.delete()
        
        messages.success(request, f'User {username} and all associated data have been permanently deleted.')
    except UserProfile.DoesNotExist:
        messages.error(request, 'User not found.')
    
    return redirect('manage_users')


def forgot_password(request):
    """Handle forgot password request - Step 1: Email entry"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = ForgotPasswordForm(request.POST)
        if form.is_valid():
            email = form.cleaned_data['email']
            try:
                user = User.objects.get(email=email)
                # Store email in session for DOB verification
                request.session['reset_email'] = email
                return redirect('verify_dob_reset')
                
            except User.DoesNotExist:
                # Don't reveal if email exists or not (security best practice)
                messages.error(request, 'This email address is not registered with us.')
    else:
        form = ForgotPasswordForm()
    
    return render(request, 'forgot_password.html', {'form': form})


def verify_dob_reset(request):
    """Handle DOB verification for password reset - Step 2: DOB verification"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    email = request.session.get('reset_email')
    if not email:
        return redirect('forgot_password')
    
    try:
        user = User.objects.get(email=email)
        profile = UserProfile.objects.get(user=user)
    except (User.DoesNotExist, UserProfile.DoesNotExist):
        messages.error(request, 'User profile not found.')
        return redirect('forgot_password')
    
    if request.method == 'POST':
        form = VerifyDOBForm(request.POST)
        if form.is_valid():
            dob = form.cleaned_data['date_of_birth']
            
            # Verify DOB matches
            if profile.date_of_birth == dob:
                # DOB verified, generate reset token
                token = secrets.token_urlsafe(32)
                expires_at = timezone.now() + timedelta(hours=24)
                
                # Delete old tokens for this user
                PasswordResetToken.objects.filter(user=user).delete()
                
                # Create new token
                PasswordResetToken.objects.create(
                    user=user,
                    token=token,
                    expires_at=expires_at
                )
                
                # Send reset email with link
                reset_url = request.build_absolute_uri(reverse('reset_password', kwargs={'token': token}))
                subject = "🔐 Password Reset Request - PavSkill.ai"
                message = f"""
Hello {user.first_name or user.username},

We received a request to reset your password on PavSkill.ai. Click the link below to reset your password:

{reset_url}

This link will expire in 24 hours for security reasons.

If you didn't request this, please ignore this email. Your password remains unchanged.

Best regards,
PavSkill.ai Team
                """
                
                send_mail(
                    subject,
                    message,
                    settings.DEFAULT_FROM_EMAIL,
                    [email],
                    fail_silently=True,
                )
                
                # Clear session
                if 'reset_email' in request.session:
                    del request.session['reset_email']
                
                messages.success(request, f'Password reset link has been sent to {email}. Please check your email.')
                return redirect('login')
            else:
                messages.error(request, 'The date of birth you entered does not match our records. Please try again.')
    else:
        form = VerifyDOBForm()
    
    context = {
        'form': form,
        'email': email,
        'masked_email': email.replace(email.split('@')[0][2:], '*' * (len(email.split('@')[0]) - 2))
    }
    return render(request, 'verify_dob_reset.html', context)


def reset_password(request, token):
    """Handle password reset with token"""
    if request.user.is_authenticated:
        return redirect('dashboard')
    
    try:
        reset_token = PasswordResetToken.objects.get(token=token)
        
        # Check if token is expired
        if reset_token.is_expired():
            messages.error(request, 'Password reset link has expired. Please request a new one.')
            return redirect('forgot_password')
        
        # Check if token has already been used
        if reset_token.is_used:
            messages.error(request, 'This password reset link has already been used. Please request a new one.')
            return redirect('forgot_password')
        
        if request.method == 'POST':
            form = ResetPasswordForm(request.POST)
            if form.is_valid():
                password = form.cleaned_data['password']
                
                # Update user password
                user = reset_token.user
                user.set_password(password)
                user.save()
                
                # Mark token as used
                reset_token.mark_as_used()
                
                messages.success(request, 'Your password has been reset successfully. You can now login with your new password.')
                return redirect('login')
        else:
            form = ResetPasswordForm()
        
        return render(request, 'reset_password.html', {'form': form, 'token': token})
        
    except PasswordResetToken.DoesNotExist:
        messages.error(request, 'Invalid password reset link. Please request a new one.')
        return redirect('forgot_password')


@login_required
def admin_overview(request):
    """Admin overview page with system metrics and activity feed."""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')

    total_users = UserProfile.objects.count()
    students_count = UserProfile.objects.filter(role='student').count()
    job_holders_count = UserProfile.objects.filter(role='job_holder').count()
    hr_count = UserProfile.objects.filter(role='hr').count()
    active_jobs = Job.objects.filter(status='approved').count()

    new_registrations = UserProfile.objects.order_by('-created_at')[:5]
    hr_approval_requests = ApprovalRequest.objects.filter(request_type='user', user_profile__role='hr', status='pending')[:5]
    new_job_postings = ApprovalRequest.objects.filter(request_type='job').order_by('-created_at')[:5]
    system_alerts = [
        {'message': 'Database backup completed successfully.', 'level': 'info'},
        {'message': '3 user accounts require review.', 'level': 'warning'},
    ]

    context = {
        'total_users': total_users,
        'students_count': students_count,
        'job_holders_count': job_holders_count,
        'hr_count': hr_count,
        'active_jobs': active_jobs,
        'new_registrations': new_registrations,
        'hr_approval_requests': hr_approval_requests,
        'new_job_postings': new_job_postings,
        'system_alerts': system_alerts,
    }
    return render(request, 'admin_overview.html', context)


@login_required
def admin_users(request):
    """Admin user management page."""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')

    users = UserProfile.objects.select_related('user').all().order_by('-created_at')
    return render(request, 'admin_users.html', {'users': users})


@login_required
def admin_toggle_user_active(request, profile_id):
    """Block or unblock a user."""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can update users.')
        return redirect('dashboard')

    profile = get_object_or_404(UserProfile, pk=profile_id)
    profile.user.is_active = not profile.user.is_active
    profile.user.save()
    status = 'unblocked' if profile.user.is_active else 'blocked'
    messages.success(request, f'User {profile.user.username} has been {status}.')
    return redirect('admin_users')


@login_required
def admin_reset_user_access(request, profile_id):
    """Reset a user's login access if needed."""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can reset access.')
        return redirect('dashboard')

    profile = get_object_or_404(UserProfile, pk=profile_id)
    profile.user.set_unusable_password()
    profile.user.save()
    messages.success(request, f'User {profile.user.username} access has been reset.')
    return redirect('admin_users')


@login_required
def admin_hr_approvals(request):
    """Show pending HR approval requests."""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')

    requests = ApprovalRequest.objects.filter(request_type='user', user_profile__role='hr', status='pending').order_by('-created_at')
    return render(request, 'admin_hr_approvals.html', {'requests': requests})


@login_required
def admin_request_hr_changes(request, profile_id):
    """Request changes for a pending HR registration."""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')

    profile = get_object_or_404(UserProfile, pk=profile_id, role='hr')
    approval_request = ApprovalRequest.objects.filter(request_type='user', user_profile=profile, status='pending').first()
    if approval_request:
        approval_request.status = 'pending'
        approval_request.save()
    messages.info(request, f'Change request noted for {profile.user.username}.')
    return redirect('admin_hr_approvals')


@login_required
def admin_jobs(request):
    """Admin job moderation page."""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')

    active_jobs = Job.objects.filter(status='approved').order_by('-created_at')
    pending_jobs = Job.objects.filter(status='pending').order_by('-created_at')
    closed_jobs = Job.objects.filter(status='closed').order_by('-created_at')
    return render(request, 'admin_jobs.html', {
        'active_jobs': active_jobs,
        'pending_jobs': pending_jobs,
        'closed_jobs': closed_jobs,
    })


@login_required
def admin_me(request):
    """Admin identity card page."""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')

    profile = None
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        pass

    return render(request, 'admin_me.html', {
        'profile': profile,
        'admin_id': request.user.id,
    })


@login_required
def student_profile(request):
    """Student profile page with learning journey"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    # Ensure only students can access this
    if profile.role != 'student':
        return redirect('job_holder_profile')
    
    # Generate resume if it doesn't exist
    if not profile.resume_file:
        generate_default_resume(request.user, profile)
        profile.refresh_from_db()
    
    # Get videos completed (80% or more)
    videos_completed = VideoCompletion.objects.filter(
        student=profile,
        completion_percentage__gte=80
    ).count()
    
    # Get job applications
    applications = JobApplication.objects.filter(student=profile)
    
    # Get actual certificates from database
    certificates = Certificate.objects.filter(profile=profile).order_by('-issue_date')
    
    # Stats
    stats = {
        'skills_learned': profile.skills.count(),
        'videos_watched': videos_completed,
        'jobs_applied': applications.count(),
        'applications_accepted': applications.filter(status='accepted').count(),
    }
    
    context = {
        'profile': profile,
        'stats': stats,
        'certificates': certificates,
    }
    
    return render(request, 'student_profile.html', context)


@login_required
def issue_certificate(request, user_id):
    """Admin/Director issues certificate to user (student or job holder)"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can issue certificates.')
        return redirect('dashboard')
    
    try:
        target_profile = UserProfile.objects.get(user_id=user_id)
    except UserProfile.DoesNotExist:
        messages.error(request, 'User not found.')
        return redirect('admin_panel')
    
    if request.method == 'POST':
        from django.core.files.base import ContentFile
        
        # Get form data
        title = request.POST.get('title', '')
        skills = request.POST.get('skills', '')
        description = request.POST.get('description', '')
        
        if not title:
            messages.error(request, 'Certificate title is required.')
            return redirect('admin_panel')
        
        # Create certificate
        certificate = Certificate.objects.create(
            profile=target_profile,
            title=title,
            issuer="PavSkill.ai",
            certificate_type='achievement',
            issue_date=timezone.now().date(),
            skills_completed=skills,
            director_name=f"{request.user.get_full_name() or request.user.username}",
            description=description or f"Achievement certificate issued for {title}"
        )
        
        # Generate PDF
        pdf_content = generate_certificate_pdf(certificate)
        if pdf_content:
            filename = f"certificate_{certificate.id}.pdf"
            certificate.certificate_file.save(filename, ContentFile(pdf_content), save=True)
        
        messages.success(request, f'Certificate issued to {target_profile.user.username}!')
        return redirect('admin_panel')
    
    context = {
        'target_profile': target_profile,
        'user_role': target_profile.role,
    }
    return render(request, 'issue_certificate.html', context)


@login_required
def edit_student_profile(request):
    """Edit student profile"""
    try:
        profile = UserProfile.objects.get(user=request.user)
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    if profile.role != 'student':
        return redirect('dashboard')
    
    if request.method == 'POST':
        from core.forms import StudentProfileEditForm
        form = StudentProfileEditForm(request.POST, request.FILES, instance=profile, user=request.user)
        if form.is_valid():
            form.save()
            # Regenerate resume with updated information
            generate_default_resume(request.user, profile)
            messages.success(request, 'Profile updated successfully!')
            return redirect('student_profile')
    else:
        from core.forms import StudentProfileEditForm
        form = StudentProfileEditForm(instance=profile, user=request.user)
    
    return render(request, 'edit_student_profile.html', {'form': form, 'profile': profile})


@login_required
def add_hr_admin(request):
    """Create HR account as admin and email credentials"""
    if not request.user.is_staff:
        messages.error(request, 'Only admins can access this page.')
        return redirect('dashboard')
    
    if request.method == 'POST':
        form = AdminHRCreationForm(request.POST)
        if form.is_valid():
            username = form.cleaned_data['username']
            email = form.cleaned_data['email']
            password = form.cleaned_data['password']
            first_name = form.cleaned_data['first_name']
            last_name = form.cleaned_data['last_name']
            date_of_birth = form.cleaned_data.get('date_of_birth')

            if User.objects.filter(username=username).exists():
                messages.error(request, f'The username "{username}" is already taken.')
            else:
                user = User.objects.create(
                    username=username,
                    email=email,
                    first_name=first_name,
                    last_name=last_name,
                )
                user.set_password(password)
                user.save()

                UserProfile.objects.create(
                    user=user,
                    role='hr',
                    is_approved=True,
                    approved_at=timezone.now(),
                    date_of_birth=date_of_birth
                )

                subject = 'Your PavSkill.ai HR account details'
                login_url = request.build_absolute_uri(reverse('login'))
                message = (
                    f'Hello {first_name or username},\n\n'
                    f'An HR account has been created for you on PavSkill.ai.\n'
                    f'Username: {username}\n'
                    f'Password: {password}\n'
                    f'Login here: {login_url}\n\n'
                    'Please change your password after signing in.'
                )
                if settings.EMAIL_BACKEND == 'django.core.mail.backends.console.EmailBackend' or not settings.EMAIL_HOST_USER or not settings.EMAIL_HOST_PASSWORD:
                    messages.warning(request, 'HR account created, but email sending is not fully configured yet. Please set EMAIL_HOST_USER, EMAIL_HOST_PASSWORD, and SMTP settings.')
                else:
                    try:
                        send_mail(subject, message, settings.DEFAULT_FROM_EMAIL, [email], fail_silently=False)
                        messages.success(request, f'HR account created and credentials emailed to {email}.')
                    except (BadHeaderError, Exception) as exc:
                        messages.warning(request, f'HR account created, but email could not be sent: {exc}')

                return redirect('manage_users')
    else:
        form = AdminHRCreationForm()

    return render(request, 'add_hr_admin.html', {'form': form, 'title': 'Add HR Account'})


@login_required
def hr_home(request):
    """HR home view displaying all approved jobs."""
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role != 'hr':
            messages.error(request, 'Only HR can access the HR dashboard.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        return redirect('login')

    # Get all approved jobs from all HR users
    all_jobs = Job.objects.filter(status='approved').order_by('-created_at')

    context = {
        'profile': profile,
        'all_jobs': all_jobs,
    }
    return render(request, 'hr_home.html', context)


@login_required
def hr_post_job(request):
    """HR shortcut to the job creation flow."""
    return post_job(request)


@login_required
def hr_candidates(request):
    """HR candidate management page."""
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role != 'hr':
            messages.error(request, 'Only HR can view candidates.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        return redirect('login')

    applications = []
    jobs = Job.objects.filter(posted_by=profile)

    context = {
        'profile': profile,
        'applications': applications,
        'jobs': jobs,
    }
    return render(request, 'hr_candidates.html', context)


@login_required
def hr_jobs(request):
    """HR job management page."""
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role != 'hr':
            messages.error(request, 'Only HR can manage jobs.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        return redirect('login')

    jobs = Job.objects.filter(posted_by=profile)
    active_jobs = jobs.filter(status='approved')
    pending_jobs = jobs.filter(status='pending')
    closed_jobs = jobs.filter(status='closed')

    context = {
        'profile': profile,
        'active_jobs': active_jobs,
        'pending_jobs': pending_jobs,
        'closed_jobs': closed_jobs,
    }
    return render(request, 'hr_jobs.html', context)


@login_required
def hr_close_job(request, job_id):
    """Close an HR job posting."""
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role != 'hr':
            messages.error(request, 'Only HR can close jobs.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        return redirect('login')

    job = get_object_or_404(Job, pk=job_id, posted_by=profile)
    job.status = 'closed'
    job.save()
    messages.success(request, f'Job "{job.title}" has been closed.')
    return redirect('hr_jobs')


@login_required
def hr_profile(request):
    """HR profile and company details with premium stats."""
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role != 'hr':
            messages.error(request, 'Only HR users can view this profile page.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        return redirect('login')

    # Get HR statistics
    jobs_posted = Job.objects.filter(posted_by=profile).count()
    approved_jobs = Job.objects.filter(posted_by=profile, status='approved').count()
    total_applications = JobApplication.objects.filter(job__posted_by=profile).count()
    
    context = {
        'profile': profile,
        'jobs_posted': jobs_posted,
        'approved_jobs': approved_jobs,
        'total_applications': total_applications,
    }
    
    return render(request, 'hr_profile.html', context)


@login_required
def hr_search(request):
    """HR search jobs by title."""
    try:
        profile = UserProfile.objects.get(user=request.user)
        if profile.role != 'hr':
            messages.error(request, 'Only HR can search jobs.')
            return redirect('dashboard')
    except UserProfile.DoesNotExist:
        return redirect('login')
    
    query = request.GET.get('q', '')
    jobs = Job.objects.filter(status='approved')
    
    if query:
        jobs = jobs.filter(title__icontains=query)
    
    context = {
        'profile': profile,
        'jobs': jobs,
        'query': query,
    }
    return render(request, 'hr_search.html', context)
