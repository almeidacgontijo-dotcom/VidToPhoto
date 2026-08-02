"""Gera a imagem de cada cena usando o Nano Banana Pro (Gemini 3 Pro Image)."""
import base64
from pathlib import Path
from google import genai
from . import config

ESTILO_PADRAO = (
    "cinematic digital illustration, dramatic lighting, detailed, "
    "consistent art style across a series, no text, no watermark"
)


def gerar_imagem(prompt_imagem: str, pasta_saida: str, numero_cena: int) -> str:
    client = genai.Client(api_key=config.GEMINI_API_KEY)
    prompt_completo = f"{prompt_imagem}, {ESTILO_PADRAO}"

    interaction = client.interactions.create(
        model=config.NANO_BANANA_MODEL,
        input=prompt_completo,
        response_format={"type": "image", "aspect_ratio": "9:16", "image_size": "1K"},
    )

    imagem = interaction.output_image
    if imagem is None:
        raise RuntimeError(f"Sem imagem retornada para a cena {numero_cena}")

    Path(pasta_saida).mkdir(parents=True, exist_ok=True)
    nome_arquivo = f"cena_{numero_cena:02d}.png"
    caminho = str(Path(pasta_saida) / nome_arquivo)
    with open(caminho, "wb") as f:
        f.write(base64.b64decode(imagem.data))

    return nome_arquivo
