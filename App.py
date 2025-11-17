# streamlit_app.py
import streamlit as st
from calculation import (
    calculate_bmi, get_bmi_category,
    calculate_bmr, get_tdee, get_calorie_target,
    calculate_water_intake
)
from database import MEAL_PLANS, parse_calories_from_text, scale_meal_plan
from visualization import plot_calorie_bar, plot_meal_pie


# -------------------------
# In-memory user store helpers
# -------------------------
def init_user_store():
    """Ensure session has a users dict (in-memory only)."""
    if "users" not in st.session_state:
        st.session_state["users"] = {
            "admin": {"password": "1234", "email": None},
            "nihal": {"password": "abcd", "email": None}
        }


def normalize(u):
    return u.strip().lower() if isinstance(u, str) else ""


def add_user_in_memory(username: str, email: str, password: str):
    init_user_store()
    if not username or not password or not email:
        return False, "Username, email, and password cannot be empty."

    uname_norm = normalize(username)

    # Check if username already exists
    for existing in st.session_state["users"].keys():
        if normalize(existing) == uname_norm:
            return False, "That username already exists (in this session)."

    # Save user in memory
    st.session_state["users"][username] = {
        "password": password,
        "email": email
    }
    return True, "User added successfully."


def verify_login(username: str, password: str) -> bool:
    init_user_store()
    if not username:
        return False
    uname_norm = normalize(username)

    # map normalized → (actual username, data)
    norm_map = {normalize(k): (k, v) for k, v in st.session_state["users"].items()}
    entry = norm_map.get(uname_norm)

    if not entry:
        return False

    _, user_data = entry
    return user_data["password"] == password


# -------------------------
# APP START
# -------------------------
st.set_page_config(page_title="NutriMate", layout="centered")
init_user_store()

if "logged_in_user" not in st.session_state:
    st.session_state["logged_in_user"] = None

st.title("🔐 NutriMate — Login (Email Enabled for New Users)")
st.info("Demo users: admin / nihal (NO email). New users will store email.")

# Tabs
tab_login, tab_create = st.tabs(["Login", "Create user"])

# -------------------------
# LOGIN TAB
# -------------------------
with tab_login:
    with st.form("login_form"):
        login_username = st.text_input("Username")
        login_password = st.text_input("Password", type="password")
        login_sub = st.form_submit_button("Login")

    if login_sub:
        if verify_login(login_username, login_password):
            norm_map = {normalize(k): k for k in st.session_state["users"].keys()}
            actual_username = norm_map[normalize(login_username)]
            st.session_state["logged_in_user"] = actual_username
            st.success(f"Welcome — logged in as: {actual_username}")
            st.rerun()
        else:
            st.error("Incorrect username or password.")

# -------------------------
# CREATE USER TAB (with email)
# -------------------------
with tab_create:
    st.write("Create a new user (email required).")
    with st.form("create_form"):
        new_username = st.text_input("Choose username")
        new_email = st.text_input("Email")
        new_password = st.text_input("Choose password", type="password")
        new_password2 = st.text_input("Confirm password", type="password")
        create_sub = st.form_submit_button("Create user")

    if create_sub:
        if new_password != new_password2:
            st.warning("Passwords do not match.")
        elif not new_email:
            st.error("Email is required.")
        else:
            ok, msg = add_user_in_memory(new_username, new_email, new_password)
            if ok:
                st.success(msg + " You can log in now.")
            else:
                st.error(msg)

