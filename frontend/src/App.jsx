import { useEffect, useState } from 'react'
import './App.css'

function copyText(text, setCopied) {
  navigator.clipboard?.writeText(text).then(() => {
    setCopied(text.slice(0, 20))
    setTimeout(() => setCopied(''), 1500)
  })
}

export default function App() {
  const [tema, setTema] = useState('')
  const [tom, setTom] = useState('descontraído')
  const [publico, setPublico] = useState('')
  const [provider, setProvider] = useState('auto')
  const [apiKey, setApiKey] = useState('')
  const [loading, setLoading] = useState(false)
  const [error, setError] = useState('')
  const [result, setResult] = useState(null)
  const [history, setHistory] = useState([])
  const [copied, setCopied] = useState('')

  async function loadHistory() {
    try {
      const res = await fetch('/api/geracoes')
      const data = await res.json()
      setHistory(data.geracoes || [])
    } catch { /* back-end pode não estar rodando */ }
  }
  useEffect(() => { loadHistory() }, [])

  async function generate(e) {
    e.preventDefault()
    if (tema.trim().length < 3) { setError('Informe um assunto.'); return }
    setLoading(true); setError(''); setResult(null)
    try {
      const res = await fetch('/api/generate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ tema, tom, publico, provider, api_key: apiKey }),
      })
      const data = await res.json()
      if (!res.ok) throw new Error(data.detail || 'Erro ao gerar.')
      setResult(data)
      loadHistory()
    } catch (err) {
      setError(err.message)
    } finally {
      setLoading(false)
    }
  }

  return (
    <div className="page">
      <header className="hero">
        <h1>Gerador de Posts para Redes Sociais</h1>
        <p>Informe o assunto e a IA cria legendas, ideias de Reels, hashtags, roteiros e o calendário da semana.</p>
      </header>

      <main>
        <form className="card form" onSubmit={generate}>
          <label>
            Assunto
            <input value={tema} onChange={(e) => setTema(e.target.value)}
              placeholder="Ex.: barbearia em Recife, cuidados com o cabelo, como vender no Instagram..." />
          </label>
          <div className="row">
            <label>
              Tom
              <select value={tom} onChange={(e) => setTom(e.target.value)}>
                <option value="descontraído">Descontraído</option>
                <option value="profissional">Profissional</option>
                <option value="engraçado">Engraçado</option>
                <option value="motivacional">Motivacional</option>
                <option value="educativo">Educativo</option>
              </select>
            </label>
            <label>
              Público (opcional)
              <input value={publico} onChange={(e) => setPublico(e.target.value)}
                placeholder="Ex.: donos de barbearia, mães, jovens de 18 a 25 anos" />
            </label>
          </div>
          <div className="row">
            <label>
              IA
              <select value={provider} onChange={(e) => setProvider(e.target.value)}>
                <option value="auto">Automática (Gemini / Claude / local)</option>
                <option value="gemini">Gemini</option>
                <option value="claude">Claude</option>
                <option value="local">Só gerador local (sem IA)</option>
              </select>
            </label>
            <label>
              Chave de API (opcional, não é salva)
              <input type="password" value={apiKey} onChange={(e) => setApiKey(e.target.value)}
                placeholder="GEMINI_API_KEY ou ANTHROPIC_API_KEY" />
            </label>
          </div>
          <button type="submit" disabled={loading}>
            {loading ? 'Gerando...' : 'Gerar posts'}
          </button>
          {error && <p className="error">{error}</p>}
          {copied && <p className="ok">Copiado!</p>}
          <p className="muted">Sem chave de IA, o gerador local funciona sozinho.</p>
        </form>

        {result && (
          <div className="result">
            <section className="card">
              <h2>Tema: {result.tema}</h2>
              <p className="muted">Fonte: {result.fonte} · Tom: {result.tom}</p>
            </section>

            <section className="card">
              <h3>Legendas para Instagram</h3>
              {result.legendas?.map((leg, i) => (
                <div className="block" key={i}>
                  <p style={{ whiteSpace: 'pre-line' }}>{leg}</p>
                  <button type="button" onClick={() => copyText(leg, setCopied)}>Copiar legenda {i + 1}</button>
                </div>
              ))}
            </section>

            <section className="card">
              <h3>Ideias de vídeos para Reels</h3>
              <ul>
                {result.ideias_reels?.map((r, i) => (
                  <li key={i}><strong>{r.titulo}</strong> — {r.descricao}</li>
                ))}
              </ul>
            </section>

            <section className="card">
              <h3>Hashtags relevantes</h3>
              <div className="chips">{result.hashtags?.map((h, i) => <span className="chip" key={i}>{h}</span>)}</div>
              <button type="button" onClick={() => copyText((result.hashtags || []).join(' '), setCopied)}>Copiar hashtags</button>
            </section>

            <section className="card">
              <h3>Roteiros para vídeos</h3>
              {result.roteiros?.map((r, i) => (
                <div className="block" key={i}>
                  <h4>{r.titulo} ({r.duracao})</h4>
                  <ol>{r.passos?.map((p, j) => <li key={j}>{p}</li>)}</ol>
                </div>
              ))}
            </section>

            <section className="card">
              <h3>Calendário de publicações — 7 dias</h3>
              <table>
                <thead><tr><th>Dia</th><th>Data</th><th>Formato</th><th>Hora</th><th>Assunto</th></tr></thead>
                <tbody>
                  {result.calendario?.map((c, i) => (
                    <tr key={i}><td>{c.dia}</td><td>{c.data}</td><td>{c.formato}</td><td>{c.horario}</td><td>{c.assunto}</td></tr>
                  ))}
                </tbody>
              </table>
            </section>
          </div>
        )}

        {history.length > 0 && (
          <section className="card">
            <h3>Gerações anteriores</h3>
            <ul>
              {history.slice(0, 10).map((g) => (
                <li key={g.id}>{g.tema} — {g.criado_em?.slice(0, 10)} — fonte: {g.fonte}</li>
              ))}
            </ul>
          </section>
        )}
      </main>
      <footer>React + JavaScript + Python/FastAPI + Gemini/Claude — IA, automação e aplicações.</footer>
    </div>
  )
}
