from django.db import models
from django.core.validators import EmailValidator, RegexValidator
from django.utils import timezone
from django.contrib.auth.models import User
from accounts.models import UserProfile

class Teacher(models.Model):
    # Personal Information
    teacher_id = models.CharField(max_length=20, unique=True, default='TCH')
    name = models.CharField(max_length=100, help_text="Teacher's full name")
    email = models.EmailField(unique=True, validators=[EmailValidator()], help_text="Unique email address")
    phone = models.CharField(
        max_length=15,
        validators=[RegexValidator(r'^[0-9]{10}$', 'Phone must be 10 digits')],
        help_text="10-digit phone number"
    )
    
    # Professional Information
    subject = models.CharField(max_length=100, help_text="Subject taught by teacher")
    qualification = models.CharField(max_length=100, blank=True, help_text="Educational qualification")
    experience_years = models.IntegerField(default=0, help_text="Years of teaching experience")
    
    # Timestamps
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)
    is_active = models.BooleanField(default=True)
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)
    
    class Meta:
        verbose_name = "Teacher"
        verbose_name_plural = "Teachers"
        ordering = ['name']
        indexes = [
            models.Index(fields=['email']),
            models.Index(fields=['teacher_id']),
        ]

    def __str__(self):
        return f"{self.name} ({self.subject})"
    
    @property
    def display_name(self):
        return f"{self.name} - {self.subject}"

    def save(self, *args, **kwargs):
        if not self.user:
            base_username = self.name.lower().replace(' ', '')
            username = base_username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
                
            password = f"{username}@123"
            
            user = User.objects.create_user(username=username, password=password, email=self.email)
            UserProfile.objects.create(user=user, role='teacher')
            self.user = user
        super().save(*args, **kwargs)
