"use strict";

const CHAVE = "entrelinhas-prototipo-mvp-v1";
function diaLocal(data = new Date()) {
  const partes = [data.getFullYear(), data.getMonth() + 1, data.getDate()];
  return partes.map(parte => String(parte).padStart(2, "0")).join("-");
}

function diaAnterior(dias) {
  const data = new Date();
  data.setDate(data.getDate() - dias);
  return diaLocal(data);
}

const amostra = [
  { id: 104, problema: "soma", nome: "Soma de pares", data: diaAnterior(0), verdict: "Aceita", tags: ["Implementação"], dificuldade: 800 },
  { id: 103, problema: null, nome: "Problema não identificado", data: diaAnterior(0), verdict: "Aceita" },
  { id: 102, problema: "soma", nome: "Soma de pares", data: diaAnterior(1), verdict: "Resposta incorreta", tags: ["Implementação"], dificuldade: 800 },
  { id: 101, problema: "sequencia", nome: "Sequência crescente", data: diaAnterior(2), verdict: "Limite de tempo", tags: ["Busca binária"], dificuldade: 1200 },
  { id: 100, problema: "sequencia", nome: "Sequência crescente", data: diaAnterior(4), verdict: "Resposta incorreta", tags: ["Busca binária"], dificuldade: 1200 },
  { id: 99, problema: "palavras", nome: "Palavras longas", data: diaAnterior(6), verdict: "Erro de execução", tags: ["Strings"] },
  { id: 98, problema: "palavras", nome: "Palavras longas", data: diaAnterior(10), verdict: "Em julgamento", tags: ["Strings"] },
];
const dataFormatada = new Intl.DateTimeFormat("pt-BR", { timeZone: "UTC" });
const conteudo = document.querySelector("#conteudo");
const nav = document.querySelector("nav");

function dadosIniciais() {
  return { sessao: false, handle: "", tentativas: [], reflexoes: {}, ultimaImportacao: null,
    revisoes: {}, registros: [] };
}

function carregar() {
  try {
    return { ...dadosIniciais(), ...JSON.parse(localStorage.getItem(CHAVE)) };
  } catch {
    return dadosIniciais();
  }
}

let dados = carregar();
let tentativaAberta = null;
let importacao = dados.ultimaImportacao ? "normal" : "inicial";
let consultando = false;
let criandoConta = false;
let assuntoTrajetoria = "";
let assuntoCaderno = "";
let filtroCaderno = "todos";
let origemDiario = "trajetoria";
let registroAberto = null;

function persistir() {
  try {
    localStorage.setItem(CHAVE, JSON.stringify(dados));
  } catch {
    // O protótipo continua funcionando na sessão quando o navegador bloqueia armazenamento.
  }
}

