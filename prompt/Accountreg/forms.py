from django import forms
from .models import RegisterModel
from  django.core.exceptions import ValidationError
class RegistrationForm(forms.ModelForm):
    class Meta:
        model = RegisterModel
        fields = ['first_name','last_name','phone_number','email', 'password', 'Confirm_Password']
        widgets = {
            'first_name': forms.TextInput(attrs={
                'class':'form-control',
                'placeholder': 'Enter first_name',
                'requred':True
            }),
            'last_name': forms.TextInput(attrs={
                'class': 'form-control',
                'placeholder': 'Enter last_name',
                'required': True  
           }),
            'phone_number': forms.NumberInput(attrs={
                 'class': 'form-control',
                 'placeholder': 'Enter phone_number',
           }),
            'email': forms.EmailInput(attrs={  
                'class:': 'form-control',
                'placeholder':  'Enter email',
                'required': True

            }),

             'password': forms.PasswordInput(attrs={  
                'class:': 'form-control',
                'placeholder':  'Enter password',
                'required': True
            }),

            'Confirm_Password': forms.PasswordInput(attrs={  
                'class:': 'form-control',
                'placeholder':  'Enter Confirm_Password',
                'required': True      
            
        }),
        }
   
    def clean(self):
        cleaned_data = super().clean()
        first_name = cleaned_data.get('first_name', '').strip()
        last_name = cleaned_data.get('last_name', '').strip()
        email = cleaned_data.get('email', '').strip()
        password = cleaned_data.get('password', '').strip()
        Confirm_Password = cleaned_data.get('confirm_password', '').strip()
        
        if not first_name:
            self.add_error('first_name', 'first_name cannot be empty')

        if not last_name:
            self.add_error('last_name', 'last_name cannot be empty')

        if not email:
            self.add_error('email', 'email cannot be empty')
        
        if password != Confirm_Password:
              self.add_error('email', 'email cannot be empty')
        
class LoginForm(forms.Form):
    user_name = forms.CharField( widget= forms.TextInput(attrs={'class': 'form-control','placeholder': 'user_name'}))
    password =  forms.CharField(widget= forms.PasswordInput(attrs={'class': 'form-control','placeholder': 'password'}))