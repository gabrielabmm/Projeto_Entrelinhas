# Contratos da API do MVP

**Status: aprovado.** O React usa JSON para conversar com o Spring Boot. O servidor identifica a conta pela sessão em todas as operações privadas. [Modelo de dados](03-modelo-de-dados.md) · [Requisitos](../produto/05-requisitos-mvp.md)

## Rotas propostas

Todas as rotas abaixo têm o prefixo `/api/v1`.

| Método e rota | Entrada e resultado |
|---|---|
| `GET /conta` | Retorna a conta atual e o handle vinculado, quando houver. |
| `DELETE /conta` | Exclui os dados da conta e encerra suas sessões. Retorna `204` após concluir a exclusão. |
| `POST /vinculos/codeforces/previa` | Recebe o `handle` e retorna o nome público confirmado pela fonte e o link do perfil. A consulta não altera o vínculo. |
| `PUT /vinculos/codeforces` | Confirma o handle escolhido. Cria o vínculo inicial com `201`. O mesmo handle preserva o histórico. Para corrigir, exige confirmação explícita e o identificador do vínculo que está sendo substituído. A troca inicia um histórico vazio. Um vínculo já alterado por outro pedido retorna `409`. |
| `POST /importacoes/codeforces` | Recebe `gatilho` com `manual` ou `abertura_trajetoria`. Inicia importação de até 100 submissões recentes e retorna `202` com a URL de acompanhamento. Para abertura da Trajetória, retorna `204` se ainda não houve sucesso ou se passou menos de uma hora desde o último sucesso. |
| `GET /importacoes/codeforces` | Retorna a operação mais recente, se houver, e o instante do último sucesso. |
| `GET /importacoes/codeforces/{id}` | Retorna o estado e o resultado da operação solicitada. |
| `GET /trajetoria` | Retorna contagens de tentativas, problemas distintos tentados e resolvidos, além do recorte coberto. |
| `GET /submissoes` | Lista tentativas da mais recente para a mais antiga. Aceita `assunto`, `cursor` e `limite`. |
| `GET /assuntos` | Retorna indicadores por assunto, datas de última tentativa e revisão, prioridade e Top 3. |
| `PUT /assuntos/{id}/ultima-revisao` | Registra o dia atual como última revisão e devolve a data atualizada. A regra de fuso será definida no detalhamento. |
| `GET /diario` | Lista o histórico do Diário. Aceita `tipo`, `assunto`, `cursor` e `limite`. |
| `GET /diario/problemas/{id}` | Retorna o contexto do problema nas tentativas da conta e a reflexão, se existir. |
| `PUT /diario/problemas/{id}/reflexao` | Cria ou atualiza a reflexão por problema. Recebe `texto` e, opcionalmente, `causa` e `proximoPasso`. |
| `POST /diario/anotacoes` | Cria anotação pessoal com título, texto e assuntos opcionais. |
| `GET /diario/reflexoes-semanais/contexto` | Gera o contexto dos últimos sete dias e devolve uma referência ao conteúdo exibido. |
| `POST /diario/reflexoes-semanais` | Salva a causa percebida e o próximo passo com o contexto exibido. O servidor valida a referência para a conta atual. |
| `GET /diario/registros/{id}` | Reabre uma anotação ou reflexão semanal da conta e retorna seu tipo e conteúdo. |

Os contratos de criação de conta, abertura e encerramento de sessão estão na [decisão de segurança e autenticação](06-seguranca-e-autenticacao.md).

## Comportamento e formatos

- A importação pode estar `em_andamento`, `concluida`, `vazia` ou `falhou`. Um novo disparo enquanto existe uma operação ativa recebe `409` e a referência à operação ativa. Uma consulta vazia atualiza o último sucesso sem apagar tentativas. Uma falha preserva o último sucesso e o histórico.
- Uma submissão traz ID externo, instante, verdict original e normalizado e referência ao problema, que pode ser `null`. A dificuldade também pode ser `null`. A taxa de erro é uma fração entre 0 e 1 ou `null` quando faltam resultados finais.
- As listas paginadas retornam `itens` e `proximoCursor`. O cursor é opaco e usa ordenação com desempate por ID. Ao fim da lista, o cursor é `null`. O limite de leitura do histórico é independente da janela de importação.
- Instantes de submissão e importação são enviados em UTC em ISO 8601. Datas de revisão e limites de períodos usam `AAAA-MM-DD`.
- Erros retornam `codigo` e `mensagem`. Usar `401` sem sessão, `404` para recurso inexistente ou fora da conta, `409` em conflito e `422` para dados inválidos. Uma indisponibilidade do Codeforces ao validar o handle recebe mensagem distinta de perfil inexistente.

## Exemplo

Ao clicar em **Importar submissões** ou **Atualizar agora**, o React envia um pedido manual. Ao abrir a Trajetória, carrega o histórico sem esperar pela importação e envia um pedido de atualização por abertura. Se receber `202` ou `409` com referência à operação ativa, acompanha essa operação e recarrega a Trajetória após o sucesso. As consultas `GET` apenas leem dados. Ao abrir um assunto do Top 3, o React usa seu ID para filtrar o histórico. Duas tentativas do mesmo problema abrem o mesmo recurso de reflexão.

O formato da referência ao contexto semanal e a retenção dos resultados de importação serão detalhados junto das decisões de integração e segurança.