function exibir(tela, moverFoco = true) {
  conteudo.replaceChildren(document.getElementById(tela).content.cloneNode(true));
  nav.hidden = !dados.sessao || !dados.handle;
  const conexao = document.querySelector("[data-conexao]");
  conexao.hidden = !dados.sessao;
  conexao.textContent = dados.handle ? "Codeforces · " + dados.handle : "Conectar Codeforces";
  document.querySelector(".masthead").hidden = tela === "entrada";
  for (const botao of nav.querySelectorAll("[data-page]")) {
    if (botao.dataset.page === (tela === "diario" ? origemDiario : tela === "registro" ? "caderno" : tela)) {
      botao.setAttribute("aria-current", "page");
    } else {
      botao.removeAttribute("aria-current");
    }
  }

  if (tela === "trajetoria") atualizarTrajetoria();
  if (tela === "caderno") atualizarCaderno();
  if (tela === "registro") preencherRegistro();
  if (tela === "entrada") {
    conteudo.querySelector("[data-boas-vindas]").textContent = criandoConta ? "Comece seu diário." : "Que bom ter você aqui.";
    conteudo.querySelector("[data-confirmacao]").hidden = !criandoConta;
    conteudo.querySelector("[data-acao-acesso]").textContent = criandoConta ? "Criar minha conta" : "Entrar no Entrelinhas";
    conteudo.querySelector('[data-action="alternar-acesso"]').textContent = criandoConta ? "Já possuo uma conta" : "Criar conta";
  }
  if (tela === "conta") conteudo.querySelector("[data-handle]").textContent = dados.handle;
  if (tela === "diario") {
    conteudo.querySelector('[data-action="voltar"]').textContent =
      origemDiario === "caderno" ? "← Voltar ao Diário" : "← Voltar à Trajetória";
    const anotacao = dados.reflexoes[tentativaAberta.problema];
    conteudo.querySelector("[data-problema]").textContent = tentativaAberta.nome;
    const tentativas = dados.tentativas.filter(t => t.problema === tentativaAberta.problema);
    const datas = tentativas.map(t => t.data).sort();
    const erros = tentativas.filter(t => ERROS_FINAIS.has(t.verdict)).length;
    const acertos = tentativas.filter(t => t.verdict === "Aceita").length;
    conteudo.querySelector("[data-contexto]").textContent =
      detalhes(tentativaAberta) + " · " + tentativas.length + " tentativas registradas · "
      + erros + " erros · " + (acertos ? acertos + " aceitas" : "sem solução registrada") + " · "
      + diasEntre(datas[0], datas.at(-1)) + " dias entre a primeira e a última. Última tentativa: " + formatarData(datas.at(-1)) + ".";
    conteudo.querySelector("#reflexao").value = anotacao?.texto ?? "";
    conteudo.querySelector("#causa").value = anotacao?.causa ?? "";
    conteudo.querySelector("#passo").value = anotacao?.passo ?? "";
  }
  if (moverFoco) {
    const titulo = conteudo.querySelector("h1");
    titulo.tabIndex = -1;
    titulo.focus();
  }
}

function formatarData(data) {
  return dataFormatada.format(new Date(data));
}

function detalhes(tentativa) {
  return (tentativa.tags?.join(", ") || "Assunto não identificado") + " · "
    + (tentativa.dificuldade == null ? "Dificuldade indisponível" : "Dificuldade " + tentativa.dificuldade);
}

function botaoComTexto(texto, campo, valor) {
  const botao = document.createElement("button");
  botao.type = "button";
  botao.textContent = texto;
  botao.dataset[campo] = valor;
  return botao;
}

function assuntosDoHistorico() {
  return resumoPorAssunto(dados.tentativas, dados.revisoes, diaLocal());
}

function preencherAssuntos(selecionado) {
  const seletor = conteudo.querySelector("[data-assunto]");
  if (!seletor) return;
  const tags = assuntosDoHistorico().map(item => item.tag).sort((a, b) => a.localeCompare(b, "pt-BR"));
  seletor.replaceChildren(new Option("Todos", ""), ...tags.map(tag => new Option(tag, tag)));
  seletor.value = selecionado;
}

function atualizarAnalise() {
  const resumo = assuntosDoHistorico();
  const top = conteudo.querySelector("[data-top]");
  const criticos = assuntosCriticos(resumo);
  top.replaceChildren();
  if (!criticos.length) {
    const item = document.createElement("li");
    item.textContent = resumo.length ? "Nenhum erro registrado nos assuntos importados." : "Importe submissões para ver os indicadores.";
    top.append(item);
  }
  for (const assunto of criticos) {
    const item = document.createElement("li");
    item.append(
      botaoComTexto(assunto.tag, "verAssunto", assunto.tag),
      " " + assunto.erros + " erros · " + assunto.acertos + " acertos · "
        + new Intl.NumberFormat("pt-BR", { style: "percent" }).format(assunto.taxa) + " de erro"
    );
    top.append(item);
  }
  const revisoes = conteudo.querySelector("[data-revisoes]");
  revisoes.replaceChildren();
  for (const assunto of resumo.sort((a, b) => (b.dias ?? -1) - (a.dias ?? -1) || a.tag.localeCompare(b.tag, "pt-BR"))) {
    const item = document.createElement("li");
    item.classList.toggle("prioridade", assunto.dias >= 7);
    item.classList.toggle("alta", assunto.dias >= 14);
    const texto = document.createElement("p");
    texto.textContent = assunto.tag + " · " + assunto.prioridade
      + (assunto.ultimaRevisao ? " · Última revisão: " + formatarData(assunto.ultimaRevisao) + " (" + assunto.dias + " dias)" : "")
      + " · Última tentativa: " + formatarData(assunto.ultimaTentativa)
      + " (" + diasEntre(assunto.ultimaTentativa, diaLocal()) + " dias)";
    item.append(texto, botaoComTexto("Marcar como revisado", "revisar", assunto.tag));
    revisoes.append(item);
  }
}

