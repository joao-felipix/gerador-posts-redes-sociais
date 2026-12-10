"""Gerador automático de posts para redes sociais — back-end FastAPI."""
import json
import uuid
from datetime import datetime, timezone
from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field

from .ai_client import generate_with_ai
from .generator import generate_locally

BASE_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = BASE_DIR / "data" / "geracoes"
DATA_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="Gerador de Posts para Redes Sociais", version="1.0.0")
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class GenerateRequest(BaseModel):
    tema: str = Field(..., min_length=3, max_length=300)
    tom: str = "descontraído"
    publico: str = ""
    provider: str = "auto"
    api_key: str = ""


@app.get("/api/health")
def health():
    return {"status": "ok", "service": "gerador-posts-redes-sociais"}


@app.post("/api/generate")
async def generate(req: GenerateRequest):
    tema = req.tema.strip()
    if len(tema) < 3:
        raise HTTPException(status_code=400, detail="Informe um assunto com pelo menos 3 caracteres.")

    local = generate_locally(tema, tom=req.tom, publico=req.publico)
    ai = await generate_with_ai(tema, tom=req.tom, publico=req.publico,
                                provider=req.provider, api_key=req.api_key or None)
    result = ai if ai else local
    if ai:
        for key, value in local.items():
            if not result.get(key):
                result[key] = value
        result["fonte"] = ai.get("fonte", "ia")
    else:
        result["fonte"] = "local"

    result["id"] = uuid.uuid4().hex[:12]
    result["tema"] = tema
    result["tom"] = req.tom
    result["publico"] = req.publico
    result["criado_em"] = datetime.now(timezone.utc).isoformat()

    out = DATA_DIR / f"{result['id']}.json"
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2), encoding="utf-8")
    return result


@app.get("/api/geracoes")
def list_geracoes():
    items = []
    for path in sorted(DATA_DIR.glob("*.json"), reverse=True):
        try:
            items.append(json.loads(path.read_text(encoding="utf-8")))
        except Exception:
            continue
    return {"geracoes": items}


@app.get("/api/geracoes/{generation_id}")
def get_geracao(generation_id: str):
    path = DATA_DIR / f"{generation_id}.json"
    if not path.exists():
        raise HTTPException(status_code=404, detail="Geração não encontrada.")
    return json.loads(path.read_text(encoding="utf-8"))


frontend_dist = BASE_DIR / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/", StaticFiles(directory=frontend_dist, html=True), name="frontend")


@app.get("/")
def root():
    index = frontend_dist / "index.html"
    if index.exists():
        return FileResponse(index)
    return {
        "servico": "Gerador de Posts para Redes Sociais",
        "docs": "/docs",
        "health": "/api/health",
        "como_usar": "POST /api/generate com JSON {tema, tom, publico, provider, api_key}.",
    }
