from fastapi import FastAPI, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from db import get_db
from models import Incidencia
from auth import router as auth_router
from deps import get_current_user

app = FastAPI(
    title="API Incidencias FastAPI",
    description="CRUD de incidencias + JWT",
    version="1.0.0"
)

app.include_router(auth_router)

# -----------------------------
# Modelos Pydantic
# -----------------------------
class IncidenciaCreate(BaseModel):
    titulo: str = Field(min_length=1, max_length=150)
    descripcion: str
    prioridad: str = Field(min_length=1, max_length=20)
    estado: str = Field(min_length=1, max_length=20)

class IncidenciaResponse(IncidenciaCreate):
    id: int
    class Config:
        from_attributes = True

# -----------------------------
# Endpoints públicos
# -----------------------------
@app.get("/")
def root():
    return {"ok": True, "mensaje": "API Incidencias lista. Ve a /docs"}

@app.get("/incidencias", response_model=list[IncidenciaResponse])
def listar_incidencias(db: Session = Depends(get_db)):
    return db.query(Incidencia).all()

# Endpoint protegido que devuelve info del token
@app.get("/usuario")
def obtener_usuario(usuario: str = Depends(get_current_user)):
    return {"usuario": usuario}

# -----------------------------
# Endpoints protegidos con JWT
# -----------------------------
@app.post("/incidencias", response_model=IncidenciaResponse, status_code=201)
def crear_incidencia(
    incidencia: IncidenciaCreate,
    db: Session = Depends(get_db),
    usuario: str = Depends(get_current_user)
):
    nueva = Incidencia(
        titulo=incidencia.titulo,
        descripcion=incidencia.descripcion,
        prioridad=incidencia.prioridad,
        estado=incidencia.estado
    )
    db.add(nueva)
    db.commit()
    db.refresh(nueva)
    return nueva