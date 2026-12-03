# POC02 — AtCoder

Esta prova de conceito coleta uma amostra de submissões públicas no [AtCoder Problems](https://github.com/kenkoooo/AtCoderProblems/blob/main/doc/api.md), cruza IDs de problemas com o catálogo e associa a dificuldade estimada quando disponível. Usa apenas a biblioteca padrão do Python.

## Testes locais

A partir da raiz do repositório:

```powershell
python -B -m unittest discover -s poc/02-atcoder -v
```

Os cinco testes passaram em 01/12/2026. Eles cobrem a sobreposição de páginas, a deduplicação por ID, a página vazia, o limite de consultas, a detecção de cursor sem avanço e o fluxo de exportação com dados e relógio simulados. Também verificam que dificuldade zero é preservada e que dados ausentes aparecem como `null`.

## Execução com dados reais

Use este comando após a aprovação do teste real, substituindo `USUARIO_PUBLICO` por um perfil do AtCoder:

```powershell
python -B poc/02-atcoder/main.py USUARIO_PUBLICO --max-paginas 2
```

O comando faz consultas externas e mostra a pasta temporária criada para `paginas.json`, `catalogo.json`, `modelos.json`, `problemas_relacionados.json` e `resumo.json`. Os três primeiros preservam os dados recebidos, com o cursor de cada página registrado ao lado de suas submissões. Se `python` não abrir no terminal, use o caminho direto do executável.

## Paginação e limites

A primeira consulta começa em `--inicio` (timestamp Unix em segundos, padrão 0). Se a página atingir 500 itens, a próxima consulta repete o maior timestamp recebido. A hipótese a validar é que a API inclui submissões no segundo solicitado. Assim, a sobreposição pode recuperar itens que ficaram no mesmo segundo da fronteira, e o ID permite contar cada submissão uma única vez.

O resumo distingue parada por página curta, limite de páginas e página cheia sem avanço do cursor. O último caso sinaliza coleta incompleta e retorna código 2. Uma resposta vazia indica ausência de registros na consulta e, por si só, não confirma se o perfil existe.

## Validação real em 01/12/2026

| Verificação | Resultado observado |
|---|---|
| Paginação | Duas páginas de 500 registros. O limite configurado encerrou a coleta com 999 submissões únicas. |
| Segundo da fronteira | A segunda página incluiu o segundo solicitado e repetiu um ID da primeira. A POC removeu a duplicata na contagem. |
| Catálogo e dificuldade | Os 634 problemas distintos da amostra estavam no catálogo. Para 96, a dificuldade estimada foi registrada como `null`. |
| Exportação | Os cinco JSONs foram gravados e relidos em uma pasta temporária fora do repositório. |

A recuperação de uma submissão nova no mesmo segundo da fronteira foi verificada com dados simulados. O histórico de rating é opcional e ficou fora da execução real.
