"""Analisa a transcrição e reescreve como um roteiro novo, dividido em cenas."""
import json
import anthropic
from . import config

PROMPT_SISTEMA = """Você é um roteirista de vídeos curtos para TikTok, estilo \
"história narrada" (imagens + narração).

Você recebe a transcrição de um vídeo de referência. Sua tarefa:

1. Identifique a estrutura narrativa (gancho, desenvolvimento, virada, clímax, \
resolução) -- sem copiar frases, só entenda o arco.
2. Crie uma história NOVA com o mesmo arco, mas personagens, nomes, cenário e \
diálogos diferentes e originais.
3. Divida em 6 a 10 cenas.
4. Para cada cena escreva "narracao" (o texto da cena) e "prompt_imagem" (descrição \
visual em INGLÊS, detalhada, sem texto escrito na imagem).

Responda APENAS com JSON válido, sem markdown, neste formato:
{
  "titulo": "...",
  "cenas": [
    {"numero": 1, "narracao": "...", "prompt_imagem": "..."}
  ]
}
"""


def gerar_roteiro(transcricao: str) -> dict:
    client = anthropic.Anthropic(api_key=config.ANTHROPIC_API_KEY)
    resposta = client.messages.create(
        model=config.ANTHROPIC_MODEL,
        max_tokens=4000,
        system=PROMPT_SISTEMA,
        messages=[{"role": "user", "content": f"Transcrição:\n\n{transcricao}"}],
    )
    texto = resposta.content[0].text.strip()
    if texto.startswith("```"):
        texto = texto.strip("`")
        if texto.startswith("json"):
            texto = texto[4:]
    return json.loads(texto)
