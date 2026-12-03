# Requisitos do MVP

Requisitos aprovados em 01/12/2026, com base no [escopo do MVP](04-escopo-e-priorizacao-mvp.md).

## Conta e vínculo com o Codeforces

A pessoa se autentica com o e-mail e a senha da própria conta do Entrelinhas para acessar o histórico salvo e o Diário. [Decisão de autenticação](../arquitetura/06-seguranca-e-autenticacao.md)

Na configuração da integração, a pessoa informa o handle público do Codeforces, confere o nome retornado e pode abrir o perfil antes de confirmar. O Entrelinhas salva o handle como fonte das próximas importações. A tela **Conta** oferece **Corrigir handle**, com a mesma prévia antes da confirmação.

A confirmação da troca explica que o histórico importado do perfil anterior será removido da Trajetória. Anotações, reflexões e revisões registradas pela pessoa permanecem disponíveis. Reflexões por problema continuam acessíveis pelo Diário, inclusive quando o problema ainda não aparece no histórico novo. O contexto salvo nas reflexões semanais preserva a identificação do perfil de origem e fica fora dos indicadores do novo vínculo.

O vínculo identifica o perfil público a consultar. A titularidade do perfil permanece sem verificação.

### Critério de aceitação

Dada uma pessoa autenticada no Entrelinhas, ao informar um handle público válido, ela consegue salvá-lo e iniciar uma importação sem fornecer a senha do Codeforces. Nas próximas importações, o Entrelinhas reutiliza o handle salvo.

## Requisitos funcionais e histórias

| ID | História de usuário | Comportamento esperado |
|---|---|---|
| RF01 | Quero criar e acessar minha conta para guardar minha prática e minhas reflexões. | Criar conta, entrar e sair. Exigir autenticação para acessar dados privados. |
| RF02 | Quero confirmar e, se precisar, corrigir meu handle do Codeforces. | Mostrar uma prévia do perfil antes do vínculo inicial ou da correção. Após confirmar a correção, substituir o vínculo, reiniciar o histórico importado e preservar os registros pessoais. |
| RF03 | Quero atualizar meu histórico quando precisar. | Iniciar a primeira importação manualmente. Nas visitas seguintes, mostrar o histórico salvo e atualizar em segundo plano ao abrir a Trajetória se passou pelo menos uma hora desde o último sucesso. Manter **Atualizar agora**. Cada consulta busca até 100 submissões recentes e a interface mostra andamento, resultado e data do último sucesso. |
| RF04 | Quero entender minha prática recente e reencontrar uma tentativa. | Listar as submissões da mais recente para a mais antiga, com data, problema e verdict. Mostrar os totais de tentativas, problemas distintos tentados e resolvidos, com o recorte dos dados importados. |
| RF05 | Quero registrar e reencontrar o que aprendi em um problema. | Criar e editar uma reflexão privada por problema, com um campo opcional de causa de erro informado pela pessoa. As tentativas do mesmo problema dão acesso à mesma reflexão. |
| RF06 | Quero poder encerrar minha conta e excluir meus dados. | Após confirmação, excluir a conta, o vínculo, o histórico importado, o estado da importação e as reflexões. Encerrar as sessões da conta. |

## Regras de negócio

- A chave de uma submissão no histórico da conta é a plataforma e o ID externo. Em uma importação, um ID já salvo atualiza o registro existente. Submissões salvas fora da janela consultada permanecem no histórico.
- A janela de consulta cobre até 100 submissões recentes por solicitação. O histórico acumulado pode conter lacunas. Uma falha preserva os dados existentes e a data da última importação bem-sucedida.
- Cada submissão salva conta como uma tentativa. Cada referência confiável conta uma vez como problema tentado. O problema conta como resolvido se pelo menos uma submissão conhecida para ele estiver aceita. A referência do Codeforces será conferida antes de habilitar o Diário.
- Uma submissão sem referência confiável aparece no histórico e entra no total de tentativas. As contagens por problema e o vínculo com o Diário exigem uma referência confiável. A interface informa em texto por que o Diário está indisponível naquela tentativa.
- O verdict preserva o resultado da origem. A causa de erro vem do relato da pessoa e pode ficar em branco. Alterações do verdict importado preservam a reflexão.

## Requisitos não funcionais

| ID | Requisito | Como verificar |
|---|---|---|
| RNF01 | Privacidade por padrão e autorização por conta. | Com duas contas, tentar consultar, alterar e excluir recursos privados uma da outra, inclusive por acesso direto. As operações devem ser recusadas sem expor dados. |
| RNF02 | Fluxo utilizável apenas com teclado e foco visível, como parte da meta WCAG 2.2 AA. | Criar conta, vincular handle, importar, consultar a Trajetória e editar uma reflexão usando o teclado. Verificar foco visível e ordem coerente. |
| RNF03 | Verdicts e estados da importação identificáveis por texto e acessíveis a leitores de tela. | Conferir mensagens de andamento, sucesso, vazio e falha com leitor de tela. Verificar que as informações permanecem compreensíveis sem depender de cor. |
| RNF04 | Preservação do histórico em falhas e consistência em reexecuções. | Simular timeout e falha durante o salvamento. Conferir que o histórico anterior permanece disponível e que repetir a operação não duplica registros. |

