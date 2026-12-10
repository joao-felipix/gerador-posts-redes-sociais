"""Gerador local (sem IA): modelos prontos a partir do tema.

Funciona mesmo sem chave de API. A IA, quando disponível, gera
textos mais originais; o local sempre garante um resultado completo.
"""
import re
from datetime import date, timedelta

HASHTAGS_BASE = [
    "dicas", "aprendizado", "conteudo", "criadordeconteudo", "instagram",
    "reels", "viral", "empreendedorismo", "brasil", "recife", "pernambuco",
]


def _slug(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[àáâã]", "a", text)
    text = re.sub(r"[éê]", "e", text)
    text = re.sub(r"[í]", "i", text)
    text = re.sub(r"[óôõ]", "o", text)
    text = re.sub(r"[ú]", "u", text)
    text = re.sub(r"[ç]", "c", text)
    text = re.sub(r"[^a-z0-9]+", "", text)
    return text


def _hashtags(tema: str) -> list[str]:
    words = [w for w in re.findall(r"[a-zà-ú]{3,}", tema.lower()) if len(w) >= 3]
    tags = []
    for w in words:
        tag = _slug(w)
        if tag and tag not in tags:
            tags.append(tag)
    for t in HASHTAGS_BASE:
        if t not in tags:
            tags.append(t)
    return [f"#{t}" for t in tags[:15]]


def _calendario(tema: str, legendas: list[str]) -> list[dict]:
    hoje = date.today()
    formatos = ["Reels", "Carrossel", "Post único", "Stories", "Reels", "Carrossel", "Post único"]
    horarios = ["18:00", "12:00", "19:00", "18:00", "12:00", "19:00", "18:00"]
    dias = ["Segunda", "Terça", "Quarta", "Quinta", "Sexta", "Sábado", "Domingo"]
    out = []
    for i in range(7):
        d = hoje + timedelta(days=i)
        out.append({
            "dia": dias[d.weekday()],
            "data": d.isoformat(),
            "formato": formatos[i],
            "horario": horarios[i],
            "assunto": legendas[i % len(legendas)].split("\n")[0][:80],
        })
    return out


def generate_locally(tema: str, tom: str = "descontraído", publico: str = "") -> dict:
    publico_txt = f" para {publico}" if publico.strip() else ""
    hashtags = _hashtags(tema)

    legendas = [
        f"Você já parou pra pensar em {tema}? 🤔\n\nMuita gente ignora isso — e perde resultado. Nesse post eu te mostro o que realmente importa{publico_txt}.\n\nSalva pra não esquecer e me segue pra mais! 👇",
        f"3 coisas que ninguém te contou sobre {tema} 👇\n\n1️⃣ O básico bem feito vale mais que truque.\n2️⃣ Consistência ganha de perfeição.\n3️⃣ Começar hoje é melhor que esperar o momento ideal.\n\nQual delas você já faz? Comenta aqui! 💬",
        f"Se você quer entender {tema} de verdade, começa por aqui. ✅\n\nSem enrolação, sem promessa milagrosa: só o que funciona na prática{publico_txt}.\n\nCompartilha com alguém que precisa ver isso! ↗️",
    ]
    ideias_reels = [
        {"titulo": f"{tema} em 30 segundos", "descricao": "Explique o essencial do tema em 3 passos rápidos, com legenda na tela e música em alta."},
        {"titulo": f"3 erros comuns em {tema}", "descricao": "Mostre cada erro com um exemplo rápido e, no final, o jeito certo de fazer."},
        {"titulo": f"Antes e depois: {tema}", "descricao": "Compare o jeito errado e o jeito certo, com cortes rápidos e reação na câmera."},
        {"titulo": f"Perguntas e respostas sobre {tema}", "descricao": "Responda 3 dúvidas frequentes do público, uma por corte, olhando para a câmera."},
    ]
    roteiros = [
        {
            "titulo": f"Roteiro — {tema} em 30 segundos",
            "duracao": "30 segundos",
            "passos": [
                "0–3s (gancho): 'Você também erra nisso quando o assunto é " + tema + "? Fica até o fim.'",
                "3–12s: mostre o problema com um exemplo do dia a dia.",
                "12–24s: explique a solução em 2 passos simples.",
                "24–30s (CTA): 'Salva esse vídeo e me segue para a parte 2.'",
            ],
        },
        {
            "titulo": f"Roteiro — 3 erros em {tema}",
            "duracao": "45 segundos",
            "passos": [
                "0–3s (gancho): '3 erros que te fazem perder tempo com " + tema + ".'",
                "3–15s: erro 1, com exemplo rápido na tela.",
                "15–27s: erro 2, com exemplo rápido na tela.",
                "27–39s: erro 3 e o jeito certo de fazer.",
                "39–45s (CTA): 'Comenta ERROS que eu te mando o resumo.'",
            ],
        },
    ]

    return {
        "legendas": legendas,
        "ideias_reels": ideias_reels,
        "hashtags": hashtags,
        "roteiros": roteiros,
        "calendario": _calendario(tema, legendas),
        "fonte": "local",
        "tom_usado": tom,
    }
