"use strict";

const DIA = 86_400_000;
const ERROS_FINAIS = new Set([
  "Resposta incorreta", "Limite de tempo", "Limite de memória",
  "Erro de execução", "Erro de compilação", "Limite de inatividade",
]);

function diasEntre(inicio, fim) {
  return Math.round((Date.parse(fim) - Date.parse(inicio)) / DIA);
}

function resumoPorAssunto(tentativas, revisoes, hoje) {
  const assuntos = new Map();
  for (const tentativa of tentativas) {
    for (const tag of new Set(tentativa.tags ?? [])) {
      const item = assuntos.get(tag) ?? { tag, erros: 0, acertos: 0, tentativas: 0, ultimaTentativa: "" };
      item.tentativas++;
      if (tentativa.verdict === "Aceita") item.acertos++;
      if (ERROS_FINAIS.has(tentativa.verdict)) item.erros++;
      if (tentativa.data > item.ultimaTentativa) item.ultimaTentativa = tentativa.data;
      assuntos.set(tag, item);
    }
  }
  return [...assuntos.values()].map(item => {
    const finais = item.erros + item.acertos;
    const ultimaRevisao = Object.hasOwn(revisoes, item.tag) ? revisoes[item.tag] : null;
    const dias = ultimaRevisao ? diasEntre(ultimaRevisao, hoje) : null;
    return {
      ...item, taxa: finais ? item.erros / finais : null, ultimaRevisao, dias,
      prioridade: dias === null ? "Sem revisão registrada"
        : dias >= 14 ? "Prioridade alta" : dias >= 7 ? "Vale revisar" : "Revisão recente",
    };
  });
}

function assuntosCriticos(resumo) {
  return resumo.filter(item => item.erros > 0).sort((a, b) =>
    b.erros - a.erros || b.taxa - a.taxa || a.tag.localeCompare(b.tag, "pt-BR")
  ).slice(0, 3);
}
