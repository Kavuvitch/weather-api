import os
import subprocess
import sys

from sqlalchemy import create_engine, text
from database import initialize_database
import models  # Register the City table in metadata.


def test_import_does_not_create_database(tmp_path):
    target = tmp_path / "production.db"
    env = {**os.environ, "DATABASE_URL": f"sqlite:///{target}"}
    subprocess.run([sys.executable, "-c", "import main"], check=True, env=env)
    assert not target.exists()


def test_legacy_database_migration_preserves_rows(tmp_path):
    engine = create_engine(f"sqlite:///{tmp_path / 'old.db'}")
    with engine.begin() as conn:
        conn.execute(text("CREATE TABLE cities (id INTEGER PRIMARY KEY, name VARCHAR(100) NOT NULL, country VARCHAR(100) NOT NULL)"))
        conn.execute(text("INSERT INTO cities VALUES (1, 'London', 'GB')"))
    initialize_database(engine)
    initialize_database(engine)
    with engine.connect() as conn:
        row = conn.execute(text("SELECT name, country, latitude, longitude FROM cities")).one()
    assert tuple(row) == ("London", "GB", None, None)
    engine.dispose()
