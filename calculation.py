# calculation.py
def calculate_bmi(weight_kg: float, height_cm: float) -> float:
    """Return BMI given weight (kg) and height (cm)."""
    try:
        if height_cm <= 0:
            return 0.0
        height_m = height_cm / 100.0
        return weight_kg / (height_m * height_m)
    except Exception:
        return 0.0

def get_bmi_category(bmi: float) -> str:
    if bmi <= 0:
        return "N/A"
    if bmi < 18.5:
        return "Underweight"
    if bmi < 25:
        return "Normal weight"
    if bmi < 30:
        return "Overweight"
    return "Obese"

def calculate_bmr(weight_kg: float, height_cm: float, age: int, gender: str) -> float:
    """
    Mifflin-St Jeor formula (height in cm).
    gender: 'male', 'female' or other.
    """
    try:
        g = (gender or "").lower()
        if g == 'male':
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
        elif g == 'female':
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161
        else:
            bmr = (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 78
        return float(bmr)
    except Exception:
        return 0.0

def get_tdee(bmr: float, activity_level: str) -> float:
    multipliers = {
        'sedentary': 1.2,
        'light': 1.375,
        'moderate': 1.55,
        'active': 1.725,
        'very active': 1.9
    }
    return float(bmr * multipliers.get((activity_level or "").lower(), 1.2))

def get_calorie_target(tdee: float, goal: str) -> float:
    g = (goal or "").lower()
    if g == 'lose':
        return float(tdee - 500)
    if g == 'gain':
        return float(tdee + 500)
    return float(tdee)

def calculate_water_intake(weight_kg: float, activity_level: str):
    """
    Returns (total_ml, total_glasses) where 1 glass = 240 mL.
    """
    try:
        base_ml = weight_kg * 32.5
        multipliers = {
            'sedentary': 1.0,
            'light': 1.1,
            'moderate': 1.2,
            'active': 1.35,
            'very active': 1.5
        }
        m = multipliers.get((activity_level or "").lower(), 1.0)
        total_ml = base_ml * m
        total_glasses = total_ml / 240.0
        return float(total_ml), float(total_glasses)
    except Exception:
        return 0.0, 0.0