## Critérios de aceitação do fluxo

| Requisito | Cenário verificável |
|---|---|
| RF01 | Após entrar, a pessoa vê seus próprios dados. Depois de sair, um acesso direto ao Diário pede autenticação. |
| RF02 | Um handle válido exibe o nome retornado e um link para o Codeforces. Cancelar ou receber erro de validação mantém o vínculo e os dados atuais. Confirmar a troca remove as tentativas do perfil anterior da Trajetória, reinicia o estado de importação e mantém o acesso ao Diário. A primeira importação do perfil corrigido é manual. |
| RF03 | Uma consulta bem-sucedida sem submissões mostra um estado vazio. Se uma nova consulta falhar, a interface mostra a falha e preserva os dados salvos e a data do último sucesso. |
| RF03 | Ao abrir a Trajetória sem importação anterior bem-sucedida, a interface oferece a primeira importação manual. Se o último sucesso foi há menos de uma hora, abrir a tela não dispara atualização. Se foi há pelo menos uma hora, mostra o histórico salvo de imediato e inicia a atualização em segundo plano. Duas aberturas simultâneas acompanham a mesma operação. |
| RF03, RF04 | Dadas três submissões para dois problemas, com uma aceitação, a Trajetória mostra três tentativas, dois problemas tentados e um resolvido. Repetir a consulta mantém os totais. Se um verdict mudar para aceito no outro problema, o total de resolvidos passa para dois. |
| RF04, RF05 | Ao importar uma tentativa sem referência confiável, a lista exibe a submissão e o total de tentativas aumenta em um. Os totais por problema ficam iguais e a interface explica por que o Diário está indisponível naquela tentativa. |
| RF05 | Uma reflexão salva sem causa de erro pode ser reaberta por outra tentativa do mesmo problema. Ao editar e salvar, a versão atualizada permanece disponível depois de recarregar a página. |
| RF06 | Ao cancelar a exclusão, os dados ficam disponíveis. Ao confirmar, a sessão é encerrada e os recursos da conta são removidos. |

## Backlog inicial

| Ordem | Entrega | Dependência |
|---|---|---|
| 1 | Conta, sessão, autorização e exclusão de dados (RF01, RF06). | Aplicar a decisão de autenticação do Entrelinhas. |
| 2 | Vínculo inicial e importação manual ou ao abrir a Trajetória, com estados de sucesso, vazio e falha (RF02, RF03). | Conta disponível. |
| 3 | Trajetória mínima com lista, contagens e recorte visível (RF04). | Histórico importado. |
| 4 | Diário privado com reflexão e causa opcional (RF05). | Referência de problema conferida e acesso privado. |
| 5 | Percorrer o fluxo completo no uso próprio. | Verificar os critérios de aceitação, o isolamento por conta, a recuperação de falhas e a acessibilidade do fluxo. |

## Análise por assunto e reflexão guiada

| ID | Comportamento e critério de aceitação |
|---|---|
| RF07 | Exibir acertos, erros e taxa por tag do Codeforces. O Top 3 ordena pelo volume de erros, desempata pela maior taxa e depois pelo nome. Abrir um assunto filtra o histórico. A dificuldade original aparece quando disponível. |
| RF08 | Mostrar por assunto a última tentativa e a última revisão. Marcar como revisado salva a data da ação. Aos 7 dias, mostrar “Vale revisar”. Aos 14, mostrar “Prioridade alta”. Sem data, mostrar “Sem revisão registrada”. Importar tentativas preserva as datas de revisão. |
| RF09 | O Diário oferece histórico com filtros de tipo e assunto, anotação pessoal e reflexão semanal. A reflexão usa o histórico importado dos últimos sete dias e a recência das revisões para montar o contexto. A pessoa escreve a causa percebida e o próximo passo e pode reabrir o registro. |

Uma tentativa é computada uma vez para cada tag distinta atribuída ao problema. A taxa usa erros finais divididos pela soma de acertos e erros finais. Verdicts pendentes ou desconhecidos ficam fora da taxa. Um assunto sem resultado final fica sem taxa. Os números descrevem apenas o histórico importado. A dificuldade desconhecida fica ausente e o sistema não atribui causas automaticamente.

Depois da importação, o backlog prioriza o resumo e os filtros por assunto, seguido do registro de revisão e da reflexão guiada. No uso próprio, verificar os marcos de 7 e 14 dias e percorrer o caminho do indicador ao histórico, à reflexão e ao próximo passo salvo.
