# API de Inventário Cíclico Simulado

> Dados 100% fictícios, sem informações operacionais reais.

**Problema:** hoje a priorização de auditorias pode demandar análise manual.
**Solução:** a API simula divergências de estoque e cria uma fila de auditoria baseada em impacto,
reduzindo o tempo de decisão e direcionando a auditoria aos itens mais relevantes.
Um modelo de ML adiciona uma fila **preditiva**: onde é mais provável (e mais caro) divergir na próxima contagem.

**Regra de prioridade (reativa):** `score = |contado − esperado| × valor_unitário × criticidade`
Faixas: CRÍTICA (top 10%), ALTA (60–90%), NORMAL.
**Fila preditiva:** `prob_divergência × saldo_esperado × valor_unitário × criticidade` (impacto esperado, proxy).

## Rodar
    pip install -r requirements.txt
    python exportar_csv.py                  # gera data/inventario.db + base_simulada.csv
    uvicorn app.main:app --reload           # docs em http://127.0.0.1:8000/docs
    streamlit run dashboard_streamlit.py    # dashboard visual
    python test_core.py                     # testes

## Endpoints
- `POST /inventories/simulate` {n_itens, seed, gerar_contagens}
- `POST /counts` {item_id, saldo_contado}
- `GET /divergences?sku=&endereco=&warehouse=&limite=`
- `GET /dashboard` → acurácia, divergências abertas, impacto estimado (falta/sobra)
- `POST /model/train` → treina o modelo (precisa de ≥100 contagens) e devolve AUC
- `GET /predictions?limite=` → fila preditiva

## Estrutura
- `app/simulator.py` base fictícia · `app/priority.py` regra e KPIs · `app/db.py` SQLite
- `app/service.py` regras de negócio · `app/ml.py` modelo · `app/main.py` API

## Honestidade sobre o modelo
A probabilidade de divergência é gerada por uma regra sintética (movimentação, cobertura parcial,
dias sem contar, saldo, tipo de tratativa) com ruído. O modelo (Gradient Boosting) aprende esse sinal
(AUC ≈ 0,63 no teste), então o resultado demonstra o **método**, não desempenho real.
Com dados reais, a validação teria que ser refeita.
