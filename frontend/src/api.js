// O ShipFast define VITE_API_URL no build (/api).
const BASE = import.meta.env.VITE_API_URL ?? '/api'

export async function api(path, method = 'GET', body) {
  let response
  try {
    response = await fetch(`${BASE}${path}`, {
      method,
      headers: body ? { 'Content-Type': 'application/json' } : undefined,
      body: body ? JSON.stringify(body) : undefined,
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
  live_url: 'Link de produção', github_url: 'Link do código', image_url: 'Imagem',
}
