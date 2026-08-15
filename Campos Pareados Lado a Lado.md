A funcionalidade foi implementada com sucesso tanto no sistema **Desktop** quanto no **Web**.

### 🌟 O que foi adicionado:

1. **Campos Pareados Lado a Lado:**
    
    - **Desconto:** `[ Desconto (R$) ]` e `[ Desconto (%) ]` com fundo escuro avermelhado e borda cobre (`#CD7F32`).
    - **Acréscimo:** `[ Acréscimo (R$) ]` e `[ Acréscimo (%) ]` com fundo escuro esverdeado e borda verde (`#28A745`).
2. **Conversão Dinâmica Bidirecional em Tempo Real:**
    
    - **Digitar em R$:** Calcula instantaneamente a porcentagem `% = (R$ / Subtotal) * 100` e atualiza o campo de `%` e o total geral.
    - **Digitar em %:** Calcula instantaneamente o valor monetário `R$ = (Subtotal * %) / 100` e atualiza o campo de `R$` e o total geral.
3. **Sincronização Completa:**
    
    - Ao adicionar, editar ou remover itens do carrinho, os percentuais são recalculados automaticamente de acordo com o novo subtotal.
    - Ao carregar um orçamento antigo do histórico, as porcentagens correspondentes aos valores salvos são automaticamente exibidas.
    - O botão `Esvaziar Lista` limpa todos os 4 campos simultaneamente.

Consulte o walkthrough.md para ver o relatório completo de testes e auditoria.




