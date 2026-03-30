import numpy as np
from sklearn.tree import DecisionTreeClassifier


# ============================================
# 1. BODY FAT CALCULATION (US Navy Method)
# ============================================
def calculate_body_fat(gender, height_cm, waist_cm, neck_cm, hip_cm=0):
    """Calculate body fat % using the U.S. Navy Method"""
    import math
    if gender == 'M':
        body_fat = (495 / (
            1.0324 - 0.19077 * math.log10(waist_cm - neck_cm) +
            0.15456 * math.log10(height_cm)
        )) - 450
    else:
        body_fat = (495 / (
            1.29579 - 0.35004 * math.log10(waist_cm + hip_cm - neck_cm) +
            0.22100 * math.log10(height_cm)
        )) - 450
    return round(max(body_fat, 3.0), 1)


# ============================================
# 2. BMR CALCULATION (Mifflin-St Jeor)
# ============================================
def calculate_bmr(gender, weight_kg, height_cm, age):
    """Mifflin-St Jeor Equation - most accurate for BMR"""
    if gender == 'M':
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else:
        bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
    return round(bmr, 1)


# ============================================
# 3. MAINTENANCE CALORIES (TDEE)
# ============================================
def calculate_maintenance_calories(bmr, activity_level):
    """Total Daily Energy Expenditure"""
    multipliers = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very_active': 1.9,
    }
    tdee = bmr * multipliers.get(activity_level, 1.2)
    return round(tdee, 1)


# ============================================
# 4. TARGET CALORIES BASED ON GOAL
# ============================================
def calculate_target_calories(maintenance_calories, goal):
    if goal == 'lose':
        return round(maintenance_calories - 500, 1)  # ~0.5kg/week loss
    elif goal == 'gain':
        return round(maintenance_calories + 400, 1)  # lean bulk
    return maintenance_calories


# ============================================
# 5. MACRO SPLIT USING ML (Decision Tree)
# ============================================
def predict_macro_split(weight_kg, body_fat, goal, activity_level):
    """
    Uses a trained Decision Tree to predict optimal
    protein/carb/fat ratio based on user profile.
    """
    # Training data: [weight, body_fat%, goal_encoded, activity_encoded]
    # Labels: [protein_ratio, carb_ratio, fat_ratio] as class index
    activity_map = {'sedentary': 0, 'light': 1, 'moderate': 2, 'active': 3, 'very_active': 4}
    goal_map = {'lose': 0, 'maintain': 1, 'gain': 2}

    # Training data (feature: weight, body_fat, goal, activity)
    X_train = np.array([
        [60, 15, 0, 0], [70, 20, 0, 1], [80, 25, 0, 2], [90, 30, 0, 3],
        [60, 12, 1, 1], [70, 18, 1, 2], [80, 22, 1, 3], [90, 28, 1, 4],
        [60, 10, 2, 2], [70, 14, 2, 3], [80, 18, 2, 4], [90, 22, 2, 4],
        [55, 25, 0, 0], [65, 30, 0, 1], [75, 35, 0, 2],
        [55, 15, 1, 1], [65, 20, 1, 2], [75, 25, 1, 3],
        [55, 10, 2, 3], [65, 12, 2, 4], [75, 15, 2, 4],
    ])

    # Labels: 0=high_protein, 1=balanced, 2=high_carb, 3=keto_style
    y_train = np.array([
        0, 0, 0, 0,   # losing weight → high protein
        1, 1, 1, 1,   # maintaining → balanced
        2, 2, 2, 2,   # gaining → high carb
        0, 0, 0,       # losing
        1, 1, 1,       # maintaining
        2, 2, 2,       # gaining
    ])

    macro_profiles = {
        0: {'protein': 0.40, 'carbs': 0.30, 'fat': 0.30},  # High Protein
        1: {'protein': 0.30, 'carbs': 0.40, 'fat': 0.30},  # Balanced
        2: {'protein': 0.25, 'carbs': 0.50, 'fat': 0.25},  # High Carb
        3: {'protein': 0.30, 'carbs': 0.20, 'fat': 0.50},  # Keto-style
    }

    clf = DecisionTreeClassifier(random_state=42)
    clf.fit(X_train, y_train)

    X_input = np.array([[weight_kg, body_fat,
                          goal_map.get(goal, 1),
                          activity_map.get(activity_level, 0)]])
    prediction = clf.predict(X_input)[0]
    return macro_profiles.get(prediction, macro_profiles[1])


