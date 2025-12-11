import pyodbc
import sys
import os

# Add project root to path
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from src.config import Config

def inspect_table(cursor, table_name):
    print(f"\n--- Columns for {table_name} ---")
    try:
        cursor.execute(f"SELECT TOP 1 * FROM {table_name}")
        columns = [column[0] for column in cursor.description]
        print(columns)
    except Exception as e:
        print(f"Error inspecting {table_name}: {e}")

def main():
    conn_str = (
        f"DRIVER={Config.SQL_DRIVER};"
        f"SERVER={Config.SQL_SERVER};"
        f"DATABASE={Config.SQL_DATABASE};"
        f"UID={Config.SQL_USERNAME};"
        f"PWD={Config.SQL_PASSWORD}"
    )
    
    try:
        conn = pyodbc.connect(conn_str)
        cursor = conn.cursor()
        
        inspect_table(cursor, "dbo.ChangesetV2_725")
        inspect_table(cursor, "dbo.ProjectSession_725")
        inspect_table(cursor, "dbo.UserEvents_725")
        
        conn.close()
    except Exception as e:
        print(f"Connection Error: {e}")

if __name__ == "__main__":
    main()
