from django.db import models
from django.contrib.auth.models import User   # ✅ IMPORTANT IMPORT

class UserProfile(models.Model):

    user = models.OneToOneField(User, on_delete=models.CASCADE)

    GENDER_CHOICES = [('M', 'Male'), ('F', 'Female')]
    GOAL_CHOICES = [
        ('weight_loss', 'Weight Loss'),
        ('muscle_gain', 'Muscle Gain'),
        ('general_fitness', 'General Fitness'),
    ]

    name = models.CharField(max_length=100)
    age = models.IntegerField()
    gender = models.CharField(max_length=1, choices=GENDER_CHOICES)
    height = models.FloatField(help_text="Height in cm")
    current_weight = models.FloatField(help_text="Weight in kg")
    target_weight = models.FloatField(help_text="Target weight in kg")
    fitness_goal = models.CharField(max_length=20, choices=GOAL_CHOICES)
    fitness_level = models.CharField(max_length=50, blank=True)
    workout_preference = models.CharField(max_length=100, blank=True)
    training_frequency = models.CharField(max_length=50, blank=True)
    injuries = models.TextField(blank=True, null=True)
    diet_type = models.CharField(
        max_length=10,
        default='veg',
        choices=[('veg', 'Vegetarian'), ('nonveg', 'Non-Vegetarian')]
    )
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.user.username} Profile"
    
class DietPlan(models.Model):

    # ✅ LINKING TO USERPROFILE
    user = models.ForeignKey(
        UserProfile,
        on_delete=models.CASCADE,
        related_name='diet_plans'
    )

    bmi = models.FloatField()
    bmi_category = models.CharField(max_length=30)
    body_fat_percentage = models.FloatField()
    bmr = models.FloatField()
    daily_calories = models.FloatField()
    protein_grams = models.FloatField()
    carbs_grams = models.FloatField()
    fats_grams = models.FloatField()
    breakfast = models.TextField()
    lunch = models.TextField()
    dinner = models.TextField()
    snacks = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"DietPlan for {self.user.user.username} - {self.created_at.strftime('%Y-%m-%d')}"