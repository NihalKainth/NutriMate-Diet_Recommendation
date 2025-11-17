# database.py
from copy import deepcopy
from typing import Dict, Tuple, List
import re
import random

# ----------------------------
# Core meal plans (rich format)
# ----------------------------
MEAL_PLANS: Dict[str, Dict[str, Dict[str, Dict]]] = {
    "weight_loss": {
        "non_vegetarian": {
            "breakfast": {
                "desc": "Omelette with vegetables",
                "kcal": 300,
                "protein_g": 22,
                "carbs_g": 8,
                "fat_g": 18,
                "portion": "1 omelette (2 eggs + veggies)"
            },
            "lunch": {
                "desc": "Grilled chicken salad (olive oil dressing)",
                "kcal": 450,
                "protein_g": 40,
                "carbs_g": 20,
                "fat_g": 22,
                "portion": "1 large bowl"
            },
            "dinner": {
                "desc": "Steamed fish & mixed veggies",
                "kcal": 400,
                "protein_g": 35,
                "carbs_g": 25,
                "fat_g": 12,
                "portion": "1 plate"
            },
            "snacks": {
                "desc": "Greek yogurt",
                "kcal": 100,
                "protein_g": 10,
                "carbs_g": 6,
                "fat_g": 3,
                "portion": "1 small cup"
            }
        },
        "vegetarian": {
            "breakfast": {
                "desc": "Poha with peanuts",
                "kcal": 320,
                "protein_g": 8,
                "carbs_g": 50,
                "fat_g": 8,
                "portion": "1 plate"
            },
            "lunch": {
                "desc": "Chickpea salad",
                "kcal": 420,
                "protein_g": 18,
                "carbs_g": 45,
                "fat_g": 12,
                "portion": "1 bowl"
            },
            "dinner": {
                "desc": "Paneer & vegetable stir-fry",
                "kcal": 430,
                "protein_g": 25,
                "carbs_g": 30,
                "fat_g": 20,
                "portion": "1 plate"
            },
            "snacks": {
                "desc": "Fruit (mixed)",
                "kcal": 80,
                "protein_g": 1,
                "carbs_g": 20,
                "fat_g": 0.5,
                "portion": "1 serving"
            }
        },
        "vegan": {
            "breakfast": {
                "desc": "Banana + oats smoothie (almond milk)",
                "kcal": 330,
                "protein_g": 8,
                "carbs_g": 55,
                "fat_g": 8,
                "portion": "1 large glass"
            },
            "lunch": {
                "desc": "Lentil & quinoa bowl",
                "kcal": 450,
                "protein_g": 22,
                "carbs_g": 60,
                "fat_g": 8,
                "portion": "1 bowl"
            },
            "dinner": {
                "desc": "Tofu & mixed veggies",
                "kcal": 380,
                "protein_g": 25,
                "carbs_g": 30,
                "fat_g": 12,
                "portion": "1 plate"
            },
            "snacks": {
                "desc": "Roasted chickpeas",
                "kcal": 120,
                "protein_g": 6,
                "carbs_g": 14,
                "fat_g": 4,
                "portion": "handful"
            }
        },
        "pescatarian": {
            "breakfast": {
                "desc": "Yogurt with fruits",
                "kcal": 300,
                "protein_g": 12,
                "carbs_g": 45,
                "fat_g": 6,
                "portion": "1 bowl"
            },
            "lunch": {
                "desc": "Tuna salad",
                "kcal": 440,
                "protein_g": 35,
                "carbs_g": 10,
                "fat_g": 26,
                "portion": "1 plate"
            },
            "dinner": {
                "desc": "Grilled shrimp & veggies",
                "kcal": 380,
                "protein_g": 30,
                "carbs_g": 20,
                "fat_g": 14,
                "portion": "1 plate"
            },
            "snacks": {
                "desc": "Nuts (mixed)",
                "kcal": 150,
                "protein_g": 6,
                "carbs_g": 8,
                "fat_g": 12,
                "portion": "small handful"
            }
        }
    },
    "weight_gain": {
        "non_vegetarian": {
            "breakfast": {
                "desc": "Peanut butter toast + eggs",
                "kcal": 600,
                "protein_g": 28,
                "carbs_g": 55,
                "fat_g": 30,
                "portion": "2 slices + 2 eggs"
            },
            "lunch": {
                "desc": "Chicken rice bowl with avocado",
                "kcal": 800,
                "protein_g": 50,
                "carbs_g": 90,
                "fat_g": 28,
                "portion": "1 large bowl"
            },
            "dinner": {
                "desc": "Salmon with sweet potato",
                "kcal": 700,
                "protein_g": 45,
                "carbs_g": 60,
                "fat_g": 28,
                "portion": "1 plate"
            },
            "snacks": {
                "desc": "Protein shake",
                "kcal": 300,
                "protein_g": 30,
                "carbs_g": 20,
                "fat_g": 6,
                "portion": "1 shake"
            }
        }
    },
    "maintain": {
        "non_vegetarian": {
            "breakfast": {
                "desc": "Eggs + whole grain toast",
                "kcal": 400,
                "protein_g": 22,
                "carbs_g": 35,
                "fat_g": 18,
                "portion": "2 eggs + 2 slices"
            },
            "lunch": {
                "desc": "Grilled chicken & brown rice",
                "kcal": 600,
                "protein_g": 45,
                "carbs_g": 60,
                "fat_g": 18,
                "portion": "1 plate"
            },
            "dinner": {
                "desc": "Light fish curry & veggies",
                "kcal": 500,
                "protein_g": 35,
                "carbs_g": 50,
                "fat_g": 12,
                "portion": "1 plate"
            },
            "snacks": {
                "desc": "Fruit & nuts",
                "kcal": 150,
                "protein_g": 4,
                "carbs_g": 18,
                "fat_g": 8,
                "portion": "small bowl"
            }
        }
    }
}

