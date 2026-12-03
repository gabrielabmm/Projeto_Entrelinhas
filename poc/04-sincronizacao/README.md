# POC04 — Sincronização

A POC reutiliza os adaptadores da POC03 e usa SQLite com a biblioteca padrão do Python. A fonte de páginas é simulada nos testes.

## Executar os testes

A partir da raiz do repositório, com Python 3.11 ou posterior:

```powershell
python -B -m unittest discover -s poc/04-sincronizacao -v
```

Cada teste cria um banco em uma pasta temporária e o remove ao terminar.

## Como funciona

`preparar_banco` cria as tabelas. `sincronizar` recebe uma conexão SQLite com a configuração padrão e sem transação aberta, uma função para buscar páginas e um normalizador. A chave da submissão é plataforma e ID externo. O ponto de retomada é guardado por plataforma e perfil.

Cada transação grava as submissões de uma página e o cursor da próxima. Uma restrição de unicidade evita duplicatas. Se os dados da mesma submissão mudarem, o registro é atualizado. A revisão do cursor impede que uma execução concorrente do mesmo perfil confirme uma página obtida antes do avanço registrado pela outra.

O Codeforces usa posição e o AtCoder repete o segundo da fronteira. Ao atingir o limite de páginas, a chamada seguinte retoma do cursor salvo. Se o cursor estagnar, a função guarda os registros obtidos e retorna `cursor_sem_avanco`. Ao chegar ao fim, limpa o cursor para a próxima execução começar do início e poder reencontrar registros modificados.

## Resultados locais em 01/12/2026

| Cenário | Resultado observado |
|---|---|
| Repetição e atualização | O mesmo lote manteve um único registro. Depois, um registro novo foi inserido e o verdict anterior passou de `em_julgamento` para `aceita`. |
| Sobreposição | A submissão repetida no AtCoder foi contada uma vez. IDs iguais em plataformas diferentes permaneceram distintos. O cursor parado foi sinalizado. |
| Falha entre páginas | A primeira página e seu cursor permaneceram gravados. Uma nova conexão retomou da segunda página. |
| Falha na gravação | O SQLite reverteu a inserção e a alteração de verdict. O cursor continuou indicando a segunda página, que foi gravada com sucesso na próxima tentativa. |
| Concorrência | Uma segunda conexão avançou o mesmo perfil. A página atrasada foi revertida integralmente. |

A POC usa dados sintéticos. A estratégia de atualização incremental e a cobertura de reavaliações antigas dependem de decisões futuras. A retomada por posição no Codeforces foi exercitada com uma fonte estável. Inserções na origem entre consultas podem deslocar posições.
