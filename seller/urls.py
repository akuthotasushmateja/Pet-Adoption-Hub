from django.urls import path
from django.contrib.auth import views as auth_views
from . import views
from .views import SellerPasswordResetCompleteView

urlpatterns = [
    path('login/', views.seller_login, name='seller_login'),
    path('signup/', views.seller_signup, name='seller_signup'),
    path('dashboard/', views.seller_dashboard, name='seller_dashboard'),
    path('logout/', views.seller_logout, name='seller_logout'),
    path('waiting-approval/', views.seller_waiting_approval, name='seller_waiting_approval'),

    path('adopt_pet/<int:pet_id>/', views.adopt_pet, name='adopt_pet'),
    path('petcare_guide/<int:pet_id>/', views.petcare_guide, name='petcare_guide'),
    path('adoption_success/<int:pet_id>/', views.adoption_success, name='adoption_success'),
    path('my-adoptions/',views.my_adoptions, name='my_adoptions'),
    path('cancel-adoption/<int:pet_id>/', views.cancel_adoption_request, name='cancel_adoption'),
    
    path('adoption_requestpage/',views.seller_adoption_requests, name='adoption_requestpage'),
    path('adoption-request/<int:request_id>/action/', views.handle_adoption_action, name='handle_adoption_action'),
    path('manage-listings', views.manage_listings, name='manage_listings'),
    path('add_pet/', views.add_pet, name='add_pet'),
    path('edit_pet/<int:pet_id>/', views.edit_pet, name='edit_pet'),  
    path('delete_pet/<int:pet_id>/', views.delete_pet, name='delete_pet'),

    path('usercart/add/<int:pet_id>/', views.add_to_usercart, name='add_to_usercart'),
    path('usercart/', views.view_usercart, name='view_usercart'),
    path('usercart/remove/<int:pet_id>/', views.remove_from_usercart, name='remove_from_usercart'),

    
    path('userwishlist/toggle/<int:pet_id>/', views.toggle_wishlist, name='toggle_wishlist'),
   
 
    path('userwishlist/', views.view_userwishlist, name='view_userwishlist'),


    path("profile/", views.seller_profile, name="seller_profile"),
    path("update-profile/", views.update_seller_profile, name="update_seller_profile"),
    
    path('dog/', views.view_dogs, name='dogs'),
    path('cat/', views.view_cats, name='cats'),

    path('password-reset/', auth_views.PasswordResetView.as_view(template_name='seller_password_reset.html'), name='seller_password_reset'),
    path('password-reset/done/', auth_views.PasswordResetDoneView.as_view(template_name='seller_password_reset_done.html'), name='seller_password_reset_done'),
    path('password-reset-confirm/<uidb64>/<token>/', auth_views.PasswordResetConfirmView.as_view(template_name='seller_password_reset_confirm.html'), name='seller_password_reset_confirm'),
    path('password-reset-complete/', SellerPasswordResetCompleteView.as_view(), name='seller_password_reset_complete'),
]
