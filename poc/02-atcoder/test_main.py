import io
import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from urllib.parse import parse_qs, urlsplit

from main import AtCoderProblems, coletar_submissoes, executar


def submissao(id_externo, segundo, problema="abc_a"):
    return {"id": id_externo, "epoch_second": segundo, "problem_id": problema, "result": "AC"}


class TestePaginacao(unittest.TestCase):
    def test_repete_segundo_da_fronteira_e_deduplica(self):
        fronteira = submissao(499, 20)
        respostas = {
            0: [submissao(i, 10) for i in range(499)] + [fronteira],
            20: [fronteira, submissao(500, 20), submissao(501, 21)],
        }
        paginas, unicas, motivo = coletar_submissoes(respostas.__getitem__, 0, 2)
        self.assertEqual([p["from_second"] for p in paginas], [0, 20])
        self.assertEqual({s["id"] for s in unicas}, set(range(502)))
        self.assertEqual(motivo, "pagina_curta")

    def test_pagina_cheia_sem_avanco(self):
        pagina = [submissao(i, 10) for i in range(500)]
        paginas, unicas, motivo = coletar_submissoes(lambda _: pagina, 10, 2)
        self.assertEqual((len(paginas), len(unicas), motivo), (1, 500, "cursor_sem_avanco"))

    def test_limite_de_paginas(self):
        pagina = [submissao(i, 10) for i in range(500)]
        _, _, motivo = coletar_submissoes(lambda _: pagina, 0, 1)
        self.assertEqual(motivo, "limite_de_paginas")

    def test_pagina_vazia(self):
        paginas, unicas, motivo = coletar_submissoes(lambda _: [], 0, 2)
        self.assertEqual((len(paginas), unicas, motivo), (1, [], "pagina_curta"))


class TesteExecucao(unittest.TestCase):
    def test_exportacao_e_intervalo_com_transporte_simulado(self):
        catalogo = [{"id": "abc_a"}, {"id": "abc_b"}]
        modelos = {"abc_a": {"difficulty": 0}, "abc_b": {"is_experimental": True}}
        pagina = [submissao(1, 10), submissao(2, 10, "abc_b"), submissao(3, 11, "abc_c")]
        respostas = iter([pagina, catalogo, modelos])
        consultas = []
        agora = 0

        def abrir(url, timeout):
            consultas.append((urlsplit(url), timeout, agora))
            return io.BytesIO(json.dumps(next(respostas)).encode())

        def esperar(segundos):
            nonlocal agora
            agora += segundos

        cliente = AtCoderProblems(abrir, lambda: agora, esperar)
        with tempfile.TemporaryDirectory() as diretorio:
            with patch("main.tempfile.mkdtemp", return_value=diretorio):
                pasta, resumo = executar(cliente, "perfil de teste", 0, 2)
            arquivos = {p.stem: json.loads(p.read_text(encoding="utf-8")) for p in Path(pasta).glob("*.json")}

        self.assertEqual(parse_qs(consultas[0][0].query), {"user": ["perfil de teste"], "from_second": ["0"]})
        self.assertEqual([url.path.rsplit("/", 1)[-1] for url, _, _ in consultas],
                         ["submissions", "problems.json", "problem-models.json"])
        self.assertEqual([timeout for _, timeout, _ in consultas], [30, 30, 30])
        self.assertEqual([instante for _, _, instante in consultas], [0, 1.2, 2.4])
        self.assertEqual(set(arquivos), {"paginas", "catalogo", "modelos", "problemas_relacionados", "resumo"})
        self.assertEqual(arquivos["paginas"][0]["submissoes"], pagina)
        self.assertEqual(arquivos["catalogo"], catalogo)
        self.assertEqual(arquivos["modelos"], modelos)
        derivados = arquivos["problemas_relacionados"]
        self.assertEqual([p["dificuldade_estimada"] for p in derivados], [0, None, None])
        self.assertIsNone(derivados[2]["problema"])
        self.assertEqual(resumo["problemas_sem_dificuldade"], 2)
        self.assertEqual(resumo["problemas_fora_do_catalogo"], 1)
        self.assertEqual(resumo, arquivos["resumo"])


if __name__ == "__main__":
    unittest.main()
