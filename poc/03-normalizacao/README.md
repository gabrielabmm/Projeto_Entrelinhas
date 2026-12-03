# POC03 — Normalização

Dois adaptadores Python convertem submissões em dicionários com uma estrutura comum, adequada para serialização em JSON. A POC usa a biblioteca padrão do Python 3.11 ou posterior.

| Campo | Regra |
|---|---|
| `chave` | Plataforma e ID externo da submissão. |
| `problema` | Plataforma e referência. No Codeforces, usa concurso e índice ou, na ausência do identificador do concurso, conjunto e índice. No AtCoder, usa `problem_id`. Se faltarem dados, a referência é `null`. |
| `data_utc` | Timestamp Unix em segundos convertido para ISO 8601 em UTC, com sufixo `Z`. |
| Verdict | Preserva o texto original e adiciona um estado comum. Verdict ausente vira `null`. Um valor presente sem mapeamento vira `desconhecido`. |
| Dificuldade e tags | Preserva valores e origem quando disponíveis. A dificuldade estimada do AtCoder é lida dos modelos do AtCoder Problems, indexados por ID de problema. As escalas permanecem independentes. |
| `original` | Cópia dos dados da submissão. Para AtCoder, `modelo_dificuldade_original` guarda também uma cópia do modelo consultado, quando disponível. |

As funções são `normalizar_codeforces(submissao)` e `normalizar_atcoder(submissao, modelos=None)`. A estrutura de referência do Codeforces ainda é experimental. A POC não resolve equivalência de problemas entre concursos ou plataformas.

## Testes locais

A partir da raiz do repositório:

```powershell
python -B -m unittest discover -s poc/03-normalizacao -v
```

Os sete testes com exemplos sintéticos passaram em 01/12/2026. Eles verificam a identidade de submissões e problemas, UTC, mapeamentos, ausências, dificuldade zero, preservação dos dados originais e rejeição de ID ou timestamp inválido.
