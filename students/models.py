from django.db import models
from django.contrib.auth.models import User
from accounts.models import UserProfile

class Student(models.Model):
    name=models.CharField(max_length=100)
    email=models.EmailField(unique=True)
    roll_number=models.CharField(
        max_length=20, 
        unique=True,
        help_text="Unique roll number used for student identification and sorting"
    )
    user = models.OneToOneField(User, on_delete=models.CASCADE, null=True, blank=True)

    class Meta:
        ordering = ['roll_number']

    def __str__(self):
        return f"{self.roll_number} - {self.name}"

    def save(self, *args, **kwargs):
        # Auto-create User account when student is created
        if not self.user:
            # Generate username from name: lowercase and remove spaces
            base_username = self.name.lower().replace(' ', '')
            username = base_username
            counter = 1
            while User.objects.filter(username=username).exists():
                username = f"{base_username}{counter}"
                counter += 1
                
            password = f"{username}@123"
            
            user = User.objects.create_user(username=username, password=password, email=self.email)
            UserProfile.objects.create(user=user, role='student')
            self.user = user
        super().save(*args, **kwargs)
