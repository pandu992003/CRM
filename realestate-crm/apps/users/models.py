from django.contrib.auth.models import AbstractUser
from django.db import models


class User(AbstractUser):

    USERNAME_FIELD = "username"
    REQUIRED_FIELDS = []

    class Roles(models.TextChoices):
        ADMIN = "ADMIN", "Admin"
        AGENT = "AGENT", "Agent"

    role = models.CharField(
        max_length=10,
        choices=Roles.choices,
        default=Roles.AGENT
    )
    
    email = models.EmailField(unique=True, max_length=255)

    def __str__(self):
        return f"{self.username} ({self.email}) - {self.role}"
