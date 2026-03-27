import requests
from bs4 import BeautifulSoup
import pandas as pd
from sqlalchemy import create_engine
import time

DB_URI = 'postgresql://postgres:admin123@localhost:5432/filipino_food_db'
engine = create_engine(DB_URI)

def get_deep_data(url):
    headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebkit/537.36'}
    try:
        res = requests.get(url, headers=headers, timeout=15)
        soup = BeautifulSoup(res.content, 'html.parser')
        
        title = soup.find('h1').text.strip()
        ing_elements = soup.select('.wprm-recipe-ingredient')
        ingredients = ", ".join([i.text.strip() for i in ing_elements])
        if not ingredients: return None

        return {"title": title, "ingredients": ingredients, "prep_time_mins": 45}
    except:
        return None

def run_unlimited_scrape(max_pages=50): 
    all_links = []
    headers = {'User-Agent': 'Mozilla/5.0'}
    
    
    for p in range(1, max_pages + 1):
        print(f"--- Fetching Links: Page {p} ---")
        url = f"https://panlasangpinoy.com/categories/recipes/page/{p}/"
        
        try:
            res = requests.get(url, headers=headers)
            if res.status_code != 200:
                print("Reached the end of the catalog.")
                break
                
            soup = BeautifulSoup(res.content, 'html.parser')
            links = [a['href'] for a in soup.select('.entry-title a')]
            
            if not links: break
            all_links.extend(links)
            time.sleep(1)
        except:
            break

    print(f"--- Total Recipes Found: {len(all_links)}. Starting deep dive... ---")
    
    final_data = []
    for i, link in enumerate(all_links):
        print(f"[{i+1}/{len(all_links)}] Scraping: {link}")
        data = get_deep_data(link)
        if data:
            final_data.append(data)
        
        if len(final_data) % 10 == 0:
            pd.DataFrame(final_data).to_sql('recipes', engine, if_exists='append', index=False)
            final_data = [] 
            print("--- Partial save to Postgres complete ---")
            
        time.sleep(1.5)

    print("✅ Full Crawl Complete!")

if __name__ == "__main__":
    run_unlimited_scrape()