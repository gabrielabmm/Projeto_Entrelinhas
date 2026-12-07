# Segurança e autenticação do MVP

**Status: aprovado.** O Entrelinhas usa uma conta própria para proteger o histórico e o Diário. O vínculo com o Codeforces usa o handle público apenas para importar a prática. [Requisitos do MVP](../produto/05-requisitos-mvp.md)

## Login e sessão

A proposta é entrar com **e-mail e senha do Entrelinhas**, como nas telas aprovadas. O Spring Security cuida da autenticação. O servidor guarda um hash de senha usando um codificador adaptativo e guarda a sessão no servidor. O navegador recebe um identificador de sessão em cookie com `HttpOnly`, `Secure` em HTTPS e `SameSite=Lax`. O React não guarda tokens no armazenamento local.

Em produção, interface e API são servidas na mesma origem, via HTTPS. O servidor troca o identificador da sessão depois do login, aplica expiração e invalida a sessão ao sair. Requisições que alteram estado usam proteção CSRF, inclusive login e logout. Tentativas de login e recuperação terão limites de frequência e mensagens que evitam revelar a existência de contas. Antes da abertura pública, a confirmação de e-mail e a recuperação de senha devem estar disponíveis. O fluxo de recuperação usa link de uso único e prazo curto.

## Contratos de acesso propostos

| Ação | Interface com a API |
|---|---|
| Obter proteção CSRF | `GET /api/v1/csrf` devolve o token que a interface envia no cabeçalho das operações de escrita. A interface obtém um novo token após transições de sessão. |
| Criar conta | `POST /api/v1/contas` recebe `email` e `senha` em JSON. O incremento local retorna `202` também para e-mails já cadastrados e preserva a conta existente. O envio da confirmação fica para o incremento de abertura pública. |
| Entrar | `POST /api/v1/sessao` recebe `email` e `senha` como formulário codificado. Uma autenticação bem-sucedida estabelece a sessão e retorna `204`. Uma falha retorna `401`. |
| Sair | `DELETE /api/v1/sessao` invalida a sessão atual e limpa o cookie. |
| Excluir conta | `DELETE /api/v1/conta` exige autenticação recente. A interface solicita uma nova autenticação quando necessário. Depois de concluída a exclusão, todas as sessões da conta são invalidadas. |

Os contratos de confirmação, recuperação, tempos de expiração e persistência das sessões serão detalhados antes da implementação de acesso público.

## Privacidade e autorização

- Toda operação privada resolve a conta no servidor pela sessão. Consultas e gravações são limitadas a essa conta, inclusive ao usar IDs de importação, revisão ou Diário recebidos pela API. Os metadados públicos de um problema podem ser compartilhados pelas contas. As reflexões permanecem privadas.
- Chamadas de atualização automática exigem a mesma autenticação e proteção CSRF que as manuais. Se uma conta for excluída durante uma importação, a operação perde a autorização para gravar dados.
- A exclusão remove vínculo, importações, submissões salvas, revisões e Diário da conta. Os logs guardam o necessário para diagnosticar a operação, como identificador e categoria da falha. Senhas, tokens e textos do Diário ficam fora dos logs.

## Verificações antes de disponibilizar o MVP

1. Com duas contas, tentar abrir, alterar e excluir recursos privados pertencentes à outra conta, usando IDs recebidos por URL ou pelo corpo do pedido.
2. Confirmar a rejeição de operações de escrita sem proteção CSRF e sem sessão válida. Checar a revogação do acesso após saída, recuperação de senha e exclusão.
3. Simular a exclusão durante uma importação e conferir que o trabalho antigo fica sem acesso à conta e não grava novos registros.
4. Verificar que erros de login e recuperação apresentam mensagens genéricas e que credenciais e reflexões ficam fora dos logs.
