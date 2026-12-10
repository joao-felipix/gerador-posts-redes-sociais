"""Chamadas de IA (Gemini / Claude) para gerar posts.

A chave nunca é salva em disco: vem do .env ou da requisição,
só para aquela geração. Sem chave, o back-end usa o gerador local
(backend/generator.py).
"""
import json
import os
import re

import httpx

SYSTEM_PROMPT = """Você é um social media experiente que cria conteúdo em português.
Responda SOMENTE com JSON válido, sem markdown, sem ```, com exatamente estas chaves:
{
  "legendas": ["3 legendas para Instagram, cada uma com gancho, valor e chamada para ação"],
  "ideias_reels": [{"titulo": "...", "descricao": "..."}],
  "hashtags": ["#hashtag", "..."],
  "roteiros": [{"titulo": "...", "duracao": "30 segundos", "passos": ["0-3s: ...", "..."]}],
  "calendario": [{"dia": "Segunda", "data": "2026-12-14", "formato": "Reels", "horario": "18:00", "assunto": "..."}]
}
Crie 3 legendas, 4 ideias de Reels, 12-15 hashtags, 2 roteiros com tempos e
um calendário de 7 dias (um post por dia, variando Reels, Carrossel, Post único e Stories).
Use o tom pedido. Não invente preços, datas de eventos ou dados que não foram informados.
"""


def _clean_json(text: str) -> dict | None:
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    try:
        return json.loads(text)
    except Exception:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if match:
            try:
                return json.loads(match.group(0))
            except Exception:
                return None
        return None


async def _call_gemini(prompt: str, api_key: str) -> dict | None:
    url = "https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent"
    payload = {
        "system_instruction": {"parts": [{"text": SYSTEM_PROMPT}]},
        "contents": [{"parts": [{"text": prompt}]}],
    }
    async with httpx.AsyncClient(timeout=90) as client:
        resp = await client.post(url, params={"key": api_key}, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return _clean_json(data["candidates"][0]["content"]["parts"][0]["text"])


async def _call_claude(prompt: str, api_key: str) -> dict | None:
    url = "https://api.anthropic.com/v1/messages"
    headers = {
        "x-api-key": api_key,
        "anthropic-version": "2023-06-01",
        "content-type": "application/json",
    }
    payload = {
        "model": os.getenv("CLAUDE_MODEL", "claude-sonnet-4-5"),
        "max_tokens": 4096,
        "system": SYSTEM_PROMPT,
        "messages": [{"role": "user", "content": prompt}],
    }
    async with httpx.AsyncClient(timeout=90) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        data = resp.json()
    return _clean_json(data["content"][0]["text"])


async def generate_with_ai(tema: str, tom: str = "descontraído", publico: str = "",
                           provider: str = "auto", api_key: str | None = None) -> dict | None:
    """Retorna o dict da IA, ou None se não houver chave / se falhar."""
    prompt = f"Crie conteúdo para redes sociais sobre o tema: {tema}\nTom: {tom}\n"
    if publico.strip():
        prompt += f"Público: {publico}\n"
    prompt += "Plataforma principal: Instagram (feed, Reels e Stories).\n"

    if provider == "gemini":
        key = api_key or os.getenv("GEMINI_API_KEY")
        if not key:
            return None
        try:
            out = await _call_gemini(prompt, key)
            return {**out, "fonte": "gemini", "tom_usado": tom} if out else None
        except Exception:
            return None
    if provider == "claude":
        key = api_key or os.getenv("ANTHROPIC_API_KEY")
        if not key:
            return None
        try:
            out = await _call_claude(prompt, key)
            return {**out, "fonte": "claude", "tom_usado": tom} if out else None
        except Exception:
            return None

    if api_key or os.getenv("GEMINI_API_KEY"):
        try:
            out = await _call_gemini(prompt, api_key or os.getenv("GEMINI_API_KEY"))
            if out:
                return {**out, "fonte": "gemini", "tom_usado": tom}
        except Exception:
            pass
    if api_key or os.getenv("ANTHROPIC_API_KEY"):
        try:
            out = await _call_claude(prompt, api_key or os.getenv("ANTHROPIC_API_KEY"))
            if out:
                return {**out, "fonte": "claude", "tom_usado": tom}
        except Exception:
            pass
    return None