# ============================================
# 6. CALCULATE MACROS IN GRAMS
# ============================================
def calculate_macros(target_calories, macro_split):
    protein_cal = target_calories * macro_split['protein']
    carb_cal = target_calories * macro_split['carbs']
    fat_cal = target_calories * macro_split['fat']

    return {
        'protein_g': round(protein_cal / 4, 1),   # 4 cal/g
        'carbs_g': round(carb_cal / 4, 1),         # 4 cal/g
        'fats_g': round(fat_cal / 9, 1),           # 9 cal/g
    }


# ============================================
# 7. DIET PLAN GENERATION
# ============================================
VEG_FOODS = {
    'breakfast': [
        {'name': 'Oats with Fruits & Nuts', 'calories': 350, 'protein': 12, 'carbs': 55, 'fat': 10},
        {'name': 'Paneer Paratha + Curd', 'calories': 400, 'protein': 18, 'carbs': 45, 'fat': 15},
        {'name': 'Moong Dal Chilla + Green Chutney', 'calories': 300, 'protein': 15, 'carbs': 40, 'fat': 8},
        {'name': 'Idli + Sambar + Coconut Chutney', 'calories': 320, 'protein': 10, 'carbs': 50, 'fat': 7},
        {'name': 'Besan Chilla + Mint Chutney', 'calories': 280, 'protein': 14, 'carbs': 35, 'fat': 9},
    ],
    'mid_morning': [
        {'name': 'Banana + Almonds (10)', 'calories': 200, 'protein': 6, 'carbs': 30, 'fat': 8},
        {'name': 'Sprouts Chaat', 'calories': 180, 'protein': 10, 'carbs': 25, 'fat': 4},
        {'name': 'Greek Yogurt + Honey', 'calories': 150, 'protein': 12, 'carbs': 18, 'fat': 3},
    ],
    'lunch': [
        {'name': 'Dal + Brown Rice + Sabzi + Salad', 'calories': 500, 'protein': 18, 'carbs': 70, 'fat': 12},
        {'name': 'Rajma + Roti (2) + Raita', 'calories': 520, 'protein': 20, 'carbs': 65, 'fat': 14},
        {'name': 'Chole + Rice + Cucumber Salad', 'calories': 480, 'protein': 16, 'carbs': 68, 'fat': 11},
        {'name': 'Paneer Bhurji + Roti (2) + Salad', 'calories': 550, 'protein': 25, 'carbs': 55, 'fat': 20},
    ],
    'evening_snack': [
        {'name': 'Roasted Makhana + Green Tea', 'calories': 120, 'protein': 4, 'carbs': 18, 'fat': 3},
        {'name': 'Peanut Butter Toast', 'calories': 250, 'protein': 10, 'carbs': 25, 'fat': 14},
        {'name': 'Fruit Smoothie (no sugar)', 'calories': 180, 'protein': 5, 'carbs': 30, 'fat': 4},
    ],
    'dinner': [
        {'name': 'Palak Paneer + Roti (2)', 'calories': 450, 'protein': 22, 'carbs': 45, 'fat': 18},
        {'name': 'Mixed Veg Curry + Quinoa', 'calories': 400, 'protein': 15, 'carbs': 55, 'fat': 12},
        {'name': 'Tofu Stir Fry + Brown Rice', 'calories': 420, 'protein': 20, 'carbs': 50, 'fat': 14},
        {'name': 'Mushroom Curry + Multigrain Roti (2)', 'calories': 380, 'protein': 14, 'carbs': 48, 'fat': 12},
    ],
}

