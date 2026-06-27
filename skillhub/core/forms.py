from django import forms
from django.contrib.auth.models import User
from django.core.validators import EmailValidator
from core.models import UserProfile, Video, Job, Skill, Certificate, Project, CareerTimeline

# Allowed email domains
ALLOWED_EMAIL_DOMAINS = ['gmail.com', 'rediff.com', 'yahoo.com']

def validate_email_domain(email):
    """Validate that email is from allowed domains"""
    if email:
        domain = email.split('@')[1] if '@' in email else ''
        if domain not in ALLOWED_EMAIL_DOMAINS:
            raise forms.ValidationError(f"Only emails from {', '.join(ALLOWED_EMAIL_DOMAINS)} are allowed.")
    return email


class UserRegistrationForm(forms.ModelForm):
    password = forms.CharField(widget=forms.PasswordInput)
    password_confirm = forms.CharField(widget=forms.PasswordInput)

    class Meta:
        model = User
        fields = ['username', 'email', 'first_name', 'last_name', 'password']

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            # Validate email format
            validator = EmailValidator()
            try:
                validator(email)
            except forms.ValidationError:
                raise forms.ValidationError("Please enter a valid email address.")
            
            # Validate email domain
            validate_email_domain(email)
            
            # Check if email already exists
            if User.objects.filter(email=email).exists():
                raise forms.ValidationError("This email address is already registered. Please use a different email.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username and User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already taken. Please choose a different username.")
        return username

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password != password_confirm:
            raise forms.ValidationError("Passwords do not match!")
        
        return cleaned_data


class StudentRegistrationForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['bio', 'date_of_birth', 'skills']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us about yourself...', 'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'required': True}),
            'skills': forms.CheckboxSelectMultiple(),
        }

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        if dob:
            from datetime import date
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 16 or age > 24:
                raise forms.ValidationError("Student must be between 16 and 24 years old.")
        return dob


class JobHolderRegistrationForm(forms.ModelForm):
    class Meta:
        model = UserProfile
        fields = ['bio', 'date_of_birth', 'company', 'experience_years', 'skills']
        widgets = {
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell us about yourself...', 'class': 'form-control'}),
            'date_of_birth': forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'required': True}),
            'company': forms.TextInput(attrs={'placeholder': 'Company name', 'class': 'form-control'}),
            'experience_years': forms.NumberInput(attrs={'placeholder': 'Years of experience', 'class': 'form-control'}),
            'skills': forms.CheckboxSelectMultiple(),
        }

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        if dob:
            from datetime import date
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 21 or age > 60:
                raise forms.ValidationError("Job holder must be between 21 and 60 years old.")
        return dob


class AdminHRCreationForm(forms.Form):
    username = forms.CharField(max_length=150, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'HR username'}))
    email = forms.EmailField(widget=forms.EmailInput(attrs={'class': 'form-control', 'placeholder': 'HR email address'}))
    password = forms.CharField(widget=forms.PasswordInput(attrs={'class': 'form-control', 'placeholder': 'HR password'}))
    first_name = forms.CharField(max_length=30, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'First name'}))
    last_name = forms.CharField(max_length=150, required=False, widget=forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Last name'}))
    date_of_birth = forms.DateField(required=False, widget=forms.DateInput(attrs={'type': 'date', 'class': 'form-control', 'placeholder': 'Date of birth'}))

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            # Validate email format
            validator = EmailValidator()
            try:
                validator(email)
            except forms.ValidationError:
                raise forms.ValidationError("Please enter a valid email address.")
            
            # Validate email domain
            validate_email_domain(email)
            
            # Check if email already exists
            if User.objects.filter(email=email).exists():
                raise forms.ValidationError("This email address is already registered. Please use a different email.")
        return email

    def clean_username(self):
        username = self.cleaned_data.get('username')
        if username and User.objects.filter(username=username).exists():
            raise forms.ValidationError("This username is already taken. Please choose a different username.")
        return username


class VideoUploadForm(forms.ModelForm):
    class Meta:
        model = Video
        fields = ['title', 'description', 'video_file', 'duration', 'skill']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Video title'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control', 'placeholder': 'Video description'}),
            'video_file': forms.FileInput(attrs={'class': 'form-control', 'accept': 'video/*'}),
            'duration': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Duration in minutes'}),
            'skill': forms.Select(attrs={'class': 'form-control'}),
        }


class JobPostForm(forms.ModelForm):
    class Meta:
        model = Job
        fields = ['title', 'description', 'required_skills', 'company', 'location', 'salary_min', 'salary_max', 'experience_required']
        widgets = {
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job title'}),
            'description': forms.Textarea(attrs={'rows': 4, 'class': 'form-control', 'placeholder': 'Job description'}),
            'required_skills': forms.CheckboxSelectMultiple(),
            'company': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Company name'}),
            'location': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Job location'}),
            'salary_min': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Minimum salary (min: 10,000)', 'min': '10000'}),
            'salary_max': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Maximum salary (must be > 10,000)', 'min': '10001'}),
            'experience_required': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Years of experience', 'min': '0'}),
        }

    def clean_salary_min(self):
        salary_min = self.cleaned_data.get('salary_min')
        if salary_min is not None and salary_min < 10000:
            raise forms.ValidationError("Minimum salary must be at least 10,000.")
        return salary_min

    def clean_salary_max(self):
        salary_max = self.cleaned_data.get('salary_max')
        if salary_max is not None and salary_max <= 10000:
            raise forms.ValidationError("Maximum salary must be greater than 10,000.")
        return salary_max

    def clean_experience_required(self):
        experience = self.cleaned_data.get('experience_required')
        if experience is not None and experience < 0:
            raise forms.ValidationError("Experience cannot be negative.")
        return experience

    def clean(self):
        cleaned_data = super().clean()
        salary_min = cleaned_data.get('salary_min')
        salary_max = cleaned_data.get('salary_max')

        if salary_min is not None and salary_max is not None:
            if salary_min > salary_max:
                raise forms.ValidationError("Minimum salary cannot be greater than maximum salary.")
        
        return cleaned_data


