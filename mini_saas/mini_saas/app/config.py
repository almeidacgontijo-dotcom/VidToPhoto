"""Configuração central: lê as chaves de API das variáveis de ambiente."""
import os

ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")
GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")

ANTHROPIC_MODEL = "claude-sonnet-4-6"
WHISPER_MODEL = "whisper-1"
NANO_BANANA_MODEL = "gemini-3-pro-image"

# pastas de trabalho
PASTA_UPLOADS = "app/uploads"
PASTA_JOBS = "app/static/jobs"


def checar_chaves():
    faltando = [
        nome for nome, valor in [
            ("ANTHROPIC_API_KEY", ANTHROPIC_API_KEY),
            ("OPENAI_API_KEY", OPENAI_API_KEY),
            ("GEMINI_API_KEY", GEMINI_API_KEY),
        ] if not valor
    ]
    if faltando:
        raise EnvironmentError(f"Faltam variáveis de ambiente: {', '.join(faltando)}")
