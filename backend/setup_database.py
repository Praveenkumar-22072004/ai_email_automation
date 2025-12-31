import os
import psycopg2
from psycopg2 import OperationalError
from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from database import Base, EmailLog

load_dotenv()

def create_database():
    """Create the email_automation database if it doesn't exist"""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL not found in environment variables")
        return False
    
    # Parse the database URL to get connection details
    # Convert postgresql+psycopg2:// to postgresql:// for psycopg2 connection
    clean_url = db_url.replace("postgresql+psycopg2://", "postgresql://")
    
    # Split to get base connection and database name
    parts = clean_url.split('/')
    if len(parts) < 4:
        print(f"Invalid DATABASE_URL format: {db_url}")
        return False
    
    base_url = '/'.join(parts[:3])  # postgresql://postgres:praveen@localhost:5432
    db_name = parts[3] if len(parts) > 3 else "email_automation"
    
    try:
        # Connect to PostgreSQL server (without specifying database)
        conn = psycopg2.connect(base_url)
        conn.autocommit = True
        cursor = conn.cursor()
        
        # Check if database exists
        cursor.execute(f"SELECT 1 FROM pg_database WHERE datname = '{db_name}'")
        exists = cursor.fetchone()
        
        if not exists:
            # Create database
            cursor.execute(f"CREATE DATABASE {db_name}")
            print(f"Database '{db_name}' created successfully!")
        else:
            print(f"Database '{db_name}' already exists!")
        
        cursor.close()
        conn.close()
        return True
        
    except OperationalError as e:
        print(f"Error connecting to PostgreSQL: {e}")
        print("Please ensure PostgreSQL is running and accessible")
        print(f"Attempted connection: {base_url}")
        return False
    except Exception as e:
        print(f"Error creating database: {e}")
        return False

def create_tables():
    """Create all tables in the database"""
    db_url = os.getenv("DATABASE_URL")
    if not db_url:
        print("DATABASE_URL not found in environment variables")
        return False
    
    try:
        # Create SQLAlchemy engine
        engine = create_engine(db_url)
        
        # Create all tables
        Base.metadata.create_all(bind=engine)
        print("All tables created successfully!")
        
        # Test connection
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM email_logs"))
            count = result.scalar()
            print(f"Email logs table created, current count: {count}")
        
        return True
        
    except Exception as e:
        print(f"Error creating tables: {e}")
        return False

def main():
    """Main setup function"""
    print("Setting up database for AI Email Automation Bot...")
    
    # Step 1: Create database
    if not create_database():
        print("Failed to create database. Please check your PostgreSQL setup.")
        return False
    
    # Step 2: Create tables
    if not create_tables():
        print("Failed to create tables.")
        return False
    
    print("Database setup completed successfully!")
    return True

if __name__ == "__main__":
    main()
