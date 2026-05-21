from django.db import models
from django.contrib.auth import get_user_model
from myapp.models import CustomUser


User = get_user_model()


class Pet(models.Model):
    CATEGORY_CHOICES = [
        ('Dog', 'Dog'),
        ('Cat', 'Cat'),
    ]
    GENDER_CHOICES = [
        ('Male', 'Male'),
        ('Female', 'Female'),
        ('Unknown', 'Unknown'),
    ]
    LIFE_STAGE_CHOICES = [
        ('Puppy/Kitten', 'Puppy/Kitten (0-12 months)'),
        ('Young', 'Young (1-3 years)'),
        ('Adult', 'Adult (3-7 years)'),
        ('Senior', 'Senior (7+ years)'),
    ]

    seller = models.ForeignKey(User, on_delete=models.CASCADE, related_name="pets")
    name = models.CharField(max_length=255)
    category = models.CharField(max_length=50, choices=CATEGORY_CHOICES)
    breed = models.CharField(max_length=100, blank=True, null=True)
    age = models.PositiveIntegerField()
    gender = models.CharField(max_length=10, choices=GENDER_CHOICES, default='Unknown')
    price = models.DecimalField(max_digits=10, decimal_places=2, null=True, blank=True)
    weight = models.FloatField(default=0.0)
    life_stage = models.CharField(max_length=20, choices=LIFE_STAGE_CHOICES, default='Puppy/Kitten')
    is_free = models.BooleanField(default=False)
    description = models.TextField()
    image = models.ImageField(upload_to="pet_images/", blank=True, null=True)
    is_available = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.name} - {self.category} ({self.seller.email})"
    
class UserWishlist(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)

class UserCart(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE)
    pet = models.ForeignKey(Pet, on_delete=models.CASCADE)
    added_at = models.DateTimeField(auto_now_add=True,null=True)


class AdoptionRequest(models.Model):
    pet = models.ForeignKey('Pet', on_delete=models.CASCADE)
    user = models.ForeignKey(CustomUser, on_delete=models.CASCADE, null=True, blank=True, related_name="user_adoption_requests") 
    seller = models.ForeignKey(CustomUser, on_delete=models.CASCADE, related_name="seller_adoption_requests", limit_choices_to={'role': 'Seller'}, null=True, blank=True)
    name = models.CharField(max_length=100)
    email = models.EmailField(blank=True, null=True)
    phone = models.CharField(max_length=20)
    age = models.IntegerField()
    address = models.TextField()
    experience = models.TextField(blank=True, null=True)
    reason = models.TextField()
    agreement = models.BooleanField(default=False)
    requested_at = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=20, choices=[('Pending', 'Pending'), ('Approved', 'Approved'), ('Rejected', 'Rejected')], default='Pending')
    is_seen = models.BooleanField(default=True)
    submitted_at = models.DateTimeField(auto_now_add=True, null=True)
    rejection_reason = models.CharField(max_length=255, blank=True, null=True)
    is_read = models.BooleanField(default=False)
    

    def __str__(self):
        return f"{self.name} - {self.pet.name} - {self.status}"