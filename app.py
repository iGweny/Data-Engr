import streamlit as st
import pandas as pd
from sqlalchemy import create_engine, text

# Database connection
DB_URI = 'postgresql://postgres:admin123@127.0.0.1:5432/filipino_food_db'
engine = create_engine(DB_URI)

st.set_page_config(page_title="Ano Ulam? - Filipino Food Recommender", layout="centered")

st.title("🍲 *Ma Anong Ulam?* (What's Cooking?)")
st.write("Find the perfect Filipino meal based on what you have in your fridge!")

# --- Sidebar Filters ---
st.sidebar.header("Filter your meal")
max_time = st.sidebar.slider("Max Prep/Cook Time (minutes)", 10, 180, 60)
dietary_pref = st.sidebar.selectbox("Dietary Preference", ["Any", "Pork", "Chicken", "Beef", "Seafood", "Soup"])

# --- Main Input ---
user_ingredients = st.text_input("What ingredients do you have? (e.g., pork, soy sauce, garlic)")

if st.button("Recommend Recipes"):
    if not user_ingredients:
        st.warning("Please enter some ingredients!")
    else:
        # Process input ingredients
        ing_list = [i.strip().lower() for i in user_ingredients.split(',')]
        
        # Build SQL Query dynamically based on ingredients
        # Using ILIKE for case-insensitive matching
        conditions = [f"ingredients ILIKE '%{ing}%'" for ing in ing_list]
        query_str = f"SELECT * FROM recipes WHERE ({' OR '.join(conditions)}) AND prep_time_mins <= {max_time}"
        
        if dietary_pref != "Any":
            query_str += f" AND dietary_tags ILIKE '%{dietary_pref}%'"
            
        # Execute Query
        with engine.connect() as conn:
            result = conn.execute(text(query_str))
            recommendations = pd.DataFrame(result.fetchall(), columns=result.keys())
        
        # Display Results
        if recommendations.empty:
            st.error("No recipes found matching your ingredients and time constraints. Try broadening your search!")
        else:
            st.success(f"Found {len(recommendations)} recipes for you!")
            
            for index, row in recommendations.iterrows():
                with st.expander(f"🍽️ {row['name'].title()} ({row['prep_time_mins']} mins)"):
                    st.markdown(f"**Ingredients Needed:** {row['ingredients'].title()}")
                    st.markdown(f"**Tags:** {row['dietary_tags']}")