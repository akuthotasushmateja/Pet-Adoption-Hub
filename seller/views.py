from django.shortcuts import render, get_object_or_404, redirect
from django.contrib.auth.decorators import login_required
from django.contrib.auth import authenticate, login, logout
from django.contrib import messages
from myapp.models import CustomUser, generate_seller_id
from django.contrib.auth import get_backends
from django.contrib.auth.views import PasswordResetCompleteView
from seller.models import Pet, UserWishlist, UserCart, AdoptionRequest
from .forms import PetForm
from django.http import JsonResponse
from django.views.decorators.http import require_POST
import re

class SellerPasswordResetCompleteView(PasswordResetCompleteView):
    def get(self, request, *args, **kwargs):
        return redirect('/seller/login/')
    
def seller_login(request):
    if request.method == "POST":
        email_or_id = request.POST.get('email')
        password = request.POST.get("password")
        
        seller = CustomUser.objects.filter(email=email_or_id).first() or CustomUser.objects.filter(seller_id=email_or_id).first()

        if not seller:
            messages.error(request, "Seller not found!")
            return redirect("seller_login")

        seller = authenticate(request, email=seller.email, password=password)

        if seller is not None and seller.role == "Seller":
            if seller.is_verified:
               login(request, seller)
               messages.success(request, "Seller login successful!")
               return redirect("seller_dashboard")
            else:
                messages.error(request, "Your account is not yet verified by admin.")
                return redirect("seller_login")
        else:
            messages.error(request, "Invalid credentials!")
            return redirect("seller_login")

    return render(request, "seller_login.html")


def seller_signup(request):

    if request.method == "POST":
        name = request.POST.get("name")
        email = request.POST.get("email")
        phone = request.POST.get("phone")
        address = request.POST.get("address")
        password = request.POST.get("password")
        confirm_password = request.POST.get("confirm_password")
        agree_terms = request.POST.get('agree_terms')
        role = "Seller"

        if not all([name, email, phone, password, confirm_password, address]):
            messages.error(request, "All fields are required!")
            return render(request, "seller_signup.html", {"temp_seller_id": generate_seller_id()})

        if password != confirm_password:
            messages.error(request, "Passwords do not match!")
            return render(request, "seller_signup.html", {"temp_seller_id": generate_seller_id()})
        
        if not re.match(r'^\d{10}$', phone):
            messages.error(request, "Phone number must be exactly 10 digits!")
            return render(request, "seller_signup.html", {"temp_seller_id": generate_seller_id()})
        
        password_pattern = r'^(?=.*[A-Z])(?=.*[a-z])(?=.*\d)(?=.*[\W_]).{8,}$'
        if not re.match(password_pattern, password):
            messages.error(request, "Please provide a strong password! ")
            return render(request, "seller_signup.html", {"temp_seller_id": generate_seller_id()})
        
        if not agree_terms:
            messages.error(request, "You must agree to the Terms & Policies to sign up.")
            return redirect('seller_signup')

        if CustomUser.objects.filter(email=email, role="Seller").exists():
            messages.error(request, "Email already registered as Seller!")
            return render(request, "seller_signup.html", {"temp_seller_id": generate_seller_id()})
        
        seller_id = generate_seller_id()
         
        seller = CustomUser.objects.create_user(
        seller_id=seller_id, 
        name=name,
        email=email,
        phone=phone,
        address=address, 
        password=password,
        role="Seller",
        is_verified=False
        )
        seller.save()

        request.session['seller_email'] = seller.email

        messages.success(request, "Account Created! Please wait for admin verification before login.")
        return redirect("seller_waiting_approval")
    
    temp_seller_id = generate_seller_id()
    return render(request, "seller_signup.html", {"temp_seller_id": temp_seller_id})

def seller_logout(request):
    logout(request)
    messages.success(request, "Logged out successfully!")
    return redirect('seller_login')


def seller_waiting_approval(request):
    email = request.session.get('seller_email')

    if not email:
        return redirect('seller_login')  # if no email in session, go to login

    try:
        seller = CustomUser.objects.get(email=email, role='Seller')
    except CustomUser.DoesNotExist:
        return redirect('seller_login')
    
    if request.method == "POST":
        if seller.is_verified:
            messages.success(request, "✅ Your account is verified! Please login now.")
            return redirect('seller_login')
        else:
            messages.info(request, "Still under review. Please wait.")

    return render(request, 'waiting_approval.html', {'email': email})

@login_required
def seller_dashboard(request):
    if request.user.role != "Seller":
        messages.error(request, "You must be logged in as a seller.")
        return redirect('seller_login')
    total_pets = Pet.objects.filter(seller=request.user).count()
    adopt_pet = AdoptionRequest.objects.filter(seller=request.user).order_by('-requested_at')
    
    pending_requests = adopt_pet.filter(status='Pending').count()
    successful_adoptions = adopt_pet.filter(status='Approved').count()

    context = {
        'total_pets': total_pets,
        'adopt_pet': adopt_pet,
        'pending_requests': pending_requests,
        'successful_adoptions': successful_adoptions,
        'feedback': 0,
        
    }
    return render(request, 'seller_dashboard.html', context)