# ----------------------------
# Helper utilities
# ----------------------------

def parse_calories_from_text(text: str) -> int:
    """
    Extract integer kcal from text like '(approx. 450 kcal)' or '450 kcal'.
    Returns 0 if no calorie number found.
    """
    if not isinstance(text, str):
        return 0
    # case-insensitive, allow commas
    m = re.search(r'\(approx\.\s*([0-9,]+)\s*kcal\)', text, flags=re.I)
    if m:
        return int(m.group(1).replace(',', ''))
    m2 = re.search(r'([0-9,]+)\s*kcal', text, flags=re.I)
    if m2:
        return int(m2.group(1).replace(',', ''))
    return 0

def get_meal_plan(goal: str, diet: str) -> Dict:
    """
    Return a deep copy of the meal plan for (goal, diet) or raise KeyError.
    goal: 'weight_loss' | 'weight_gain' | 'maintain'
    diet: 'non_vegetarian' | 'vegetarian' | 'vegan' | 'pescatarian'
    """
    if not isinstance(goal, str) or not isinstance(diet, str):
        raise TypeError("goal and diet must be strings")
    g = goal.strip().lower()
    d = diet.strip().lower()
    if g not in MEAL_PLANS:
        raise KeyError(f"Unknown goal '{goal}'. Available goals: {sorted(list(MEAL_PLANS.keys()))}")
    plans_for_goal = MEAL_PLANS[g]
    if d not in plans_for_goal:
        raise KeyError(f"No plan for diet '{diet}' under goal '{goal}'. Available diets: {sorted(list(plans_for_goal.keys()))}")
    return deepcopy(plans_for_goal[d])

def total_calories(plan: Dict) -> int:
    """Sum kcal across breakfast/lunch/dinner/snacks in a plan dict."""
    if not isinstance(plan, dict):
        raise TypeError("plan must be a dict")
    total = 0
    for k in ("breakfast", "lunch", "dinner", "snacks"):
        entry = plan.get(k)
        if isinstance(entry, dict):
            try:
                total += int(entry.get("kcal", 0))
            except (ValueError, TypeError):
                total += 0
    return total

