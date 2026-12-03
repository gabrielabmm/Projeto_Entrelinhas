# POC05 — Algoritmos

Regras experimentais em Python para o Mapa de habilidades, Próximos passos e Relembre. As funções recebem a data como argumento. Os testes usam dados sintéticos e uma data fixa.

## Mapa de habilidades

Forneça uma evidência por problema de um mesmo assunto e plataforma. A dificuldade relativa deve vir normalizada entre 0 e 1 dentro daquela plataforma. A independência é um registro do Diário e aceita ausência.

| Fator | Peso | Regra experimental |
|---|---:|---|
| Resolução | 30% | Proporção de problemas resolvidos entre os tentados. |
| Dificuldade relativa | 25% | Média dos valores disponíveis nos problemas resolvidos. |
| Independência | 20% | Proporção de resoluções independentes entre as que têm anotação. |
| Consistência | 15% | Proporção das quatro janelas consecutivas de sete dias com alguma última tentativa registrada. |
| Recência | 10% | Vale 1 para uma tentativa hoje e cai linearmente até 0 em 30 dias. |

Com menos de três problemas distintos, a função devolve `evidencia_insuficiente`. Quando um fator está ausente, a média é recalculada usando apenas os pesos com valores disponíveis. A saída inclui os fatores. Pontuações com coberturas diferentes podem refletir conjuntos diferentes de evidências.

## Próximos passos

Ordena atividades de reforço, revisão e desafio. Reforço usa a proporção de problemas ainda sem resolução (35%). Revisão usa a data prevista (25%). Nível (25%) e objetivos (15%) são sinais de aderência já fornecidos entre 0 e 1. A média usa os pesos disponíveis e a saída inclui os fatores e motivos. Em empate, a ordem usa o ID da atividade. Revisões futuras e atividades sem sinal positivo ficam fora da lista.

## Relembre

A primeira revisão começa em 1 dia. A sequência experimental é 1, 3, 7, 14 e 30 dias. Lembrar avança uma etapa. Ter dificuldade recua uma etapa. O prazo é contado da data da revisão e limitado aos extremos da sequência.

## Testes locais

A partir da raiz, com Python 3.10 ou posterior:

```powershell
python -B -m unittest discover -s poc/05-algoritmos -v
```

Os oito testes passaram em 01/12/2026. Eles cobrem o cálculo dos fatores, as ausências, a evidência insuficiente, os motivos, os empates, a exclusão de revisões futuras e a adaptação dos intervalos. As fórmulas, os pesos e os intervalos ainda precisam ser avaliados no uso próprio.
