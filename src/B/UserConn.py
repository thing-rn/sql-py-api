import getpass
import os

import pyodbc

SERVER = os.getenv("DB_SERVER", "sqlserver")
DB_PORT = os.getenv("DB_PORT", "1433")
ADMIN_USER = os.getenv("DB_USER", "sa")
ADMIN_PASSWORD = os.getenv("DB_PASSWORD")

username = input("Enter SQL Username: ")
password = getpass.getpass("Enter SQL Password: ")

try:
    if not ADMIN_PASSWORD:
        raise RuntimeError("DB_PASSWORD is not set. Run this in the Compose app environment.")

    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={SERVER},{DB_PORT};"
        f"UID={username};"
        f"PWD={password};"
        "TrustServerCertificate=yes;"
    )

    cursor = conn.cursor()

    cursor.execute("SELECT @@SERVERNAME")
    server_row = cursor.fetchone()
    server_name = server_row[0] if server_row is not None else "Unknown"

    print("\n✅ Login Successful")
    print("Connected to:", server_name)

    admin_conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={SERVER},{DB_PORT};"
        f"DATABASE=ConnectionChecker;"
        f"UID={ADMIN_USER};"
        f"PWD={ADMIN_PASSWORD};"
        "TrustServerCertificate=yes;"
    )


    admin_cursor = admin_conn.cursor()

    admin_cursor.execute(
        "INSERT INTO UserConnections (UserName) VALUES (?)",
        username
    )

    admin_conn.commit()
    print("Login recorded in UserConnections.")
    admin_conn.close()

    cursor.close()
    conn.close()

except Exception as e:
    print("\n❌ Login Failed")
    print(e)
