import pytest

from app import database_url_from_env


def test_database_url_escapes_password_and_configures_driver() -> None:
    url = database_url_from_env(
        {
            "DB_SERVER": "sqlserver",
            "DB_NAME": "master",
            "DB_USER": "sa",
            "DB_PASSWORD": "p@ss word:/?",
        }
    )

    assert url.host == "sqlserver"
    assert url.port == 1433
    assert url.database == "master"
    assert url.password == "p@ss word:/?"
    assert url.query["driver"] == "ODBC Driver 18 for SQL Server"
    assert url.query["Encrypt"] == "yes"
    assert url.query["TrustServerCertificate"] == "yes"


def test_database_url_reports_missing_environment_variables() -> None:
    with pytest.raises(ValueError, match="DB_PASSWORD"):
        database_url_from_env({})
