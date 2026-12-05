"""Camada de serviço em memória (sem dependências externas)."""
import random
from .simulator import simular_inventario, simular_contagem
from .priority import calcular_prioridade, faixa, dashboard
from . import db


class Estoque:
    def __init__(self, db_path=None):
        self.con = db.conectar(db_path)
        self.itens, self.contagens = db.carregar(self.con)  # retoma o que já está salvo

    def simular(self, n_itens=200, seed=42, contar=True):
        self.itens = {i["item_id"]: i for i in simular_inventario(n_itens, seed)}
        self.contagens = {}
        db.limpar(self.con)
        for it in self.itens.values():
            db.salvar_item(self.con, it)
        if contar:
            rng = random.Random(seed + 1)
            for it in self.itens.values():
                self.registrar_contagem(it["item_id"], simular_contagem(it, rng), commit=False)
        self.con.commit()
        return len(self.itens)

    def registrar_contagem(self, item_id, saldo_contado, commit=True):
        it = self.itens[item_id]
        div, impacto, score = calcular_prioridade(
            it["saldo_esperado"], saldo_contado, it["valor_unitario"], it["criticidade"])
        self.contagens[item_id] = {
            **it, "saldo_contado": saldo_contado, "divergencia": div,
            "impacto_usd": impacto, "score_prioridade": score, "status": "aberta" if div else "ok",
        }
        db.salvar_contagem(self.con, self.contagens[item_id])
        if commit:
            self.con.commit()
        return self.contagens[item_id]

    def divergencias(self, sku=None, endereco=None, warehouse=None, limite=50):
        lista = [c for c in self.contagens.values() if c["divergencia"] != 0]
        if sku: lista = [c for c in lista if c["sku"] == sku]
        if endereco: lista = [c for c in lista if c["endereco"].startswith(endereco)]
        if warehouse: lista = [c for c in lista if c["warehouse"] == warehouse]
        lista.sort(key=lambda c: c["score_prioridade"], reverse=True)
        scores = sorted(c["score_prioridade"] for c in self.contagens.values() if c["divergencia"])
        p = lambda q: scores[int(len(scores) * q)] if scores else 0
        p90, p60 = p(0.9), p(0.6)
        for pos, c in enumerate(lista, 1):
            c["posicao_fila"] = pos
            c["faixa"] = faixa(c["score_prioridade"], p90, p60)
        return lista[:limite]

    def dashboard(self):
        return dashboard(list(self.itens.values()), list(self.contagens.values()))
