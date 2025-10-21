from django.urls import path
from . import views

urlpatterns = [
    path('', views.accountregistration_view, name='acountregistration'),
    path('login/', views.Login_view, name='login'),
]