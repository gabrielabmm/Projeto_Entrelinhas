# Entrelinhas
*Existe aprendizado entre cada tentativa.*

Seu diário de evolução em programação competitiva. Projeto pessoal web, gratuito, em português, voltado a iniciantes e intermediários.

## Documentação
- [Visão](docs/produto/01-visao-do-produto.md)
- [Concorrentes](docs/produto/02-analise-de-concorrentes.md)
- [Viabilidade](docs/produto/03-viabilidade-tecnica.md)
- [Roadmap](ROADMAP.md)
- [POC01](poc/01-codeforces/README.md)

## Rodar a fundação local no Windows

Use JDK 21, Node.js com npm e Docker Desktop em execução. A partir da raiz do repositório, gere uma senha local se o arquivo de configuração ainda não existir e inicie o PostgreSQL:

```powershell
if (-not (Test-Path .env)) {
    $senha = [guid]::NewGuid().ToString('N')
    Set-Content -LiteralPath .env -Value "POSTGRES_PASSWORD=$senha" -Encoding ascii
}
docker compose up -d --wait postgres
```

O Compose lê a senha do arquivo `.env`, que o Git ignora. Use a mesma senha enquanto estiver usando o volume existente.

Em um terminal na raiz, inicie o backend:

```powershell
Set-Location backend
.\mvnw.cmd spring-boot:run "-Dspring-boot.run.profiles=local"
```

Em outro terminal na raiz, inicie o frontend:

```powershell
Set-Location frontend
npm.cmd ci
npm.cmd run dev
```

Abra `http://127.0.0.1:5173`. Clique em **Criar conta**, use um e-mail fictício e uma senha de pelo menos 12 caracteres. Depois, entre com os mesmos dados. Recarregue a página para conferir a sessão e clique em **Sair** para encerrá-la. Este fluxo é para validação local e ainda não envia confirmação de e-mail.

O perfil `local` permite usar o cookie de sessão com o HTTP do computador. Ao iniciar, o Flyway aplica as migrações ao PostgreSQL. Para conferir a infraestrutura separadamente, abra **Diagnóstico local → Verificar conexão local**. O Vite encaminha `/api/status` ao Spring Boot na porta 8080, que consulta o PostgreSQL na porta 5432.

Para rodar as verificações, use `.\mvnw.cmd test` em `backend` e `npm.cmd run build` em `frontend`. Para parar, use **Ctrl+C** nos dois terminais e `docker compose stop postgres` na raiz. O volume mantém os dados locais.

Status: fundação local disponível. Licença a definir; repositório público não implica licença open source.
