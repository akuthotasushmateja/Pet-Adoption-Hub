from django.shortcuts import render, redirect  
from django.contrib.auth import authenticate, login, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import CustomUser
from seller.models import Pet
from django.db.models import Q
from django.contrib.auth import get_user_model
import re

CustomUser = get_user_model()

def home(request):
    return render(request, 'home.html')
                  
def about(request):
    return render(request, 'about.html')

def user_login(request):
    if request.method == "POST":
        email = request.POST.get("email")
        password = request.POST.get("password")

        users = CustomUser.objects.filter(email=email)
        
        if users.exists():
            user = users.first()  
            auth_user = authenticate(request, email=user.email, password=password)

            if auth_user:
                login(request, auth_user)
                messages.success(request, "Login successful!")
                return redirect("home")
            else:
                 messages.error(request, "Invalid password. Please try again.")
            return redirect('login')
        else:
            messages.error(request, "No account found with this email. Please sign up.")
            return redirect('login')

    return render(request, 'user/login.html')

def user_signup(request):
    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone_number")
        address = request.POST.get("address")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        agree_terms = request.POST.get('agree_terms')
        role = "User"

        if not all([name, email, phone, password, confirm_password, address]):
            messages.error(request, "All fields are required!")
            return render(request, "signup.html")
        
        if not phone.isdigit() or len(phone) != 10:
            messages.error(request, "Phone number must be exactly 10 digits!")
            return render(request, "user/signup.html")

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return render(request, "user/signup.html")
        
        if not re.match(r'^(?=.*[a-z])(?=.*[A-Z])(?=.*\d)(?=.*[@$!%*#?&])[A-Za-z\d@$!%*#?&]{8,}$', password):
            messages.error(request, "Please provide a strong password!")
            return render(request, "user/signup.html")
        
        if not agree_terms:
            messages.error(request, "You must agree to the Terms & Policies to sign up.")
            return redirect('user/signup.html')
        

        if CustomUser.objects.filter(email=email, role="User").exists():
            messages.error(request, "Email already registered as User!")
            return render(request, "user/signup.html")

        user = CustomUser.objects.create_user(name=name, email=email, phone=phone,  password=password, role="User")
        user.name = name
        user.address = address
        user.save()
        user.backend = 'django.contrib.auth.backends.ModelBackend'
        login(request, user, backend='django.contrib.auth.backends.ModelBackend')
        messages.success(request, "User account created successfully!")
        return redirect("home")

    return render(request, "user/signup.html")

@login_required
def user_profile(request):
    return render(request, 'user/user_profile.html')

def user_logout(request):
    logout(request)
    return redirect('home')

@login_required
def update_profile(request):
    if request.method == 'POST':
        name = request.POST.get('name')
        email = request.POST.get('email')
        phone = request.POST.get('phone')
        address = request.POST.get('address')

        user = request.user
        user.name = name
        user.email = email
        user.phone = phone
        user.address = address
        user.save()

        messages.success(request, 'Your profile has been updated successfully.')
        return redirect('user_profile')

    return redirect('user_profile')


def search_results(request):
    query = request.GET.get('q')
    pet_type = request.GET.get('pet_type')
    breed = request.GET.get('breed')
    gender = request.GET.get('gender')

    pets = Pet.objects.filter(is_available=True)

    if query:
        pets = pets.filter(
            Q(name__icontains=query) |
            Q(category__icontains=query) |
            Q(breed__icontains=query)
        )

    if pet_type:
        pets = pets.filter(category__iexact=pet_type)

    if breed:
        pets = pets.filter(breed__icontains=breed)

    if gender:
        pets = pets.filter(gender__iexact=gender)


    return render(request, 'search_results.html', {
        'pets': pets,
        'query': query,
        'pet_type': pet_type,
        'breed': breed,
        'gender': gender,
    })

def terms_and_policies(request):
    return render(request, 'terms_and_policies.html')

