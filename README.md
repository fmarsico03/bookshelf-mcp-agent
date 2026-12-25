# Bookshelf MCP Agent

Agente de consola para manejar una biblioteca personal en lenguaje natural. Un server [MCP](https://modelcontextprotocol.io) expone los libros de una base SQLite como tools, y un agente de LangChain las usa para responder. Funciona con Gemini, con un modelo local en Ollama o con Grok.

```
Vos: Marcá Rayuela como leído
Agente: El libro "Rayuela" de Julio Cortázar ha sido marcado como "Leido" en tu biblioteca personal.

Vos: Borrá Bestiario
Agente: Encontré el libro "Bestiario" en la biblioteca. Antes de proceder a su eliminación, ¿confirmás que querés borrar este libro?
```

## Cómo funciona

```mermaid
flowchart LR
    U[Consola] --> A[Agente<br/>LangChain]
    A <--> M[Gemini / Ollama / Grok]
    A -->|MCP por HTTP| S[Server<br/>FastMCP]
    S --> R[repository.py]
    R --> D[(SQLite)]
```

| Tool | Qué hace |
|---|---|
| `agregar_libro` | Agrega un libro. Si no se indica el estado, queda como `No leido` |
| `listar_libros` | Lista los libros, con filtros opcionales por autor, estado y género |
| `buscar_libro` | Busca por título o autor |
| `actualizar_libro` | Cambia uno o más campos de un libro, por `id` |
| `borrar_libro` | Borra un libro, por `id` |

Los estados posibles son `No leido`, `Leido`, `Empezado` y `Abandonado`. Las búsquedas por título, autor y género no distinguen mayúsculas ni tildes.

## Configuración

Cloná el repo y creá un archivo `.env` en la raíz con el proveedor que quieras usar:

```bash
git clone https://github.com/fmarsico03/bookshelf-mcp-agent.git
cd bookshelf-mcp-agent
```

```env
# gemini (por defecto), ollama o grok
MODEL_PROVIDER=ollama

# Ollama
OLLAMA_MODEL=qwen3.5:9b

# Gemini (clave de Google AI Studio)
GOOGLE_API_KEY=
GEMINI_MODEL=gemini-3.5-flash

# Grok (clave de xAI)
XAI_API_KEY=
GROK_MODEL=grok-4.7
```

Solo hacen falta las variables del proveedor elegido. El modelo tiene que soportar tool calling.

- **Ollama:** tiene que estar abierto y con el modelo descargado (`ollama pull qwen3.5:9b`).
- **Gemini:** cada pedido hace varios llamados al modelo, así que la capa gratuita se agota rápido.
- **Grok:** está implementado, pero todavía no se probó contra la API.

## Uso con Docker

```bash
docker compose up -d --build      # levanta el server MCP
docker compose run --rm agent     # abre el chat
docker compose down               # apaga todo
```

Para salir del chat, escribí `salir`. El agente usa el Ollama de tu máquina, no uno dentro de Docker.

## Uso sin Docker

Requiere Python 3.11 o superior (probado con 3.13).

```bash
python -m venv venv
venv\Scripts\activate             # en Linux o macOS: source venv/bin/activate
pip install -r requirements.txt
```

En dos terminales, desde la raíz del proyecto y con el entorno activado:

```bash
python -m mcp_server.server       # terminal 1: server en http://localhost:8000/mcp
python -m agent.main              # terminal 2: chat
```

## Datos

La base se crea sola en `database/bookshelf.db` la primera vez que arranca el server, con los libros de [`database/seed.csv`](database/seed.csv). Para empezar con los tuyos, editá ese archivo antes.

- El CSV se carga solo si la tabla está vacía, así que reiniciar no pisa los cambios.
- Los cambios hechos desde el chat quedan en la base y no vuelven al CSV.
- Para volver a los datos iniciales, apagá el server y borrá `bookshelf.db`.

Con y sin Docker se usa el mismo archivo. Para ver los datos, abrilo con DBeaver o cualquier cliente de SQLite.

## Estructura

```
agent/
  main.py             chat, prompt y conexión al MCP
  model_factory.py    elige el modelo según MODEL_PROVIDER
mcp_server/
  server.py           tools MCP
  repository.py       consultas SQL
database/
  connection.py       conexión y carga inicial
  schema.sql          tabla libros
  seed.csv            libros iniciales
```

Para sumar otro proveedor, agregá una función en `model_factory.py` y registrala en `PROVEEDORES`.
