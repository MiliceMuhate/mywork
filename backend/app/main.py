from contextlib import asynccontextmanager
from typing import Annotated, Literal

from fastapi import Cookie, Depends, FastAPI, HTTPException, Path, Request, Response
from fastapi.responses import FileResponse
from pydantic import AfterValidator, BaseModel, ConfigDict, HttpUrl, StringConstraints, TypeAdapter, ValidationInfo, field_validator
from sqlalchemy import select
from sqlalchemy.orm import Session

from . import auth, images
from .config import COOKIE_SECURE, UPLOADS
from .db import Project, get_db, init_db


@asynccontextmanager
async def lifespan(_: FastAPI):
    init_db()
    yield


# As rotas não levam /api: em produção o Nginx do ShipFast remove o prefixo.
app = FastAPI(title="Portfólio", lifespan=lifespan)

# HttpUrl só aceita http(s), o que impede links javascript: na página pública.
_http_url = TypeAdapter(HttpUrl)
Url = Annotated[str, AfterValidator(lambda value: str(_http_url.validate_python(value)))]
Image = Annotated[
    str, AfterValidator(lambda value: value if images.PATH_RE.fullmatch(value) else str(_http_url.validate_python(value)))
]
Tag = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=30)]


class ProjectIn(BaseModel):
    title: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)]
    description: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=600)]
    stack: list[Tag] = []
    company: Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=80)] | None = None
    live_url: Url
    github_url: Url | Literal[""]
    image_url: Image | None = None

    @field_validator("github_url")
    @classmethod
    def personal_needs_code(cls, value: str, info: ValidationInfo) -> str:
        if not value and not info.data.get("company"):
            raise ValueError("Os projetos pessoais precisam do link do código.")
        return value


class ProjectOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)
    id: int
    title: str
    description: str
    stack: list[str]
    company: str | None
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


def discard_image(db: Session, path: str | None) -> None:
    """Apaga a imagem se nenhum projeto a usar (duas iguais partilham o ficheiro)."""
    if path and db.scalar(select(Project.id).where(Project.image_url == path).limit(1)) is None:
        images.delete(path)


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
    old_image = project.image_url
    for field, value in body.model_dump().items():
        setattr(project, field, value)
    db.commit()
    discard_image(db, old_image)
    return project


@app.delete("/projects/{project_id}", status_code=204, dependencies=admin_only)
def delete_project(project_id: int, db: Db):
    project = find(db, project_id)
    image = project.image_url
    db.delete(project)
    db.commit()
    discard_image(db, image)


@app.post("/images", status_code=201, dependencies=admin_only)
async def upload_image(request: Request):
    return {"image_url": await images.save(request)}


@app.get("/images/{name}")
def get_image(name: Annotated[str, Path(pattern=f"^{images.NAME}$")]):
    file = UPLOADS / name
    if not file.is_file():
        raise HTTPException(404, "Imagem não encontrada.")
    return FileResponse(file, headers={
        "Cache-Control": "public, max-age=31536000, immutable", "X-Content-Type-Options": "nosniff",
    })
