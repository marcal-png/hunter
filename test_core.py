import os, tempfile, unittest
from app.priority import calcular_prioridade
from app.service import Estoque


class T(unittest.TestCase):
    def setUp(self):
        self.e = Estoque(os.path.join(tempfile.mkdtemp(), "t.db"))
        self.e.simular(300, seed=1)

    def test_formula(self):
        self.assertEqual(calcular_prioridade(10, 7, 20.0, 5), (-3, 60.0, 300.0))

    def test_fila_ordenada(self):
        s = [d["score_prioridade"] for d in self.e.divergencias(limite=1000)]
        self.assertEqual(s, sorted(s, reverse=True))

    def test_contagem_manual_e_persistencia(self):
        it = next(iter(self.e.itens.values()))
        r = self.e.registrar_contagem(it["item_id"], it["saldo_esperado"])
        self.assertEqual(r["divergencia"], 0)
        e2 = Estoque(self.e.con.execute("PRAGMA database_list").fetchone()[2])
        self.assertEqual(len(e2.contagens), 300)

    def test_acuracia(self):
        d = self.e.dashboard()
        self.assertTrue(0 < d["acuracia_pct"] < 100)


if __name__ == "__main__":
    unittest.main()
