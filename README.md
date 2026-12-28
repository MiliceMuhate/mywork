# Portfólio

Página pública com os meus projetos (link de produção e código) e uma área `/admin`, protegida por password, para os gerir.

React + Vite em `frontend/`, FastAPI + SQLite em `backend/`. Deploy com o ShipFast.

## Desenvolvimento

Copia `.env.example` para `.env` e preenche-o. Depois (PowerShell, na raiz do projeto):

```powershell
python -m venv backend/.venv
backend/.venv/Scripts/python -m pip install -r backend/requirements-dev.txt
backend/.venv/Scripts/python -m uvicorn app.main:app --app-dir backend --reload
```

Noutro terminal:

```powershell
cd frontend
npm install
npm run dev
```

Site em http://localhost:5173, administração em http://localhost:5173/admin.

Testes: `cd backend; .venv/Scripts/python -m pytest`

O nome, a apresentação e os contactos estão em `frontend/src/profile.js`.

## Produção (ShipFast)

1. Faz push deste repositório para o GitHub.
2. No painel, **Novo projeto**: indica o repositório e a branch, com frontend e backend ativos. O resto fica em automático.
3. Em **Variáveis do backend**, define `ADMIN_PASSWORD` com pelo menos 12 caracteres. Sem ela, o backend não arranca.
4. **Publicar**. Cada `git push` seguinte faz deploy sozinho.

O ShipFast cria `SECRET_KEY` e `DATABASE_URL`. Os projetos ficam em `/data/app.db` e as imagens em `/data/uploads`; ambos se mantêm entre deploys e entram no backup diário.

Usa um domínio ou o endereço automático, ambos com HTTPS. O acesso por IP não tem HTTPS e envia a password sem cifra.
