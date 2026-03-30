import random
import numpy as np
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler

# ============================================
# ML MODEL TRAINING (Auto runs on server start)
# ============================================

# Features: [age, weight, height, bmi]
X = np.array([
    [18, 45, 165, 16.5],
    [22, 50, 170, 17.3],
    [25, 60, 170, 20.7],
    [30, 70, 175, 22.8],
    [35, 85, 170, 29.4],
    [40, 95, 168, 33.7],
    [28, 55, 160, 21.5],
    [32, 78, 172, 26.3],
])

# Labels:
# 0 = weight_loss
# 1 = muscle_gain
# 2 = general_fitness
y = np.array([1, 1, 2, 2, 0, 0, 2, 0])

scaler = StandardScaler()
X_scaled = scaler.fit_transform(X)

model = RandomForestClassifier(n_estimators=100, random_state=42)
model.fit(X_scaled, y)

# ============================================
# BODY CALCULATIONS
# ============================================

def calculate_bmi(weight_kg, height_cm):
    height_m = height_cm / 100
    bmi = weight_kg / (height_m ** 2)
    return round(bmi, 2)


def get_bmi_category(bmi):
    if bmi < 18.5:
        return "Underweight"
    elif bmi < 25:
        return "Normal"
    elif bmi < 30:
        return "Overweight"
    else:
        return "Obese"


def calculate_bmr(weight_kg, height_cm, age, gender):
    if gender == 'M':
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
    else:
        bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161
    return round(bmr, 2)


def calculate_body_fat(bmi, age, gender):
    # gender_value = 1 if gender == 'M' else 0
    body_fat = (1.20 * bmi) + (0.23 * age)  - 5.4
    return round(max(body_fat, 3.0), 2)


def calculate_daily_calories(bmr, predicted_goal):
    if predicted_goal == 'weight_loss':
        return round(bmr - 400)
    elif predicted_goal == 'muscle_gain':
        return round(bmr + 400)
    else:
        return round(bmr + 200)


def calculate_macros(daily_calories, predicted_goal):
    if predicted_goal == 'weight_loss':
        protein_pct, carbs_pct, fats_pct = 0.40, 0.30, 0.30
    elif predicted_goal == 'muscle_gain':
        protein_pct, carbs_pct, fats_pct = 0.35, 0.45, 0.20
    else:
        protein_pct, carbs_pct, fats_pct = 0.30, 0.40, 0.30

    protein_g = round((daily_calories * protein_pct) / 4, 1)
    carbs_g = round((daily_calories * carbs_pct) / 4, 1)
    fats_g = round((daily_calories * fats_pct) / 9, 1)

    return protein_g, carbs_g, fats_g


# ============================================
# ML GOAL PREDICTION
# ============================================

def predict_goal(age, weight, height):
    bmi = calculate_bmi(weight, height)
    user_data = np.array([[age, weight, height, bmi]])
    user_scaled = scaler.transform(user_data)
    prediction = model.predict(user_scaled)[0]

    if prediction == 0:
        return "weight_loss"
    elif prediction == 1:
        return "muscle_gain"
    else:
        return "general_fitness"


# ============================================
# MEAL DATABASE (SHORTENED FOR READABILITY)
# ============================================