function atualizarCaderno() {
  preencherAssuntos(assuntoCaderno);
  for (const botao of conteudo.querySelectorAll("[data-filtro]")) {
    botao.setAttribute("aria-pressed", String(botao.dataset.filtro === filtroCaderno));
  }
  const entradas = [
    ...dados.tentativas.map(t => ({ ...t, tipo: "problema", titulo: t.nome })),
    ...dados.registros,
  ].filter(item => (filtroCaderno === "todos" || item.tipo === filtroCaderno)
      && (!assuntoCaderno || item.tags?.includes(assuntoCaderno)))
    .sort((a, b) => b.data.localeCompare(a.data) || b.id - a.id);
  const lista = conteudo.querySelector("[data-fichas]");
  lista.replaceChildren();
  let dataAnterior = "";
  for (const entrada of entradas) {
    if (entrada.data !== dataAnterior) {
      const separador = document.createElement("li");
      separador.className = "dia-historico";
      separador.textContent = formatarData(entrada.data);
      lista.append(separador);
      dataAnterior = entrada.data;
    }
    const item = document.createElement("li");
    item.className = "registro " + entrada.tipo;
    const categoria = document.createElement("small");
    categoria.textContent = { problema: "Tentativa · Codeforces", nota: "Anotação pessoal", semana: "Reflexão semanal" }[entrada.tipo];
    const titulo = document.createElement("h3");
    titulo.textContent = entrada.titulo;
    const contexto = document.createElement("p");
    contexto.textContent = entrada.tipo === "problema"
      ? entrada.verdict + " · " + detalhes(entrada) : entrada.texto;
    item.append(categoria, titulo, contexto);
    if (entrada.tipo === "problema" && entrada.problema) {
      const anotacao = dados.reflexoes[entrada.problema];
      if (anotacao) {
        const nota = document.createElement("p");
        nota.textContent = anotacao.passo ? "Meu próximo passo: " + anotacao.passo : anotacao.texto;
        item.append(nota);
      }
      item.append(botaoComTexto("Abrir Diário do problema", "tentativa", entrada.id));
    } else if (entrada.tipo !== "problema") {
      item.append(botaoComTexto("Abrir registro", "registro", entrada.id));
    } else {
      item.append("Diário indisponível. O problema não pôde ser identificado.");
    }
    lista.append(item);
  }
  conteudo.querySelector("[data-registros]").textContent = entradas.length
    ? entradas.length + " registros · mais recentes primeiro" : "Nenhum registro neste recorte.";
}

