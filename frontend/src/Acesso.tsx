import { useEffect, useState } from "react";
import type { FormEvent } from "react";

const base = "/api/v1";
type Tela = "entrar" | "cadastro";

async function consultarConta(signal?: AbortSignal): Promise<string | null> {
  const resposta = await fetch(base + "/conta", { signal });
  if (resposta.status === 401) return null;
  if (!resposta.ok) throw new Error("Não foi possível consultar sua sessão.");
  const conta: { email: string } = await resposta.json();
  return conta.email;
}

async function enviar(caminho: string, metodo: string, corpo?: string, tipo?: string) {
  const resposta = await fetch(base + "/csrf");
  if (!resposta.ok) throw new Error("Não foi possível preparar a solicitação.");
  const csrf: { cabecalho: string; token: string } = await resposta.json();
  const headers = new Headers({ [csrf.cabecalho]: csrf.token });
  if (tipo) headers.set("Content-Type", tipo);
  return fetch(base + caminho, { method: metodo, headers, body: corpo });
}

export function Acesso() {
  const [tela, definirTela] = useState<Tela>("entrar");
  const [conta, definirConta] = useState<string | null>(null);
  const [email, definirEmail] = useState("");
  const [carregando, definirCarregando] = useState(true);
  const [ocupado, definirOcupado] = useState(false);
  const [erro, definirErro] = useState("");
  const [aviso, definirAviso] = useState("");
  const cadastro = tela === "cadastro";

  useEffect(() => {
    const requisicao = new AbortController();
    void consultarConta(requisicao.signal)
      .then(definirConta)
      .catch(() => {
        if (!requisicao.signal.aborted) definirErro("Não foi possível consultar sua sessão. Confira o servidor e recarregue.");
      })
      .finally(() => {
        if (!requisicao.signal.aborted) definirCarregando(false);
      });
    return () => requisicao.abort();
  }, []);

  function alternarTela(proxima: Tela) {
    definirTela(proxima);
    definirErro("");
    definirAviso("");
  }

  async function submeter(evento: FormEvent<HTMLFormElement>) {
    evento.preventDefault();
    const campos = new FormData(evento.currentTarget);
    const senha = String(campos.get("senha") ?? "");
    definirErro("");
    definirAviso("");
    if (cadastro && senha !== campos.get("confirmacao")) {
      definirErro("As senhas precisam ser iguais.");
      return;
    }
    definirOcupado(true);
    try {
      const resposta = cadastro
        ? await enviar("/contas", "POST", JSON.stringify({ email, senha }), "application/json")
        : await enviar("/sessao", "POST", new URLSearchParams({ email, senha }).toString(), "application/x-www-form-urlencoded");
      if (!resposta.ok) {
        if (resposta.status === 401) throw new Error("E-mail ou senha inválidos.");
        if (resposta.status === 422) throw new Error("Confira o e-mail e use uma senha de 12 a 128 caracteres.");
        throw new Error("Não foi possível concluir. Tente novamente.");
      }
      if (cadastro) {
        alternarTela("entrar");
        definirAviso("Solicitação recebida. Você pode tentar entrar com suas credenciais.");
      } else {
        const atual = await consultarConta();
        if (!atual) throw new Error("O navegador não recebeu uma sessão válida.");
        definirConta(atual);
      }
    } catch (falha) {
      definirErro(falha instanceof Error && !(falha instanceof TypeError)
        ? falha.message : "Não foi possível conectar ao servidor.");
    } finally {
      definirOcupado(false);
    }
  }

  async function sair() {
    definirOcupado(true);
    definirErro("");
    try {
      const resposta = await enviar("/sessao", "DELETE");
      if (!resposta.ok) throw new Error();
      definirConta(null);
      definirAviso("Você saiu da sua conta.");
    } catch {
      definirErro("Não foi possível sair. Tente novamente.");
    } finally {
      definirOcupado(false);
    }
  }

  return (
    <main className="fundo-acesso">
      <section className="ficha-acesso" aria-labelledby="titulo-acesso">
        <p className="sobretitulo">Seu espaço de aprendizado</p>
        <h1 id="titulo-acesso">Entrelinhas</h1>
        <p className="saudacao">{cadastro && !conta ? "Comece seu diário." : "Que bom ter você aqui."}</p>
        {carregando ? <p role="status">Verificando sua sessão…</p> : conta ? (
          <>
            <p>Você entrou como <strong>{conta}</strong>.</p>
            <button type="button" disabled={ocupado} onClick={sair}>Sair</button>
          </>
        ) : (
          <form key={tela} onSubmit={submeter}>
            <label htmlFor="email">E-mail</label>
            <input id="email" name="email" type="email" autoComplete="username" value={email}
              onChange={evento => definirEmail(evento.target.value)} maxLength={254} required />
            <label htmlFor="senha">Senha</label>
            <input id="senha" name="senha" type="password" autoComplete={cadastro ? "new-password" : "current-password"}
              minLength={cadastro ? 12 : undefined} maxLength={128} required />
            {cadastro && <>
              <label htmlFor="confirmacao">Confirmar senha</label>
              <input id="confirmacao" name="confirmacao" type="password" autoComplete="new-password"
                minLength={12} maxLength={128} required />
              <p className="dica">Use pelo menos 12 caracteres.</p>
            </>}
            <button disabled={ocupado} type="submit">{cadastro ? "Criar minha conta" : "Entrar no Entrelinhas"}</button>
            <button disabled={ocupado} className="secundario" type="button"
              onClick={() => alternarTela(cadastro ? "entrar" : "cadastro")}>
              {cadastro ? "Já possuo uma conta" : "Criar conta"}
            </button>
          </form>
        )}
        {erro && <p role="alert" className="erro-acesso">{erro}</p>}
        {aviso && <p role="status">{aviso}</p>}
      </section>
    </main>
  );
}
