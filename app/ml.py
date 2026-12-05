"""Modelo preditivo: probabilidade de um endereço/item divergir na próxima contagem."""
from datetime import date

CAT = ["categoria", "warehouse", "tipo_tratativa", "flag_movimentacao", "cobertura"]
NUM = ["criticidade", "valor_unitario", "saldo_esperado", "dias_sem_contar"]


def _features(item, hoje=None):
    hoje = hoje or date.today()
    f = {k: item[k] for k in CAT + ["criticidade", "valor_unitario", "saldo_esperado"]}
    f["dias_sem_contar"] = (hoje - date.fromisoformat(item["dia_ultima_contagem"])).days
    return f


class ModeloRisco:
    def __init__(self):
        self.pipe = None
        self.metricas = {}

    def treinar(self, contagens):
        import pandas as pd
        from sklearn.compose import ColumnTransformer
        from sklearn.ensemble import GradientBoostingClassifier
        from sklearn.metrics import roc_auc_score, average_precision_score
        from sklearn.model_selection import train_test_split
        from sklearn.pipeline import Pipeline
        from sklearn.preprocessing import OneHotEncoder

        rows = list(contagens)
        if len(rows) < 100:
            raise ValueError("Poucos dados: simule ao menos 100 itens com contagens.")
        X = pd.DataFrame([_features(r) for r in rows])
        y = pd.Series([int(r["divergencia"] != 0) for r in rows])
        if y.nunique() < 2:
            raise ValueError("Só existe uma classe (todas OK ou todas divergentes).")
        Xtr, Xte, ytr, yte = train_test_split(X, y, test_size=0.25, random_state=7, stratify=y)
        pre = ColumnTransformer([("cat", OneHotEncoder(handle_unknown="ignore"), CAT)],
                                remainder="passthrough")
        self.pipe = Pipeline([("pre", pre), ("clf", GradientBoostingClassifier(random_state=7))])
        self.pipe.fit(Xtr, ytr)
        p = self.pipe.predict_proba(Xte)[:, 1]
        self.metricas = {
            "auc_roc_teste": round(float(roc_auc_score(yte, p)), 3),
            "avg_precision_teste": round(float(average_precision_score(yte, p)), 3),
            "taxa_base_divergencia": round(float(y.mean()), 3),
            "n_treino": len(Xtr), "n_teste": len(Xte),
        }
        return self.metricas

    def prever(self, itens, limite=50):
        """Fila PREDITIVA: risco × saldo × valor × criticidade (impacto esperado, proxy)."""
        import pandas as pd
        if self.pipe is None:
            raise RuntimeError("Modelo não treinado. Chame POST /model/train.")
        itens = list(itens)
        proba = self.pipe.predict_proba(pd.DataFrame([_features(i) for i in itens]))[:, 1]
        out = []
        for it, pr in zip(itens, proba):
            esperado = pr * it["saldo_esperado"] * it["valor_unitario"] * it["criticidade"]
            out.append({"item_id": it["item_id"], "sku": it["sku"], "endereco": it["endereco"],
                        "warehouse": it["warehouse"], "titulo": it["titulo"],
                        "prob_divergencia": round(float(pr), 3),
                        "score_previsto": round(float(esperado), 2)})
        out.sort(key=lambda r: r["score_previsto"], reverse=True)
        for pos, r in enumerate(out, 1):
            r["posicao_fila"] = pos
        return out[:limite]
