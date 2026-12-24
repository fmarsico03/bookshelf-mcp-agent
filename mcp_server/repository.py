from typing import Literal

from database.connection import get_connection

Estado = Literal["No leido", "Leido", "Empezado", "Abandonado"]


def _obtener(conn, id: int) -> dict | None:
    fila = conn.execute("SELECT * FROM libros WHERE id = ?", (id,)).fetchone()
    return dict(fila) if fila else None


def agregar(libro: str, autor: str, genero: str | None = None, estado: Estado = "No leido") -> dict:
    with get_connection() as conn:
        cursor = conn.execute(
            "INSERT INTO libros (libro, autor, estado, genero) VALUES (?, ?, ?, ?)",
            (libro, autor, estado, genero),
        )
        return _obtener(conn, cursor.lastrowid)


def listar(autor: str | None = None, estado: Estado | None = None, genero: str | None = None) -> list[dict]:
    """Los filtros son opcionales y se combinan con AND."""
    condiciones, valores = [], []
    if autor:
        condiciones.append("instr(normalizar(autor), normalizar(?)) > 0")
        valores.append(autor)
    if estado:
        condiciones.append("estado = ?")
        valores.append(estado)
    if genero:
        condiciones.append("instr(normalizar(genero), normalizar(?)) > 0")
        valores.append(genero)
    where = f"WHERE {' AND '.join(condiciones)}" if condiciones else ""
    with get_connection() as conn:
        return [dict(f) for f in conn.execute(f"SELECT * FROM libros {where} ORDER BY id", valores)]


def buscar(texto: str) -> list[dict]:
    """Busca el texto en el título o en el autor."""
    with get_connection() as conn:
        filas = conn.execute(
            "SELECT * FROM libros "
            "WHERE instr(normalizar(libro), normalizar(:texto)) > 0 "
            "OR instr(normalizar(autor), normalizar(:texto)) > 0 ORDER BY id",
            {"texto": texto},
        )
        return [dict(f) for f in filas]


def actualizar(
    id: int,
    libro: str | None = None,
    autor: str | None = None,
    estado: Estado | None = None,
    genero: str | None = None,
) -> dict | None:
    """Cambia solo los campos recibidos. Devuelve None si el id no existe."""
    campos = {"libro": libro, "autor": autor, "estado": estado, "genero": genero}
    cambios = {columna: valor for columna, valor in campos.items() if valor is not None}
    if not cambios:
        raise ValueError("No se indicó ningún campo para actualizar")
    asignaciones = ", ".join(f"{columna} = :{columna}" for columna in cambios)
    with get_connection() as conn:
        conn.execute(f"UPDATE libros SET {asignaciones} WHERE id = :id", {**cambios, "id": id})
        return _obtener(conn, id)


def borrar(id: int) -> bool:
    """Devuelve False si el id no existe."""
    with get_connection() as conn:
        return conn.execute("DELETE FROM libros WHERE id = ?", (id,)).rowcount > 0
