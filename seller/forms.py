from django import forms
from .models import Pet

class PetForm(forms.ModelForm):
    class Meta:
        model = Pet
        fields = ['name', 'category', 'breed', 'age', 'gender', 'life_stage', 'weight', 'price', 'is_free', 'description', 'image', 'is_available']

        widgets = {
            'name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Pet Name'}),
            'category': forms.Select(attrs={'class': 'form-select'}),  
            'breed': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Breed'}),
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Age in years'}),
            'gender': forms.Select(attrs={'class': 'form-select'}),  
            'life_stage': forms.Select(attrs={'class': 'form-select'}), 
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Weight in KG', 'step': '0.01'}),
            'price': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Price', 'step': '0.01'}),
            'is_free': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
            'description': forms.Textarea(attrs={'class': 'form-control', 'placeholder': 'Description'}),
            'image': forms.FileInput(attrs={'class': 'form-control'}),
            'is_available': forms.CheckboxInput(attrs={'class': 'form-check-input'}),
        }