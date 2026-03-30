from django.contrib import admin
from django.urls import path
from fit import views
from . import views

from django.contrib import admin
from django.urls import path, include



urlpatterns = [
    path("",views.home,name='home'),
    path("signup/",views.signup,name='signup'),
    path("login/",views.login,name='login'),
    path('logout/', views.user_logout, name='user_logout'),
    path("register/",views.register,name="register"),
    path('diet/', views.diet_result, name='diet_result'),
    path('workout/',views.workout,name="workout")
    
]


