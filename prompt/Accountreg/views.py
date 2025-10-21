from django.shortcuts import render
from django.shortcuts import render, redirect
from django.contrib import messages
from django.contrib.auth import login
from django.db.models import Q
from .models import RegisterModel
from .forms import RegistrationForm, LoginForm


def accountregistration_view(request): #create user account endpoint
    """List View: Show all songs with search functionality"""
    if request.method == "POST":
        form = RegistrationForm(request.POST)
        if form.is_valid():
            user = form.save(commit=False)
            user.set_password(form.cleaned_data['password'])
            user.save()
            return redirect('sigin-page')
        else:
          print("something gi wrong")
        

    else:
        form = RegistrationForm()

    return render(request, 'register.html', {'form': form})

def Login_view(request):
    if request.method =='POST':
        form = LoginForm(request.POST)
        if form.is_valid():
         email = form.cleaned_data('email')
         return redirect(request,'homepage')
    else:
        form = LoginForm()
    return render(request, 'login.html', {'form': form})

def homepage(request):

    return render(request, 'homepage.html')
    


    
   