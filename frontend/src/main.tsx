import { useState } from "react";
import { createRoot } from "react-dom/client";
import { Acesso } from "./Acesso";
import "./estilos.css";

function Diagnostico() {
  const [mensagem, definirMensagem] = useState("");
  const [consultando, definirConsultando] = useState(false);

  async function verificarConexao() {
    definirConsultando(true);
    definirMensagem("Verificando a conexão…");
    try {
      const resposta = await fetch("/api/status", { signal: AbortSignal.timeout(5000) });
      const status = await resposta.json();
      if (resposta.ok && status.api === "disponivel" && status.banco === "disponivel") {
        definirMensagem("Servidor e PostgreSQL conectados.");
      } else if (resposta.status === 503 && status.api === "disponivel" && status.banco === "indisponivel") {
        definirMensagem("Servidor conectado. PostgreSQL indisponível.");
      } else {
        definirMensagem("O servidor retornou uma resposta inesperada.");
      }
    } catch {
      definirMensagem("Servidor indisponível. Confira se o Spring Boot está em execução.");
    } finally {
      definirConsultando(false);
    }
  }

  return (
    <details className="diagnostico">
      <summary>Diagnóstico local</summary>
      <button type="button" disabled={consultando} onClick={verificarConexao}>
        Verificar conexão local
      </button>
      <p role="status">{mensagem}</p>
    </details>
  );
}

createRoot(document.getElementById("root")!).render(<><Acesso /><Diagnostico /></>);
