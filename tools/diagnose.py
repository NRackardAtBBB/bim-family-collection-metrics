import pyodbc
from notion_client import Client
import os

print("--- ODBC Drivers ---")
try:
    drivers = pyodbc.drivers()
    for driver in drivers:
        print(driver)
except Exception as e:
    print(f"Error listing drivers: {e}")

print("\n--- Notion Client ---")
try:
    client = Client(auth="secret_test")
    print(f"Client type: {type(client)}")
    print(f"Databases endpoint type: {type(client.databases)}")
    print(f"Databases endpoint dir: {dir(client.databases)}")
except Exception as e:
    print(f"Error checking Notion client: {e}")
