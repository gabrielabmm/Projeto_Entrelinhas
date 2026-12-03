# Integração com o Codeforces no MVP

**Status: desenho aprovado.** Cada importação consulta até 100 submissões recentes do handle salvo. O Spring Boot concentra as chamadas ao Codeforces e devolve ao React o estado de cada operação. [Contratos da API](04-contratos-da-api.md) · [Validação da POC01](../../poc/01-codeforces/README.md)

## Quando atualizar

A primeira importação começa pela ação **Importar submissões**. Após o primeiro sucesso, abrir a Trajetória mostra o histórico salvo imediatamente e pode iniciar uma atualização em segundo plano se já passou pelo menos uma hora desde o último sucesso. O React faz uma verificação por abertura. O servidor decide pela data salva e pela existência de uma operação ativa. Com a Trajetória fechada, não são iniciadas atualizações programadas.

**Atualizar agora** permite pedir uma atualização antes de completar uma hora. Os limites do adaptador continuam valendo. Se já houver uma operação ativa, ambos os disparos acompanham essa mesma operação. Uma falha preserva o histórico e a data do último sucesso. A interface permite uma nova tentativa pelo botão e uma visita posterior pode disparar outra atualização.

## Vínculo e consultas

- O adaptador usa `user.info` para montar uma prévia com o nome público e o link do perfil. O servidor valida a escolha antes de gravar a confirmação. Se o perfil for inexistente ou a consulta estiver indisponível, a interface recebe mensagens distintas e o vínculo atual é preservado.
- A importação usa `user.status` com `from=1` e `count=100`. Tags e dificuldade são lidas do problema quando presentes na resposta. O histórico acumulado preserva tentativas anteriores à janela e pode ter lacunas entre importações.
- O MVP usa um único consumidor de importações no servidor. As consultas de vínculo e importação passam pelo mesmo controle de intervalo. A referência experimental é 2,1 segundos entre inícios de chamadas. Intervalo, timeout e condições de uso serão conferidos antes de habilitar a integração real.

## Fluxo da importação

1. O pedido autorizado grava uma operação pendente no banco e retorna `202`. O banco garante no máximo uma operação ativa por vínculo, mesmo se dois pedidos chegarem juntos. O segundo pedido recebe `409` com a referência à operação ativa.
2. O consumidor assume a operação, registra o início e consulta o Codeforces fora da transação de gravação das submissões. A interface acompanha o estado pela URL da operação.
3. O adaptador valida a resposta e normaliza as submissões. A transação insere ou atualiza pela chave conta + plataforma + ID externo e confirma, junto, o resultado da operação e o instante do último sucesso. Uma lista vazia conclui com estado `vazia` e preserva as tentativas anteriores.
4. Se a consulta ou a gravação falhar, o servidor registra a falha sem alterar o último sucesso. Em caso de reinício, as operações pendentes podem ser retomadas. Operações em execução cujo prazo tenha expirado serão encerradas como falha. Uma execução expirada ou cujo vínculo tenha sido excluído perde a autorização de gravar. A pessoa pode disparar uma nova importação após uma falha.

## Dados de origem e tratamento de falhas

O adaptador preserva o verdict original e seu estado normalizado. Identifica problemas por concurso e índice ou conjunto e índice quando disponíveis e confiáveis. Referências incompletas ficam ausentes, com a tentativa preservada no histórico. A estabilidade dessas chaves deve ser verificada antes de habilitar o vínculo com o Diário. Dificuldade ausente permanece ausente.

Configure um tempo limite por chamada. Para o primeiro incremento, uma falha termina a operação e a interface permite repetir manualmente. Se houver indicação de limite de chamadas, o controle do adaptador respeita o tempo de espera informado quando disponível. Registros operacionais identificam a operação e a categoria do erro sem incluir reflexões ou o corpo bruto da resposta.

## Cenários para validar na implementação

| Cenário | Resultado esperado |
|---|---|
| Reimportar a mesma janela | A contagem permanece igual. Um verdict reavaliado atualiza o ID existente. |
| Resposta vazia | A interface mostra o resultado vazio. O histórico anterior e as reflexões permanecem disponíveis. |
| Timeout, resposta inválida ou falha no banco | A operação termina em falha. O histórico e a data do último sucesso permanecem consistentes. |
| Dois disparos para o mesmo vínculo | Apenas uma consulta de importação é iniciada. O segundo pedido aponta para a operação ativa. |
| Abertura da Trajetória | Antes do primeiro sucesso ou com sucesso há menos de uma hora, continua lendo o histórico sem iniciar uma importação. Com sucesso há pelo menos uma hora, mostra os dados salvos e inicia uma atualização em segundo plano. |
| Reinício ou exclusão durante a importação | Um trabalho interrompido tem estado recuperável ou terminal. Uma execução antiga não volta a gravar depois da expiração ou exclusão do vínculo. |
| Troca de handle durante uma importação | O vínculo anterior perde a autorização de gravar. A Trajetória do novo vínculo começa vazia e o Diário continua acessível. |

Os testes do servidor devem usar um adaptador simulado antes do percurso com o Codeforces real.
