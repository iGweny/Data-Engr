import pandas as pd
from sqlalchemy import create_engine

# Replace with your actual PostgreSQL credentials
# Format: postgresql://username:password@localhost:5432/database_name
DB_USER = "postgres"
DB_PASS = "yourpassword"
DB_HOST = "localhost"
DB_PORT = "5432"
DB_NAME = "filipino_food_db"

def load_to_postgres(csv_file):
    df = pd.read_csv(csv_file)
    
    # Create database engine
    engine = create_engine(f'postgresql://{DB_USER}:{DB_PASS}@{DB_HOST}:{DB_PORT}/{DB_NAME}')
    
    # Load DataFrame into the SQL table
    # if_exists='replace' is good for testing; use 'append' for production pipelines
    df.to_sql('recipes', engine, if_exists='replace', index=False)
    print(f"Successfully loaded {len(df)} recipes into PostgreSQL database: {DB_NAME}")

if __name__ == "__main__":
    # Ensure you have created the database 'filipino_food_db' in Postgres first!
    # CREATE DATABASE filipino_food_db;
    load_to_postgres("cleaned_recipes.csv")