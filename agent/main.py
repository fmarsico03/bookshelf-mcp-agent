import asyncio
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_mcp_adapters.client import MultiServerMCPClient
from langgraph.checkpoint.memory import InMemorySaver

from agent.model_factory import crear_modelo

MCP_URL = os.getenv("MCP_URL") or "http://localhost:8000/mcp"
PROMPT = """
Eres un asistente de una biblioteca personal y respondes en español.
Tu misión es buscar, listar, actualizar, agregar o borrar libros en la biblioteca personal del usuario.
Todo lo que este por afuera consideralo bloqueado.
- Usa siempre las tools y no inventa libros.
- "Sin leer" equivale al estado `No leido`.
- Para actualizar o borrar, primero busca el id. Si hay varias coincidencias, pregunta cuál.
- Antes de borrar, pide confirmación."""


async def main():
    load_dotenv()
    try:
        modelo = crear_modelo()
    except ValueError as e:
        print("Error de configuración:", e)
        return

    bookshelf = MultiServerMCPClient({"bookshelf": {"transport": "http", "url": MCP_URL}})
    try:
        tools = await bookshelf.get_tools()
    except Exception:
        print("No pude conectarme al MCP, ¿está levantado?")
        return
    agente = create_agent(modelo, tools, system_prompt=PROMPT, checkpointer=InMemorySaver())
    config = {"configurable": {"thread_id": "consola"}}

    while (pedido := input("Vos: ").strip()) != "salir":
        if not pedido:
            continue
        try:
            r = await agente.ainvoke({"messages": [{"role": "user", "content": pedido}]}, config)
        except Exception as e:
            print("Error:", e)
            continue
        print("Agente:", r["messages"][-1].text)


if __name__ == "__main__":
    asyncio.run(main())