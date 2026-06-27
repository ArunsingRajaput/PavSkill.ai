from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from core.models import Skill, UserProfile, Video, Job
from datetime import timedelta
from django.utils import timezone


class Command(BaseCommand):
    help = 'Populate database with sample data'

    def handle(self, *args, **options):
        # Create skills
        self.stdout.write('Creating skills...')
        skills_data = [
            ('Python', 'Learn Python programming'),
            ('JavaScript', 'Master JavaScript'),
            ('Django', 'Build web apps with Django'),
            ('React', 'Frontend development with React'),
            ('Data Science', 'Learn data science and analytics'),
            ('Machine Learning', 'Understanding ML algorithms'),
            ('HTML/CSS', 'Web design fundamentals'),
            ('PHP', 'Server-side programming'),
            ('Java', 'Enterprise Java programming'),
            ('C++', 'System programming with C++'),
        ]
        
        skills = {}
        for skill_name, description in skills_data:
            skill, created = Skill.objects.get_or_create(
                name=skill_name,
                defaults={'description': description}
            )
            skills[skill_name] = skill
            if created:
                self.stdout.write(f'✓ Created skill: {skill_name}')
        
        # Create sample admin if not exists
        self.stdout.write('Creating admin user...')
        admin_user, created = User.objects.get_or_create(
            username='admin',
            defaults={
                'email': 'admin@skillhub.com',
                'is_staff': True,
                'is_superuser': True
            }
        )
        if created:
            admin_user.set_password('admin123')
            admin_user.save()
            self.stdout.write('✓ Admin user created (username: admin, password: admin123)')
        
        # Create UserProfile for admin if not exists
        admin_profile, created = UserProfile.objects.get_or_create(
            user=admin_user,
            defaults={
                'role': 'admin',
                'is_approved': True,
                'bio': 'Platform Administrator'
            }
        )
        if created:
            self.stdout.write('✓ Admin profile created')
        
        # Create sample job holder user
        self.stdout.write('Creating sample job holder...')
        user1, created = User.objects.get_or_create(
            username='recruiter1',
            defaults={
                'email': 'recruiter@example.com',
                'first_name': 'Jane',
                'last_name': 'Recruiter'
            }
        )
        if created:
            user1.set_password('recruiter123')
            user1.save()
        
        profile1, created = UserProfile.objects.get_or_create(
            user=user1,
            defaults={
                'role': 'job_holder',
                'is_approved': True,
                'company': 'Tech Corp',
                'experience_years': 5,
                'bio': 'Recruiting talented developers'
            }
        )
        if created or not profile1.skills.exists():
            profile1.skills.set([skills['Django'], skills['React'], skills['Python']])
            self.stdout.write('✓ Sample job holder created')
        
        # Create sample student user
        self.stdout.write('Creating sample student...')
        user2, created = User.objects.get_or_create(
            username='student1',
            defaults={
                'email': 'student@example.com',
                'first_name': 'John',
                'last_name': 'Student'
            }
        )
        if created:
            user2.set_password('student123')
            user2.save()
        
        profile2, created = UserProfile.objects.get_or_create(
            user=user2,
            defaults={
                'role': 'student',
                'is_approved': True,
                'bio': 'Passionate about learning programming'
            }
        )
        if created or not profile2.skills.exists():
            profile2.skills.set([skills['Python'], skills['JavaScript'], skills['Django']])
            self.stdout.write('✓ Sample student created')
        
        # Create sample videos
        self.stdout.write('Creating sample videos...')
        videos_data = [
            ('Python Basics for Beginners', 'Learn the fundamentals of Python programming', 
             'https://www.youtube.com/embed/rfscVS0vtik', 45, skills['Python']),
            ('Advanced JavaScript Concepts', 'Deep dive into JavaScript promises, async/await and more',
             'https://www.youtube.com/embed/PoojliqmjJo', 60, skills['JavaScript']),
            ('Django REST Framework Tutorial', 'Build powerful APIs with Django REST Framework',
             'https://www.youtube.com/embed/PwAHavSoTYQ', 90, skills['Django']),
            ('React Hooks Deep Dive', 'Master React hooks - useState, useEffect, useContext and more',
             'https://www.youtube.com/embed/jd8R0BqJRB0', 75, skills['React']),
            ('Data Science with Python', 'Learn data manipulation with pandas and NumPy',
             'https://www.youtube.com/embed/LHBE6newkEE', 120, skills['Data Science']),
        ]
        
        for title, description, url, duration, skill in videos_data:
            video, created = Video.objects.get_or_create(
                title=title,
                defaults={
                    'description': description,
                    'duration': duration,
                    'skill': skill,
                    'added_by': profile1,
                    'status': 'approved',
                    'approved_at': timezone.now(),
                }
            )
            if created:
                self.stdout.write(f'✓ Created video: {title}')
        
        # Create sample jobs
        self.stdout.write('Creating sample jobs...')
        jobs_data = [
            ('Senior Python Developer', 
             'We are looking for an experienced Python developer to join our team',
             'New York, NY', 80000, 120000, 3,
             [skills['Python'], skills['Django']]),
            ('React Frontend Developer',
             'Build amazing user interfaces with React',
             'San Francisco, CA', 90000, 130000, 2,
             [skills['React'], skills['JavaScript']]),
            ('Full Stack Developer',
             'Work on both frontend and backend - Python, Django, React',
             'Remote', 95000, 140000, 3,
             [skills['Python'], skills['Django'], skills['React']]),
            ('Data Science Engineer',
             'Apply machine learning to real-world problems',
             'Boston, MA', 100000, 150000, 4,
             [skills['Data Science'], skills['Python'], skills['Machine Learning']]),
        ]
        
        for title, description, location, salary_min, salary_max, exp, job_skills in jobs_data:
            job, created = Job.objects.get_or_create(
                title=title,
                company=profile1.company,
                defaults={
                    'description': description,
                    'location': location,
                    'salary_min': salary_min,
                    'salary_max': salary_max,
                    'experience_required': exp,
                    'posted_by': profile1,
                    'status': 'approved',
                    'approved_at': timezone.now(),
                }
            )
            if created:
                job.required_skills.set(job_skills)
                self.stdout.write(f'✓ Created job: {title}')
        
        self.stdout.write(self.style.SUCCESS('\n✅ Sample data created successfully!'))
        self.stdout.write('\nAccounts created:')
        self.stdout.write('Admin - username: admin, password: admin123')
        self.stdout.write('Job Holder - username: recruiter1, password: recruiter123')
        self.stdout.write('Student - username: student1, password: student123')