function preencherRegistro() {
  const semanal = registroAberto.tipo === "semana";
  conteudo.querySelector("[data-titulo-registro]").textContent = semanal ? "Reflexão semanal" : "Anotação pessoal";
  conteudo.querySelector("[data-pergunta]").textContent = semanal ? "Qual você acha que foi a causa desses erros?" : "Minha anotação";
  conteudo.querySelector("[data-proximo]").hidden = !semanal;
  conteudo.querySelector("#titulo-nota").hidden = semanal;
  conteudo.querySelector("[data-titulo-nota]").hidden = semanal;
  conteudo.querySelector("#titulo-nota").value = registroAberto.titulo ?? "";
  conteudo.querySelector("#texto-registro").value = registroAberto.texto ?? "";
  conteudo.querySelector("#passo-semana").value = registroAberto.passo ?? "";
  if (!semanal) return;
  const hoje = diaLocal();
  const semana = dados.tentativas.filter(t => t.data >= diaAnterior(6) && t.data <= hoje);
  const principal = assuntosCriticos(resumoPorAssunto(semana, dados.revisoes, hoje))[0];
  const atrasado = assuntosDoHistorico().filter(item => item.dias >= 7).sort((a, b) => b.dias - a.dias)[0];
  const contexto = conteudo.querySelector("[data-contexto-semana]");
  contexto.hidden = false;
  registroAberto.tags ??= [...new Set([principal?.tag, atrasado?.tag].filter(Boolean))];
  contexto.textContent = registroAberto.contexto ?? (
    (principal ? "Nos últimos 7 dias, você teve " + principal.erros + " erros registrados em " + principal.tag + "."
      : "Nenhum erro por assunto no histórico importado dos últimos 7 dias.")
    + (atrasado ? " Sua última revisão de " + atrasado.tag + " foi há " + atrasado.dias + " dias." : "")
  );
}

function criarLinha(tentativa) {
  const linha = document.createElement("li");
  const data = document.createElement("time");
  data.dateTime = tentativa.data;
  data.textContent = formatarData(tentativa.data);
  const problema = document.createElement("strong");
  problema.textContent = tentativa.nome;
  const meta = document.createElement("small");
  meta.className = "detalhes";
  meta.textContent = detalhes(tentativa);
  problema.append(meta);
  const verdict = document.createElement("span");
  verdict.textContent = tentativa.verdict;
  linha.append(data, problema, verdict);
  if (tentativa.problema) {
    const botao = document.createElement("button");
    botao.type = "button";
    botao.dataset.tentativa = tentativa.id;
    botao.textContent = dados.reflexoes[tentativa.problema] ? "Ver reflexão" : "Abrir Diário";
    botao.setAttribute("aria-label", botao.textContent + " de " + tentativa.nome + ", " + data.textContent);
    linha.append(botao);
  } else {
    const nota = document.createElement("small");
    nota.textContent = "Diário indisponível. O problema não pôde ser identificado.";
    linha.append(nota);
  }
  return linha;
}

function atualizarTrajetoria(fase = consultando ? "andamento" : importacao) {
  const tentativas = [...dados.tentativas].sort((a, b) => b.data.localeCompare(a.data) || b.id - a.id);
  const comProblema = tentativas.filter(tentativa => tentativa.problema);
  conteudo.querySelector('[data-count="tentativas"]').textContent = tentativas.length;
  conteudo.querySelector('[data-count="tentados"]').textContent = new Set(comProblema.map(t => t.problema)).size;
  conteudo.querySelector('[data-count="resolvidos"]').textContent = new Set(
    comProblema.filter(t => t.verdict === "Aceita").map(t => t.problema)
  ).size;

  const status = conteudo.querySelector("[data-status]");
  const mensagens = {
    inicial: "Nenhuma importação realizada.",
    andamento: "Consultando as submissões…",
    normal: "Histórico atualizado.",
    vazio: "A consulta foi concluída sem submissões.",
    falha: tentativas.length
      ? "A conexão falhou. Seu histórico salvo continua disponível."
      : "A conexão falhou. Tente importar novamente.",
  };
  status.textContent = mensagens[fase];
  status.classList.toggle("erro", fase === "falha");
  status.classList.toggle("andamento", fase === "andamento");
  const botao = conteudo.querySelector('[data-action="importar"]');
  botao.setAttribute("aria-disabled", String(fase === "andamento"));
  botao.textContent = fase === "falha" ? "Tentar novamente" : "Importar submissões";
  conteudo.querySelector("[data-ultima]").textContent = dados.ultimaImportacao
    ? "Última importação bem-sucedida: " + formatarData(dados.ultimaImportacao)
    : "";
  conteudo.querySelector(".historico").hidden = tentativas.length === 0;
  if (tentativas.length) {
    conteudo.querySelector("[data-periodo]").textContent =
      "Período salvo: " + formatarData(tentativas.at(-1).data) + " a " + formatarData(tentativas[0].data);
  }
  preencherAssuntos(assuntoTrajetoria);
  atualizarAnalise();
  const visiveis = tentativas.filter(t => !assuntoTrajetoria || t.tags?.includes(assuntoTrajetoria));
  conteudo.querySelector("[data-tentativas]").replaceChildren(...visiveis.map(criarLinha));
}

