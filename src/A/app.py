# Read environment variables
import os

# Type hints
from collections.abc import Mapping

# SQLAlchemy imports
from sqlalchemy import (
    URL,
    Column,
    DateTime,
    Identity,
    Integer,
    MetaData,
    Table,
    Unicode,
    create_engine,
    func,
    text,
)

from sqlalchemy.engine import Engine

# Database name used by this project
DATABASE_NAME = "PythonDev"

# Holds table definitions
metadata = MetaData()

# Define dbo.Contacts table
contacts = Table(
    "Contacts",
    metadata,

    # Auto-increment primary key
    Column("id", Integer, Identity(), primary_key=True),

    # Required columns
    Column("name", Unicode(100), nullable=False),
    Column("email", Unicode(255), nullable=False),

    # Optional column
    Column("city", Unicode(100)),

    # Automatically filled by SQL Server
    Column(
        "created_at",
        DateTime,
        nullable=False,
        server_default=func.sysdatetime(),
    ),

    schema="dbo",
)


def database_url_from_env(
    environ: Mapping[str, str] | None = None
) -> URL:

    # Read variables from environment
    config = os.environ if environ is None else environ

    # Mandatory settings
    required = (
        "DB_SERVER",
        "DB_NAME",
        "DB_USER",
        "DB_PASSWORD",
    )

    # Check for missing settings
    missing = [
        key for key in required
        if not config.get(key)
    ]

    if missing:
        raise ValueError(
            f"Missing required database environment variables:"
            f" {', '.join(missing)}"
        )

    # Build connection string
    return URL.create(
        "mssql+pyodbc",

        username=config["DB_USER"],
        password=config["DB_PASSWORD"],

        host=config["DB_SERVER"],
        port=int(config.get("DB_PORT", "1433")),

        database=config["DB_NAME"],

        query={
            "driver": "ODBC Driver 18 for SQL Server",

            # Enable encryption
            "Encrypt": "yes",

            # Allow self-signed certificates
            "TrustServerCertificate": "yes",
        },
    )


def create_database_engine(
    environ: Mapping[str, str] | None = None
) -> Engine:

    # Create SQLAlchemy engine
    return create_engine(
        database_url_from_env(environ),
        pool_pre_ping=True
    )


def ensure_database_exists(
    environ: Mapping[str, str] | None = None
) -> None:

    # Copy current configuration
    config = dict(
        os.environ if environ is None else environ
    )

    # Connect to master database
    config["DB_NAME"] = "master"

    engine = create_database_engine(config)

    try:
        # AUTOCOMMIT is required
        # because CREATE DATABASE cannot run
        # inside a transaction.
        with engine.connect().execution_options(
            isolation_level="AUTOCOMMIT"
        ) as connection:

            connection.execute(
                text(
                    """
                    IF DB_ID(:database_name) IS NULL
                    CREATE DATABASE [PythonDev]
                    """
                ),
                {"database_name": DATABASE_NAME},
            )

    finally:
        engine.dispose()


def main() -> None:

    # Ensure database exists
    ensure_database_exists()

    # Connect to PythonDev
    engine = create_database_engine()

    try:

        # Create tables if missing
        metadata.create_all(engine)

        # Read SQL Server version
        with engine.connect() as connection:
            version = connection.execute(
                text("SELECT @@VERSION")
            ).scalar_one()

        print(
            f"Database {DATABASE_NAME} is ready. "
            f"Table dbo.Contacts is ready."
        )

        print(
            f"Connected to: "
            f"{version.splitlines()[0]}"
        )

    finally:
        engine.dispose()


if __name__ == "__main__":
    main()