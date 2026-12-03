import json
import sqlite3
import sys
import tempfile
import unittest
from contextlib import closing
from pathlib import Path

from sincronizacao import Pagina, pagina_atcoder, pagina_codeforces, preparar_banco, sincronizar

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "03-normalizacao"))
try:
    from main import normalizar_atcoder, normalizar_codeforces
finally:
    sys.path.pop(0)


def codeforces(id_externo, verdict="OK"):
    return {"id": id_externo, "creationTimeSeconds": 100, "verdict": verdict}


def atcoder(id_externo, segundo):
    return {"id": id_externo, "epoch_second": segundo, "result": "AC", "problem_id": "abc_a"}


class TesteSincronizacao(unittest.TestCase):
    def setUp(self):
        pasta = tempfile.TemporaryDirectory()
        self.addCleanup(pasta.cleanup)
        self.caminho = Path(pasta.name) / "poc04.sqlite"
        self.banco = sqlite3.connect(self.caminho)
        self.addCleanup(self.banco.close)
        preparar_banco(self.banco)

    def importar_codeforces(self, buscar, **opcoes):
        return sincronizar(self.banco, "codeforces", "perfil-teste", 1, buscar,
                           normalizar_codeforces, **opcoes)

    def registros(self):
        return {
            (plataforma, id_externo): json.loads(dados)
            for plataforma, id_externo, dados in self.banco.execute(
                "SELECT plataforma, id_externo, dados FROM submissao"
            )
        }

    def cursor(self):
        return self.banco.execute(
            "SELECT cursor FROM retomada WHERE plataforma = 'codeforces' AND perfil = 'perfil-teste'"
        ).fetchone()[0]

    def test_reexecuta_sem_duplicar_insere_nova_e_atualiza_verdict(self):
        pagina = Pagina([codeforces(1, "TESTING")], None)
        self.assertEqual(self.importar_codeforces(lambda _: pagina), "fim")
        inicial = self.registros()
        self.assertEqual(inicial[("codeforces", 1)]["verdict_normalizado"], "em_julgamento")
        self.assertEqual(self.importar_codeforces(lambda _: pagina), "fim")
        self.assertEqual(self.registros(), inicial)
        atualizada = Pagina([codeforces(1), codeforces(2)], None)
        self.assertEqual(self.importar_codeforces(lambda _: atualizada), "fim")
        final = self.registros()
        self.assertEqual(set(final), {("codeforces", 1), ("codeforces", 2)})
        self.assertEqual(final[("codeforces", 1)]["verdict_normalizado"], "aceita")
        self.assertEqual(final[("codeforces", 1)]["original"]["verdict"], "OK")

    def test_sobreposicao_atcoder_e_ids_iguais_em_plataformas_distintas(self):
        self.importar_codeforces(lambda _: Pagina([codeforces(1)], None))
        paginas = {
            0: [atcoder(1, 10), atcoder(2, 20)],
            20: [atcoder(2, 20), atcoder(3, 20)],
        }
        cursores = []

        def buscar(cursor):
            cursores.append(cursor)
            return pagina_atcoder(paginas[cursor], tamanho=2)

        resultado = sincronizar(self.banco, "atcoder", "perfil-teste", 0, buscar, normalizar_atcoder)
        self.assertEqual(resultado, "cursor_sem_avanco")
        self.assertEqual(cursores, [0, 20])
        self.assertEqual(set(self.registros()), {("codeforces", 1), ("atcoder", 1), ("atcoder", 2), ("atcoder", 3)})

    def test_falha_entre_paginas_preserva_checkpoint_apos_reabrir_banco(self):
        def buscar(cursor):
            if cursor == 1:
                return pagina_codeforces([codeforces(1)], cursor, tamanho=1)
            raise OSError("Falha simulada na segunda consulta")

        with self.assertRaises(OSError):
            self.importar_codeforces(buscar)
        self.assertEqual(set(self.registros()), {("codeforces", 1)})
        self.assertEqual(self.cursor(), 2)

        with closing(sqlite3.connect(self.caminho)) as reaberto:
            def retomar(cursor):
                self.assertEqual(cursor, 2)
                return Pagina([codeforces(2)], None)

            self.assertEqual(sincronizar(reaberto, "codeforces", "perfil-teste", 1,
                                         retomar, normalizar_codeforces), "fim")
        self.assertEqual(set(self.registros()), {("codeforces", 1), ("codeforces", 2)})
        self.assertIsNone(self.cursor())

    def test_falha_na_gravacao_reverte_submissoes_e_preserva_cursor(self):
        resultado = self.importar_codeforces(lambda _: Pagina([codeforces(1, "TESTING")], 2), max_paginas=1)
        self.assertEqual(resultado, "limite_de_paginas")
        self.banco.executescript("""
            CREATE TRIGGER simular_falha BEFORE UPDATE ON retomada
            BEGIN SELECT RAISE(ABORT, 'falha simulada ao gravar cursor'); END;
        """)
        antes = self.registros()

        def segunda(cursor):
            self.assertEqual(cursor, 2)
            return Pagina([codeforces(1), codeforces(2)], None)

        with self.assertRaisesRegex(sqlite3.IntegrityError, "falha simulada"):
            self.importar_codeforces(segunda)
        self.assertEqual(self.registros(), antes)
        self.assertEqual(self.cursor(), 2)
        self.banco.execute("DROP TRIGGER simular_falha")
        self.assertEqual(self.importar_codeforces(segunda), "fim")
        self.assertEqual(len(self.registros()), 2)
        self.assertEqual(self.registros()[("codeforces", 1)]["verdict_normalizado"], "aceita")
        self.assertIsNone(self.cursor())

    def test_pagina_desatualizada_do_mesmo_perfil_tem_gravacao_revertida(self):
        def buscar(cursor):
            self.assertEqual(cursor, 1)
            outra = sqlite3.connect(self.caminho)
            try:
                sincronizar(outra, "codeforces", "perfil-teste", 1,
                            lambda _: Pagina([codeforces(1)], None), normalizar_codeforces)
            finally:
                outra.close()
            return Pagina([codeforces(2)], None)

        with self.assertRaisesRegex(RuntimeError, "Outra sincronização"):
            self.importar_codeforces(buscar)
        self.assertEqual(set(self.registros()), {("codeforces", 1)})
