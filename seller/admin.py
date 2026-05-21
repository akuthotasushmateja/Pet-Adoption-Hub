from django.contrib import admin
from .models import Pet, UserWishlist, UserCart, AdoptionRequest


class PetAdmin(admin.ModelAdmin):
    list_display = ('name', 'category', 'breed', 'age', 'price', 'is_available', 'created_at')
    search_fields = ('name', 'category', 'breed', 'seller__email')  
    list_filter = ('category', 'is_available', 'created_at')
    ordering = ('-created_at',)

class UserWishlistAdmin(admin.ModelAdmin):
    list_display = ('user', 'pet')
    search_fields = ('user__email', 'pet__name')

class UserCartAdmin(admin.ModelAdmin):
    list_display = ('user', 'pet', 'added_at')
    search_fields = ('user__email', 'pet__name')


class AdoptionRequestAdmin(admin.ModelAdmin):
    list_display = ('name', 'pet', 'user', 'seller', 'status', 'requested_at', 'is_seen')
    list_filter = ('status', 'is_seen')
    search_fields = ('name', 'pet__name', 'user__email', 'seller__email')
    readonly_fields = ('requested_at', 'submitted_at')

admin.site.register(Pet, PetAdmin)
admin.site.register(UserWishlist, UserWishlistAdmin)
admin.site.register(UserCart, UserCartAdmin)
admin.site.register(AdoptionRequest, AdoptionRequestAdmin)


