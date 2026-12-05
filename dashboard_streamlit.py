"""Dashboard visual. Rodar:  streamlit run dashboard_streamlit.py
Lê o SQLite (data/inventario.db). Gere os dados antes: python exportar_csv.py"""
import pandas as pd
import streamlit as st
from app import db
from app.ml import ModeloRisco
from app.priority import dashboard as kpis, faixa

st.set_page_config(page_title="Inventário Cíclico Simulado", layout="wide")
st.title("Inventário Cíclico Simulado — fila de auditoria por impacto")
st.caption("Dados 100% fictícios.")

con = db.conectar()
itens, contagens = db.carregar(con)
if not contagens:
    st.warning("Banco vazio. Rode `python exportar_csv.py` primeiro.")
    st.stop()

k = kpis(list(itens.values()), list(contagens.values()))
c1, c2, c3, c4 = st.columns(4)
c1.metric("Acurácia", f"{k['acuracia_pct']}%")
c2.metric("Divergências abertas", k["divergencias_abertas"])
c3.metric("Impacto estimado (USD)", f"{k['impacto_estimado_usd']:,.0f}")
c4.metric("Falta / Sobra (USD)", f"{k['falta_usd']:,.0f} / {k['sobra_usd']:,.0f}")

df = pd.DataFrame(contagens.values())
div = df[df["divergencia"] != 0].copy()
p90, p60 = div["score_prioridade"].quantile(0.9), div["score_prioridade"].quantile(0.6)
div["faixa"] = div["score_prioridade"].apply(lambda s: faixa(s, p90, p60))

st.sidebar.header("Filtros")
wh = st.sidebar.multiselect("Armazém", sorted(div["warehouse"].unique()))
cad = st.sidebar.multiselect("CAD tratativa", sorted(div["cad_tratativa"].unique()))
fx = st.sidebar.multiselect("Faixa", ["CRÍTICA", "ALTA", "NORMAL"])
busca = st.sidebar.text_input("SKU ou endereço")
if wh: div = div[div["warehouse"].isin(wh)]
if cad: div = div[div["cad_tratativa"].isin(cad)]
if fx: div = div[div["faixa"].isin(fx)]
if busca: div = div[div["sku"].str.contains(busca, case=False) | div["endereco"].str.contains(busca, case=False)]

a, b = st.columns(2)
a.subheader("Impacto (USD) por CAD")
a.bar_chart(div.groupby("cad_tratativa")["impacto_usd"].sum().sort_values(ascending=False))
b.subheader("Impacto (USD) por categoria")
b.bar_chart(div.groupby("categoria")["impacto_usd"].sum().sort_values(ascending=False))

st.subheader("Fila de auditoria (maior prioridade primeiro)")
cols = ["faixa", "cad_tratativa", "warehouse", "sku", "titulo", "endereco", "saldo_esperado",
        "saldo_contado", "divergencia", "impacto_usd", "score_prioridade"]
fila = div.sort_values("score_prioridade", ascending=False)[cols].reset_index(drop=True)
fila.index += 1
st.dataframe(fila, use_container_width=True)
st.download_button("Exportar CSV", fila.to_csv(index_label="posicao").encode("utf-8"), "fila_auditoria.csv")

st.divider()
st.subheader("Previsão: onde divergir na próxima contagem?")
if st.button("Treinar modelo e prever"):
    m = ModeloRisco()
    met = m.treinar(contagens.values())
    st.json(met)
    st.dataframe(pd.DataFrame(m.prever(itens.values(), 30)), use_container_width=True)
