# Mapa de telas e fluxos do MVP

O fluxo principal começa na conta do Entrelinhas e termina com uma reflexão que pode ser reencontrada por outra tentativa do mesmo problema. [Requisitos do MVP](05-requisitos-mvp.md)

## Mapa de telas

| Tela | Para que serve | Próxima ação |
|---|---|---|
| Entrar ou criar conta | Acessar o espaço privado do Entrelinhas. | Configurar o Codeforces no primeiro acesso ou abrir a Trajetória se já houver vínculo. |
| Vincular Codeforces | Informar o handle público e conferir a prévia do perfil. Um erro de validação permite corrigir o valor. | Confirmar o vínculo e abrir a Trajetória. |
| Trajetória | Ver o recorte importado, a última importação bem-sucedida, três contagens e a lista de tentativas. | Importar submissões ou abrir o Diário de um problema identificado. |
| Diário do problema | Escrever, editar e salvar uma reflexão privada e uma causa de erro opcional. | Voltar à Trajetória no ponto de origem. |
| Conta | Consultar ou corrigir o handle vinculado, sair ou excluir a conta. | Confirmar a troca ou a exclusão, ou voltar ao fluxo. |

A navegação principal oferece **Diário**, **Trajetória** e **Conta**. O Diário reúne problemas, anotações pessoais e reflexões semanais com filtros por tipo e assunto. Uma tentativa identificada abre a mesma reflexão de problema a partir do Diário ou da Trajetória. Reflexões preservadas durante uma troca continuam acessíveis pelo Diário.

O vínculo inicial mostra uma prévia do perfil e um link para conferência no Codeforces antes de **Usar este perfil**. Em **Conta → Corrigir handle**, a mesma prévia antecede a confirmação de que o histórico importado será reiniciado. Se a pessoa cancelar, ela volta à Conta com os dados atuais. Após confirmar, a Trajetória oferece a primeira importação do novo perfil.

Na Trajetória, o Top 3 leva ao histórico filtrado por assunto. A lista de revisões mostra a última tentativa, a última revisão e a ação de registrar uma revisão. A reflexão semanal, acessível pela Trajetória ou pelo Diário, apresenta o contexto observado e perguntas sobre causa percebida e ação prática.

## Fluxos

1. **Primeiro acesso.** Criar conta ou entrar → informar e salvar o handle público → abrir a Trajetória → selecionar **Importar submissões** → consultar os resultados.
2. **Retorno.** Entrar → abrir a Trajetória com o histórico salvo → acompanhar a atualização em segundo plano se passou pelo menos uma hora desde o último sucesso. A ação **Atualizar agora** permite atualizar antes desse intervalo. A interface indica que cada consulta cobre até 100 submissões recentes.
3. **Reflexão.** Escolher uma tentativa com problema identificado → abrir o Diário → escrever a reflexão e, se quiser, informar uma causa de erro → salvar → voltar ao histórico. Ao abrir outra tentativa do mesmo problema, a reflexão salva reaparece.
4. **Exclusão.** Abrir Conta → selecionar a exclusão → revisar o que será removido → cancelar e voltar à Conta ou confirmar e retornar à tela de entrada com a sessão encerrada.

## Estados para os wireframes

| Estado | O que a pessoa vê e pode fazer |
|---|---|
| Primeira importação pendente | A Trajetória indica que ainda não houve importação e oferece **Importar submissões**. |
| Importação em andamento | Uma mensagem de estado informa que a consulta começou. |
| Importação bem-sucedida e vazia | A Trajetória informa que a consulta não encontrou submissões e mostra a data do sucesso. Se houver histórico anterior, ele continua visível. |
| Falha de importação | A interface mostra a falha e oferece uma nova tentativa. O histórico e a data do último sucesso permanecem visíveis se existirem. |
| Tentativa sem referência confiável | A tentativa aparece na lista e entra no total. A interface explica em texto por que o Diário está indisponível para ela. |
| Reflexão salva | A interface confirma o salvamento em texto e oferece o caminho de volta ao histórico. |

Nos esboços, os estados terão texto visível e a ordem de navegação por teclado vai acompanhar a sequência de leitura, com foco visível.

## Direção visual aprovada

- Fundo creme, texto marrom espresso, azul suave em áreas de apoio e amarelo-manteiga em destaques pontuais.
- Trajetória em grade, com as três contagens acima da lista de tentativas. No celular, os blocos se reorganizam conforme o espaço.
- Diário com aparência de ficha de caderno e o nome do problema no topo da área de escrita.
- Títulos serifados, texto simples para leitura e formulários, e listras discretas no vínculo inicial. Os tons finais serão escolhidos com verificação de contraste.
- Na entrada, uma ficha creme central aparece sobre listras verticais de azul suave e bege quente.

Referência visual: [Pasta Entrelinhas no Pinterest](https://br.pinterest.com/182772287382a/entrelinhas/).
