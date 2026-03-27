import streamlit as st
import pandas as pd
import plotly.express as px
import plotly.express as px
from collections import Counter
from sqlalchemy import create_engine, text

DB_URI = 'postgresql://postgres:admin123@127.0.0.1:5432/filipino_food_db'
engine = create_engine(DB_URI)

st.set_page_config(page_title="Ano Ulam? - Filipino Food Recommender", layout="centered")

st.title("🍲 *Ma Anong Ulam?* (What's Cooking?)")
st.write("Find the perfect Filipino meal based on what you have in your fridge!")

st.sidebar.header("Filter your meal")
max_time = st.sidebar.slider("Max Prep/Cook Time (minutes)", 10, 180, 60)
dietary_pref = st.sidebar.selectbox("Dietary Preference", ["Any", "Pork", "Chicken", "Beef", "Seafood", "Soup"])

user_ingredients = st.text_input(
    "What ingredients do you have? (e.g., pork, soy sauce, garlic)", 
    key="search_input"
)

if st.button("Recommend Recipes"):
    if not user_ingredients:
        st.warning("Please enter some ingredients!")
    else:
        ing_list = [i.strip().lower() for i in user_ingredients.split(',')]
        
        conditions = [f"ingredients ILIKE '%{ing}%'" for ing in ing_list]
        query_str = f"SELECT * FROM recipes WHERE ({' OR '.join(conditions)}) AND prep_time_mins <= {max_time}"
        
        if dietary_pref != "Any":
            query_str += f" AND dietary_tags ILIKE '%{dietary_pref}%'"
            
        with engine.connect() as conn:
            result = conn.execute(text(query_str))
            recommendations = pd.DataFrame(result.fetchall(), columns=result.keys())
        
        if recommendations.empty:
            st.error("No recipes found matching your ingredients and time constraints. Try broadening your search!")
        else:
            st.success(f"Found {len(recommendations)} recipes for you!")
            
            for index, row in recommendations.iterrows():
                with st.expander(f"🍽️ {row['title'].title()} ({row['prep_time_mins']} mins)"):
                     st.markdown(f"**Ingredients Needed:** {row['ingredients'].title()}")
                     st.markdown(f"**Tags:** {row['dietary_tags']}")
search_term = f"%{user_ingredients}%"

query = text("SELECT * FROM recipes WHERE ingredients ILIKE :ing")

with engine.connect() as conn:
    result = conn.execute(query, {"ing": search_term})
    recommendations = pd.DataFrame(result.fetchall(), columns=result.keys())

if not recommendations.empty:
    st.write(f"Found {len(recommendations)} matches!")             
tab1, tab2 = st.tabs(["🔍 Find Recipes", "📊 Food Trends"])

with tab1:

   with tab2:
    st.header("📊 Filipino Food Analytics")
    st.markdown("Discover the data behind the cuisine.")
    
    # 1. Pull ALL data for the trends (not just the search results)
    with engine.connect() as conn:
        df_all = pd.read_sql("SELECT * FROM recipes", conn)

    if not df_all.empty:
        # Create two columns for the charts to sit side-by-side
        col_chart1, col_chart2 = st.columns(2)

        with col_chart1:
            # Chart 1: The Protein Breakdown (Pie Chart)
            tag_counts = df_all['dietary_tags'].value_counts().reset_index()
            tag_counts.columns = ['Tag', 'Count']
            
            fig_pie = px.pie(
                tag_counts, 
                names='Tag', 
                values='Count', 
                title="Recipe Categories (Protein Split)",
                color_discrete_sequence=px.colors.sequential.Oranges # Matches our Dark Mode Theme!
            )
            # Make the chart background transparent to fit dark mode
            fig_pie.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_pie, width="stretch")

        with col_chart2:
            # Chart 2: Prep Time Distribution (Histogram)
            fig_hist = px.histogram(
                df_all, 
                x="prep_time_mins", 
                nbins=10,
                title="How long do Filipino dishes take to cook?",
                color_discrete_sequence=['#ff8c00']
            )
            fig_hist.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)")
            st.plotly_chart(fig_hist, width="stretch")

        # Chart 3: The Most Common Ingredients (Bar Chart)
        st.subheader("🧅 The 'Holy Trinity' of Filipino Cooking")
        
        # We merge all ingredients into one massive string, lowercase it, and split by comma
        all_ings = ",".join(df_all['ingredients'].dropna().tolist()).lower()
        # Clean up the list by stripping extra spaces
        ing_list = [i.strip() for i in all_ings.split(",") if i.strip()]
        
        # Count the top 10 most used items
        top_10 = Counter(ing_list).most_common(10)
        df_top10 = pd.DataFrame(top_10, columns=['Ingredient', 'Frequency'])
        
        fig_bar = px.bar(
            df_top10, 
            x='Frequency', 
            y='Ingredient', 
            orientation='h', # Horizontal bar chart is easier to read
            title="Top 10 Most Used Ingredients",
            color_discrete_sequence=['#d35400']
        )
        fig_bar.update_layout(template="plotly_dark", paper_bgcolor="rgba(0,0,0,0)", yaxis={'categoryorder':'total ascending'})
        st.plotly_chart(fig_bar, width="stretch")

    else:
        st.info("No data available for trends yet. Run your scraper!")