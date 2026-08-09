import importlib
import json
import os
import sqlite3
import sys
from pathlib import Path

import pytest

HERE = Path(__file__).parent

@pytest.fixture(scope="session")
def fixtures_dir():
    return HERE / "fixtures"

@pytest.fixture(scope="session")
def metrics_fixture(fixtures_dir):
    p = fixtures_dir / "metrics_inputs.json"
    return json.loads(p.read_text())

@pytest.fixture(scope="session")
def recommend_fixture(fixtures_dir):
    p = fixtures_dir / "recommend_table.json"
    return json.loads(p.read_text())

@pytest.fixture(scope="session", autouse=True)
def isolated_api_db(tmp_path_factory):
    db_dir = tmp_path_factory.mktemp("db")
    db_file = db_dir / "test.db"
    os.environ["DATABASE_URL"] = str(db_file)

    # Ensure the API backend imports use the isolated database file.
    for module_name in ("src.api.main", "src.api.routes", "src.api.db"):
        if module_name in sys.modules:
            del sys.modules[module_name]

    importlib.import_module("src.api.db")
    return str(db_file)

@pytest.fixture(autouse=True)
def reset_db(isolated_api_db):
    conn = sqlite3.connect(isolated_api_db)
    with conn:
        conn.execute("DELETE FROM workouts")
    conn.close()
