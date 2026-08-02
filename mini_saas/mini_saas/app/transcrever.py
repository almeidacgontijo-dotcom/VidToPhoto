"""Extrai áudio do vídeo e transcreve com Whisper."""
import subprocess
from openai import OpenAI
from . import config


def extrair_audio(caminho_video: str, caminho_audio_saida: str) -> str:
    subprocess.run(
        ["ffmpeg", "-y", "-i", caminho_video, "-vn", "-acodec", "mp3",
         "-ar", "16000", "-ac", "1", caminho_audio_saida],
        check=True, capture_output=True,
    )
    return caminho_audio_saida


def transcrever_video(caminho_video: str, caminho_audio_temp: str) -> str:
    extrair_audio(caminho_video, caminho_audio_temp)
    client = OpenAI(api_key=config.OPENAI_API_KEY)
    with open(caminho_audio_temp, "rb") as f:
        resposta = client.audio.transcriptions.create(
            model=config.WHISPER_MODEL, file=f, response_format="text",
        )
    return resposta
