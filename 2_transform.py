import pandas as pd
import re

def clean_recipe_data(input_csv, output_csv):
    df = pd.read_csv(input_csv)
    
    # 1. Standardize text (lowercase for easier searching later)
    df['ingredients_clean'] = df['ingredients'].str.lower()
    df['title_clean'] = df['title'].str.strip()

    # 2. Extract numeric time (in minutes) using Regex
    def extract_minutes(time_string):
        if pd.isna(time_string):
            return 0
        
        time_string = time_string.lower()
        total_mins = 0
        
        # Extract hours
        hour_match = re.search(r'(\d+)\s*h', time_string)
        if hour_match:
            total_mins += int(hour_match.group(1)) * 60
            
        # Extract minutes
        min_match = re.search(r'(\d+)\s*m', time_string)
        if min_match:
            total_mins += int(min_match.group(1))
            
        return total_mins if total_mins > 0 else 45 # Default fallback

    df['total_time_mins'] = df['time_str'].apply(extract_minutes)
    
    # 3. Drop unneeded columns and reorder
    final_df = df[['title_clean', 'ingredients_clean', 'total_time_mins', 'tags']]
    final_df.columns = ['title', 'ingredients', 'prep_time_mins', 'dietary_tags']
    
    final_df.to_csv(output_csv, index=False)
    print(f"Transformation complete. Cleaned data saved to {output_csv}")

if __name__ == "__main__":
    clean_recipe_data("raw_recipes.csv", "cleaned_recipes.csv")