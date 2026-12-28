from contextlib import asynccontextmanager
from typing import Annotated

from fastapi import Cookie, Depends, FastAPI, HTTPException, Request, Response
from pydantic import AfterValidator, BaseModel, ConfigDict, HttpUrl, StringConstraints, TypeAdapter
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import auth
from .config import COOKIE_SECURE
from .db import Base, Project, engine, get_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(engine)
    yield


# As rotas não levam /api: em produção o Nginx do ShipFast remove o prefixo.
app = FastAPI(title="Portfólio", lifespan=lifespan)

# HttpUrl só aceita http(s), o que impede links javascript: na página pública.
_http_url = TypeAdapter(HttpUrl)
Url = Annotated[str, AfterValidator(lambda value: str(_http_url.validate_python(value)))]
Tag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=30)]


class ProjectIn(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=600)]
    stack: list[Tag] = []
    live_url: Url
    github_url: Url
    image_url: Url | None = None


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    stack: list[str]
    live_url: str
    github_url: str
    image_url: str | None


class Login(BaseModel):
    password: str


Db = Annotated[Session, Depends(get_db)]
admin_only = [Depends(auth.require_admin)]


def find(db: Session, project_id: int) -> Project:
    project = db.get(Project, project_id)
    if project is None:
        raise HTTPException(404, "Projeto não encontrado.")
    return project


@app.get("/health")
def health():
    return {"ok": True}


@app.get("/session")
def session_status(session: str | None = Cookie(default=None)):
    return {"admin": auth.is_valid(session)}


@app.post("/login", status_code=204)
def login(body: Login, request: Request, response: Response):
    # X-Real-IP é escrito pelo Nginx; o X-Forwarded-For pode ser forjado pelo visitante.
    client = request.headers.get("x-real-ip") or (request.client.host if request.client else "")
    auth.check_password(body.password, client)
    response.set_cookie(
        auth.COOKIE, auth.create_token(), max_age=auth.SESSION_SECONDS,
        httponly=True, secure=COOKIE_SECURE, samesite="strict",
    )


@app.post("/logout", status_code=204)
def logout(response: Response):
    response.delete_cookie(auth.COOKIE)


@app.get("/projects", response_model=list[ProjectOut])
def list_projects(db: Db):
    return db.scalars(select(Project).order_by(Project.id.desc())).all()


@app.post("/projects", response_model=ProjectOut, status_code=201, dependencies=admin_only)
def create_project(body: ProjectIn, db: Db):
    project = Project(**body.model_dump())
    db.add(project)
    db.commit()
    return project


@app.put("/projects/{project_id}", response_model=ProjectOut, dependencies=admin_only)
def update_project(project_id: int, body: ProjectIn, db: Db):
    project = find(db, project_id)
    for field, value in body.model_dump().items():
        setattr(project, field, value)
    db.commit()
    return project


@app.delete("/projects/{project_id}", status_code=204, dependencies=admin_only)
def delete_project(project_id: int, db: Db):
    db.delete(find(db, project_id))
    db.commit()
