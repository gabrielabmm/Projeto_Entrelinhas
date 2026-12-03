import json
from dataclasses import dataclass


@dataclass(frozen=True)
class Pagina:
    registros: list
    proximo_cursor: int | None


def preparar_banco(banco):
    banco.executescript("""
        CREATE TABLE IF NOT EXISTS submissao (
            plataforma TEXT NOT NULL,
            id_externo INTEGER NOT NULL,
            dados TEXT NOT NULL,
            PRIMARY KEY (plataforma, id_externo)
        );
        CREATE TABLE IF NOT EXISTS retomada (
            plataforma TEXT NOT NULL,
            perfil TEXT NOT NULL,
            cursor INTEGER,
            revisao INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (plataforma, perfil)
        );
    """)


def pagina_codeforces(registros, inicio, tamanho):
    proximo = inicio + len(registros) if len(registros) == tamanho else None
    return Pagina(registros, proximo)


def pagina_atcoder(registros, tamanho):
    # O próximo lote inclui o último segundo para preservar submissões empatadas.
    proximo = max(item["epoch_second"] for item in registros) if len(registros) == tamanho else None
    return Pagina(registros, proximo)


def sincronizar(banco, plataforma, perfil, inicio, buscar, normalizar, max_paginas=10):
    if max_paginas < 1:
        raise ValueError("O limite deve ser de pelo menos uma página.")
    chave = (plataforma, perfil)
    with banco:
        banco.execute("INSERT OR IGNORE INTO retomada (plataforma, perfil) VALUES (?, ?)", chave)
    cursor, revisao = banco.execute(
        "SELECT cursor, revisao FROM retomada WHERE plataforma = ? AND perfil = ?", chave
    ).fetchone()
    if cursor is None:
        cursor = inicio

    for _ in range(max_paginas):
        pagina = buscar(cursor)
        proximo = pagina.proximo_cursor
        if proximo is not None and proximo < cursor:
            raise ValueError("A fonte retornou um cursor anterior ao solicitado.")
        linhas = []
        for registro in pagina.registros:
            submissao = normalizar(registro)
            chave_externa = submissao["chave"]
            if chave_externa["plataforma"] != plataforma:
                raise ValueError("O adaptador retornou uma plataforma diferente da fonte.")
            linhas.append((plataforma, chave_externa["id_externo"], json.dumps(submissao, sort_keys=True)))

        with banco:
            banco.executemany("""
                INSERT INTO submissao (plataforma, id_externo, dados) VALUES (?, ?, ?)
                ON CONFLICT (plataforma, id_externo) DO UPDATE SET dados = excluded.dados
                WHERE submissao.dados <> excluded.dados
            """, linhas)
            atualizado = banco.execute("""
                UPDATE retomada SET cursor = ?, revisao = revisao + 1
                WHERE plataforma = ? AND perfil = ? AND revisao = ?
            """, (proximo, *chave, revisao))
            if atualizado.rowcount != 1:
                raise RuntimeError("Outra sincronização avançou este perfil. Tente novamente.")

        if proximo is None:
            return "fim"
        if proximo == cursor:
            return "cursor_sem_avanco"
        cursor = proximo
        revisao += 1

    return "limite_de_paginas"
