"""
Tests for SkillHub application
"""
from django.test import TestCase, Client
from django.contrib.auth.models import User
from core.models import Skill, UserProfile, Video, Job


class UserRegistrationTest(TestCase):
    def setUp(self):
        self.client = Client()
    
    def test_student_registration(self):
        """Test student registration"""
        response = self.client.post('/register/student/', {
            'username': 'testuser',
            'email': 'test@example.com',
            'first_name': 'Test',
            'last_name': 'User',
            'password': 'testpass123',
            'password_confirm': 'testpass123',
            'bio': 'Test bio',
            'skills': []
        })
        self.assertEqual(User.objects.count(), 1)


class SkillModelTest(TestCase):
    def test_create_skill(self):
        """Test creating a skill"""
        skill = Skill.objects.create(name='Python', description='Python programming')
        self.assertEqual(skill.name, 'Python')
        self.assertEqual(str(skill), 'Python')


class VideoModelTest(TestCase):
    def setUp(self):
        self.user = User.objects.create_user('testuser', 'test@example.com', 'pass')
        self.profile = UserProfile.objects.create(user=self.user, role='job_holder')
        self.skill = Skill.objects.create(name='Python')
    
    def test_create_video(self):
        """Test creating a video"""
        video = Video.objects.create(
            title='Python Basics',
            description='Learn Python',
            video_url='https://youtube.com/watch?v=test',
            duration=30,
            skill=self.skill,
            added_by=self.profile
        )
        self.assertEqual(video.title, 'Python Basics')
        self.assertEqual(video.status, 'pending')
