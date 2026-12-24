import os

from langchain_core.language_models import BaseChatModel

def _variable(nombre: str) -> str:
    valor = os.getenv(nombre)
    if not valor:
        raise ValueError(f"Falta configurar {nombre} en el .env")
    return valor


def _crear_gemini() -> BaseChatModel:
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(model=_variable("GEMINI_MODEL"), api_key=_variable("GOOGLE_API_KEY"))


def _crear_ollama() -> BaseChatModel:
    from langchain_ollama import ChatOllama

    return ChatOllama(
        model=_variable("OLLAMA_MODEL"),
        base_url=os.getenv("OLLAMA_BASE_URL") or "http://localhost:11434",
    )


def _crear_grok() -> BaseChatModel:
    from langchain_xai import ChatXAI

    return ChatXAI(model=_variable("GROK_MODEL"), api_key=_variable("XAI_API_KEY"))


PROVEEDORES = {
    "gemini": _crear_gemini,
    "ollama": _crear_ollama,
    "grok": _crear_grok,
}


def crear_modelo() -> BaseChatModel:
    """Crea el modelo del proveedor indicado en MODEL_PROVIDER (por defecto, gemini)."""
    proveedor = (os.getenv("MODEL_PROVIDER") or "gemini").strip().lower()
    if proveedor not in PROVEEDORES:
        raise ValueError(f"MODEL_PROVIDER '{proveedor}' no es válido. Opciones: {', '.join(PROVEEDORES)}")
    return PROVEEDORES[proveedor]()