async function importar() {
  if (consultando) return;
  const cenario = conteudo.querySelector("#cenario").value;
  consultando = true;
  nav.querySelector('[data-page="conta"]').disabled = true;
  nav.querySelector('[data-page="trajetoria"]').disabled = true;
  atualizarTrajetoria("andamento");
  await new Promise(resolve => setTimeout(resolve, 550));
  if (cenario !== "falha") {
    const porId = new Map(dados.tentativas.map(tentativa => [tentativa.id, tentativa]));
    const atualizadas = cenario === "atualizacao" || porId.has(105);
    if (cenario !== "vazio") {
      for (const tentativa of amostra) {
        const registro = atualizadas && tentativa.id === 101 ? { ...tentativa, verdict: "Aceita" } : tentativa;
        porId.set(registro.id, { ...registro, data: porId.get(registro.id)?.data ?? registro.data });
      }
      if (atualizadas) {
        porId.set(105, { ...amostra.find(t => t.id === 101), id: 105, data: porId.get(105)?.data ?? diaLocal(), verdict: "Aceita" });
      }
    }
    if (cenario !== "vazio") {
      for (const [tag, dias] of [["Busca binária", 14], ["Strings", 7]]) {
        dados.revisoes[tag] ??= diaAnterior(dias);
      }
    }
    dados.tentativas = [...porId.values()];
    dados.ultimaImportacao = new Date().toISOString();
    persistir();
  }
  importacao = cenario === "atualizacao" ? "normal" : cenario;
  consultando = false;
  nav.querySelector('[data-page="conta"]').disabled = false;
  nav.querySelector('[data-page="trajetoria"]').disabled = false;
  if (conteudo.querySelector("[data-status]")) atualizarTrajetoria();
}

nav.addEventListener("click", evento => {
  const pagina = evento.target.closest("[data-page]");
  if (pagina && dados.sessao && dados.handle) exibir(pagina.dataset.page);
});

conteudo.addEventListener("change", evento => {
  if (!evento.target.matches("[data-assunto]")) return;
  if (conteudo.querySelector("[data-fichas]")) {
    assuntoCaderno = evento.target.value;
    atualizarCaderno();
  } else {
    assuntoTrajetoria = evento.target.value;
    atualizarTrajetoria();
  }
});

