"""Gera data/base_simulada.csv (planilha fictícia no formato da imagem)."""
import csv, json
from app.service import Estoque

e = Estoque(); e.simular(1000, seed=42)
campos = ["cad_tratativa","tipo_tratativa","warehouse","item_id","sku","titulo","categoria",
          "criticidade","valor_unitario","endereco","flag_movimentacao","cobertura",
          "dia_ultima_contagem","saldo_esperado","saldo_contado","divergencia",
          "impacto_usd","score_prioridade","status"]
with open("data/base_simulada.csv","w",newline="",encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=campos, extrasaction="ignore"); w.writeheader()
    w.writerows(sorted(e.contagens.values(), key=lambda c: -c["score_prioridade"]))
json.dump(e.dashboard(), open("data/dashboard_exemplo.json","w"), indent=2, ensure_ascii=False)
print(e.dashboard())
for c in e.divergencias(limite=5):
    print(c["posicao_fila"], c["faixa"], c["sku"], c["endereco"], c["divergencia"], c["score_prioridade"])
