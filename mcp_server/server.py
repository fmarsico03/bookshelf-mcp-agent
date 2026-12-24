from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from database.connection import init_db
from mcp_server import repository
from mcp_server.repository import Estado

mcp = FastMCP("Bookshelf")

@mcp.tool
def buscar_libro(texto: str) -> list[dict]:
    """Busca libros por nombre de libro o por nombre de autor"""
    libros = repository.buscar(texto)
    return libros
        

@mcp.tool
def actualizar_libro(
    id: int,
    libro: str | None = None,
    autor: str | None = None,
    estado: Estado | None = None,
    genero: str | None = None) -> dict:
    """Actualiza un libro por id. Pasá solo los campos a cambiar (al menos uno), los demás quedan igual. Si no sabés el id, usá antes buscar_libro"""
    actualizado = repository.actualizar(id, libro=libro, autor=autor, estado=estado, genero=genero)
    if actualizado is None:
        raise ToolError(f"No existe un libro con id {id}")
    return actualizado

@mcp.tool
def listar_libros(
    autor: str | None = None,
    estado: Estado | None = None,
    genero: str | None = None) -> list[dict]:
    """Lista los libros de la base de datos. Se puede filtrar tanto por autor, estado y genero, los filtros son opcionales"""
    libros = repository.listar(autor,estado,genero)
    return libros

@mcp.tool
def borrar_libro(id: int) -> bool:
    """Borra el libro con el ID especificado. Si no sabes el id, usá antes buscar_libro"""
    borrado = repository.borrar(id)
    if not borrado:
        raise ToolError(f"No existe un libro con id {id}")
    return borrado

@mcp.tool
def agregar_libro(
    libro: str,
    autor: str,
    genero: str,
    estado: Estado = "No leido") -> dict:
    """Agrega un libro a la biblioteca. Si no se indica el estado, queda como No leido. Si no hay genero solicitarlo"""
    libro = repository.agregar(libro, autor, genero, estado)
    if libro is None:
        raise ToolError(f"No se pudo crear libro")
    return libro

if __name__ == "__main__":
    init_db()
    mcp.run(transport="http", port=8000)