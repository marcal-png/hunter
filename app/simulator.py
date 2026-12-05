"""Gerador de base 100% FICTÍCIA para inventário cíclico (nenhum dado real)."""
import random
import uuid
from datetime import date, timedelta

CATEGORIAS = {
    # categoria: (faixa de preço USD, criticidade 1-5)
    "Eletrônicos": ((15, 400), 5),
    "Beleza": ((3, 40), 2),
    "Bebê": ((5, 60), 3),
    "Casa": ((4, 80), 2),
    "Ferramentas": ((8, 120), 3),
    "Informática": ((10, 600), 5),
    "Alimentos": ((2, 25), 4),
}
PRODUTOS = {
    "Eletrônicos": ["Fone Bluetooth", "Caixa de Som", "Carregador Turbo", "Smartwatch"],
    "Beleza": ["Shampoo 300ml", "Hidratante Facial", "Escova Elétrica", "Perfume 50ml"],
    "Bebê": ["Fralda Tam G", "Lenço Umedecido", "Mamadeira 260ml", "Banheira Dobrável"],
    "Casa": ["Luva Térmica", "Filtro de Água", "Tapete Higiênico", "Organizador"],
    "Ferramentas": ["Chave Elétrica", "Kit Chaves", "Trena 5m", "Furadeira Compacta"],
    "Informática": ["Pen Drive 64GB", "Mouse Sem Fio", "Teclado Mecânico", "SSD 480GB"],
    "Alimentos": ["Castanhas 200g", "Café Torrado", "Barra Proteica", "Azeite 500ml"],
}
WAREHOUSES = ["WH01", "WH02", "WH03", "WH04"]
CADS = [f"CAD{n:02d}" for n in range(1, 9)]
TIPOS = ["Interno", "Parceiro"]
STATUS_MOV = ["Movimentado", "Não Movimentado"]
COBERTURA = ["Cobre integral", "Cobre parcial"]


def _sku(rng):
    return "SK" + "".join(rng.choices("ABCDEFGHJKLMNPQRSTUVWXYZ0123456789", k=7))


def _endereco(rng):
    return f"R{rng.randint(0,3)}-{rng.randint(1,60):03d}-{rng.randint(1,200):03d}-{rng.randint(1,12):02d}"


def simular_inventario(n_itens=200, seed=42, hoje=None):
    """Retorna lista de dicts (uma linha por SKU/endereço) com saldo esperado."""
    rng = random.Random(seed)
    hoje = hoje or date.today()
    linhas = []
    for _ in range(n_itens):
        cat = rng.choice(list(CATEGORIAS))
        (pmin, pmax), crit = CATEGORIAS[cat]
        preco = round(rng.uniform(pmin, pmax), 2)
        linhas.append({
            "item_id": str(uuid.UUID(int=rng.getrandbits(128)))[:8],
            "sku": _sku(rng),
            "titulo": f"{rng.choice(PRODUTOS[cat])} {rng.choice(['Pro','Plus','Lite','Max'])}",
            "categoria": cat,
            "criticidade": crit,
            "valor_unitario": preco,
            "warehouse": rng.choice(WAREHOUSES),
            "cad_tratativa": rng.choice(CADS),
            "tipo_tratativa": rng.choice(TIPOS),
            "endereco": _endereco(rng),
            "saldo_esperado": rng.choice([1, 1, 2, 3, 5, 8, 12, 20, 40, 80]),
            "flag_movimentacao": rng.choices(STATUS_MOV, weights=[65, 35])[0],
            "cobertura": rng.choices(COBERTURA, weights=[75, 25])[0],
            "dia_ultima_contagem": (hoje - timedelta(days=rng.randint(1, 120))).isoformat(),
        })
    return linhas


def prob_divergencia(item, hoje=None):
    """Probabilidade fictícia de divergir. Embute um sinal para o ML aprender
    (itens movimentados, com cobertura parcial, sem contagem recente e de alto giro divergem mais)."""
    hoje = hoje or date.today()
    dias = (hoje - date.fromisoformat(item["dia_ultima_contagem"])).days
    p = 0.06
    p += 0.18 if item["flag_movimentacao"] == "Movimentado" else 0
    p += 0.12 if item["cobertura"] == "Cobre parcial" else 0
    p += 0.0020 * dias
    p += 0.0015 * min(item["saldo_esperado"], 80)
    p += 0.05 if item["tipo_tratativa"] == "Parceiro" else 0
    return min(p, 0.9)


def simular_contagem(item, rng):
    """Gera uma contagem fictícia: parte dos itens diverge (falta > sobra)."""
    esperado = item["saldo_esperado"]
    if rng.random() > prob_divergencia(item):
        return esperado
    delta = max(1, int(esperado * rng.choice([0.1, 0.25, 0.5, 1.0])))
    sinal = rng.choices([-1, 1], weights=[70, 30])[0]
    return max(0, esperado + sinal * delta)
