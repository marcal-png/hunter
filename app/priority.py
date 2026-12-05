"""Regra de prioridade e indicadores."""


def calcular_prioridade(saldo_esperado, saldo_contado, valor_unitario, criticidade):
    divergencia = saldo_contado - saldo_esperado
    impacto_usd = abs(divergencia) * valor_unitario
    score = impacto_usd * criticidade  # |divergência| × valor unitário × criticidade
    return divergencia, round(impacto_usd, 2), round(score, 2)


def faixa(score, p90, p60):
    if score >= p90:
        return "CRÍTICA"
    if score >= p60:
        return "ALTA"
    return "NORMAL"


def dashboard(itens, contagens):
    contados = len(contagens)
    corretos = sum(1 for c in contagens if c["divergencia"] == 0)
    abertas = [c for c in contagens if c["divergencia"] != 0 and c.get("status") != "resolvida"]
    return {
        "itens_total": len(itens),
        "itens_contados": contados,
        "acuracia_pct": round(100 * corretos / contados, 2) if contados else None,
        "divergencias_abertas": len(abertas),
        "impacto_estimado_usd": round(sum(c["impacto_usd"] for c in abertas), 2),
        "falta_usd": round(sum(c["impacto_usd"] for c in abertas if c["divergencia"] < 0), 2),
        "sobra_usd": round(sum(c["impacto_usd"] for c in abertas if c["divergencia"] > 0), 2),
    }
