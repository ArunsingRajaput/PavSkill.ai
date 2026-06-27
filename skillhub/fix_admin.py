import os
import django

os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'skillhub.settings')
django.setup()

from django.contrib.auth.models import User
from core.models import UserProfile

admin_user = User.objects.get(username='admin')
profile, created = UserProfile.objects.get_or_create(
    user=admin_user,
    defaults={'role': 'admin', 'is_approved': True, 'bio': 'Platform Administrator'}
)
if created:
    print("✓ Admin profile created successfully!")
else:
    print("✓ Admin profile already exists")
