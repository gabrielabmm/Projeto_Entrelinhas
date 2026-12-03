# Escopo e priorização do MVP

Proposta registrada em 01/12/2026.

O primeiro fluxo utilizável do Entrelinhas permite importar a prática recente do Codeforces, consultar as tentativas e registrar o que foi aprendido. A Trajetória ajuda a encontrar o problema. O Diário permite registrar e recuperar uma reflexão privada sobre ele.

## Ordem de entrega

| Ordem | Entrega | Escopo |
|---|---|---|
| 1 | Conta, perfil e privacidade | Criar uma conta, conferir uma prévia do perfil público do Codeforces, vincular ou corrigir o handle e gerenciar os próprios dados. A correção reinicia o histórico da Trajetória e preserva os registros pessoais. |
| 2 | Importação e histórico | Iniciar a primeira importação manualmente. Depois, atualizar ao abrir a Trajetória se passou pelo menos uma hora desde o último sucesso. Manter **Atualizar agora** e consultar até 100 submissões recentes por importação. Mostrar a data da última sincronização e seu resultado. Preservar o histórico salvo, evitar duplicatas e atualizar verdicts que mudaram dentro da janela consultada. |
| 3 | Trajetória e análise por assunto | Listar submissões com data, problema, verdict e dificuldade quando disponível. Mostrar as contagens gerais, o Top 3 por erros, a taxa de erro e as datas da última tentativa e revisão por assunto. Filtrar o histórico por assunto e registrar revisões. |
| 4 | Diário e reflexão guiada | Reunir tentativas, anotações e reflexões em um histórico privado com filtros. Oferecer reflexão por problema e reflexão semanal guiada pelos dados, com causa informada pela pessoa e próximo passo recuperável. |

O primeiro ciclo de uso próprio reúne as quatro entregas. A avaliação inicial observa se a pessoa consegue identificar onde mais erra, decidir o que revisar e reencontrar um próximo passo. Privacidade e acessibilidade entram desde o primeiro fluxo, com navegação por teclado, foco visível e estados identificados por texto.

## Limites do primeiro fluxo

- O histórico pode ter lacunas se houver mais de 100 submissões entre duas importações. Importação completa e atualizações programadas com a Trajetória fechada serão reconsideradas após o uso próprio. [Validação do Codeforces](../../poc/01-codeforces/README.md) · [Sincronização](../../poc/04-sincronizacao/README.md)
- Antes de associar reflexões às tentativas, é preciso conferir se a referência de problema do Codeforces atende a esse uso. Tempo de estudo, consulta a editorial e independência ficam para um incremento posterior do Diário. [Normalização](../../poc/03-normalizacao/README.md)
- AtCoder, gráficos avançados, histórico de rating na interface, Mapa de habilidades, recomendações, revisão espaçada adaptativa, Conexões e Retrospectiva ficam para incrementos posteriores. O MVP usa revisão marcada pela pessoa e indicadores de 7 e 14 dias. [Visão do produto](01-visao-do-produto.md) · [Algoritmos](../../poc/05-algoritmos/README.md)
