import importlib.util
import sys
from pathlib import Path
from types import ModuleType


def test_main_checks_connection_before_initializing_database(
    monkeypatch,
) -> None:
    calls: list[str] = []

    check_module = ModuleType("check_sql_connection")
    app_module = ModuleType("app")

    def check_connection() -> None:
        calls.append("check")

    def initialize_database() -> None:
        calls.append("initialize")

    check_module.main = check_connection
    app_module.main = initialize_database
    monkeypatch.setitem(sys.modules, "check_sql_connection", check_module)
    monkeypatch.setitem(sys.modules, "app", app_module)

    main_path = (
        Path(__file__).parents[1]
        / "src"
        / "01-database-inatialization"
        / "main.py"
    )
    spec = importlib.util.spec_from_file_location("database_main", main_path)
    assert spec is not None
    assert spec.loader is not None

    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    module.main()

    assert calls == ["check", "initialize"]
