# Read environment variables (.env values loaded into the container)
import os

# SQLAlchemy function used to execute SQL statements
from sqlalchemy import text

# Import our database engine creator from app.py
from app import create_database_engine


def main() -> None:

    # Copy current environment variables
    config = dict(os.environ)

    # Connect first to the master database
    # because PythonDev may not exist yet.
    config["DB_NAME"] = "master"

    # Create a connection engine
    server_engine = create_database_engine(config)

    try:
        # Open connection to SQL Server
        with server_engine.connect() as connection:

            # Run a query to gather information
            # about the SQL Server instance.
            server = connection.execute(
                text(
                    """
                    SELECT
                        @@SERVERNAME AS server_name,
                        SERVERPROPERTY('Edition') AS edition,
                        SUSER_SNAME() AS login_name,
                        DB_ID(N'PythonDev') AS python_dev_database_id
                    """
                )
            ).mappings().one()

        print("SQL Server connection succeeded.")
        print(f"Server: {server['server_name']}")
        print(f"Edition: {server['edition']}")

        # Displays the login account actually used
        # to connect to SQL Server.
        print(f"Login: {server['login_name']}")

    finally:
        # Cleanly release connection resources
        server_engine.dispose()

    # Check whether PythonDev database exists
    if server["python_dev_database_id"] is None:
        print("Database PythonDev does not exist yet.")
        print("Run app.py to initialize it.")
        return

    # Create engine for PythonDev database
    database_engine = create_database_engine()

    try:
        # Connect to PythonDev
        with database_engine.connect() as connection:

            # Check if dbo.Contacts table exists
            contacts_exists = connection.execute(
                text(
                    "SELECT OBJECT_ID(N'dbo.Contacts', N'U')"
                )
            ).scalar_one()

    finally:
        database_engine.dispose()

    print("Connection to PythonDev succeeded.")

    if contacts_exists is None:
        print("Table dbo.Contacts does not exist yet.")
        print("Run app.py to initialize it.")
    else:
        print("Table dbo.Contacts exists.")


if __name__ == "__main__":
    main()