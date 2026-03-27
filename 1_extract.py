import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

def scrape_filipino_recipes(pages_to_scrape=1):
    base_url = "https://example-filipino-recipe-site.com/recipes?page="
    all_recipes = []

    for page in range(1, pages_to_scrape + 1):
        print(f"Scraping page {page}...")
        # response = requests.get(base_url + str(page))
        # soup = BeautifulSoup(response.content, 'html.parser')
        
        # --- MOCK DATA FOR DEMONSTRATION ---
        # In a real scenario, you extract this from the 'soup' object
        mock_scraped_data = [
            {
                "title": "Pork Adobo", 
                "time_str": "Prep: 10 mins | Cook: 40 mins", 
                "ingredients": "Pork belly, soy sauce, vinegar, garlic, bay leaves, black peppercorn",
                "tags": "Pork, Main Course, Gluten-Free"
            },
            {
                "title": "Sinigang na Baboy", 
                "time_str": "Total Time: 1 hour", 
                "ingredients": "Pork ribs, tamarind soup base, tomatoes, onions, water spinach (kangkong), radish",
                "tags": "Pork, Soup"
            },
            {
                "title": "Chicken Tinola", 
                "time_str": "45 minutes", 
                "ingredients": "Chicken, green papaya, ginger, garlic, malunggay leaves, chicken broth",
                "tags": "Chicken, Soup, Healthy"
            }
        ]
        all_recipes.extend(mock_scraped_data)
        time.sleep(1) # Be polite to servers!

    return pd.DataFrame(all_recipes)

if __name__ == "__main__":
    raw_df = scrape_filipino_recipes()
    raw_df.to_csv("raw_recipes.csv", index=False)
    print("Extraction complete. Saved to raw_recipes.csv")