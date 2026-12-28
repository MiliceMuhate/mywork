// O ShipFast define VITE_API_URL no build (/api).
const BASE = import.meta.env.VITE_API_URL ?? '/api'

// As imagens enviadas são guardadas como /images/...; as externas têm o endereço completo.
export const imageSrc = (url) => (url?.startsWith('/') ? BASE + url : url)

export async function api(path, method = 'GET', body) {
  const isFile = body instanceof Blob
  let response
  try {
    response = await fetch(`${BASE}${path}`, {
      method,
      headers: body && !isFile ? { 'Content-Type': 'application/json' } : undefined,
      body: body && !isFile ? JSON.stringify(body) : body,
    })
  } catch {
    throw new Error('Sem ligação ao servidor. Tenta de novo.')
  }
  const data = response.status === 204 ? null : await response.json().catch(() => null)
  if (!response.ok) {
    const detail = data?.detail
    const message = typeof detail === 'string' ? detail
      : Array.isArray(detail) ? `Verifica o campo "${LABELS[detail[0].loc[1]] ?? detail[0].loc[1]}".`
      : 'O servidor não respondeu como esperado. Tenta de novo.'
    throw Object.assign(new Error(message), { status: response.status })
  }
  return data
}

const LABELS = {
  title: 'Nome', description: 'Descrição', stack: 'Tecnologias',
  company: 'Nome da empresa', live_url: 'Link de produção', github_url: 'Link do código', image_url: 'Imagem',
}
