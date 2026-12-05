"""API FastAPI - Inventário Cíclico Simulado.  Rodar: uvicorn app.main:app --reload"""
from typing import Optional
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from .service import Estoque
from .ml import ModeloRisco

app = FastAPI(title="API de Inventário Cíclico Simulado",
              description="Dados 100% fictícios. Prioriza auditoria por impacto.")
estoque = Estoque()
modelo = ModeloRisco()


class SimulacaoIn(BaseModel):
    n_itens: int = Field(200, ge=1, le=5000)
    seed: int = 42
    gerar_contagens: bool = True


class ContagemIn(BaseModel):
    item_id: str
    saldo_contado: int = Field(..., ge=0)


@app.post("/inventories/simulate")
def simular(body: SimulacaoIn = SimulacaoIn()):
    n = estoque.simular(body.n_itens, body.seed, body.gerar_contagens)
    return {"itens_gerados": n, **estoque.dashboard()}


@app.post("/counts")
def registrar(body: ContagemIn):
    if body.item_id not in estoque.itens:
        raise HTTPException(404, "item_id não encontrado")
    return estoque.registrar_contagem(body.item_id, body.saldo_contado)


@app.get("/divergences")
def divergencias(sku: Optional[str] = None, endereco: Optional[str] = None,
                 warehouse: Optional[str] = None, limite: int = 50):
    return estoque.divergencias(sku, endereco, warehouse, limite)


@app.get("/dashboard")
def dashboard():
    return estoque.dashboard()


@app.post("/model/train")
def treinar():
    """Treina o modelo de risco com as contagens já registradas."""
    try:
        return modelo.treinar(estoque.contagens.values())
    except ValueError as e:
        raise HTTPException(400, str(e))


@app.get("/predictions")
def predicoes(limite: int = 50):
    """Fila preditiva: itens com maior impacto ESPERADO na próxima contagem."""
    try:
        return modelo.prever(estoque.itens.values(), limite)
    except RuntimeError as e:
        raise HTTPException(409, str(e))
