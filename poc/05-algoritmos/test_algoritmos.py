import unittest
from datetime import date, timedelta

from algoritmos import Atividade, Evidencia, agendar_revisao, estimar_habilidade, recomendar


HOJE = date(2026, 12, 1)


class TesteHabilidade(unittest.TestCase):
    def test_evidencia_insuficiente(self):
        resultado = estimar_habilidade([Evidencia("a", HOJE, True)], HOJE)
        self.assertEqual(resultado["estado"], "evidencia_insuficiente")
        self.assertIsNone(resultado["pontuacao"])

    def test_fatores_pesos_e_determinismo(self):
        evidencias = [
            Evidencia("a", HOJE, True, 0.8, True),
            Evidencia("b", HOJE - timedelta(days=10), True, 0.4, False),
            Evidencia("c", HOJE - timedelta(days=18), False),
        ]
        resultado = estimar_habilidade(evidencias, HOJE)
        self.assertEqual(resultado["estado"], "estimativa")
        fatores = resultado["fatores"]
        self.assertAlmostEqual(fatores["resolucao"], 2 / 3)
        self.assertAlmostEqual(fatores["dificuldade_relativa"], 0.6)
        self.assertEqual(fatores["independencia"], 0.5)
        self.assertEqual(fatores["consistencia"], 0.75)
        self.assertEqual(fatores["recencia"], 1)
        self.assertAlmostEqual(resultado["pontuacao"], 0.6625)
        self.assertEqual(resultado, estimar_habilidade(evidencias[::-1], HOJE))

    def test_ausencias_e_zero_tem_efeitos_distintos(self):
        base = [Evidencia("b", HOJE, False), Evidencia("c", HOJE, False)]
        ausente = estimar_habilidade([Evidencia("a", HOJE, True), *base], HOJE)
        zero = estimar_habilidade([Evidencia("a", HOJE, True, 0, False), *base], HOJE)
        self.assertIsNone(ausente["fatores"]["dificuldade_relativa"])
        self.assertIsNone(ausente["fatores"]["independencia"])
        self.assertEqual(zero["fatores"]["dificuldade_relativa"], 0)
        self.assertEqual(zero["fatores"]["independencia"], 0)
        self.assertAlmostEqual(ausente["pontuacao"], 23.75 / 55)
        self.assertGreater(ausente["pontuacao"], zero["pontuacao"])


class TesteRecomendacoes(unittest.TestCase):
    def test_ordena_desempata_e_expoe_motivos(self):
        atividades = [
            Atividade("z", "desafio", nivel=0.6),
            Atividade("b", "reforco", tentados=4, resolvidos=1),
            Atividade("r", "revisao", revisao_em=HOJE),
            Atividade("a", "reforco", tentados=4, resolvidos=1),
        ]
        ordenadas = recomendar(atividades, HOJE)
        self.assertEqual([item["id"] for item in ordenadas], ["r", "a", "b", "z"])
        self.assertEqual(ordenadas, recomendar(atividades[::-1], HOJE))
        self.assertIn("2026-12-01", ordenadas[0]["motivos"][0])
        self.assertIn("3 de 4", ordenadas[1]["motivos"][0])
        self.assertIn("60%", ordenadas[-1]["motivos"][0])

    def test_aplica_os_quatro_pesos(self):
        atividade = Atividade("r", "revisao", 4, 2, HOJE, 0.8, 0.4)
        resultado = recomendar([atividade], HOJE)[0]
        self.assertAlmostEqual(resultado["pontuacao"], 0.685)
        self.assertEqual(len(resultado["motivos"]), 4)

    def test_ausencia_de_evidencia_e_revisao_futura(self):
        atividades = [
            Atividade("a", "desafio"),
            Atividade("b", "revisao", revisao_em=HOJE + timedelta(days=1), nivel=1),
            Atividade("c", "reforco", tentados=0, resolvidos=0),
        ]
        self.assertEqual(recomendar(atividades, HOJE), [])


class TesteRevisao(unittest.TestCase):
    def test_intervalos_e_ajuste_por_resultado(self):
        inicial = agendar_revisao(HOJE)
        self.assertEqual(inicial["proxima_revisao"], date(2026, 12, 2))
        etapas = [agendar_revisao(HOJE, etapa, True)["intervalo_dias"] for etapa in range(5)]
        self.assertEqual(etapas, [3, 7, 14, 30, 30])
        dificuldade = agendar_revisao(HOJE, 2, False)
        self.assertEqual(dificuldade["intervalo_dias"], 3)
        self.assertEqual(dificuldade["proxima_revisao"], date(2026, 12, 4))
        self.assertEqual(agendar_revisao(HOJE, 0, False)["intervalo_dias"], 1)

    def test_rejeita_etapa_invalida(self):
        with self.assertRaises(ValueError):
            agendar_revisao(HOJE, 5, True)
