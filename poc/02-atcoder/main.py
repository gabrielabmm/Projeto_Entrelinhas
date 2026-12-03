import argparse
import json
import sys
import tempfile
import time
from pathlib import Path
from urllib.error import URLError
from urllib.parse import urlencode
from urllib.request import urlopen

BASE_URL = "https://kenkoooo.com/atcoder"
LIMITE_PAGINA = 500
INTERVALO = 1.2


class AtCoderProblems:
    def __init__(self, abrir=urlopen, relogio=time.monotonic, esperar=time.sleep):
        self.abrir = abrir
        self.relogio = relogio
        self.esperar = esperar
        self.ultima_consulta = None

    def consultar(self, rota, parametros=None):
        url = BASE_URL + rota
        if parametros:
            url += "?" + urlencode(parametros)
        if self.ultima_consulta is not None:
            restante = INTERVALO - (self.relogio() - self.ultima_consulta)
            if restante > 0:
                self.esperar(restante)
        self.ultima_consulta = self.relogio()
        with self.abrir(url, timeout=30) as resposta:
            return json.load(resposta)

    def submissoes(self, usuario, cursor):
        return self.consultar(
            "/atcoder-api/v3/user/submissions",
            {"user": usuario, "from_second": cursor},
        )


def coletar_submissoes(buscar_pagina, inicio, max_paginas):
    cursor = inicio
    paginas = []
    por_id = {}
    motivo = "limite_de_paginas"
    for _ in range(max_paginas):
        pagina = buscar_pagina(cursor)
        if not isinstance(pagina, list) or len(pagina) > LIMITE_PAGINA:
            raise ValueError("Formato ou tamanho inesperado da página de submissões.")
        segundos = [item["epoch_second"] for item in pagina]
        if any(type(segundo) is not int or segundo < cursor for segundo in segundos):
            raise ValueError("Timestamp inválido ou anterior ao cursor solicitado.")
        paginas.append({"from_second": cursor, "submissoes": pagina})
        por_id.update((item["id"], item) for item in pagina)
        if len(pagina) < LIMITE_PAGINA:
            motivo = "pagina_curta"
            break

        # Repetir o segundo da fronteira para tentar recuperar registros empatados.
        proximo = max(segundos)
        if proximo == cursor:
            motivo = "cursor_sem_avanco"
            break
        cursor = proximo

    return paginas, list(por_id.values()), motivo


def relacionar_problemas(submissoes, catalogo, modelos):
    if not isinstance(catalogo, list) or not isinstance(modelos, dict):
        raise ValueError("Formato inesperado do catálogo ou dos modelos.")
    por_id = {problema["id"]: problema for problema in catalogo}
    ids = sorted({item["problem_id"] for item in submissoes})
    return [
        {
            "problem_id": id_problema,
            "problema": por_id.get(id_problema),
            "dificuldade_estimada": modelos.get(id_problema, {}).get("difficulty"),
        }
        for id_problema in ids
    ]


def executar(cliente, usuario, inicio, max_paginas):
    paginas, submissoes, motivo = coletar_submissoes(
        lambda cursor: cliente.submissoes(usuario, cursor), inicio, max_paginas
    )
    catalogo = cliente.consultar("/resources/problems.json")
    modelos = cliente.consultar("/resources/problem-models.json")
    problemas = relacionar_problemas(submissoes, catalogo, modelos)
    resumo = {
        "paginas_consultadas": len(paginas),
        "submissoes_unicas": len(submissoes),
        "registros_repetidos": sum(len(p["submissoes"]) for p in paginas) - len(submissoes),
        "problemas_distintos": len(problemas),
        "problemas_fora_do_catalogo": sum(item["problema"] is None for item in problemas),
        "problemas_sem_dificuldade": sum(item["dificuldade_estimada"] is None for item in problemas),
        "motivo_da_parada": motivo,
    }
    pasta = Path(tempfile.mkdtemp(prefix="entrelinhas-poc02-"))
    arquivos = {
        "paginas": paginas,
        "catalogo": catalogo,
        "modelos": modelos,
        "problemas_relacionados": problemas,
        "resumo": resumo,
    }
    for nome, dados in arquivos.items():
        (pasta / f"{nome}.json").write_text(
            json.dumps(dados, ensure_ascii=False, indent=2), encoding="utf-8"
        )
    return pasta, resumo


def main():
    parser = argparse.ArgumentParser(description="Amostra de dados públicos do AtCoder Problems.")
    parser.add_argument("usuario", help="Nome público do usuário no AtCoder")
    parser.add_argument("--inicio", type=int, default=0, help="Timestamp Unix inicial")
    parser.add_argument("--max-paginas", type=int, default=2, help="Limite de consultas de submissões")
    args = parser.parse_args()
    if not args.usuario.strip() or args.inicio < 0 or args.max_paginas < 1:
        parser.error("Informe um usuário, início não negativo e pelo menos uma página.")
    try:
        pasta, resumo = executar(
            AtCoderProblems(), args.usuario.strip(), args.inicio, args.max_paginas
        )
    except (URLError, OSError, ValueError, KeyError, TypeError, AttributeError) as erro:
        print(f"Falha na coleta: {erro}", file=sys.stderr)
        return 1
    print(json.dumps(resumo, ensure_ascii=False, indent=2))
    print(f"Arquivos: {pasta}")
    if resumo["motivo_da_parada"] == "cursor_sem_avanco":
        print("Coleta incompleta: o cursor não avançou.")
        return 2
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
