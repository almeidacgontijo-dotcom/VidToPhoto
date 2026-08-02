"""
Servidor principal do mini-SaaS.

Rotas:
  GET  /                    -> frontend (upload + aba Fotos)
  POST /api/upload          -> recebe o vídeo, cria um job, começa a processar
  GET  /api/jobs/{job_id}   -> status atual do job (fotos já prontas, progresso, etc)
"""
import shutil
import uuid
from pathlib import Path

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import FileResponse, JSONResponse
from fastapi.staticfiles import StaticFiles

from . import config, jobs

Path(config.PASTA_UPLOADS).mkdir(parents=True, exist_ok=True)
Path(config.PASTA_JOBS).mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Vídeo -> Fotos IA")

app.mount("/static", StaticFiles(directory="app/static"), name="static")

EXTENSOES_PERMITIDAS = {".mp4", ".mov", ".webm", ".mkv"}


@app.get("/")
def home():
    return FileResponse("app/static/index.html")


@app.post("/api/upload")
async def upload_video(file: UploadFile = File(...)):
    extensao = Path(file.filename or "").suffix.lower()
    if extensao not in EXTENSOES_PERMITIDAS:
        raise HTTPException(
            status_code=400,
            detail=f"Formato não suportado. Use: {', '.join(EXTENSOES_PERMITIDAS)}",
        )

    nome_temp = f"{uuid.uuid4().hex[:12]}{extensao}"
    caminho_salvo = str(Path(config.PASTA_UPLOADS) / nome_temp)

    with open(caminho_salvo, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    job_id = jobs.criar_job(caminho_salvo)

    return JSONResponse({"job_id": job_id})


@app.get("/api/jobs/{job_id}")
def status_job(job_id: str):
    status = jobs.ler_status(job_id)
    if status is None:
        raise HTTPException(status_code=404, detail="Job não encontrado")
    return JSONResponse(status)