def scale_meal_plan(plan: Dict, target_calories: int) -> Dict:
    """
    Scale the plan's meals proportionally to reach target_calories total.
    Returns a new plan dict with adjusted 'kcal' and macros (rounded to 1 decimal).
    """
    if not isinstance(plan, dict):
        raise TypeError("plan must be a dict from get_meal_plan()")
    if not isinstance(target_calories, (int, float)):
        raise TypeError("target_calories must be numeric")
    target_calories = int(round(target_calories))
    if target_calories < 0:
        raise ValueError("target_calories must be non-negative")

    current = total_calories(plan)
    if current <= 0:
        return deepcopy(plan)  # nothing to scale

    factor = float(target_calories) / float(current)
    scaled = deepcopy(plan)
    for meal_name, meal in scaled.items():
        if isinstance(meal, dict):
            kcal = meal.get("kcal", 0)
            new_kcal = max(0, int(round(kcal * factor)))
            meal["kcal"] = new_kcal
            # scale macros proportionally (1 decimal)
            for macro in ("protein_g", "carbs_g", "fat_g"):
                if macro in meal and isinstance(meal[macro], (int, float)):
                    meal[macro] = round(meal[macro] * factor, 1)

    # Fix rounding diff by adjusting the largest meal's kcal
    diff = target_calories - total_calories(scaled)
    if diff != 0:
        # find meal with max kcal
        max_meal_name = max(
            ( (m.get("kcal", 0), name) for name, m in scaled.items() if isinstance(m, dict) ),
            key=lambda x: x[0]
        )[1]
        scaled[max_meal_name]["kcal"] = int(max(0, scaled[max_meal_name]["kcal"] + diff))

    return scaled

def add_custom_meal_plan(goal: str, diet: str, plan_dict: Dict) -> Tuple[bool, str]:
    """
    Add or replace a meal plan in memory.
    plan_dict should be like {'breakfast': {...}, 'lunch': {...}, ...}
    Returns (True,msg) on success.
    """
    if not isinstance(goal, str) or not isinstance(diet, str) or not isinstance(plan_dict, dict):
        return False, "Invalid arguments"
    g = goal.strip().lower()
    d = diet.strip().lower()
    if g not in MEAL_PLANS:
        MEAL_PLANS[g] = {}
    MEAL_PLANS[g][d] = deepcopy(plan_dict)
    return True, f"Added/updated plan for goal='{g}', diet='{d}'."

def list_available_plans() -> List[Tuple[str, str]]:
    """Return a sorted list of (goal, diet) pairs available."""
    pairs = []
    for g, dd in MEAL_PLANS.items():
        for d in dd.keys():
            pairs.append((g, d))
    return sorted(pairs)

# ----------------------------
# Snack options
# ----------------------------
SNACK_OPTIONS = [
    {"desc":"Apple (medium)", "kcal":95, "protein_g":0.5, "carbs_g":25, "fat_g":0.3},
    {"desc":"Banana (medium)", "kcal":105, "protein_g":1.3, "carbs_g":27, "fat_g":0.4},
    {"desc":"Handful mixed nuts", "kcal":170, "protein_g":5, "carbs_g":6, "fat_g":15},
    {"desc":"Greek yogurt (100g)", "kcal":100, "protein_g":10, "carbs_g":6, "fat_g":3},
]

def recommend_snacks(count: int = 2, randomize: bool = False) -> List[Dict]:
    """Return `count` snack options. If randomize=True, return a random sample."""
    if not isinstance(count, int) or count <= 0:
        return []
    if randomize:
        c = min(count, len(SNACK_OPTIONS))
        return [deepcopy(x) for x in random.sample(SNACK_OPTIONS, c)]
    else:
        return [deepcopy(x) for x in SNACK_OPTIONS[:min(count, len(SNACK_OPTIONS))]]
