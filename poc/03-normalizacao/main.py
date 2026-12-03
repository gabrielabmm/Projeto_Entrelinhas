from copy import deepcopy
from datetime import UTC, datetime


VERDICTS_CODEFORCES = {
    "OK": "aceita",
    "WRONG_ANSWER": "resposta_incorreta",
    "TIME_LIMIT_EXCEEDED": "limite_de_tempo",
    "MEMORY_LIMIT_EXCEEDED": "limite_de_memoria",
    "RUNTIME_ERROR": "erro_de_execucao",
    "COMPILATION_ERROR": "erro_de_compilacao",
    "TESTING": "em_julgamento",
}

VERDICTS_ATCODER = {
    "AC": "aceita",
    "WA": "resposta_incorreta",
    "TLE": "limite_de_tempo",
    "MLE": "limite_de_memoria",
    "RE": "erro_de_execucao",
    "CE": "erro_de_compilacao",
    "WJ": "em_julgamento",
}


def montar_submissao(plataforma, original, referencia, timestamp, verdict, mapeamento,
                     dificuldade, fonte_dificuldade, tags):
    id_externo = original["id"]
    if type(id_externo) is not int or id_externo <= 0:
        raise ValueError("O ID da submissão deve ser um inteiro positivo.")
    if type(timestamp) is not int:
        raise ValueError("O timestamp deve ser um inteiro em segundos.")
    if verdict is not None and not isinstance(verdict, str):
        raise ValueError("O verdict deve ser texto ou nulo.")
    return {
        "chave": {"plataforma": plataforma, "id_externo": id_externo},
        "problema": {"plataforma": plataforma, "referencia": referencia},
        "data_utc": datetime.fromtimestamp(timestamp, UTC).isoformat().replace("+00:00", "Z"),
        "verdict_original": verdict,
        "verdict_normalizado": None if verdict is None else mapeamento.get(verdict, "desconhecido"),
        "dificuldade": (
            None if dificuldade is None else {"valor": dificuldade, "fonte": fonte_dificuldade}
        ),
        "tags": None if tags is None else {"valores": deepcopy(tags), "fonte": "codeforces"},
        "original": deepcopy(original),
    }


def normalizar_codeforces(submissao):
    problema = submissao.get("problem") or {}
    indice = problema.get("index")
    concurso = problema.get("contestId")
    conjunto = problema.get("problemsetName")
    referencia = None
    if indice and concurso is not None:
        referencia = {"tipo": "concurso", "id": concurso, "indice": indice}
    elif indice and conjunto:
        referencia = {"tipo": "conjunto", "id": conjunto, "indice": indice}

    return montar_submissao(
        "codeforces", submissao, referencia, submissao["creationTimeSeconds"],
        submissao.get("verdict"), VERDICTS_CODEFORCES,
        problema.get("rating"), "codeforces.problem.rating", problema.get("tags"),
    )


def normalizar_atcoder(submissao, modelos=None):
    id_problema = submissao.get("problem_id")
    referencia = {"tipo": "problema", "id": id_problema} if id_problema else None
    modelo = modelos.get(id_problema) if modelos is not None and referencia else None
    normalizada = montar_submissao(
        "atcoder", submissao, referencia, submissao["epoch_second"],
        submissao.get("result"), VERDICTS_ATCODER,
        modelo.get("difficulty") if modelo is not None else None,
        "atcoder_problems.problem_models.difficulty", None,
    )
    normalizada["modelo_dificuldade_original"] = deepcopy(modelo)
    return normalizada
