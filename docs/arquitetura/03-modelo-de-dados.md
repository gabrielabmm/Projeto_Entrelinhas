# Modelo de dados do MVP

**Status: aprovado.** Este modelo descreve quais dados guardar e como se relacionam. [Requisitos do MVP](../produto/05-requisitos-mvp.md) · [Fluxo de dados e componentes](01-fluxo-e-componentes.md)

| Entidade | Dados principais e vínculo |
|---|---|
| Conta | Identificador interno. É a proprietária do vínculo, do histórico importado, das revisões e do Diário. O identificador de login depende da decisão de autenticação. |
| Vínculo externo | Conta, plataforma, handle público e identificador do vínculo ativo. O MVP consulta apenas o Codeforces e permite configurar ou corrigir o vínculo. |
| Submissão | Conta, plataforma, ID externo, instante, verdict original e normalizado, e referência opcional ao problema. A chave única é conta + plataforma + ID externo. |
| Problema | Plataforma e referência externa confiável, título, dificuldade original opcional e tags conhecidas. Várias submissões podem apontar para o mesmo problema. |
| Assunto | Plataforma e tag de origem. Um problema pode ter várias tags. Cada relação problema–assunto é única. |
| Revisão de assunto | Conta, assunto e data da última revisão registrada. Uma marcação atualiza o registro da mesma conta e assunto. |
| Reflexão de problema | Conta, problema, reflexão, causa opcional, próximo passo opcional e datas de criação e edição. Uma conta mantém uma reflexão por problema. |
| Anotação pessoal | Conta, título, texto e datas de criação e edição. Pode ter assuntos associados para o filtro do Diário. |
| Reflexão semanal | Conta, período observado, contexto apresentado ao escrever, handle de origem quando aplicável, causa percebida e próximo passo. Os assuntos citados podem ser usados no filtro do Diário. |
| Estado de importação | Vínculo, estado e instante do último resultado, instante do último sucesso e categoria de falha quando aplicável. |

## Regras de integridade

- Corrigir o handle substitui o vínculo ativo e remove as submissões e o estado de importação anteriores na mesma transação. Anotações, reflexões e revisões da conta são independentes do vínculo. Problemas referenciados pelo Diário permanecem disponíveis mesmo sem submissões associadas no novo histórico.

- Uma repetição da importação atualiza o registro existente pelo ID. A gravação da janela de submissões e a atualização do último sucesso ficam na mesma transação. Em caso de falha, o estado pode registrar a falha separadamente e preservar os dados confirmados.
- Uma tentativa sem referência confiável permanece no histórico com problema ausente. Ela conta como tentativa. O Diário por problema e as contagens por problema dependem da referência confiável. A chave de problema do Codeforces ainda precisa ser conferida antes da implementação.
- A análise calcula o Top 3 a partir das submissões da conta. Conta cada tentativa uma vez por tag distinta e usa acertos mais erros finais como denominador da taxa. O historial importado pode ter lacunas. A última tentativa vem das submissões, e a revisão vem do registro feito pela pessoa.
- A reflexão semanal guarda o contexto exibido no momento da escrita para que uma importação posterior não altere o sentido da anotação. A reflexão de problema é recuperada pela conta e pelo problema, independentemente da tentativa usada para abri-la.
- Leituras e gravações privadas usam o identificador da conta autenticada. A exclusão da conta remove vínculos, histórico importado, revisões e Diário e encerra suas sessões. Problemas e tags podem ser compartilhados como metadados públicos, sem vínculo com o Diário de outra conta.

Tipos SQL, índices, migrações, esquema de sessões e política de concorrência serão especificados após a revisão do modelo. O MVP guarda os dados originais necessários ao histórico, incluindo o verdict e a dificuldade na escala de origem.
