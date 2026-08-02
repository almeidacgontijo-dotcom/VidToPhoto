"""
Gerencia os "jobs" (cada vídeo enviado vira um job).
Cada job roda em uma thread separada e vai atualizando seu próprio status.json
conforme processa -- assim o frontend consegue ir mostrando as fotos uma a uma
enquanto elas ainda estão sendo geradas.
"""
import json
import threading
import traceback
import uuid
from pathlib import Path

from . import config, transcrever, roteiro, imagens

_LOCK = threading.Lock()


def _caminho_status(job_id: str) -> Path:
    return Path(config.PASTA_JOBS) / job_id / "status.json"


def _salvar_status(job_id: str, dados: dict):
    caminho = _caminho_status(job_id)
    caminho.parent.mkdir(parents=True, exist_ok=True)
    with _LOCK:
        with open(caminho, "w", encoding="utf-8") as f:
            json.dump(dados, f, ensure_ascii=False, indent=2)


def ler_status(job_id: str) -> dict | None:
    caminho = _caminho_status(job_id)
    if not caminho.exists():
        return None
    with open(caminho, "r", encoding="utf-8") as f:
        return json.load(f)


def criar_job(caminho_video: str) -> str:
    """Cria um novo job e dispara o processamento em background. Retorna o job_id."""
    job_id = uuid.uuid4().hex[:12]
    _salvar_status(job_id, {
        "job_id": job_id,
        "status": "enviado",
        "mensagem": "Vídeo recebido, iniciando processamento...",
        "titulo": None,
        "fotos": [],
        "erro": None,
    })

    thread = threading.Thread(target=_processar_job, args=(job_id, caminho_video), daemon=True)
    thread.start()

    return job_id


def _atualizar(job_id: str, **campos):
    status_atual = ler_status(job_id) or {}
    status_atual.update(campos)
    _salvar_status(job_id, status_atual)


def _processar_job(job_id: str, caminho_video: str):
    pasta_job = Path(config.PASTA_JOBS) / job_id
    pasta_job.mkdir(parents=True, exist_ok=True)

    try:
        config.checar_chaves()

        # 1. transcrever
        _atualizar(job_id, status="transcrevendo", mensagem="Transcrevendo o vídeo...")
        caminho_audio = str(pasta_job / "audio.mp3")
        transcricao = transcrever.transcrever_video(caminho_video, caminho_audio)

        # 2. roteiro
        _atualizar(job_id, status="roteiro", mensagem="Escrevendo o roteiro adaptado...")
        dados_roteiro = roteiro.gerar_roteiro(transcricao)
        cenas = dados_roteiro["cenas"]

        _atualizar(
            job_id,
            status="gerando_imagens",
            titulo=dados_roteiro.get("titulo"),
            mensagem=f"Gerando imagens (0/{len(cenas)})...",
        )

        # 3. imagens -- uma por uma, atualizando o status a cada uma pronta
        fotos = []
        for i, cena in enumerate(cenas, start=1):
            nome_arquivo = imagens.gerar_imagem(
                cena["prompt_imagem"], str(pasta_job), cena["numero"]
            )
            fotos.append({
                "numero": cena["numero"],
                "arquivo": f"/static/jobs/{job_id}/{nome_arquivo}",
                "narracao": cena.get("narracao", ""),
            })
            _atualizar(
                job_id,
                fotos=fotos,
                mensagem=f"Gerando imagens ({i}/{len(cenas)})...",
            )

        _atualizar(job_id, status="concluido", mensagem="Pronto!")

    except Exception as e:
        _atualizar(
            job_id,
            status="erro",
            mensagem="Ocorreu um erro durante o processamento.",
            erro=f"{type(e).__name__}: {e}\n{traceback.format_exc()}",
        )
