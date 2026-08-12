# Plano de Implementação: Controle de Status e Forma de Pagamento no Histórico

Este plano propõe estender a tabela de orçamentos no banco de dados Oracle Cloud e atualizar a interface gráfica do sistema **EletroArte** (Desktop) para permitir um controle financeiro e operacional muito mais refinado, diretamente pela aba de Histórico.

## User Review Required

> [!IMPORTANT]
> A migração de banco de dados usará a instrução `ALTER TABLE` com tratamento de exceções do driver `oracledb`. Isso garante que a atualização seja executada de forma invisível e segura tanto para novas tabelas quanto para bancos de dados que já estão em produção na OCI.

> [!TIP]
> As cores das caixas de status na interface gráfica (Dropdowns) se ajustarão de forma inteligente às cores do tema do EletroArte: Amarelo/Laranja para *Aguardando*, Verde para *Fechado / Aprovado* e Azul para *Concluído*.

## Proposed Changes

---

### [Componente 1: Banco de Dados]

#### [MODIFY] [database.py](file:///d:/Arquivos_Obsidian/EletroArte/database.py)
*   **Rotina DDL**: Atualizar o método `criar_tabelas_se_nao_existirem` para adicionar as colunas `situacao` e `forma_pagamento` à tabela `historico_orcamentos`. Implementar blocos `try/except` capturando o erro `ORA-01430` para que bancos que já possuem as colunas não quebrem ao iniciar o app.
*   **Obtenção do Histórico**: Atualizar o método `obter_historico` para buscar as colunas `situacao` e `forma_pagamento`, retornando-as nos dicionários da lista.
*   **Nova Função de Atualização**: Adicionar o método `atualizar_status_pagamento(self, orcamento_id: int, situacao: str, forma_pagamento: str) -> bool` para gravar modificações de status em tempo real.

---

### [Componente 2: Interface Gráfica]

#### [MODIFY] [app.py](file:///d:/Arquivos_Obsidian/EletroArte/app.py)
*   **Filtros do Histórico**: 
    *   No método `_construir_aba_historico`, adicionar um componente `CTkComboBox` ao lado da pesquisa de clientes para filtrar por status (`Todos`, `Aguardando`, `Fechado / Aprovado`, `Concluído`).
    *   No método `atualizar_historico`, aplicar a filtragem com base no status selecionado.
*   **Atualização do Card no Histórico**:
    *   No método `atualizar_historico`, adicionar dois dropdowns (`CTkComboBox`) à direita em cada card de orçamento:
        1.  **Situação**: Valores `["Aguardando", "Fechado / Aprovado", "Concluído"]`
        2.  **Forma de Pagamento**: Valores `["Pendente", "Pix", "Dinheiro", "Cartão de Crédito", "Cartão de Débito", "Boleto"]`
    *   Implementar uma função interna `aplicar_cores_status` para pintar os botões e bordas do dropdown de acordo com a situação selecionada (Amarelo para Aguardando, Verde para Aprovado, Azul para Concluído).
    *   Implementar lógica inteligente de regras de negócio interativas:
        *   Se o usuário seleciona um meio de pagamento diferente de `"Pendente"` enquanto o status está `"Aguardando"`, o status avança para `"Fechado / Aprovado"` automaticamente.
        *   Se o usuário redefine a Situação para `"Aguardando"`, a forma de pagamento é redefinida para `"Pendente"` na interface.
        *   Toda alteração de valor salva os dados diretamente no banco via `self.db.atualizar_status_pagamento`.

## Verification Plan

### Automated/Manual Tests
1.  **Migração**: Iniciar a aplicação localmente e verificar que a inicialização ocorre sem erros e as colunas são devidamente criadas ou ignoradas se já existirem.
2.  **Fluxo de Criação**: Criar um orçamento novo e validar que ele entra por padrão com o status de "Aguardando" e pagamento "Pendente".
3.  **Filtro**: Utilizar o dropdown superior do histórico e verificar se a filtragem dinâmica por "Aguardando" e "Fechado / Aprovado" funciona em conjunto com a caixa de texto de pesquisa por cliente.
4.  **Ajuste Inteligente**:
    *   Alterar a forma de pagamento de um orçamento do histórico para "Pix" e certificar-se de que seu status avança para "Fechado / Aprovado" visualmente e no banco de dados.
    *   Retornar o status para "Aguardando" e verificar se a forma de pagamento retorna para "Pendente".
