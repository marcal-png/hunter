"""Persistência SQLite (stdlib). Arquivo: data/inventario.db"""
import os
import sqlite3

DB_PATH = os.environ.get("INVENTARIO_DB", os.path.join(os.path.dirname(__file__), "..", "data", "inventario.db"))

COLS_ITEM = ["item_id", "sku", "titulo", "categoria", "criticidade", "valor_unitario", "warehouse",
             "cad_tratativa", "tipo_tratativa", "endereco", "saldo_esperado", "flag_movimentacao",
             "cobertura", "dia_ultima_contagem"]
COLS_CONT = ["item_id", "saldo_contado", "divergencia", "impacto_usd", "score_prioridade", "status"]


def conectar(path=None):
    con = sqlite3.connect(path or DB_PATH, check_same_thread=False)
    con.row_factory = sqlite3.Row
    con.executescript("""
    CREATE TABLE IF NOT EXISTS itens (
      item_id TEXT PRIMARY KEY, sku TEXT, titulo TEXT, categoria TEXT, criticidade INTEGER,
      valor_unitario REAL, warehouse TEXT, cad_tratativa TEXT, tipo_tratativa TEXT, endereco TEXT,
      saldo_esperado INTEGER, flag_movimentacao TEXT, cobertura TEXT, dia_ultima_contagem TEXT);
    CREATE TABLE IF NOT EXISTS contagens (
      item_id TEXT PRIMARY KEY REFERENCES itens(item_id), saldo_contado INTEGER, divergencia INTEGER,
      impacto_usd REAL, score_prioridade REAL, status TEXT);
    CREATE INDEX IF NOT EXISTS ix_itens_sku ON itens(sku);
    CREATE INDEX IF NOT EXISTS ix_itens_end ON itens(endereco);
    """)
    return con


def limpar(con):
    con.executescript("DELETE FROM contagens; DELETE FROM itens;")
    con.commit()


def salvar_item(con, it):
    con.execute(f"INSERT OR REPLACE INTO itens VALUES ({','.join('?'*len(COLS_ITEM))})",
                [it[c] for c in COLS_ITEM])


def salvar_contagem(con, c):
    con.execute(f"INSERT OR REPLACE INTO contagens VALUES ({','.join('?'*len(COLS_CONT))})",
                [c[k] for k in COLS_CONT])


def carregar(con):
    itens = {r["item_id"]: dict(r) for r in con.execute("SELECT * FROM itens")}
    contagens = {}
    for r in con.execute("SELECT * FROM contagens"):
        r = dict(r)
        contagens[r["item_id"]] = {**itens[r["item_id"]], **r}
    return itens, contagens
