from django.db import models
from django.contrib.auth.models import AbstractUser, BaseUserManager, Group, Permission
import random
import string

class CustomUserManager(BaseUserManager):
    def create_user(self, email, password=None, **extra_fields):
        if not email:
            raise ValueError("Email is required")
        email = self.normalize_email(email)
        extra_fields.setdefault('is_active', True)

        if extra_fields.get("role") == "Seller" and not extra_fields.get("seller_id"):
            extra_fields["seller_id"] = generate_seller_id()

        user = self.model(email=email, **extra_fields)
        if password:
            user.set_password(password)
        user.save(using=self._db)
        return user

    def create_superuser(self, email, password=None, **extra_fields):
        extra_fields.setdefault('is_staff', True)
        extra_fields.setdefault('is_superuser', True)

        if not extra_fields.get('is_staff'):
            raise ValueError("Superuser must have is_staff=True.")
        if not extra_fields.get('is_superuser'):
            raise ValueError("Superuser must have is_superuser=True.")

        return self.create_user(email=email, password=password, **extra_fields)

def generate_seller_id():
    while True:
        seller_id = "SEL" + "".join(random.choices(string.digits, k=5))
        if not CustomUser.objects.filter(seller_id=seller_id).exists():
            return seller_id 

class CustomUser(AbstractUser):
    ROLE_CHOICES = (
        ('User', 'User'),
        ('Seller', 'Seller'),
    )

    email = models.EmailField(unique=False)  
    phone = models.CharField(max_length=15, unique=False, blank=True, null=True)  
    role = models.CharField(max_length=10, choices=ROLE_CHOICES, default='User')
    seller_id = models.CharField(max_length=20, unique=True, blank=True, null=True)
    name = models.CharField(max_length=255, default='Default Name')
    address = models.CharField(max_length=255, blank=True, null=True)
    
    
    is_verified = models.BooleanField(default=False)

    username = None  
    groups = models.ManyToManyField(Group, related_name="customuser_groups", blank=True)
    user_permissions = models.ManyToManyField(Permission, related_name="customuser_permissions", blank=True)

    USERNAME_FIELD = 'email'
    REQUIRED_FIELDS = ['phone']

    objects = CustomUserManager()

    class Meta:
        constraints = [
            models.UniqueConstraint(fields=['email', 'role'], name='unique_email_per_role'),
            models.UniqueConstraint(fields=['phone', 'role'], name='unique_phone_per_role'),
        ]

    def __str__(self):
        return f"{self.email} ({self.role})"

