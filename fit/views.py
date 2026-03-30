from django.shortcuts import render, redirect, HttpResponse,get_object_or_404
from django.contrib.auth.models import User
from django.contrib.auth import login as auth_login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from .models import UserProfile, DietPlan
from .ml_models import get_full_analysis


# =====================================
# SIGNUP
# =====================================
def signup(request):
    if request.method == 'POST':
        uname = request.POST.get('username')
        email = request.POST.get('Email')
        pass1 = request.POST.get('password1')
        pass2 = request.POST.get('password2')

        if pass1 != pass2:
            return HttpResponse("Your passwords do not match!")

        if User.objects.filter(username=uname).exists():
            return HttpResponse("Username already exists!")

        my_user = User.objects.create_user(uname, email, pass1)
        my_user.save()
        return redirect('login')

    return render(request, "signup.html")


# =====================================
# LOGIN
# =====================================
def login(request):
    if request.method == 'POST':
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)

        if user is not None:
            auth_login(request, user)
            return redirect('home')   # 🔥 CHANGE HERE
        else:
            return HttpResponse("Incorrect username or password!")

    return render(request, "login.html")

# =====================================
# LOGOUT
# =====================================
@login_required
def user_logout(request):
    logout(request)
    return redirect('home')


# =====================================
# HOME
# =====================================
def home(request):
#check this when get free
    if request.user.is_authenticated:
        profile = UserProfile.objects.filter(user=request.user).first()
    else:
        profile = None

    return render(request, 'home.html', {'user_profile': profile})

# =====================================
# REGISTER USER PROFILE
# =====================================
@login_required
@login_required
def register(request):

    # If profile already exists → go home
    if UserProfile.objects.filter(user=request.user).exists():
        return redirect('home')

    if request.method == 'POST':
        try:
            UserProfile.objects.create(
                user=request.user,
                name=request.POST.get('name'),
                age=int(request.POST.get('age')),
                gender=request.POST.get('gender'),
                height=float(request.POST.get('height')),
                current_weight=float(request.POST.get('current_weight')),
                target_weight=float(request.POST.get('target_weight')),
                fitness_goal=request.POST.get('fitness_goal'),
                fitness_level=request.POST.get('fitness_level', ''),
                workout_preference=request.POST.get('workout_preference', ''),
                training_frequency=request.POST.get('training_frequency', ''),
                injuries=request.POST.get('injuries', ''),
                diet_type=request.POST.get('diet_type'),
            )

            return redirect('home')  # 🔥 NOT diet_result

        except Exception as e:
            return HttpResponse(f"Error saving profile: {e}")

    return render(request, "register.html")   # 🔥 FIXED
# =====================================
# DIET RESULT VIEW
# =====================================

@login_required
@login_required
def diet_result(request):

    user_profile = UserProfile.objects.filter(user=request.user).first()

    # 🔥 If profile not filled properly
    if not user_profile:
        return redirect('register')

    # Extra safety: required fields check
    if not user_profile.height or not user_profile.current_weight:
        return redirect('register')

    analysis = get_full_analysis(user_profile)

    diet_plan, created = DietPlan.objects.get_or_create(
        user=user_profile,
        defaults={
            'bmi': analysis['bmi'],
            'bmi_category': analysis['bmi_category'],
            'body_fat_percentage': analysis['body_fat_percentage'],
            'bmr': analysis['bmr'],
            'daily_calories': analysis['daily_calories'],
            'protein_grams': analysis['protein_grams'],
            'carbs_grams': analysis['carbs_grams'],
            'fats_grams': analysis['fats_grams'],
            'breakfast': analysis['breakfast'],
            'lunch': analysis['lunch'],
            'dinner': analysis['dinner'],
            'snacks': analysis['snacks'],
        }
    )

    return render(request, "diet_result.html", {
        'user_profile': user_profile,
        'plan': diet_plan,
        'analysis': analysis,
    })

def workout(request):
    return render (request,"workout.html")