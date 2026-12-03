from dataclasses import dataclass
from datetime import date, timedelta


PESOS_HABILIDADE = {
    "resolucao": 30, "dificuldade_relativa": 25, "independencia": 20,
    "consistencia": 15, "recencia": 10,
}
PESOS_RECOMENDACAO = {"reforco": 35, "revisao": 25, "nivel": 25, "objetivos": 15}
INTERVALOS = (1, 3, 7, 14, 30)
MINIMO_PROBLEMAS = 3


@dataclass(frozen=True)
class Evidencia:
    problema: str
    ultima_tentativa: date
    resolvido: bool
    dificuldade_relativa: float | None = None
    independente: bool | None = None


@dataclass(frozen=True)
class Atividade:
    id: str
    tipo: str
    tentados: int | None = None
    resolvidos: int | None = None
    revisao_em: date | None = None
    nivel: float | None = None
    objetivos: float | None = None


def media_ponderada(fatores, pesos):
    disponiveis = {nome: valor for nome, valor in fatores.items() if valor is not None}
    if any(not 0 <= valor <= 1 for valor in disponiveis.values()):
        raise ValueError("Os fatores devem estar entre 0 e 1.")
    total = sum(pesos[nome] for nome in disponiveis)
    if total == 0:
        return None
    return sum(valor * pesos[nome] for nome, valor in disponiveis.items()) / total


def estimar_habilidade(evidencias, hoje):
    """Recebe uma evidência por problema de um assunto em uma única plataforma."""
    if len({e.problema for e in evidencias}) != len(evidencias):
        raise ValueError("Informe uma evidência por problema.")
    idades = [(hoje - e.ultima_tentativa).days for e in evidencias]
    if any(idade < 0 for idade in idades):
        raise ValueError("Uma tentativa não pode estar no futuro.")
    if len(evidencias) < MINIMO_PROBLEMAS:
        return {"estado": "evidencia_insuficiente", "problemas": len(evidencias),
                "pontuacao": None, "fatores": None}

    resolvidos = [e for e in evidencias if e.resolvido]
    dificuldades = [e.dificuldade_relativa for e in resolvidos if e.dificuldade_relativa is not None]
    independencias = [e.independente for e in resolvidos if e.independente is not None]
    if any(not 0 <= valor <= 1 for valor in dificuldades):
        raise ValueError("A dificuldade relativa deve estar entre 0 e 1.")
    fatores = {
        "resolucao": len(resolvidos) / len(evidencias),
        "dificuldade_relativa": sum(sorted(dificuldades)) / len(dificuldades) if dificuldades else None,
        "independencia": sum(independencias) / len(independencias) if independencias else None,
        "consistencia": len({idade // 7 for idade in idades if idade < 28}) / 4,
        "recencia": max(0, 1 - min(idades) / 30),
    }
    return {"estado": "estimativa", "problemas": len(evidencias),
            "pontuacao": media_ponderada(fatores, PESOS_HABILIDADE), "fatores": fatores}


def recomendar(atividades, hoje):
    if len({atividade.id for atividade in atividades}) != len(atividades):
        raise ValueError("Os identificadores das atividades devem ser únicos.")
    recomendacoes = []
    for atividade in atividades:
        if atividade.tipo not in ("reforco", "revisao", "desafio"):
            raise ValueError("Tipo de atividade desconhecido.")
        if atividade.tipo == "revisao" and (atividade.revisao_em is None or atividade.revisao_em > hoje):
            continue
        reforco = None
        motivos = []
        if atividade.tentados is not None and atividade.resolvidos is not None:
            if not 0 <= atividade.resolvidos <= atividade.tentados:
                raise ValueError("As contagens de tentativas e resoluções são inconsistentes.")
            if atividade.tentados:
                pendentes = atividade.tentados - atividade.resolvidos
                reforco = pendentes / atividade.tentados
                if pendentes:
                    motivos.append(f"{pendentes} de {atividade.tentados} problemas tentados ainda sem resolução.")
        revisao = None
        if atividade.revisao_em is not None:
            revisao = float(atividade.revisao_em <= hoje)
            if revisao:
                motivos.append(f"Revisão prevista para {atividade.revisao_em.isoformat()}.")
        if atividade.nivel:
            motivos.append(f"Aderência ao nível informado de {atividade.nivel:.0%}.")
        if atividade.objetivos:
            motivos.append(f"Aderência aos objetivos informados de {atividade.objetivos:.0%}.")
        fatores = {"reforco": reforco, "revisao": revisao,
                   "nivel": atividade.nivel, "objetivos": atividade.objetivos}
        pontuacao = media_ponderada(fatores, PESOS_RECOMENDACAO)
        if pontuacao and motivos:
            recomendacoes.append({"id": atividade.id, "tipo": atividade.tipo,
                                   "pontuacao": pontuacao, "fatores": fatores, "motivos": motivos})
    return sorted(recomendacoes, key=lambda item: (-item["pontuacao"], item["id"]))


def agendar_revisao(hoje, etapa=None, lembrou=None):
    if etapa is None and lembrou is None:
        proxima_etapa = 0
    elif type(etapa) is int and 0 <= etapa < len(INTERVALOS) and type(lembrou) is bool:
        proxima_etapa = min(etapa + 1, len(INTERVALOS) - 1) if lembrou else max(etapa - 1, 0)
    else:
        raise ValueError("Informe a etapa atual e se conseguiu lembrar.")
    intervalo = INTERVALOS[proxima_etapa]
    return {"etapa": proxima_etapa, "intervalo_dias": intervalo,
            "proxima_revisao": hoje + timedelta(days=intervalo)}