@require_POST
@login_required
def handle_adoption_action(request, request_id):
    if request.user.role != "Seller":
        messages.error(request, "Unauthorized access.")
        return redirect('seller_login')

    adopt_pet = get_object_or_404(AdoptionRequest, id=request_id, seller=request.user)
    action = request.POST.get("action")

    if action == "approve":
        adopt_pet.status = "Approved"
        adopt_pet.rejection_reason = "" 

        adopt_pet.is_seen = False
        adopt_pet.is_read = False
        
        adopt_pet.pet.is_available = False
        adopt_pet.pet.save()
        adopt_pet.save()
        messages.success(request, "Adoption request approved.")
    elif action == "reject":
        reason = request.POST.get("reason", "")
        custom_reason = request.POST.get("custom_reason", "").strip()

        final_reason = custom_reason if custom_reason else reason

        if not final_reason:
                messages.error(request, "Please provide a reason for rejection.")
                return redirect("adoption_requestpage")
        
        adopt_pet.status = "Rejected"
        adopt_pet.rejection_reason = final_reason

        adopt_pet.is_seen = False
        adopt_pet.is_read = False

        adopt_pet.save()
        messages.warning(request, f"Request rejected with reason: {final_reason}")
    else:
        messages.error(request, "Invalid action!")

    return redirect('seller_dashboard')

@login_required
def seller_adoption_requests(request):
    seller = request.user
    pets = Pet.objects.filter(seller=seller)

    adopt_pet_pending = AdoptionRequest.objects.filter(pet__seller=seller, status='Pending')
    adopt_pet_approved = AdoptionRequest.objects.filter(pet__seller=seller, status='Approved')
    adopt_pet_rejected = AdoptionRequest.objects.filter(pet__seller=seller, status='Rejected')
    
    adopter_ids = AdoptionRequest.objects.filter(pet__seller=seller).values_list('user_id', flat=True).distinct()
    
    adoption_histories = {}  
    for adopter_id in adopter_ids:
        history = AdoptionRequest.objects.filter(user_id=adopter_id, status="Approved").select_related('pet')
        adoption_histories[adopter_id] = history

       
    context = {
        'adopt_pet': adopt_pet_pending, 
        'adopt_pet_approved': adopt_pet_approved,
        'adopt_pet_rejected': adopt_pet_rejected,
        'adoption_histories': adoption_histories, 
    }
    return render(request, 'dashboard/adoption_requestspage.html', context)

@login_required
def manage_listings(request):
    seller_pets = Pet.objects.filter(seller=request.user)
    return render(request, 'dashboard/manage_listings.html', {'seller_pets': seller_pets})


@login_required
def add_pet(request):
    if request.method == 'POST':
        if not request.POST.get('confirm_terms'):
            messages.error(request, "You must confirm that the pet is healthy and you are legally allowed to give it for adoption.")
            return redirect('add_pet')

        form = PetForm(request.POST, request.FILES)
        if form.is_valid():
            pet = form.save(commit=False)
            pet.seller = request.user 

            if not pet.price:
                pet.price = 0.00

            pet.save()
            messages.success(request, "Pet added successfully!")
            return redirect('manage_listings')
        else:
            messages.error(request, "Error adding pet. Please check the form.")
    else:
        form = PetForm()
    return render(request, 'dashboard/add_pet.html', {'form': form})


