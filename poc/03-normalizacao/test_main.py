import unittest

from main import normalizar_atcoder, normalizar_codeforces


CODEFORCES = {
    "id": 42,
    "creationTimeSeconds": 1704067200,
    "verdict": "OK",
    "problem": {"contestId": 123, "index": "A", "rating": 800, "tags": ["implementation"]},
}
ATCODER = {"id": 42, "epoch_second": 1704067200, "result": "AC", "problem_id": "abc123_a"}


class TesteNormalizacao(unittest.TestCase):
    def test_chaves_por_plataforma_e_data_utc(self):
        codeforces = normalizar_codeforces(CODEFORCES)
        atcoder = normalizar_atcoder(ATCODER)
        self.assertEqual(codeforces["chave"], {"plataforma": "codeforces", "id_externo": 42})
        self.assertEqual(atcoder["chave"], {"plataforma": "atcoder", "id_externo": 42})
        for resultado in (codeforces, atcoder):
            self.assertEqual(resultado["data_utc"], "2024-01-01T00:00:00Z")
            self.assertEqual(resultado["verdict_normalizado"], "aceita")
        self.assertEqual(codeforces["verdict_original"], "OK")
        self.assertEqual(atcoder["verdict_original"], "AC")

    def test_identidade_do_problema(self):
        resultado = normalizar_codeforces(CODEFORCES)
        self.assertEqual(resultado["problema"]["referencia"], {"tipo": "concurso", "id": 123, "indice": "A"})
        conjunto = normalizar_codeforces(dict(CODEFORCES, problem={"problemsetName": "exemplo", "index": "A"}))
        self.assertEqual(conjunto["problema"]["referencia"], {"tipo": "conjunto", "id": "exemplo", "indice": "A"})
        self.assertIsNone(normalizar_codeforces(dict(CODEFORCES, problem={"index": "A"}))["problema"]["referencia"])
        self.assertEqual(normalizar_atcoder(ATCODER)["problema"]["referencia"], {"tipo": "problema", "id": "abc123_a"})
        self.assertIsNone(normalizar_atcoder(dict(ATCODER, problem_id=None))["problema"]["referencia"])

    def test_mapeamentos_de_verdict(self):
        pares = [
            ("WRONG_ANSWER", "WA", "resposta_incorreta"),
            ("TIME_LIMIT_EXCEEDED", "TLE", "limite_de_tempo"),
            ("MEMORY_LIMIT_EXCEEDED", "MLE", "limite_de_memoria"),
            ("RUNTIME_ERROR", "RE", "erro_de_execucao"),
            ("COMPILATION_ERROR", "CE", "erro_de_compilacao"),
            ("TESTING", "WJ", "em_julgamento"),
        ]
        for cf, ac, esperado in pares:
            with self.subTest(verdict=esperado):
                self.assertEqual(normalizar_codeforces(dict(CODEFORCES, verdict=cf))["verdict_normalizado"], esperado)
                self.assertEqual(normalizar_atcoder(dict(ATCODER, result=ac))["verdict_normalizado"], esperado)

    def test_verdict_ausente_e_desconhecido(self):
        for adaptar, original, campo in (
            (normalizar_codeforces, CODEFORCES, "verdict"),
            (normalizar_atcoder, ATCODER, "result"),
        ):
            with self.subTest(campo=campo):
                sem_verdict = dict(original)
                del sem_verdict[campo]
                ausente = adaptar(sem_verdict)
                desconhecido = adaptar(dict(original, **{campo: "NOVO"}))
                self.assertIsNone(ausente["verdict_original"])
                self.assertIsNone(ausente["verdict_normalizado"])
                self.assertEqual(desconhecido["verdict_original"], "NOVO")
                self.assertEqual(desconhecido["verdict_normalizado"], "desconhecido")

    def test_dificuldade_e_tags_com_origem(self):
        codeforces = normalizar_codeforces(CODEFORCES)
        self.assertEqual(codeforces["dificuldade"], {"valor": 800, "fonte": "codeforces.problem.rating"})
        self.assertEqual(codeforces["tags"], {"valores": ["implementation"], "fonte": "codeforces"})
        modelo = {"difficulty": 0, "is_experimental": True}
        atcoder = normalizar_atcoder(ATCODER, {"abc123_a": modelo})
        self.assertEqual(atcoder["dificuldade"], {"valor": 0, "fonte": "atcoder_problems.problem_models.difficulty"})
        self.assertEqual(atcoder["modelo_dificuldade_original"], modelo)
        self.assertIsNone(atcoder["tags"])
        self.assertIsNone(normalizar_atcoder(ATCODER)["dificuldade"])
        self.assertIsNone(normalizar_atcoder(ATCODER, {"abc123_a": {}})["dificuldade"])
        sem_dificuldade = normalizar_codeforces(dict(CODEFORCES, problem={"tags": []}))
        self.assertIsNone(sem_dificuldade["dificuldade"])
        self.assertEqual(sem_dificuldade["tags"]["valores"], [])

    def test_original_preservado_e_saida_deterministica(self):
        original = dict(CODEFORCES, problem=dict(CODEFORCES["problem"], tags=["math"]))
        resultado = normalizar_codeforces(original)
        self.assertEqual(resultado, normalizar_codeforces(original))
        self.assertEqual(resultado["original"], original)
        resultado["tags"]["valores"].append("greedy")
        resultado["original"]["problem"]["tags"].append("dp")
        self.assertEqual(original["problem"]["tags"], ["math"])
        self.assertEqual(normalizar_atcoder(ATCODER)["original"], ATCODER)

    def test_rejeita_id_e_timestamp_invalidos(self):
        with self.assertRaises(ValueError):
            normalizar_atcoder(dict(ATCODER, id=True))
        with self.assertRaises(ValueError):
            normalizar_codeforces(dict(CODEFORCES, creationTimeSeconds="1704067200"))
