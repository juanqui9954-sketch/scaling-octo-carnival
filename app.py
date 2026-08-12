import streamlit as st
import requests

st.set_page_config(page_title="AI Fitness & Calorie Tracker", page_icon="🏋️‍♂️", layout="centered")

st.title("🏋️‍♂️ AI Nutrition & Body Projection Tracker")
st.write("Log what you eat daily to see your nutrient breakdown and predicted physical transformation.")

# Sidebar for User Metrics
st.sidebar.header("Your Physical Profile")
gender = st.sidebar.selectbox("Gender", ["Male", "Female"])
age = st.sidebar.number_input("Age", min_value=15, max_value=80, value=25)
weight_lb = st.sidebar.number_input("Current Weight (lbs)", min_value=70, max_value=400, value=175)
height_in = st.sidebar.number_input("Height (inches)", min_value=48, max_value=84, value=70)
activity_level = st.sidebar.selectbox("Activity Level", [
    "Sedentary (desk job, minimal exercise)",
    "Lightly Active (light exercise 1-3 days/wk)",
    "Moderately Active (moderate exercise 3-5 days/wk)",
    "Very Active (hard exercise 6-7 days/wk)"
])

# Calculate BMR & TDEE
weight_kg = weight_lb * 0.453592
height_cm = height_in * 2.54

if gender == "Male":
    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age + 5
else:
    bmr = 10 * weight_kg + 6.25 * height_cm - 5 * age - 161

activity_multipliers = {
    "Sedentary (desk job, minimal exercise)": 1.2,
    "Lightly Active (light exercise 1-3 days/wk)": 1.375,
    "Moderately Active (moderate exercise 3-5 days/wk)": 1.55,
    "Very Active (hard exercise 6-7 days/wk)": 1.725
}
tdee = int(bmr * activity_multipliers[activity_level])

st.sidebar.markdown(f"**Maintenance Calories (TDEE):** `{tdee} kcal/day`")

# Food Input Form
st.header("1. Enter What You Ate Today")
food_input = st.text_area(
    "List your meals (e.g. '3 eggs and 2 slices of toast for breakfast, 200g chicken breast and 1 cup rice for lunch')",
    height=100
)

def analyze_nutrition(text):
    """Fetches nutrition estimates using CalorieNinja public API."""
    url = f"https://api.calorieninja.com/v1/nutrition?query={text}"
    try:
        response = requests.get(url, headers={'X-Api-Key': 'FREE_TIER_KEY'}) # Fallback local estimate if no key
        if response.status_code == 200:
            return response.json().get('items', [])
    except Exception:
        pass
    return []

if st.button("Analyze Meals & Predict Outlook"):
    if not food_input.strip():
        st.warning("Please enter your food intake first!")
    else:
        # Query nutrition API
        api_url = f"https://api.calorieninja.com/v1/nutrition?query={food_input}"
        response = requests.get(api_url)
        
        items = []
        if response.status_code == 200:
            items = response.json().get('items', [])
            
        if items:
            total_calories = sum(item['calories'] for item in items)
            total_protein = sum(item['protein_g'] for item in items)
            total_carbs = sum(item['carbohydrates_total_g'] for item in items)
            total_fat = sum(item['fat_total_g'] for item in items)
            
            st.subheader("2. Total Daily Nutrition")
            col1, col2, col3, col4 = st.columns(4)
            col1.metric("Total Calories", f"{int(total_calories)} kcal")
            col2.metric("Protein", f"{int(total_protein)}g")
            col3.metric("Carbs", f"{int(total_carbs)}g")
            col4.metric("Fat", f"{int(total_fat)}g")
            
            # Breakdown table
            st.markdown("### Itemized Breakdown")
            breakdown_data = [{
                "Food Item": item['name'].title(),
                "Serving Size (g)": item['serving_size_g'],
                "Calories": item['calories'],
                "Protein (g)": item['protein_g'],
                "Carbs (g)": item['carbohydrates_total_g'],
                "Fat (g)": item['fat_total_g']
            } for item in items]
            st.dataframe(breakdown_data)
            
            # Caloric Surplus / Deficit & Body Projection
            st.header("3. Physical Appearance & Weight Projection")
            calorie_diff = total_calories - tdee
            
            # Projections over 4 weeks and 12 weeks
            weekly_lbs = (calorie_diff * 7) / 3500
            weight_4wks = weight_lb + (weekly_lbs * 4)
            weight_12wks = weight_lb + (weekly_lbs * 12)
            
            if calorie_diff > 250:
                st.error(f"🔥 **Calorie Surplus:** You are eating **+{int(calorie_diff)} kcal** above your maintenance level.")
                if total_protein >= (weight_lb * 0.7):
                    projection_desc = (
                        "**Expected Look:** With high protein intake, much of this weight gain will support muscle growth if combined with strength training. "
                        "Over time, your physique will look fuller, broader, and more muscular, with modest body fat gain."
                    )
                else:
                    projection_desc = (
                        "**Expected Look:** Because protein intake is relatively low relative to the surplus, most of the excess calories will be stored as body fat. "
                        "Over time, expect increased fullness around the midsection, softer facial features, and higher overall body fat percentage."
                    )
            elif calorie_diff < -250:
                st.success(f"📉 **Calorie Deficit:** You are eating **{int(calorie_diff)} kcal** below your maintenance level.")
                if total_protein >= (weight_lb * 0.8):
                    projection_desc = (
                        "**Expected Look:** You are in an optimal range for lean fat loss. "
                        "Because your protein intake is adequate, your body will preserve lean muscle mass while burning body fat. "
                        "Your physique will appear leaner, more toned, and more defined."
                    )
                else:
                    projection_desc = (
                        "**Expected Look:** You are losing weight, but low protein intake increases the risk of losing muscle alongside fat ('skinny-fat' effect). "
                        "Your overall scale weight will drop, but body composition and muscle definition may remain soft."
                    )
            else:
                st.info(f"⚖️ **Maintenance:** You are eating right at your maintenance level ({int(total_calories)} kcal vs {tdee} kcal target).")
                projection_desc = "**Expected Look:** Your body weight and physique will remain stable with minimal change."

            st.write(projection_desc)
            
            # Projections Summary Box
            st.subheader("Projected Scale Weight")
            p_col1, p_col2 = st.columns(2)
            p_col1.metric("In 4 Weeks", f"{weight_4wks:.1f} lbs", delta=f"{weekly_lbs * 4:+.1f} lbs")
            p_col2.metric("In 12 Weeks", f"{weight_12wks:.1f} lbs", delta=f"{weekly_lbs * 12:+.1f} lbs")

        else:
            st.error("Could not parse nutrition data. Try simpler descriptions like '200g chicken' or '2 eggs and 1 apple'.")
