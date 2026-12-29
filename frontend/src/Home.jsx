import { useEffect, useState } from 'react'
import { api, imageSrc } from './api.js'
import { profile } from './profile.js'

const contacts = [
  profile.email && { label: 'Email', href: `mailto:${profile.email}` },
  profile.linkedin && { label: 'LinkedIn', href: profile.linkedin },
  profile.github && { label: 'GitHub', href: profile.github },
].filter(Boolean)

function codeLabel(url) {
  const host = new URL(url).hostname
  if (host.endsWith('github.com')) return 'Ver no GitHub'
  if (host.endsWith('gitlab.com')) return 'Ver no GitLab'
  return 'Ver o código'
}

function Cover({ project }) {
  const [failed, setFailed] = useState(false)
  const hasImage = project.image_url && !failed
  return (
    <a className={`cover ${hasImage ? 'photo' : `tone${project.id % 4}`}`} href={project.live_url} target="_blank" rel="noreferrer" tabIndex={-1} aria-hidden="true">
      {hasImage
        ? <img src={imageSrc(project.image_url)} alt="" loading="lazy" onError={() => setFailed(true)} />
        : <span>{project.title}</span>}
    </a>
  )
}

function Project({ project }) {
  return (
    <article>
      <Cover project={project} />
      <div className="info">
        <div>
          <p className="kind">{project.company ? `Projeto de empresa: ${project.company}` : 'Projeto pessoal'}</p>
          <h2>{project.title}</h2>
        </div>
        <p>{project.description}</p>
        {project.stack.length > 0 && <p className="stack">{project.stack.join(', ')}</p>}
        <div className="actions">
          <a className="button" href={project.live_url} target="_blank" rel="noreferrer" aria-label={`Abrir ${project.title} em produção`}>Abrir projeto</a>
          {project.github_url && (
            <a className="button quiet" href={project.github_url} target="_blank" rel="noreferrer" aria-label={`${codeLabel(project.github_url)}: ${project.title}`}>{codeLabel(project.github_url)}</a>
          )}
        </div>
      </div>
    </article>
  )
}

export default function Home() {
  const [projects, setProjects] = useState(null)
  const [error, setError] = useState('')

  function load() {
    setError('')
    api('/projects').then(setProjects, (e) => setError(e.message))
  }
  useEffect(load, [])

  return (
    <>
      <header className="hero">
        <h1>{profile.name}</h1>
        <div>
          <p>{profile.intro}</p>
          {contacts.length > 0 && (
            <nav aria-label="Contactos">
              {contacts.map((c) => <a key={c.label} href={c.href} target="_blank" rel="noreferrer">{c.label}</a>)}
            </nav>
          )}
        </div>
      </header>
      <main className="projects" aria-busy={!projects && !error}>
        {error && <div className="notice" role="alert"><p>{error}</p><button onClick={load}>Tentar de novo</button></div>}
        {!projects && !error && <p className="notice">A carregar projetos…</p>}
        {projects?.length === 0 && <p className="notice">Os primeiros projetos chegam em breve.</p>}
        {projects?.map((p) => <Project key={p.id} project={p} />)}
      </main>
    </>
  )
}
