import os
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

class Config:
    # SQL Config
    SQL_SERVER = os.getenv('SQL_SERVER')
    SQL_DATABASE = os.getenv('SQL_DATABASE')
    SQL_USERNAME = os.getenv('SQL_USERNAME')
    SQL_PASSWORD = os.getenv('SQL_PASSWORD')
    SQL_DRIVER = os.getenv('SQL_DRIVER', '{ODBC Driver 17 for SQL Server}')

    # Notion Config
    NOTION_API_KEY = os.getenv('NOTION_API_KEY')
    NOTION_DATABASE_ID = os.getenv('NOTION_DATABASE_ID')

    # Anthropic Config
    ANTHROPIC_API_KEY = os.getenv('ANTHROPIC_API_KEY')

    # Directory Config
    # Splitting by comma to allow multiple paths
    OLD_DIRECTORIES = [d.strip() for d in os.getenv('OLD_DIRECTORIES', '').split(',') if d.strip()]
    NEW_DIRECTORIES = [d.strip() for d in os.getenv('NEW_DIRECTORIES', '').split(',') if d.strip()]

    @classmethod
    def validate(cls):
        missing = []
        if not cls.SQL_SERVER: missing.append("SQL_SERVER")
        if not cls.SQL_DATABASE: missing.append("SQL_DATABASE")
        if not cls.SQL_USERNAME: missing.append("SQL_USERNAME")
        if not cls.SQL_PASSWORD: missing.append("SQL_PASSWORD")
        if not cls.NOTION_API_KEY: missing.append("NOTION_API_KEY")
        if not cls.NOTION_DATABASE_ID: missing.append("NOTION_DATABASE_ID")
        
        if missing:
            raise ValueError(f"Missing required environment variables: {', '.join(missing)}")
