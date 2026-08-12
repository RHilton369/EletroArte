### ✅ Sincronização de Preços do Catálogo ao "Atualizar Orçamento"

**Novo método** 

![](vscode-file://vscode-app/c:/Users/rhton/AppData/Local/Programs/Antigravity%20IDE/resources/app/extensions/theme-symbols/src/icons/files/python.svg)

`_atualizar_precos_do_catalogo()` em 

![](vscode-file://vscode-app/c:/Users/rhton/AppData/Local/Programs/Antigravity%20IDE/resources/app/extensions/theme-symbols/src/icons/files/python.svg)

app.py:

**Como funciona:**

1. Quando você clica em **"Atualizar Orçamento"** (modo edição), o sistema busca o catálogo completo do banco de dados
2. Indexa todos os itens do catálogo por **descrição** (case-insensitive)
3. Percorre cada item do orçamento atual e compara o `valor_unitario` com o preço vigente no catálogo
4. Se o preço mudou → atualiza o `valor_unitario` e recalcula o `valor_total` (quantidade × novo preço)
5. Recalcula os totais financeiros e atualiza a lista visual
6. Grava o orçamento com os preços atualizados
7. Exibe mensagem informando quantos itens foram atualizados: _"📦 X item(ns) tiveram os preços atualizados pelo Catálogo."_

**Observações:**

- Itens do tipo "Ambiente" são ignorados (não possuem preço)
- Se nenhum preço mudou, o orçamento é salvo normalmente sem mensagem extra
- A sincronização só ocorre no modo de **edição** (botão laranja "Atualizar Orçamento"), não na primeira gravação

### ✅ Campo de Margem (%) — Distribuição nos Itens

**O que foi adicionado:**

1. **Campo `Margem (%)`** com borda azul no painel de Resumo Financeiro, logo abaixo do Acréscimo (R$)
2. **Botão `Aplicar %`** ao lado do campo

**Como funciona:**

- Digite um valor (ex: `10` para +10%, ou `-5` para -5%)
- Clique em **"Aplicar %"**
- Cada item do orçamento (exceto Ambientes) tem seu `valor_unitario` multiplicado pelo fator `(1 + %/100)`
- O `valor_total` de cada item é recalculado
- Totais financeiros são atualizados
- O campo é limpo automaticamente após aplicar
- Uma mensagem confirma: _"Margem de +10.00% aplicada em X item(ns)."_

**Observação importante:** A operação é **permanente** — modifica os preços unitários. Se precisar reverter, aplique a porcentagem inversa (ex: aplicou +10%, reverte com -9.09%).

PyInstaller rebuild finished

✅ **Build concluído!** O atalho da Área de Trabalho já está atualizado com o campo de **Margem (%)** e o botão **Aplicar %**. Pode abrir e testar.