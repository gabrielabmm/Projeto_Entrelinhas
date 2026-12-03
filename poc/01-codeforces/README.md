# POC01 — Codeforces
Objetivo: testar perfil, últimas 100 submissões, histórico de rating e catálogo de busca binária.
## Execução
Na pasta desta POC:
```bash
python -m venv .venv
```
Windows PowerShell: `.\.venv\Scripts\python.exe -m pip install -r requirements.txt` e `.\.venv\Scripts\python.exe main.py`.
Linux: `.venv/bin/python -m pip install -r requirements.txt` e `.venv/bin/python main.py`.
Informe um handle público. A execução padrão grava cinco JSONs em `data/` ao lado de `main.py`. O Git ignora essa pasta. Na validação, a saída foi redirecionada para uma pasta temporária fora do repositório.
## Validação em 01/12/2026

Consultas reais ao Codeforces com `requests` 2.34.2, instalado em um ambiente temporário. O CT08 foi executado localmente com falhas simuladas. Os resultados abaixo foram registrados sem incluir os handles ou os arquivos exportados.

| Caso | Resultado observado |
|---|---|
| CT01 · Perfil válido | HTTP 200 com o perfil solicitado. |
| CT02 · Perfil inexistente | HTTP 400 com mensagem de usuário não encontrado. |
| CT03 · Submissões | 100 submissões na primeira página. |
| CT04 · Rating | 116 registros para um perfil e uma lista vazia para outro perfil válido. |
| CT05 · Catálogo | 1.320 problemas retornados com o filtro `binary search`. |
| CT06 · Problemas únicos | Recálculo da primeira página confirmou 45 problemas tentados e 43 resolvidos. |
| CT07 · Intervalo | Mínimo de 2,100 segundos entre os inícios das chamadas sequenciais medidas. |
| CT08 · Falha de conexão | `ConnectionError` e `Timeout` simulados com exceções do `requests`. Em ambos os casos, a POC exibiu o erro e retornou código 1 sem gravar arquivos. |
| CT09 · Paginação | A chamada com `inicio=101` retornou mais 100 submissões. Os 200 IDs das duas páginas eram distintos nessa execução. |
| CT10 · Exportação | Os cinco JSONs foram gravados e relidos na pasta temporária. |
## Limitações
O fluxo interativo exporta até 100 submissões. A segunda página foi consultada separadamente, chamando a função de submissões. O teste de paginação cobre uma execução e não avalia mudanças no histórico entre chamadas. A identidade de problemas é experimental. Banco, sincronização incremental, titularidade e estimativa de domínio estão fora do escopo da POC. O controle de intervalo é sequencial.
