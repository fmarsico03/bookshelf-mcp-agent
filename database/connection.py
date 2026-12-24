import csv
import sqlite3
import unicodedata
from contextlib import contextmanager
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "bookshelf.db"
SCHEMA_PATH = BASE_DIR / "schema.sql"
SEED_PATH = BASE_DIR / "seed.csv"


def normalizar(texto):
    """Pasa a minúsculas y saca tildes, para comparar textos en las búsquedas."""
    descompuesto = unicodedata.normalize("NFD", texto or "")
    return "".join(c for c in descompuesto if not unicodedata.combining(c)).lower()


@contextmanager
def get_connection():
    """Abre una conexión: commit si todo sale bien, rollback si hay error."""
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row  # permite fila["autor"] y dict(fila)
    conn.create_function("normalizar", 1, normalizar, deterministic=True)
    try:
        with conn:
            yield conn
    finally:
        conn.close()


def init_db():
    """Crea la tabla si no existe y, si está vacía, la carga desde seed.csv."""
    with get_connection() as conn:
        conn.executescript(SCHEMA_PATH.read_text(encoding="utf-8"))
        if conn.execute("SELECT 1 FROM libros LIMIT 1").fetchone():
            return
        with SEED_PATH.open(encoding="utf-8-sig", newline="") as f:
            conn.executemany(
                "INSERT INTO libros (libro, autor, estado, genero) "
                "VALUES (:libro, :autor, :estado, :genero)",
                csv.DictReader(f),
            )


if __name__ == "__main__":
    init_db()
    print(f"Base lista en {DB_PATH}")