def edit_pet(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    if request.method == 'POST':
        form = PetForm(request.POST, request.FILES, instance=pet)
        if form.is_valid():
            form.save()
            messages.success(request, "Pet details updated successfully!")
            return redirect('manage_listings')
    else:
        form = PetForm(instance=pet)
    return render(request, 'dashboard/edit_pet.html', {'form': form, 'pet': pet})


def delete_pet(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    if request.method == "POST":
        pet.delete()
        messages.success(request, "Pet deleted successfully!")
        return redirect('manage_listings')
    return render(request, 'dashboard/delete_pet.html', {'pet': pet})


@login_required
def seller_profile(request):
    return render(request, "dashboard/seller_profile.html")


@login_required
def update_seller_profile(request):
    if request.method == "POST":
        user = request.user
        user.name = request.POST.get("name")
        user.phone = request.POST.get("phone")
        user.save()
        messages.success(request, "Profile updated successfully!")
        return redirect("seller_profile")
    return redirect("seller_profile")


def view_dogs(request):
    dogs = Pet.objects.filter(category="Dog", is_available=True)
    return render(request, 'pets/dog.html', {'pets': dogs})


def view_cats(request):
    cats = Pet.objects.filter(category="Cat", is_available=True)
    return render(request, 'pets/cats.html', {'pets': cats})

@login_required
def view_userwishlist(request):
    wishlist_items = UserWishlist.objects.filter(user=request.user, pet__isnull=False).select_related('pet')
    UserWishlist.objects.filter(user=request.user, pet__isnull=True).delete()
    return render(request, 'pets/userwishlist.html', {'wishlist_items': wishlist_items})

@login_required
def toggle_wishlist(request, pet_id):
    user = request.user
    try:
        pet = Pet.objects.get(id=pet_id)
    except Pet.DoesNotExist:
        return JsonResponse({'status': 'error', 'message': 'Pet not found'}, status=404)

    wishlist_item, created = UserWishlist.objects.get_or_create(user=user, pet=pet)
    if not created:
        wishlist_item.delete()
        return JsonResponse({'status': 'removed'})
    return JsonResponse({'status': 'added'})


@login_required
def add_to_usercart(request, pet_id):
    try:
        pet = Pet.objects.get(id=pet_id)
        if UserCart.objects.filter(user=request.user, pet=pet).exists():
            return JsonResponse({'message': 'Already in cart ✅'})

        UserCart.objects.create(user=request.user, pet=pet)
        return JsonResponse({'message': 'Added to cart 🛒'})
    except Pet.DoesNotExist:
        return JsonResponse({'message': 'Pet not found '}, status=404)
    except Exception as e:
         return JsonResponse({'message': 'Something went wrong '}, status=500)


@login_required
def view_usercart(request):
    cart_items = UserCart.objects.filter(user=request.user)
    return render(request, 'pets/usercart.html', {'cart_items': cart_items})

@login_required
def remove_from_usercart(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    UserCart.objects.filter(user=request.user, pet=pet).delete()
    messages.success(request, "Removed from cart ✅")
    return redirect('view_usercart')

@login_required
def adopt_pet(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)

    existing_request = AdoptionRequest.objects.filter(user=request.user, pet=pet).exists()
    if existing_request:
        messages.warning(request, "You have already requested to adopt this pet.")
        return redirect('my_adoptions') 
    
    if request.method == "POST":
        name = request.POST.get('name', '').strip()
        email = request.POST.get('email', '').strip()
        phone = request.POST.get('phone', '').strip()
        age = request.POST.get('age', '').strip()
        address = request.POST.get('address', '').strip()
        experience = request.POST.get('experience', '').strip()
        reason = request.POST.get('reason', '').strip()
        agreement = request.POST.get('agreement')

        if not all([name, phone, age, address, reason, agreement]):
            messages.error(request, "All fields are required and agreement must be checked!")
            return redirect('adopt_pet', pet_id=pet_id)

        if not agreement:
            messages.error(request, "You must agree to take proper care of the pet.")
            return redirect('adopt_pet', pet_id=pet_id)
        

        AdoptionRequest.objects.create(
            pet=pet,
            user=request.user,
            seller=pet.seller,
            name=name,
            email=email,
            phone=phone,
            age=age,
            address=address,
            experience=experience,
            reason=reason,
            agreement=True,
            status='Pending'  
        )
        messages.success(request, "Adoption request submitted successfully! Status: Pending Approval.")
        return redirect('adoption_success', pet_id=pet.id)  
    
    return render(request, 'pets/adopt_pet.html', {'pet': pet})

def adoption_success(request, pet_id):
    pet = Pet.objects.get(id=pet_id)
    return render(request, 'pets/adoption_success.html', {'pet_id': pet_id})

def petcare_guide(request, pet_id):
    pet = get_object_or_404(Pet, id=pet_id)
    return render(request, 'pets/petcare_guide.html', {'pet': pet})

    
@login_required
def my_adoptions(request):
    status_filter = request.GET.get('status')

    AdoptionRequest.objects.filter(user=request.user, is_read=False).update(is_read=True)

    adoptions = AdoptionRequest.objects.filter(user=request.user).select_related('pet').order_by('-submitted_at')
    
    if status_filter and status_filter != 'All':
        adoptions = adoptions.filter(status=status_filter)
    
    unseen_adoptions = adoptions.filter(is_seen=False).exclude(status="Pending")
    unseen_adoptions.update(is_seen=True)


    return render(request, 'pets/my_adoptions.html', {
        'adoptions': adoptions,
        'selected_status': status_filter or 'All'
    })

@login_required
def cancel_adoption_request(request, pet_id):
    adoption = AdoptionRequest.objects.filter(user=request.user, pet_id=pet_id).first()
    if adoption:
        adoption.delete()
        messages.success(request, "Your adoption request has been cancelled.")
    else:
        messages.warning(request, "No adoption request found.")
    return redirect('my_adoptions')  

@login_required
def view_adoption_requests(request):
    seller = request.user 
    requests = AdoptionRequest.objects.filter(seller=seller).order_by('-id')

    return render(request, 'seller_dashboard', {'requests': requests})