# -------------------------
# DASHBOARD
# -------------------------
if st.session_state["logged_in_user"]:
    st.markdown("---")

    # Fetch email for sidebar
    user_obj = st.session_state["users"].get(st.session_state["logged_in_user"], {})
    email_display = user_obj.get("email", None)

    if email_display:
        st.sidebar.success(f"Logged in as: {st.session_state['logged_in_user']} ({email_display})")
    else:
        st.sidebar.success(f"Logged in as: {st.session_state['logged_in_user']}")

    if st.sidebar.button("Logout"):
        st.session_state["logged_in_user"] = None
        st.rerun()

    st.title("NutriMate Diet Recommender")
    st.sidebar.header("Your Details")

    # Inputs
    age = st.sidebar.number_input("Age:", min_value=1, max_value=120, value=25)
    weight = st.sidebar.number_input("Weight (kg):", min_value=10.0, value=70.0)
    height_cm = st.sidebar.number_input("Height (cm):", min_value=50.0, value=170.0)
    gender = st.sidebar.selectbox("Gender:", ["male", "female", "other"])
    activity = st.sidebar.selectbox("Activity Level:", ["sedentary", "light", "moderate", "active", "very active"])
    goal = st.sidebar.selectbox("Your Goal:", ["lose", "maintain", "gain"])
    diet = st.sidebar.selectbox("Diet Preference:", ["non_vegetarian", "vegetarian", "vegan", "pescatarian"])

    if st.sidebar.button("Generate My Plan"):
        try:
            # Calculations
            bmr = calculate_bmr(weight, height_cm, age, gender)
            tdee = get_tdee(bmr, activity)
            calorie_target = get_calorie_target(tdee, goal)
            bmi = calculate_bmi(weight, height_cm)
            bmi_category = get_bmi_category(bmi)
            water_ml, water_glasses = calculate_water_intake(weight, activity)

            # Results
            st.header(f"✨ {st.session_state['logged_in_user']}'s Personalized Plan ✨")

            st.subheader("Your Stats:")
            st.write(f"- *BMI:* {bmi:.1f} ({bmi_category})")
            st.write(f"- *BMR:* {bmr:.0f} kcal")
            st.write(f"- *TDEE:* {tdee:.0f} kcal")
            st.success(f"- *Daily Target:* {calorie_target:.0f} kcal")
            st.info(f"*Hydration:* {water_ml:.0f} mL (~{water_glasses:.1f} glasses)")

            # Bar chart
            labels = ['BMR (Resting)', 'TDEE (Maintenance)', f'Target ({goal.capitalize()})']
            values = [bmr, tdee, calorie_target]
            colors = ['#1f77b4', '#ff7f0e', '#2ca02c']
            fig_bar = plot_calorie_bar(labels, values, colors=colors)
            st.pyplot(fig_bar)

            # -------------------------
            # MEAL PLAN (AUTO-SCALED)
            # -------------------------
            goal_key = 'maintain' if goal == 'maintain' else ('weight_loss' if goal == 'lose' else 'weight_gain')
            meal_plan_original = MEAL_PLANS.get(goal_key, {}).get(diet)

            if meal_plan_original:
                meal_plan = scale_meal_plan(meal_plan_original, calorie_target)

                st.markdown("---")
                st.header("🍽 Scaled Meal Plan (Matches Your Target!)")


                def fmt_meal(m):
                    return f"{m['desc']} - {m['kcal']} kcal [P: {m['protein_g']}g, C: {m['carbs_g']}g, F: {m['fat_g']}g] ({m['portion']})"


                st.write(f"*Breakfast:* {fmt_meal(meal_plan['breakfast'])}")
                st.write(f"*Lunch:* {fmt_meal(meal_plan['lunch'])}")
                st.write(f"*Dinner:* {fmt_meal(meal_plan['dinner'])}")
                st.write(f"*Snacks:* {fmt_meal(meal_plan['snacks'])}")

                sizes = [
                    meal_plan["breakfast"]["kcal"],
                    meal_plan["lunch"]["kcal"],
                    meal_plan["dinner"]["kcal"],
                    meal_plan["snacks"]["kcal"]
                ]
                labels_p = ["Breakfast", "Lunch", "Dinner", "Snacks"]

                fig_pie = plot_meal_pie(labels_p, sizes, title=f"Total: {sum(sizes)} kcal")
                st.pyplot(fig_pie)
            else:
                st.warning("No meal plan for this combination.")

        except Exception as e:
            st.error(f"Error: {e}")

else:
    st.info("Please log in or create a user.")

# Debug
if st.checkbox("Show in-memory users (debug)", value=False):
    init_user_store()
    st.write(st.session_state["users"])
