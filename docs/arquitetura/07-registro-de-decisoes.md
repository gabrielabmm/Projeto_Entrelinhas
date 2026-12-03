# Registro das decisões de arquitetura do MVP

| Decisão aprovada | Motivo e consequência |
|---|---|
| React com TypeScript, Spring Boot com Java e PostgreSQL | A stack atende ao objetivo de praticar Java e React. As regras testadas nas POCs serão reimplementadas em Java. [Stack](02-decisao-de-stack.md) |
| Um servidor organizado por módulos | Conta, importação, Trajetória e Diário têm responsabilidades próprias no mesmo serviço. O servidor centraliza o acesso aos dados e ao Codeforces. [Fluxo e componentes](01-fluxo-e-componentes.md) |
| Histórico por conta e reflexão por problema | A chave de submissão evita duplicação. Tentativas do mesmo problema levam à mesma reflexão da conta. O contexto semanal é preservado com o registro. [Modelo de dados](03-modelo-de-dados.md) |
| API JSON e importação acompanhável | O React consulta o estado da operação. O histórico confirmado permanece disponível durante a atualização ou em caso de falha. [API](04-contratos-da-api.md) |
| Codeforces com janela de até 100 e atualização por visita | A primeira importação é manual. A Trajetória pode atualizar após pelo menos uma hora do último sucesso. Corrigir o handle reinicia o histórico importado e preserva o Diário. [Integração](05-integracao-codeforces.md) |
| E-mail e senha com sessão no servidor | A conta protege os dados privados. O vínculo público identifica qual perfil importar. A confirmação de e-mail e a recuperação de senha antecedem a abertura pública. [Segurança](06-seguranca-e-autenticacao.md) |

A fundação vai definir as versões e as ferramentas de desenvolvimento e preparar a estrutura executável. Os prazos de sessão e os contratos de confirmação e recuperação de conta serão detalhados antes da abertura pública.
