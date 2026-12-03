# Identidade visual e componentes do MVP

O Entrelinhas usa referências de caderno e fichas de papel. A entrada tem uma ficha creme central sobre listras verticais em azul e bege. A Trajetória organiza as contagens acima do histórico. O Diário reserva a maior área da tela para a reflexão. [Mapa de telas e direção visual](06-mapa-de-telas-e-fluxos-mvp.md)

## Paleta

| Cor | Valor | Uso |
|---|---|---|
| Creme | `#FAF5E9` | Fundo das telas e das fichas. |
| Espresso | `#3E2723` | Texto, títulos e botões principais. |
| Azul suave | `#DBE8EE` | Mensagens informativas e áreas de apoio. |
| Azul das listras | `#B7D2DF` | Fundo decorativo da entrada. |
| Bege quente | `#E1CFAD` | Segunda cor das listras da entrada. |
| Amarelo-manteiga | `#FFEDAA` | Destaques pontuais. |
| Marfim | `#FFFDF7` | Campos e área de escrita. |
| Marrom de borda | `#79665C` | Borda dos campos. |
| Azul escuro | `#305D72` | Indicador de foco do teclado. |
| Vinho e rosado | `#8A302C` e `#FAE7DE` | Texto e fundo de mensagens de erro. |

Os títulos usam Georgia com alternativa serifada. Campos, botões e listas usam a fonte do sistema com alternativa sem serifa.

## Componentes

| Componente | Aparência e comportamento |
|---|---|
| Botão principal | Fundo espresso e texto creme. Destaca a ação principal da tela, como importar submissões ou salvar uma reflexão. |
| Botão secundário | Contorno espresso e rótulo visível. A exclusão de conta tem rótulo explícito e confirmação própria. |
| Campo | Fundo marfim, borda marrom e rótulo visível acima. Identifica a causa de erro como opcional. |
| Foco | Indicador visível em azul escuro, com separação suficiente da borda e do fundo do controle. |
| Mensagem de estado | Azul suave para informação. Vinho sobre rosado para erro. Explica em texto o que ocorreu e oferece uma ação quando aplicável. |
| Histórico | Exibe verdicts por escrito. Uma tentativa sem referência confiável permanece visível e apresenta o motivo da indisponibilidade do Diário. |
| Ficha do Diário | Título serifado com o nome do problema e área de escrita em marfim. |

## Contraste e revisão no protótipo

| Combinação | Contraste calculado |
|---|---:|
| Espresso sobre creme | 12,70:1 |
| Espresso sobre azul suave | 11,05:1 |
| Espresso sobre amarelo-manteiga | 11,81:1 |
| Vinho sobre rosado | 6,91:1 |
| Borda marrom sobre marfim | 5,34:1 |
| Azul escuro sobre creme | 6,58:1 |

O protótipo deve verificar os componentes em contexto, incluindo a ordem do teclado, a visibilidade do foco e a leitura das mensagens de importação. Os valores da tabela vêm do cálculo dos pares de cores.
