import os
import subprocess
import sys
from pathlib import Path

import pyodbc

SERVER = os.getenv("DB_SERVER", "sqlserver")
DB_PORT = os.getenv("DB_PORT", "1433")
ADMIN_USER = os.getenv("DB_USER", "sa")
ADMIN_PASSWORD = os.getenv("DB_PASSWORD")

DATABASE_NAME = "ConnectionChecker"

try:
    if not ADMIN_PASSWORD:
        raise RuntimeError("DB_PASSWORD is not set. Run this in the Compose app environment.")

    conn = pyodbc.connect(
        f"DRIVER={{ODBC Driver 18 for SQL Server}};"
        f"SERVER={SERVER},{DB_PORT};"
        f"UID={ADMIN_USER};"
        f"PWD={ADMIN_PASSWORD};"
        "TrustServerCertificate=yes;",
        autocommit=True
    )

    cursor = conn.cursor()

    cursor.execute(f"""
    IF DB_ID('{DATABASE_NAME}') IS NULL
        CREATE DATABASE [{DATABASE_NAME}]
    """)

    cursor.execute(f"USE [{DATABASE_NAME}]")

    cursor.execute("""
    DECLARE @TableCreated BIT = 0;

    IF OBJECT_ID('dbo.UserConnections', 'U') IS NULL
    BEGIN
        CREATE TABLE dbo.UserConnections (
            ID INT IDENTITY(1,1) PRIMARY KEY,
            UserName NVARCHAR(255),
            LoginDate DATETIME DEFAULT GETDATE()
        );
        SET @TableCreated = 1;
    END;

    SELECT @TableCreated;
    """)
    table_result = cursor.fetchone()
    if table_result is None:
        raise RuntimeError("Could not determine whether UserConnections was created.")
    table_created = table_result[0]
    if table_created:
        print("Created table UserConnections.")
    else:
        print("Table UserConnections already exists.")

    print(f"Database '{DATABASE_NAME}' verified/created successfully.")

    cursor.close()
    conn.close()

    print("Starting UserConn.py...")
    subprocess.run([sys.executable, str(Path(__file__).with_name("UserConn.py"))])

except Exception as e:
    print("Error creating/checking database:")
    print(e)