NONVEG_FOODS = {
    'breakfast': [
        {'name': 'Egg Omelette (3 eggs) + Toast', 'calories': 380, 'protein': 22, 'carbs': 30, 'fat': 18},
        {'name': 'Boiled Eggs (3) + Avocado Toast', 'calories': 400, 'protein': 24, 'carbs': 28, 'fat': 22},
        {'name': 'Chicken Sandwich + Juice', 'calories': 420, 'protein': 28, 'carbs': 40, 'fat': 14},
        {'name': 'Egg Bhurji + Paratha', 'calories': 450, 'protein': 20, 'carbs': 45, 'fat': 18},
    ],
    'mid_morning': [
        {'name': 'Protein Shake + Banana', 'calories': 250, 'protein': 25, 'carbs': 30, 'fat': 5},
        {'name': 'Boiled Eggs (2) + Almonds', 'calories': 220, 'protein': 18, 'carbs': 5, 'fat': 15},
        {'name': 'Chicken Tikka (4 pcs)', 'calories': 200, 'protein': 28, 'carbs': 4, 'fat': 8},
    ],
    'lunch': [
        {'name': 'Grilled Chicken + Rice + Salad', 'calories': 550, 'protein': 40, 'carbs': 55, 'fat': 14},
        {'name': 'Fish Curry + Brown Rice + Raita', 'calories': 520, 'protein': 35, 'carbs': 50, 'fat': 16},
        {'name': 'Chicken Biryani + Raita', 'calories': 600, 'protein': 30, 'carbs': 70, 'fat': 18},
        {'name': 'Egg Curry + Roti (2) + Salad', 'calories': 480, 'protein': 22, 'carbs': 50, 'fat': 16},
    ],
    'evening_snack': [
        {'name': 'Chicken Salad Wrap', 'calories': 280, 'protein': 22, 'carbs': 25, 'fat': 10},
        {'name': 'Tuna Sandwich', 'calories': 300, 'protein': 25, 'carbs': 28, 'fat': 12},
        {'name': 'Protein Bar + Green Tea', 'calories': 200, 'protein': 20, 'carbs': 22, 'fat': 6},
    ],
    'dinner': [
        {'name': 'Grilled Fish + Steamed Veggies', 'calories': 400, 'protein': 35, 'carbs': 20, 'fat': 18},
        {'name': 'Tandoori Chicken + Salad + Roti', 'calories': 450, 'protein': 38, 'carbs': 35, 'fat': 16},
        {'name': 'Egg White Omelette + Soup', 'calories': 300, 'protein': 25, 'carbs': 15, 'fat': 12},
        {'name': 'Chicken Soup + Multigrain Bread', 'calories': 350, 'protein': 28, 'carbs': 30, 'fat': 10},
    ],
}


def generate_meal_plan(diet_type, target_calories, macros):
    """Generate a 7-day meal plan based on diet type and calorie target"""
    import random
    foods = VEG_FOODS if diet_type == 'veg' else NONVEG_FOODS
    meals = ['breakfast', 'mid_morning', 'lunch', 'evening_snack', 'dinner']
    week_plan = {}

    days = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday']

    for day in days:
        day_plan = {}
        day_calories = 0
        for meal in meals:
            options = foods[meal]
            chosen = random.choice(options)
            day_plan[meal] = chosen
            day_calories += chosen['calories']

        day_plan['total_calories'] = day_calories
        week_plan[day] = day_plan

    return week_plan


# ============================================
# 8. MAIN FUNCTION - GENERATE COMPLETE PLAN
# ============================================
def generate_complete_diet_plan(user_data):
    """
    Main function that orchestrates everything.
    
    user_data = {
        'gender': 'M' or 'F',
        'age': int,
        'height_cm': float,
        'weight_kg': float,
        'waist_cm': float,
        'neck_cm': float,
        'hip_cm': float (for females),
        'activity_level': str,
        'diet_type': 'veg' or 'nonveg',
        'goal': 'lose', 'maintain', or 'gain'
    }
    """
    # Step 1: Body Fat
    body_fat = calculate_body_fat(
        user_data['gender'], user_data['height_cm'],
        user_data['waist_cm'], user_data['neck_cm'],
        user_data.get('hip_cm', 0)
    )

    # Step 2: BMR
    bmr = calculate_bmr(
        user_data['gender'], user_data['weight_kg'],
        user_data['height_cm'], user_data['age']
    )

    # Step 3: Maintenance Calories
    maintenance = calculate_maintenance_calories(bmr, user_data['activity_level'])

    # Step 4: Target Calories
    target = calculate_target_calories(maintenance, user_data['goal'])

    # Step 5: ML-predicted Macro Split
    macro_split = predict_macro_split(
        user_data['weight_kg'], body_fat,
        user_data['goal'], user_data['activity_level']
    )

    # Step 6: Calculate Macro Grams
    macros = calculate_macros(target, macro_split)

    # Step 7: Generate Meal Plan
    meal_plan = generate_meal_plan(user_data['diet_type'], target, macros)

    return {
        'body_fat_percentage': body_fat,
        'bmr': bmr,
        'maintenance_calories': maintenance,
        'target_calories': target,
        'macro_split': macro_split,
        'macros': macros,
        'meal_plan': meal_plan,
    }
