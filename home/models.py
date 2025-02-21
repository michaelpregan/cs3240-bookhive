from django.db import models
from django.contrib.auth.models import User

# Create your models here.
class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE)
    first_name = models.CharField(max_length=255, blank=True, null=True)
    last_name = models.CharField(max_length=255, blank=True, null=True)    
    age = models.PositiveIntegerField(blank=True, null=True)
    location = models.CharField(max_length=255, blank=True, null=True)
    university = models.CharField(max_length=255, blank=True, null=True)

    class UserType(models.TextChoices):
        LIBRARIAN = "librarian"
        PATRON = "patron"
    user_type = models.CharField(max_length=10, choices=UserType.choices, default=UserType.PATRON)

    def __str__(self):
        return self.user.username