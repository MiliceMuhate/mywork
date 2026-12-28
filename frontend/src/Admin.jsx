import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { api } from './api.js'

const EMPTY = { title: '', description: '', stack: '', live_url: '', github_url: '', image_url: '' }

function Login({ onLogin }) {
  const [password, setPassword] = useState('')
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    try {
      await api('/login', 'POST', { password })
      onLogin()
    } catch (e) {
      setError(e.message)
      setBusy(false)
    }
  }

  return (
    <form className="login" onSubmit={submit}>
      <h1>Administração</h1>
      <label>Password
        <input type="password" autoComplete="current-password" required autoFocus value={password} onChange={(e) => setPassword(e.target.value)} />
      </label>
      {error && <p className="error" role="alert">{error}</p>}
      <button disabled={busy}>Entrar</button>
    </form>
  )
}

function ProjectForm({ project, onSaved, onCancel, onError }) {
  const [form, setForm] = useState(project
    ? { ...project, stack: project.stack.join(', '), image_url: project.image_url ?? '' }
    : EMPTY)
  const [error, setError] = useState('')
  const [busy, setBusy] = useState(false)
  const field = (name) => ({ value: form[name], onChange: (e) => setForm({ ...form, [name]: e.target.value }) })

  async function submit(event) {
    event.preventDefault()
    setBusy(true)
    setError('')
    const body = {
      ...form,
      stack: form.stack.split(',').map((s) => s.trim()).filter(Boolean),
      image_url: form.image_url.trim() || null,
    }
    try {
      await (project ? api(`/projects/${project.id}`, 'PUT', body) : api('/projects', 'POST', body))
      setForm(EMPTY)
      onSaved()
    } catch (e) {
      setError(e.message)
      onError(e)
    } finally {
      setBusy(false)
    }
  }

  return (
    <form onSubmit={submit}>
      <h2>{project ? `Editar ${project.title}` : 'Adicionar projeto'}</h2>
      <label>Nome<input required maxLength={80} {...field('title')} /></label>
      <label>Descrição<textarea required maxLength={600} rows={4} {...field('description')} /></label>
      <label>Tecnologias, separadas por vírgulas<input placeholder="React, FastAPI, PostgreSQL" {...field('stack')} /></label>
      <label>Link de produção<input type="url" required placeholder="https://" {...field('live_url')} /></label>
      <label>Link do código (GitHub)<input type="url" required placeholder="https://github.com/" {...field('github_url')} /></label>
      <label>Link de uma imagem (opcional)<input type="url" placeholder="https://" {...field('image_url')} /></label>
      {error && <p className="error" role="alert">{error}</p>}
      <div className="actions">
        <button disabled={busy}>{project ? 'Guardar alterações' : 'Adicionar projeto'}</button>
        {project && <button type="button" className="quiet" onClick={onCancel}>Cancelar</button>}
      </div>
    </form>
  )
}

export default function Admin() {
  const [admin, setAdmin] = useState(null)
  const [projects, setProjects] = useState([])
  const [editing, setEditing] = useState(null)
  const [error, setError] = useState('')
  const top = useRef(null)

  function fail(e) {
    if (e.status === 401) setAdmin(false)
    else setError(e.message)
  }
  function load() {
    setError('')
    setEditing(null)
    api('/projects').then(setProjects, fail)
  }
  useEffect(() => {
    document.title = 'Administração'
    api('/session').then((s) => setAdmin(s.admin), (e) => { setError(e.message); setAdmin(false) })
  }, [])
  useEffect(() => { if (admin) load() }, [admin])

  async function remove(project) {
    if (!window.confirm(`Apagar "${project.title}"? Não dá para desfazer.`)) return
    try {
      await api(`/projects/${project.id}`, 'DELETE')
      load()
    } catch (e) { fail(e) }
  }
  function logout() {
    api('/logout', 'POST').then(() => setAdmin(false), fail)
  }

  if (admin === null) return null
  if (!admin) return <main className="admin">{error && <p className="error" role="alert">{error}</p>}<Login onLogin={() => setAdmin(true)} /></main>

  return (
    <main className="admin" ref={top}>
      <div className="bar">
        <h1>Os meus projetos</h1>
        <Link to="/">Ver página pública</Link>
        <button className="quiet" onClick={logout}>Sair</button>
      </div>
      {error && <p className="error" role="alert">{error}</p>}
      <div className="columns">
        <ProjectForm key={editing?.id ?? 'new'} project={editing} onSaved={load} onCancel={() => setEditing(null)} onError={(e) => e.status === 401 && fail(e)} />
        <section>
          <h2>Publicados ({projects.length})</h2>
          {projects.length === 0 && <p>Ainda não há projetos. Adiciona o primeiro no formulário.</p>}
          <ul>
            {projects.map((p) => (
              <li key={p.id}>
                <span>{p.title}</span>
                <button className="quiet" aria-label={`Editar ${p.title}`} onClick={() => { setEditing(p); top.current.scrollIntoView() }}>Editar</button>
                <button className="quiet danger" aria-label={`Apagar ${p.title}`} onClick={() => remove(p)}>Apagar</button>
              </li>
            ))}
          </ul>
        </section>
      </div>
    </main>
  )
}