class LoginForm(forms.Form):
    username = forms.CharField(max_length=150)
    password = forms.CharField(widget=forms.PasswordInput)


class ForgotPasswordForm(forms.Form):
    email = forms.EmailField(widget=forms.EmailInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter your registered email address',
        'required': True
    }))

    def clean_email(self):
        email = self.cleaned_data.get('email')
        if email:
            # Validate email format
            validator = EmailValidator()
            try:
                validator(email)
            except forms.ValidationError:
                raise forms.ValidationError("Please enter a valid email address.")
            
            # Validate email domain
            validate_email_domain(email)
            
            # Check if email exists
            if not User.objects.filter(email=email).exists():
                raise forms.ValidationError("This email address is not registered with us.")
        return email


class ResetPasswordForm(forms.Form):
    password = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Enter your new password'
    }))
    password_confirm = forms.CharField(widget=forms.PasswordInput(attrs={
        'class': 'form-control',
        'placeholder': 'Confirm your new password'
    }))

    def clean(self):
        cleaned_data = super().clean()
        password = cleaned_data.get('password')
        password_confirm = cleaned_data.get('password_confirm')

        if password != password_confirm:
            raise forms.ValidationError("Passwords do not match!")
        
        return cleaned_data


class VerifyDOBForm(forms.Form):
    date_of_birth = forms.DateField(
        widget=forms.DateInput(attrs={
            'type': 'date',
            'class': 'form-control',
            'required': True
        }),
        label='Date of Birth (MM/DD/YYYY)',
        help_text='Required for security verification'
    )

    def clean_date_of_birth(self):
        dob = self.cleaned_data.get('date_of_birth')
        if dob:
            from datetime import date
            today = date.today()
            age = today.year - dob.year - ((today.month, today.day) < (dob.month, dob.day))
            if age < 13:
                raise forms.ValidationError("You must be at least 13 years old.")
        return dob


class StudentProfileEditForm(forms.ModelForm):
    """Form to edit student profile"""
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    
    class Meta:
        model = UserProfile
        fields = ['first_name', 'last_name', 'profile_picture', 'bio', 'skills']
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'First name', 'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name', 'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell others about your learning journey...', 'class': 'form-control'}),
            'skills': forms.CheckboxSelectMultiple(),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data.get('first_name', '')
        user.last_name = self.cleaned_data.get('last_name', '')
        if commit:
            user.save()
            profile.save()
            self.save_m2m()
        return profile


class JobHolderProfileEditForm(forms.ModelForm):
    """Form to edit job holder profile"""
    first_name = forms.CharField(max_length=150, required=False)
    last_name = forms.CharField(max_length=150, required=False)
    
    class Meta:
        model = UserProfile
        fields = ['first_name', 'last_name', 'profile_picture', 'job_title', 'company', 'experience_years', 'bio', 'skills', 'github_url', 'linkedin_url', 'leetcode_url']
        widgets = {
            'first_name': forms.TextInput(attrs={'placeholder': 'First name', 'class': 'form-control'}),
            'last_name': forms.TextInput(attrs={'placeholder': 'Last name', 'class': 'form-control'}),
            'profile_picture': forms.FileInput(attrs={'class': 'form-control', 'accept': 'image/*'}),
            'job_title': forms.TextInput(attrs={'placeholder': 'Job title', 'class': 'form-control'}),
            'company': forms.TextInput(attrs={'placeholder': 'Company name', 'class': 'form-control'}),
            'experience_years': forms.NumberInput(attrs={'placeholder': 'Years of experience', 'class': 'form-control', 'min': '0'}),
            'bio': forms.Textarea(attrs={'rows': 4, 'placeholder': 'Tell others about your professional background...', 'class': 'form-control'}),
            'skills': forms.CheckboxSelectMultiple(),
            'github_url': forms.URLInput(attrs={'placeholder': 'GitHub profile URL', 'class': 'form-control', 'required': False}),
            'linkedin_url': forms.URLInput(attrs={'placeholder': 'LinkedIn profile URL', 'class': 'form-control', 'required': False}),
            'leetcode_url': forms.URLInput(attrs={'placeholder': 'LeetCode profile URL', 'class': 'form-control', 'required': False}),
        }
    
    def __init__(self, *args, **kwargs):
        user = kwargs.pop('user', None)
        super().__init__(*args, **kwargs)
        if user:
            self.fields['first_name'].initial = user.first_name
            self.fields['last_name'].initial = user.last_name
    
    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data.get('first_name', '')
        user.last_name = self.cleaned_data.get('last_name', '')
        if commit:
            user.save()
            profile.save()
            self.save_m2m()
        return profile