MEAL_DATABASE = {
    "veg": {
        "weight_loss": {
            "breakfast": [
                {"name": "Oats", "grams": 50, "calories": 190},
                {"name": "Moong Dal Chilla (2)", "grams": 120, "calories": 220},
                {"name": "Vegetable Upma", "grams": 150, "calories": 250},
            ],
            "lunch": [
                {"name": "Brown Rice", "grams": 150, "calories": 170},
                {"name": "2 Multigrain Roti", "grams": 120, "calories": 220},
                {"name": "Quinoa + Veg", "grams": 180, "calories": 240},
            ],
            "dinner": [
                {"name": "Vegetable Soup", "grams": 250, "calories": 150},
                {"name": "Grilled Paneer", "grams": 100, "calories": 265},
                {"name": "Dal + 1 Roti", "grams": 180, "calories": 230},
            ],
            "snacks": [
                {"name": "Apple", "grams": 150, "calories": 80},
                {"name": "Roasted Chana", "grams": 50, "calories": 160},
                {"name": "Almonds (10)", "grams": 20, "calories": 120},
            ]
        },

        "muscle_gain": {
            "breakfast": [
                {"name": "Paneer Paratha (2)", "grams": 200, "calories": 450},
                {"name": "Oats + Peanut Butter", "grams": 100, "calories": 420},
                
            ],
            "lunch": [
                {"name": "Rice + Rajma", "grams": 250, "calories": 500},
                {"name": "3 Roti + Dal", "grams": 300, "calories": 600},
            ],
            "dinner": [
                {"name": "Paneer Tikka", "grams": 200, "calories": 520},
                {"name": "Soybean Curry", "grams": 200, "calories": 480},
            ],
            "snacks": [
                {"name": "Protein Shake", "grams": 300, "calories": 350},
                {"name": "Mixed Nuts", "grams": 50, "calories": 300},
            ]
        },

        "general_fitness": {
            "breakfast": [
                {"name": "Idli (3)", "grams": 180, "calories": 300},
                {"name": "Poha", "grams": 200, "calories": 320},
            ],
            "lunch": [
                {"name": "2 Roti + Sabzi", "grams": 250, "calories": 450},
                {"name": "Rice + Dal", "grams": 250, "calories": 420},
            ],
            "dinner": [
                {"name": "Khichdi", "grams": 250, "calories": 350},
                {"name": "Vegetable Curry", "grams": 200, "calories": 300},
            ],
            "snacks": [
                {"name": "Fruit Bowl", "grams": 200, "calories": 150},
                {"name": "Sprouts", "grams": 150, "calories": 180},
            ]
        }
    },

    "nonveg": {
        "weight_loss": {
            "breakfast": [
                {"name": "Egg Whites (4)", "grams": 120, "calories": 140},
                {"name": "Oats + 2 Eggs", "grams": 200, "calories": 300},
            ],
            "lunch": [
                {"name": "Grilled Chicken Breast", "grams": 150, "calories": 250},
                {"name": "Fish Curry + Rice", "grams": 250, "calories": 450},
            ],
            "dinner": [
                {"name": "Chicken Soup", "grams": 250, "calories": 180},
                {"name": "Grilled Fish", "grams": 150, "calories": 220},
            ],
            "snacks": [
                {"name": "Boiled Egg", "grams": 60, "calories": 70},
                {"name": "Greek Yogurt", "grams": 150, "calories": 120},
            ]
        },

        "muscle_gain": {
            "breakfast": [
                {"name": "4 Whole Eggs + Toast", "grams": 250, "calories": 600},
                {"name": "Chicken Sandwich", "grams": 250, "calories": 550},
            ],
            "lunch": [
                {"name": "Chicken Biryani", "grams": 350, "calories": 700},
                {"name": "Mutton Curry + 3 Roti", "grams": 400, "calories": 800},
            ],
            "dinner": [
                {"name": "Salmon + Rice", "grams": 300, "calories": 650},
                {"name": "Chicken Steak", "grams": 250, "calories": 600},
            ],
            "snacks": [
                {"name": "Whey Protein Shake", "grams": 300, "calories": 350},
                {"name": "Tuna Sandwich", "grams": 200, "calories": 400},
            ]
        },

        "general_fitness": {
            "breakfast": [
                {"name": "2 Eggs + Toast", "grams": 200, "calories": 350},
                {"name": "Egg Omelette", "grams": 180, "calories": 320},
            ],
            "lunch": [
                {"name": "Chicken Curry + Rice", "grams": 300, "calories": 550},
                {"name": "Fish Fry + Roti", "grams": 250, "calories": 500},
            ],
            "dinner": [
                {"name": "Chicken Tikka", "grams": 200, "calories": 450},
                {"name": "Egg Curry + Rice", "grams": 250, "calories": 500},
            ],
            "snacks": [
                {"name": "Boiled Egg + Nuts", "grams": 100, "calories": 200},
                {"name": "Yogurt + Seeds", "grams": 150, "calories": 180},
            ]
        }
    }
}

# ============================================
# FULL ANALYSIS FUNCTION (USED IN VIEWS)
# ============================================


def get_full_analysis(user_profile):

    # -------------------------
    # Body Calculations
    # -------------------------
    bmi = calculate_bmi(user_profile.current_weight, user_profile.height)
    bmi_category = get_bmi_category(bmi)

    predicted_goal = predict_goal(
        user_profile.age,
        user_profile.current_weight,
        user_profile.height
    )

    bmr = calculate_bmr(
        user_profile.current_weight,
        user_profile.height,
        user_profile.age,
        user_profile.gender
    )

    body_fat = calculate_body_fat(
        bmi,
        user_profile.age,
        user_profile.gender
    )

    daily_calories = calculate_daily_calories(bmr, predicted_goal)
    protein_g, carbs_g, fats_g = calculate_macros(daily_calories, predicted_goal)

    # -------------------------
    # Diet Selection Logic
    # -------------------------

    # Safe diet key
    diet_key = user_profile.diet_type if user_profile.diet_type in MEAL_DATABASE else "veg"

    # Safe goal key
    goal_key = predicted_goal if predicted_goal in MEAL_DATABASE[diet_key] else "maintenance"

    meals = MEAL_DATABASE[diet_key][goal_key]

    # -------------------------
    # Meal Selector Function
    # -------------------------
    def select_meal(meal_type):
        if meal_type not in meals or not meals[meal_type]:
            return "Meal not available"

        meal = random.choice(meals[meal_type])

        return f"{meal['name']} ({meal['grams']}g) - {meal['calories']} kcal"

    breakfast = select_meal("breakfast")
    lunch = select_meal("lunch")
    dinner = select_meal("dinner")
    snacks = select_meal("snacks")

    # -------------------------
    # Final Result Dictionary
    # -------------------------
    return {
        'bmi': round(bmi, 2),
        'bmi_category': bmi_category,
        'body_fat_percentage': round(body_fat, 2),
        'bmr': round(bmr, 2),
        'daily_calories': round(daily_calories, 2),
        'protein_grams': round(protein_g, 2),
        'carbs_grams': round(carbs_g, 2),
        'fats_grams': round(fats_g, 2),
        'breakfast': breakfast,
        'lunch': lunch,
        'dinner': dinner,
        'snacks': snacks,
        'predicted_goal': predicted_goal,
        'diet_type': diet_key,
    }