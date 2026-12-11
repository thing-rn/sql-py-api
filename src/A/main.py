import app
import check_sql_connection


def main() -> None:
    check_sql_connection.main()
    app.main()


if __name__ == "__main__":
    main()