conteudo.addEventListener("click", evento => {
  const botao = evento.target.closest("button");
  if (!botao) return;
  if (botao.dataset.tentativa) {
    origemDiario = conteudo.querySelector("[data-fichas]") ? "caderno" : "trajetoria";
    tentativaAberta = dados.tentativas.find(item => item.id === Number(botao.dataset.tentativa));
    exibir("diario");
    return;
  }
  if (botao.dataset.filtro) {
    filtroCaderno = botao.dataset.filtro;
    atualizarCaderno();
    return;
  }
  if (botao.dataset.verAssunto) {
    assuntoTrajetoria = botao.dataset.verAssunto;
    atualizarTrajetoria();
    conteudo.querySelector("[data-assunto]").focus();
    return;
  }
  if (botao.dataset.revisar) {
    const tag = botao.dataset.revisar;
    dados.revisoes[tag] = diaLocal();
    persistir();
    atualizarAnalise();
    const equivalente = [...conteudo.querySelectorAll("[data-revisar]")].find(item => item.dataset.revisar === tag);
    equivalente.focus();
    conteudo.querySelector("[data-revisao-status]").textContent = "Revisão de " + tag + " registrada.";
    return;
  }
  if (botao.dataset.registro) {
    registroAberto = { ...dados.registros.find(item => item.id === Number(botao.dataset.registro)) };
    exibir("registro");
    return;
  }
  switch (botao.dataset.action) {
    case "alternar-acesso":
      criandoConta = !criandoConta;
      exibir("entrada", false);
      conteudo.querySelector("[data-boas-vindas]").tabIndex = -1;
      conteudo.querySelector("[data-boas-vindas]").focus();
      break;
    case "nova-nota":
    case "semana":
      registroAberto = { tipo: botao.dataset.action === "semana" ? "semana" : "nota" };
      exibir("registro");
      break;
    case "caderno":
      exibir("caderno");
      break;
    case "importar":
      importar();
      break;
    case "voltar":
      exibir(origemDiario, false);
      conteudo.querySelector('[data-tentativa="' + tentativaAberta.id + '"]')?.focus();
      break;
    case "sair":
      dados.sessao = false;
      persistir();
      exibir("entrada");
      break;
    case "confirmar":
      conteudo.querySelector("dialog").showModal();
      break;
    case "cancelar":
      conteudo.querySelector("dialog").close();
      break;
    case "excluir":
      dados = dadosIniciais();
      tentativaAberta = null;
      importacao = "inicial";
      criandoConta = false;
      filtroCaderno = "todos";
      assuntoCaderno = assuntoTrajetoria = "";
      persistir();
      exibir("entrada");
      break;
  }
});

conteudo.addEventListener("submit", evento => {
  evento.preventDefault();
  const formulario = evento.target;
  if (formulario.dataset.form === "acesso") {
    dados.sessao = true;
    persistir();
    exibir(dados.handle ? "caderno" : "vinculo");
  } else if (formulario.dataset.form === "vinculo") {
    const handle = formulario.elements.handle.value.trim().toLowerCase();
    if (handle !== "aprendiz_demo") {
      const erro = formulario.querySelector("#erro-handle");
      erro.hidden = false;
      erro.textContent = "Perfil de demonstração não encontrado. Use aprendiz_demo.";
      formulario.elements.handle.setAttribute("aria-invalid", "true");
      formulario.elements.handle.focus();
      return;
    }
    dados.handle = handle;
    persistir();
    exibir("trajetoria");
  } else if (formulario.dataset.form === "diario") {
    const texto = formulario.elements.reflexao.value.trim();
    const status = formulario.querySelector("[data-salvo]");
    status.hidden = false;
    if (!texto) {
      status.textContent = "Escreva uma reflexão antes de salvar.";
      formulario.elements.reflexao.focus();
      return;
    }
    dados.reflexoes[tentativaAberta.problema] = {
      texto, causa: formulario.elements.causa.value.trim(), passo: formulario.elements.passo.value.trim(),
    };
    persistir();
    status.textContent = "Reflexão salva.";
  } else if (formulario.dataset.form === "registro") {
    const texto = formulario.elements.texto.value.trim();
    const status = formulario.querySelector("[data-registro-salvo]");
    status.hidden = false;
    if (!texto) {
      status.textContent = "Escreva um registro antes de salvar.";
      formulario.elements.texto.focus();
      return;
    }
    const semanal = registroAberto.tipo === "semana";
    registroAberto = {
      ...registroAberto,
      id: registroAberto.id ?? Date.now(),
      data: registroAberto.data ?? diaLocal(),
      titulo: semanal ? "O que ficou desta semana" : formulario.elements.titulo.value.trim() || "Anotação pessoal",
      texto,
      passo: semanal ? formulario.elements.passo.value.trim() : "",
      contexto: semanal ? conteudo.querySelector("[data-contexto-semana]").textContent : "",
    };
    dados.registros = dados.registros.filter(item => item.id !== registroAberto.id).concat(registroAberto);
    persistir();
    status.textContent = "Registro salvo.";
  }
});

exibir(dados.sessao ? (dados.handle ? "caderno" : "vinculo") : "entrada", false);
