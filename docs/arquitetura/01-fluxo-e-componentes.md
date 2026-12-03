# Fluxo de dados e componentes do MVP

Fluxo e componentes aprovados. O navegador apresenta a Trajetória e o Diário. O servidor autoriza os acessos, importa submissões e calcula os indicadores. O banco guarda os registros necessários para recuperar o histórico e as reflexões. [Requisitos do MVP](../produto/05-requisitos-mvp.md)

## Contexto

```mermaid
flowchart LR
    pessoa["Pessoa usuária"] --> navegador["Navegador"]
    navegador <-->|"Sessão e API"| servidor["Servidor do Entrelinhas"]
    servidor <-->|"Consultas e gravações"| banco[("Banco de dados")]
    servidor -->|"Consulta de dados públicos"| cf["Codeforces"]
    cf -->|"Submissões e metadados"| servidor
```

## Componentes e responsabilidades

| Componente | Responsabilidade |
|---|---|
| Interface web | Disparar a importação, apresentar seu estado, mostrar o histórico e os filtros e permitir registrar revisões e reflexões. |
| Conta e autorização | Resolver a conta a partir da sessão, proteger os dados privados e coordenar exclusão dos dados e encerramento das sessões. |
| Importação | Usar o handle salvo, consultar as últimas 100 submissões, normalizar a resposta e gravar as mudanças e o estado da operação. O adaptador concentra o formato e as falhas do Codeforces. |
| Trajetória | Consultar o histórico da conta, calcular contagens e Top 3 por assunto e mostrar separadamente a data da última tentativa e da última revisão. |
| Diário | Recuperar a reflexão pela conta e pelo problema, manter anotações pessoais e gerar o contexto da reflexão semanal com os mesmos dados usados na Trajetória. |
| Persistência | Guardar vínculos, submissões, referências de problemas, revisões, registros do Diário e estado de importação. |

Os componentes do servidor são módulos de um único serviço. A separação é por responsabilidade e permite testar a importação com uma fonte simulada.

## Da importação à reflexão

1. A pessoa aciona **Importar submissões** no primeiro uso. Em visitas posteriores, a Trajetória pode disparar a atualização se passou pelo menos uma hora desde o último sucesso. A ação **Atualizar agora** permanece disponível. O servidor identifica a conta pela sessão e usa o handle público salvo. O resultado da operação aparece na interface.
2. O adaptador consulta até 100 submissões recentes e converte os campos para o formato interno. O servidor guarda as informações originais necessárias, como o verdict, e associa o problema e as tags quando identificáveis.
3. O servidor insere ou atualiza as submissões pela plataforma e pelo ID externo dentro da conta. As mudanças e a atualização da data do último sucesso são confirmadas juntas. Se a consulta ou a gravação falhar, a Trajetória continua lendo o histórico confirmado anteriormente.
4. A Trajetória calcula os indicadores a partir das tentativas salvas. Cada tentativa entra uma vez por tag distinta. A taxa usa acertos e erros finais. A última tentativa vem do histórico e a última revisão vem da ação **Marcar como revisado**.
5. Ao abrir um assunto do Top 3, a pessoa vê as tentativas que sustentam o cálculo. A consulta mostra a cobertura disponível, que pode ter lacunas entre importações.
6. O Diário reúne as tentativas com a mesma referência confiável de problema. Na reflexão semanal, o servidor usa os últimos sete dias registrados e a recência das revisões para montar o contexto. A pessoa escreve a causa percebida e o próximo passo.

Por exemplo, se uma submissão que estava em julgamento passar a **Resposta incorreta**, a próxima importação atualiza o mesmo ID. A tentativa passa a participar da taxa de erro e pode mudar o Top 3. A revisão registrada e a reflexão continuam ligadas às suas referências originais.

## Isolamento por conta

O servidor aplica o filtro pela conta da sessão em toda leitura ou gravação privada, inclusive ao abrir uma reflexão por uma referência recebida na API. O handle do Codeforces identifica a fonte pública. As reflexões, revisões e sessões pertencem à conta do Entrelinhas. Em caso de exclusão, o servidor remove os dados dessa conta e encerra suas sessões.

## Próximas decisões

As escolhas estão reunidas no [registro de decisões](07-registro-de-decisoes.md). O esquema físico será detalhado na implementação. O primeiro teste de ponta a ponta deverá percorrer importação, Top 3 e Diário com duas contas, além de simular falha durante a gravação.
