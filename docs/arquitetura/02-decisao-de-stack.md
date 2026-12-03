# Decisão de stack do MVP

**Status: aprovada.**

O Entrelinhas terá uma interface em **React com TypeScript**, um servidor **Java com Spring Boot** organizado como monólito modular e um banco **PostgreSQL**. A interface consumirá a API do Entrelinhas. A integração com o Codeforces ficará no servidor. [Fluxo de dados e componentes](01-fluxo-e-componentes.md)

React e TypeScript permitem reaproveitar a direção visual e o CSS do protótipo e tipar o contrato da interface. Java e Spring Boot atendem ao objetivo de aprender a construir uma API e organizar as regras de negócio em módulos. PostgreSQL permite aplicar restrições de unicidade e confirmar a importação e seu último sucesso em uma transação.

Django com páginas renderizadas no servidor foi considerado porque reduziria a preparação inicial e permitiria reutilizar parte do código Python. A escolha por Java e React implica dois ambientes de desenvolvimento e a reimplementação das regras em Java. Os cenários já exercitados nas POCs servirão como referência para os testes.

Versões e ferramentas auxiliares serão definidas na fundação. O método de autenticação está na [decisão de segurança](06-seguranca-e-autenticacao.md).
