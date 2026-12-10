# Gerador Automático de Posts para Redes Sociais

Informe um assunto e a IA cria materiais para redes sociais:
legendas para Instagram, ideias de vídeos para Reels, hashtags
relevantes, roteiros para vídeos e um calendário de publicações.

## O que demonstra
- Integração com IA (Gemini ou Claude, com gerador local de fallback)
- Desenvolvimento de aplicações (React + FastAPI)
- Automação (um assunto vira uma semana inteira de conteúdo)

## Tecnologias
- **Front-end:** React + Vite, JavaScript
- **Back-end:** Python + FastAPI
- **IA:** Gemini (`gemini-2.5-flash`) ou Claude (`claude-sonnet-4-5`)

## Como rodar

```bash
# Back-end
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn backend.main:app --reload --port 8000

# Front-end (outro terminal)
cd frontend
npm install
npm run dev
```

Abra http://localhost:5173 (o Vite redireciona `/api` para o back-end na porta 8000).

## Chave de IA (opcional)

Sem chave, o **gerador local** funciona sozinho: modelos prontos a partir
do tema, com hashtags, roteiros e calendário. Com chave, a IA gera textos
mais originais para o tema.

```bash
cp .env.example .env
# edite o .env com GEMINI_API_KEY ou ANTHROPIC_API_KEY
```

Também dá para colar a chave no formulário, só para aquela geração —
ela **não é salva em disco**.

## API

| Método | Rota | O que faz |
|---|---|---|
| GET | `/api/health` | Saúde do serviço |
| POST | `/api/generate` | Gera o conteúdo (JSON: `tema`, `tom`, `publico`, `provider`, `api_key`) |
| GET | `/api/geracoes` | Lista gerações salvas |
| GET | `/api/geracoes/{id}` | Uma geração salva |

Documentação interativa: http://localhost:8000/docs

## Exemplo de uso

Tema: `barbearia em Recife`
Tom: `descontraído`
Público: `homens de 18 a 35 anos`

Resultado: 3 legendas, 4 ideias de Reels, hashtags, 2 roteiros
e um calendário de 7 dias com formato e horário de cada post.

## Estrutura

```
backend/
  main.py        # FastAPI: rotas e salvamento das gerações
  generator.py   # gerador local: legendas, hashtags, roteiros, calendário
  ai_client.py   # Gemini / Claude (JSON estruturado)
frontend/        # React + Vite: formulário, resultado, copiar, histórico
data/
  geracoes/      # gerações salvas em JSON
```
