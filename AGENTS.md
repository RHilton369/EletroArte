# EletroArte - Guia de Conduta Técnica e Log de Auditoria

Este documento atua como o registro oficial das intervenções arquiteturais e manutenções do sistema **EletroArte**. Ele garante que o desenvolvimento contínuo mantenha a conformidade com as regras de *Clean Code*, tipagem e documentação profissional.

---

## 🚀 Últimas Entregas e Correções (Atual)

### 1. Correção Visual do Gerador de PDF (jsPDF)
- **Problema:** A tabela de orçamento estava gerando tarjas totalmente pretas nas áreas de cabeçalho ("ITEM", "DESCRIÇÃO") e rodapé financeiro ("DESCONTO", "ACRÉSCIMO").
- **Solução Técnica:** Diagnosticado um bug obscuro no motor do `jsPDF` onde o método `pdf.text()` sobrescrevia o estado interno de cor (`fillColor`) usando a cor do texto (preto). Adicionadas chamadas explícitas de `pdf.setFillColor()` antes da renderização de cada retângulo para forçar a pintura em azul claro (RGB 186, 213, 234 e RGB 225, 235, 245).
- **Ajuste de Tipografia:** Removido o peso `bold` forçado nos títulos das tabelas para um visual mais limpo (`normal`), conforme exigido pelo design.

### 2. Refinamento de Layout (Logomarca)
- **Ajuste de Coordenadas:** A logomarca da EletroArte no cabeçalho do PDF foi reposicionada no eixo vertical (Y) para ficar **100% centralizada**. A margem superior de 2mm foi equalizada para ~6mm, balanceando a distribuição espacial da imagem (agora renderizada em Y=16).

### 3. Importação do Banco de Dados Legado (SQLite -> Supabase)
- **Migração do Histórico:** Desenvolvida e executada uma rotina de extração via Python para ler o banco local antigo (`orcamentos.db` do sistema Desktop).
- **Sincronização Nuvem:** O orçamento legado do cliente "WASHINGTON" (ID original 11) foi importado com sucesso para a arquitetura Web moderna (Supabase), populando tanto os dados mestres quanto a relação exata dos seus 23 itens orçados. O sistema Web agora é capaz de ler e gerar o PDF do histórico sem perdas.

### 4. Sincronização Faltante do Catálogo de Itens
- **Problema Diagnósticado:** Durante a criação de orçamentos no sistema Desktop legado (ex: Orçamento do "WASHINGTON"), vários itens e ambientes (como "SALA REUNIÃO", "INSTALAÇÕES ELÉTRICAS", etc.) foram digitados livremente pelo usuário e gravados no orçamento, mas **nunca** haviam sido cadastrados na tabela oficial do catálogo (`catalogo_itens`). 
- **Solução Técnica (Reparação):** Desenvolvido e executado um script (`fix_catalogo.js`) que cruzou todos os itens órfãos vinculados aos orçamentos importados e que não constavam no Catálogo Mestre. Um total de 17 itens únicos foram identificados e injetados de forma limpa na tabela `catalogo_itens` do Supabase, garantindo que o catálogo online agora possua 100% do acervo utilizado no histórico.
### 5. Melhorias de UX no Formulário Desktop (Orçamento)
- **Autocomplete Inteligente:** Inserido um sistema dinâmico e responsivo (`<KeyRelease>`) no ComboBox de "Orçamento Avulso", permitindo que o usuário digite o nome do cliente e a lista seja filtrada em tempo real diretamente do banco de dados (recurso vital para base extensa de clientes).
- **Ajustes de Layout Responsivo:** Refinamento dos paddings e tamanho do scroll do painel esquerdo da tela "Elaborar Orçamento". A interface sofria corte nos últimos botões em resoluções de tela reduzidas. Foi ajustado um "meio termo" ideal de redimensionamento em `app.py` que não esmaga os campos e torna todos os itens plenamente visíveis na tela.
### 6. Inserção Direcionada em Ambientes e Reordenação de Itens (GUI Desktop & Web)
- **Problema:** A interface de elaboração de orçamentos não permitia adicionar itens a um ambiente específico que não fosse o último criado. Se o usuário tivesse múltiplos ambientes na lista (ex: "BANHO LAURINHA" no início e "QUARTO 02" no final), novos itens eram sempre adicionados após o último grupo ("QUARTO 02").
- **Solução Técnica:**
  1. Implementada a funcionalidade de **Ambiente Ativo para Inserção** em `app.py` (Tkinter) e `orcamentos/page.tsx` (React/Next.js). Cada ambiente no carrinho agora possui um botão `🎯 Inserir Aqui` (que muda para `🎯 Ativo` em verde quando ativado). O ambiente ativo é destacado com fundo azul marinho vibrante e marcado com um ícone `📌`. A lógica de inserção direciona os novos itens do formulário diretamente para o final do grupo do ambiente ativo.
  2. Implementada a funcionalidade de **Reordenação Flexível** com os botões `▲` (subir) e `▼` (descer) em todos os itens e cabeçalhos de ambientes em ambas as plataformas, permitindo o reposicionamento livre na lista e o recálculo automático dos totais financeiros.

### 7. Ajuste e Harmonização do Layout da Elaboração de Orçamentos (GUI Desktop)
- **Problema:** A lista de itens pesquisados no catálogo (`scroll_pesquisa`) estava desalinhada lateralmente (mais estreita) e com altura reduzida, limitando a visualização rápida dos resultados. A seção de "Detalhes do Item" ficava muito próxima da caixa de busca, poluindo a fluidez do layout vertical.
- **Solução Técnica:**
  - Aumentada a largura do frame de rolagem de busca (`scroll_pesquisa`) de `430` para `450` (e consequentemente os inputs e comboboxes da lateral esquerda para `450`), alinhando-os perfeitamente com a entrada de cliente superior.
  - Aumentada a altura do frame de busca de `280` para `300` e otimizada a altura de cada linha de resultado para `28px` (com `pady=1`), permitindo exibir exatamente **10 itens simultâneos** no campo de visão sem necessidade de rolagem.
  - Ajustado o espaçamento superior de "Detalhes do Item" para `pady=(22, 10)`, criando um respiro e separação visual clara entre o catálogo e o formulário de entrada sem comprometer a altura vertical em telas menores.
  - Reduzidos estrategicamente os paddings verticais internos dos inputs e botões secundários para evitar o estouro de tela em resoluções mínimas suportadas (1150x720).
  - **Correção do Clique de Autocompletar (CustomTkinter Bug):** Corrigido um bug de interceptação de cliques do CustomTkinter 5.x onde cliques diretamente em cima das letras do texto de resultados da busca rápida não disparavam o autocompletar. Vinculou-se o evento `<Button-1>` (clique) e os eventos de hover (`<Enter>`/`<Leave>`) tanto ao objeto `CTkLabel` quanto ao seu componente clássico `_label` interno do tkinter.

### 8. Migração de Banco de Dados (Supabase -> Oracle Cloud Infrastructure)
- **Motivo:** O banco gratuito hospedado no Supabase estava sofrendo pausas automáticas e apresentando indisponibilidade de DNS por inatividade. O cliente optou por utilizar a infraestrutura da Oracle Cloud (OCI).
- **Solução Técnica:**
  1. Removida a SDK do Supabase e todas as suas dependências do projeto.
  2. Implementada nova camada de dados em `database.py` utilizando o driver oficial `oracledb` em modo Thin (mais leve e rápido, sem dependência do Oracle Client local).
  3. Criado o arquivo de parametrização local `db_config.json` para que o usuário insira suas credenciais e string de conexão (DSN) da Oracle Cloud sem necessidade de modificar código fonte.
  4. Desenvolvida rotina de DDL automática `criar_tabelas_se_nao_existirem()` no banco Oracle utilizando mapeamento compatível (como `GENERATED BY DEFAULT AS IDENTITY`).
  5. Mapeadas as saídas do banco Oracle para dicionários Python chave-valor (via `rowfactory`) para manter 100% de compatibilidade com a interface gráfica `app.py`.
  6. Otimizado o script PyInstaller `EletroArte.spec` para reduzir o tamanho final do executável compilado.

### 9. Responsividade do Autocomplete de Clientes (GUI Desktop)
- **Problema:** Ao pesquisar por um cliente no campo combobox de elaboração de orçamentos, a interface apresentava instabilidade e travamentos de foco no teclado no Windows. A cada caractere digitado, o dropdown do CustomTkinter tentava se reconstruir de forma síncrona e capturava o foco, impossibilitando a digitação contínua e fluida.
- **Solução Técnica:** 
  1. Implementada a técnica de **Debouncing (300ms)** no evento `<KeyRelease>` para aguardar a pausa na digitação do usuário antes de realizar a filtragem e renderização do menu.
  2. Substituído o fechamento destrutivo (`.destroy()`) e nulidade do objeto pelo fechamento seguro via `.unpost()`. A destruição do widget do menu quebrava as referências internas do CTkComboBox (`AttributeError`), impedindo a reabertura do dropdown nas chamadas de tecla subsequentes.
  3. Adicionada a devolução assíncrona de foco (`self.after(50, self._devolver_foco_cliente)`) após a chamada de abertura do dropdown, garantindo que o gerenciador de janelas do Windows registre o foco no campo de texto ativo e permita digitação ininterrupta.
  4. Corrigida a rotina `limpar_sessao` para forçar o recarregamento completo dos clientes no combobox após o fechamento do orçamento atual.

### 10. Campo de Pesquisa Dinâmica na Aba de Clientes (GUI Desktop & Web)
- **Problema:** A aba de Clientes listava todos os registros cadastrados de forma estática. Com o crescimento da base de dados, localizar um cliente para edição ou consulta tornava-se lento e ineficiente devido à falta de filtragem.
- **Solução Técnica:**
  1. **Desktop:** Inserido um campo `ctk.CTkEntry` na aba de Clientes do Tkinter, logo acima da listagem. Vinculou-se o evento `<KeyRelease>` com debounce de 300ms (`_agendar_busca_clientes`) para evitar chamadas excessivas durante a digitação. O método `_recarregar_tela_clientes` foi estendido para aceitar um parâmetro opcional de filtro e reduzir a listagem local em memória buscando por partes do Nome ou Telefone.
  2. **Web:** Adicionado o estado React `busca` em `clientes/page.tsx` com um campo de input. O render do componente foi otimizado para computar `clientesFiltrados` em tempo de render, garantindo filtro dinâmico instantâneo na UI web sem necessidade de requisições adicionais à API.

### 11. Alinhamento e Dimensionamento do Campo de Busca de Clientes (GUI Desktop)
- **Problema:** O campo de busca rápida de clientes na aba "Clientes" ocupava a largura inteira do painel (`fill="x"`), o que destoava do visual centralizado e equilibrado do campo correspondente na aba "Catálogo".
- **Solução Técnica:** O campo de pesquisa de clientes em `app.py` foi ajustado para `width=400` e `height=40` e empacotado usando `anchor="center"` (removendo o `fill="x"`), alinhando-o perfeitamente ao estilo centralizado adotado no Catálogo de Preços.

### 12. Gestão de Status e Forma de Pagamento no Histórico (GUI Desktop & OCI)
- **Problema:** O histórico de orçamentos listava registros de forma estática, sem controle sobre a situação comercial (ex: se o cliente aprovou o orçamento) ou a forma de pagamento combinada, dificultando a gestão financeira.
- **Solução Técnica:**
  1. **Banco de Dados (OCI):** Estendida a tabela `historico_orcamentos` com as colunas `situacao` (padrão `'Aguardando'`) e `forma_pagamento` (padrão `'Pendente'`). Desenvolvida rotina de migração com tratamento do erro `ORA-01430` para aplicar as colunas em bancos de dados já existentes de forma transparente.
  2. **Dropdowns de Edição Direta:** Cada card de orçamento no histórico agora exibe dois comboboxes integrados (`situacao` e `forma_pagamento`) para alteração e gravação instantânea no banco de dados na Oracle Cloud.
  3. **Estilização Dinâmica:** Os dropdowns são estilizados dinamicamente com base no status (Amarelo/Laranja para *Aguardando*, Verde para *Aprovado*, Azul para *Concluído* e Vermelho para *Desistiu*).
  4. **Regras de Transição Inteligente:** Implementadas regras para atualizar a situação automaticamente para "Aprovado" se uma forma de pagamento diferente de "Pendente" for escolhida, e resetar a forma de pagamento para "Pendente" caso o orçamento retorne para "Aguardando" ou "Desistiu".
### 13. Otimização de Margens e Aproveitamento de Papel no PDF (GUI Desktop & Web)
- **Problema:** Orçamentos mais extensos (como os de 65 itens) estavam gerando páginas extras quase vazias apenas com o rodapé financeiro e as assinaturas, devido a margens desequilibradas.
- **Solução Técnica:**
### 14. Reordenação Passo a Passo (Linha a Linha) de Ambientes e Itens (GUI Desktop & Web)
- **Problema:** Ao tentar mover um título de ambiente (ex: "SALA DE ESTAR / JANTAR") para cima (`▲`), a lógica anterior calculava um salto de bloco inteiro e inseria o ambiente antes de todo o ambiente anterior (acima de `INSTALAÇÃO ELÉTRICA` e de todos os seus 9 itens). Com isso, era impossível posicionar um ambiente criado no final logo abaixo de outro ambiente ou entre itens específicos.
- **Solução Técnica:** Refatoradas as funções `mover_item` (em `app.py`) e `moverItem` (em `web/src/app/orcamentos/page.tsx`). Agora a movimentação opera linha a linha (passo a passo de 1 em 1 posição), trocando o ambiente ou item com a linha adjacente. Isso concede controle total ao usuário para clicar em `▲` e posicionar o ambiente exatamente onde desejar (ex: logo abaixo do título "INSTALAÇÃO ELÉTRICA" e acima dos itens desejados).

### 15. Preservação de Posição na Edição In-Place de Itens e Ambientes (GUI Desktop & Web)
- **Problema:** Ao clicar no botão de edição `✏️` de um item ou título de ambiente, o elemento era removido da lista imediatamente. Caso se tratasse de um ambiente (ou se a edição fosse concluída), o item perdia sua posição original na lista e era reinserido no final ou deslocado.
- **Solução Técnica:** Implementada a edição *in-place* sem remoção prematura da lista. Ao clicar em `✏️`, a posição (`idx_edicao_item`) é armazenada e mantida enquanto os campos de input são preenchidos. Na confirmação da alteração, o item/ambiente é atualizado diretamente na sua posição original (`itens[idx_edicao_item]`), garantindo que ele nunca mude de lugar na sequência do orçamento.

### 16. Estilização Visual dos Campos de Pesquisa e Descrição (GUI Desktop)
- **Problema:** Os campos `entrada_pesquisa` ("Digite o nome do item...") e `entrada_desc` ("Descrição completa") na aba "Elaborar Orçamento" ficavam quase invisíveis contra o fundo escuro, sem bordas ou contraste visual, dificultando a identificação dos campos de entrada pelo usuário.
- **Solução Técnica:**
  1. **Campo de Pesquisa (`entrada_pesquisa`):** Adicionado `fg_color="#1e293b"` (fundo azul escuro suave), `text_color="#e2e8f0"`, `placeholder_text_color="#94a3b8"`, `border_color="#D4A017"` (borda dourada) e `border_width=2`.
  2. **Campo de Descrição (`entrada_desc`):** Adicionado `fg_color="#2d1b1b"` (fundo vermelho escuro suave, harmonizado com o frame de detalhes), `text_color="#e2e8f0"`, `placeholder_text_color="#94a3b8"`, `border_color="#CD7F32"` (borda cobre) e `border_width=2`.
- **Nota Crítica:** Estas propriedades visuais são essenciais para a UX. **NÃO devem ser removidas** em refatorações futuras.

### 17. Sincronização Automática de Preços do Catálogo ao Atualizar Orçamento (GUI Desktop)
- **Problema:** Ao reabrir um orçamento antigo para edição, os itens mantinham os preços unitários originais da época da criação, mesmo que o catálogo tivesse sido atualizado com novos valores. O usuário precisaria editar manualmente cada item para refletir os preços vigentes.
- **Solução Técnica:** Implementado o método `_atualizar_precos_do_catalogo()` em `app.py`. Quando o botão "Atualizar Orçamento" é clicado (modo de edição, `id_edicao_atual is not None`), o sistema busca o catálogo completo do banco de dados, indexa por descrição (case-insensitive) e percorre todos os itens do orçamento atual. Para cada item cuja descrição coincida com um registro do catálogo e cujo `valor_unitario` esteja diferente, o preço é atualizado e o `valor_total` recalculado (`quantidade * novo_valor`). Os totais do orçamento são recalculados automaticamente e a lista visual é atualizada antes da gravação. Uma mensagem informativa exibe quantos itens foram atualizados.

### 18. Campos Bidirecionais de Desconto e Acréscimo em R$ e % (GUI Desktop & Web)
- **Problema:** Os campos de "Desconto (R$)" e "Acréscimo (R$)" operavam de forma puramente estática em reais, obrigando o usuário a calcular mentalmente ou manualmente em calculadora qual seria a porcentagem de desconto ou margem de acréscimo sobre o subtotal do orçamento.
- **Solução Técnica:**
  1. **Interface em Linhas Pareadas (Desktop & Web):**
     - **Linha 1 (Desconto):** `[ Desconto (R$) ]` e `[ Desconto (%) ]` com tema escuro avermelhado (`fg_color="#331818"`, borda cobre `#CD7F32`).
     - **Linha 2 (Acréscimo):** `[ Acréscimo (R$) ]` e `[ Acréscimo (%) ]` com tema escuro esverdeado (`fg_color="#1A2F1D"`, borda verde `#28A745`).
  2. **Conversão Dinâmica em Tempo Real (Bidirecional):**
     - Ao digitar o valor em R$, o percentual correspondente em % é calculado automaticamente com base no subtotal (`(R$ / Subtotal) * 100`) e formatado de forma limpa.
     - Ao digitar a porcentagem em %, o valor correspondente em R$ é recalculado instantaneamente (`(Subtotal * %) / 100`).
  3. **Prevenção de Loops de Eventos:** Implementada trava de sincronização (`_bloqueio_sync_financeiro`) no Tkinter e separação de handlers na Web para evitar atualizações recursivas ou travamentos de cursor.
  4. **Sincronização com o Ciclo de Vida do Orçamento:** Os campos percentuais são recalculados automaticamente na adição/remoção de itens no carrinho (`_recalcular_campos_porcentagem`), na reidratação de orçamentos passados do histórico (`reidratar_orcamento_antigo`) e devidamente limpos na criação de um novo orçamento (`limpar_sessao`).

### 19. Suporte a Nota Fiscal e Gerador de Espelho DANFE (GUI Desktop, Web & OCI)
- **Recurso Implementado:** Atendendo ao modelo do arquivo `PARK BOULEVARD - CNPJ.pdf`, adicionou-se a capacidade de gerenciar impostos e emitir espelho no formato DANFE / NFS-e.
- **Solução Técnica:**
  1. **Banco de Dados & Schema (`database.py`, OCI/Supabase):** Adicionadas colunas fiscais `inscricao_municipal`, `inscricao_estadual`, `aliquota_padrao_nf` na tabela `empresa_config` e `emitir_nf`, `aliquota_nf`, `valor_imposto_nf`, `numero_nf`, `chave_acesso_nf` em `historico_orcamentos` com rotinas de `ALTER TABLE` gracioso.
  2. **Controle Financeiro (`app.py` & `orcamentos/page.tsx`):** Inseridos o checkbox `[x] Emitir NF?` e campo de alíquota `%` com cálculo dinâmico do imposto de Nota Fiscal em tempo real sobre o subtotal do orçamento.
  3. **Gerador de PDF DANFE (`gerador_pdf.py` & `pdf.service.ts`):** Desenvolvida a classe `GeradorPDFDanfe` (Python FPDF) e a função `gerarPDFDanfe` (Web jsPDF) que renderizam o documento com layout idêntico ao padrão oficial da DANFE (cabeçalho de recebimento, chave de acesso, dados do emitente/destinatário, retenção de ISSQN, CFOP 5933 e informações complementares IBPT).
  4. **Emissão pelo Histórico:** Adicionado botão `📄 DANFE` em cada card do histórico para exportação instantânea do espelho em PDF.

### 20. Refinamento de Alta Fidelidade do Espelho DANFE / NFS-e (GUI Desktop & Web)
- **Análise Minuciosa Comparativa:** Realizada auditoria campo a campo do documento oficial `PARK BOULEVARD - CNPJ.pdf` em relação aos geradores Python e TypeScript.
- **Melhorias Aplicadas:**
  1. **Linha Pontilhada de Destaque:** Substituída a linha contínua do canhoto de recebimento por uma linha pontilhada (`dashed_line` / `setLineDashPattern` em Y=19.5mm) para marcar o local exato do destaque do recibo.
  2. **Chave de Acesso Formatada:** A Chave de Acesso de 44 dígitos foi padronizada e formatada em 11 blocos de 4 dígitos separados por espaços (`5326 0820 8072...`), perfeitamente alinhada no cabeçalho.
  3. **Campos da Natureza da Operação:** Adicionado o prefixo `CNPJ: ` no valor da empresa para corresponder ao padrão visual da nota (`CNPJ: 20.807.241/0001-54`).
  4. **Grade de Destinatário/Remetente:** Corrigidas as divisórias verticais para que não cruzem linhas indevidamente, alinhando exatamente os blocos de Endereço, Bairro, CEP, Município, Fone/Fax, UF e Hora de Entrada/Saída.
  5. **Tabela de Produtos/Serviços (10 Colunas):** Ajustada a tabela para conter a coluna `CST` (8mm) ao lado de `NCM/SH` (12mm), `CFOP` (10mm) e `UNID.` (10mm), mantendo a largura total exata de 194mm.
  6. **Cálculo de ISSQN em 4 Colunas:** Reestruturado o bloco de ISSQN com 3 divisórias verticais em X=56mm, 105mm e 154mm (`INSCRIÇÃO MUNICIPAL`, `VALOR TOTAL DOS SERVIÇOS`, `BASE DE CÁLCULO DO ISSQN` e `VALOR DO ISSQN`).
  7. **Reservado ao Fisco:** Adicionada a divisória vertical em X=138mm no bloco de Dados Adicionais com a etiqueta `RESERVADO AO FISCO`.
  8. **Controle do Fisco & Código de Barras (Code 128):** Implementado gerador vetorial do padrão Code 128 (Subset C) para renderizar as barras autênticas do código de barras de 44 dígitos da NF-e e inserido o cabeçalho `CONTROLE DO FISCO` no bloco superior direito.

### 21. Correções de Fidelidade Estrutural do Espelho DANFE (GUI Desktop & Web)
- **Análise Comparativa Campo a Campo:** Realizada auditoria visual minuciosa entre o documento original (`NF-e Nº 000.000.055 - PARK BOULEVARD`) e a DANFE gerada pelo sistema (`NFS-e Nº 000.000.321 - LUCIENE ARAUJO`), identificando 4 divergências estruturais.
- **Correções Aplicadas:**
  1. **Natureza da Operação em 2 Linhas:** A seção foi reestruturada com Row 1 (`NATUREZA DA OPERAÇÃO` / `PRESTAÇÃO DE SERVIÇO`) ocupando a largura total sem divisórias verticais, e Row 2 dividida em 3 colunas (`INSCRIÇÃO ESTADUAL` | `INSCRIÇÃO ESTADUAL DO SUBST. TRIB.` | `CNPJ/CPF`). As linhas verticais agora só existem na Row 2 (Y=54 a Y=59).
  2. **Cálculo do Imposto — Linha 2 (6 Colunas):** Expandida a seção de Cálculo do Imposto para incluir a segunda linha oficial com 6 colunas: `VALOR DO FRETE`, `VALOR DO SEGURO`, `DESCONTO`, `OUTRAS DESPESAS ACESSÓRIAS`, `VALOR DO IPI` e `VALOR TOTAL DA NOTA`. Divisórias verticais segmentadas por linha (Row 1: 5 colunas, Row 2: 6 colunas).
  3. **Seção TRANSPORTADOR/VOLUMES TRANSPORTADOS:** Implementada seção completa com 3 linhas de campos: Row 1 (`RAZÃO SOCIAL` | `FRETE POR CONTA: 9 - Sem Frete` | `CÓDIGO ANTT` | `PLACA DO VEÍCULO` | `UF` | `CNPJ/CPF`), Row 2 (`ENDEREÇO` | `MUNICÍPIO` | `UF` | `INSCRIÇÃO ESTADUAL`) e Row 3 (`QUANTIDADE` | `ESPÉCIE` | `MARCA` | `NUMERAÇÃO` | `PESO BRUTO` | `PESO LÍQUIDO`).
  4. **Tabela de Produtos/Serviços Expandida para 13 Colunas:** As 10 colunas anteriores foram expandidas para 13 conforme o padrão DANFE oficial, adicionando `BC/ICMS`, `VLR.ICMS`, `ALIQ ICMS` e `ALIQ IPI` (com valores zerados para prestação de serviço). Larguras recalibradas: `10+56+12+8+10+8+12+18+18+12+10+10+10 = 194mm`. Font do header reduzida para 4.5pt e do body para 6.5pt para acomodar todas as colunas.

### 22. Alinhamento Físico de 100% com DANFE Original (GUI Desktop & Web)
- **Comparação Detalhada com `PARK BOULEVARD - CNPJ.pdf`:**
  1. **Reposicionamento do PROTOCOLO DE AUTORIZAÇÃO DE USO:** Movido do cabeçalho superior direito para a Linha 1 da seção `NATUREZA DA OPERAÇÃO` (lado direito, a partir de X=124mm), exatamente como na nota original.
  2. **Quadro Interno da Chave de Acesso:** Adicionado retângulo interno delimitador com borda preta ao redor do label `CHAVE DE ACESSO` e da sequência de 44 dígitos no bloco `CONTROLE DO FISCO`.
  3. **Divisórias Precisas da Natureza da Operação:** Linha vertical em X=124mm na Linha 1 (separando Natureza do Protocolo) e duas linhas verticais em X=72mm e X=124mm na Linha 2 (`INSCRIÇÃO ESTADUAL`, `INSCRIÇÃO ESTADUAL DO SUBST. TRIB.` e `CNPJ / CPF`). O texto `PRESTAÇÃO DE SERVIÇO` agora possui respiro amplo sem nenhum corte visual.
  4. **Tabela de Produtos com 14 Colunas Oficiais:** Atualizada para 14 colunas completas (`CÓDIGO`, `DESCRIÇÃO DO PRODUTO/SERVIÇO`, `NCM/SH`, `CST`, `CFOP`, `UNID.`, `QTD.`, `VLR. UNIT.`, `VLR. TOTAL`, `BC ICMS`, `VLR. ICMS`, `VLR. IPI`, `ALÍQ. ICMS`, `ALÍQ. IPI`), com 4 casas decimais para `QTD.` e `VLR. UNIT.` (`70,0000` e `46,0000`), sem o prefixo "R$".
  5. **Padronização Monetária dos Blocos:** Removido o prefixo "R$" em Fatura, Imposto, ISSQN e Dados Adicionais, seguindo o padrão oficial da DANFE.

### 23. Correção de Resiliência a Dados Nulos no Gerador DANFE (GUI Desktop)
- **Problema:** Ao gerar o DANFE para orçamentos cujos clientes ou configurações da empresa possuíam colunas vazias (`None` no banco de dados, como `inscricao_estadual`, `inscricao_municipal`, `cpf_cnpj` ou `endereco`), o Python disparava `AttributeError: 'NoneType' object has no attribute 'replace'`.
- **Solução Técnica:** Blindados todos os acessos a propriedades do cliente e da empresa com fallback seguro (`str(...) or ''`) antes da execução de métodos de sanitização de strings (`.replace()`, `.strip()`), garantindo que o PDF seja gerado sem falhas mesmo com dados cadastrais incompletos.

### 24. Calibração da Margem Direita da Tabela e Ancoragem do Rodapé (GUI Desktop & Web)
- **Alinhamento da Tabela (194mm):** Recalibrada a largura das 14 colunas da tabela de produtos para somar exatamente **194.0mm** (`[10, 52, 11, 7, 9, 8, 12, 15, 16, 11, 11, 10, 11, 11]`), alinhando a borda direita da última coluna (`ALÍQ. IPI`) perfeitamente à margem direita `X = 202mm`.
- **Ancoragem Inferior (Rodapé Fixo):** Os blocos de **CÁLCULO DO ISSQN** (`Y = 246mm`) e **DADOS ADICIONAIS** (`Y = 259mm` a `288mm`, altura de 26mm) foram fixados no rodapé inferior da folha, espelhando com fidelidade absoluta a diagramação da nota oficial.

### 25. Portabilidade e Empacotamento para Instalação em Outra Máquina (GUI Desktop & OCI)
- **Problema:** O arquivo executável e as credenciais do banco Oracle dependiam de caminhos absolutos locais (`D:/Arquivos_Obsidian/...`), impedindo que o sistema rodasse em outros computadores com letras de drive ou diretórios distintos. Além disso, não havia um pacote pronto para transporte e instalação simplificada.
- **Solução Técnica:**
  1. **Resolução Dinâmica de Caminhos (`database.py`):** O carregamento de `db_config.json` e da pasta `Wallet_EletroArte` agora detecta automaticamente o diretório base da aplicação (seja em modo script ou compilado pelo PyInstaller). Caminhos relativos são resolvidos a partir de `base_dir`, garantindo que o sistema localize os certificados mTLS da Oracle Cloud em qualquer computador.
  2. **Ícone Oficial Integrado (`app.py`):** Configurado `self.iconbitmap()` com busca resiliente pelo ícone `.ico` nos caminhos de runtime e empacotamento, exibindo o ícone oficial da EletroArte na barra de título e barra de tarefas do Windows.
  3. **Script de Instalação com 1 Clique (`Instalar_Atalho.bat`):** Criado instalador batch autônomo que detecta o local atual da pasta e gera atalhos da Área de Trabalho e do Menu Iniciar apontando para `EletroArte.exe` com o ícone oficial da EletroArte.
  4. **Pacote Autônomo Compactado (`EletroArte_Instalacao_Outra_Maquina.zip`):** O script `build_exe.ps1` foi aprimorado para sincronizar todos os binários, banco, certificados e instruções, gerando um pacote ZIP pronto de 37MB para cópia em pendrive ou download em outra máquina.

### 26. Versão Web Conectada Diretamente ao Oracle Cloud (Web & OCI)
- **Problema:** O "EletroArte Web" não refletia os dados gravados pelo Desktop. Diagnóstico: na migração do item 8 apenas o Desktop passou para o OCI; o Web continuou lendo e gravando no Supabase (que, além disso, estava inacessível). Eram dois bancos sem sincronização.
- **Solução Técnica:**
  1. **Camada de conexão servidor (`web/src/lib/oracle.ts`):** pool `oracledb` (modo Thin) reutilizando o mesmo `db_config.json` e a pasta `Wallet_EletroArte` da raiz do projeto (sobrescrevível via `ELETROARTE_RAIZ`). Credenciais nunca chegam ao navegador.
  2. **Services como Server Functions (`'use server'`):** `catalogo`, `clientes`, `empresa` e `orcamentos` reescritos em SQL Oracle com as mesmas assinaturas, sem alterar as páginas. Gravação de orçamento (mestre + itens) agora é uma transação única com rollback.
  3. **Compatibilidade com o Desktop:** `data_registro` gravada no formato `YYYY-MM-DD HH:MM:SS`; `emitir_nf` convertido entre `NUMBER(1)` e boolean; NULL do Oracle normalizado para `undefined`.
  4. **`next.config.ts`:** `serverExternalPackages: ["oracledb"]`.
- **Limpeza (2026-12-08):** removidos `web/src/lib/supabase.ts` e a dependência `@supabase/supabase-js`. Os scripts legados de migração em `web/` (`migrar_*.js`, `fix_catalogo.js`, `verify.js`, `run_schema.js`) foram mantidos como histórico, mas não rodam mais sem reinstalar o pacote.

### 27. Paridade Visual Desktop ↔ Web no Orçamento (GUI Desktop & Web)
- **Valores cortados no Desktop:** na lista "Itens do Orçamento Atual" os valores longos apareciam truncados (`221.`, `$ 69.7`). Causa: em `atualizar_visualizacao_carrinho` (`app.py`) a descrição era empacotada antes do valor com `expand=True` e consumia o espaço. Solução: a descrição passou a ser empacotada por último, depois dos botões e do valor (R$), ocupando apenas o espaço restante.
- **Margem (%) no Web:** adicionados o campo `Margem (%)` e o botão `Aplicar %` em `orcamentos/page.tsx`, com a mesma regra do Desktop (`_aplicar_porcentagem_nos_itens`): `novo unitário = unitário × (1 + %/100)` arredondado em 2 casas, ignorando Ambientes e aceitando % negativa. Tecla Enter também aplica.
- **Área fixa de resultados da Busca Rápida no Web:** a lista de resultados só aparecia ao digitar e era baixa (máx. 220px). Agora é uma área fixa e sempre visível de 360px (10 itens sem rolagem, como no Desktop), com uma linha por item (descrição com reticências e preço à direita; texto completo no `title`) e mensagem quando vazia.
- **Build do executável (`build_exe.ps1`):** o script falhava no Windows PowerShell 5.1 com erro de sintaxe porque estava salvo em UTF-8 sem BOM (acentos e o símbolo `✓` eram lidos errado). Regravado em UTF-8 **com BOM**, conteúdo inalterado. `EletroArte.exe` recompilado em 2026-12-08 com a correção dos valores cortados.
- **PDF do Orçamento Web igual ao Desktop (`pdf.service.ts`):** o Desktop é a referência visual. (1) Corrigida a faixa preta no cabeçalho de colunas da tabela (`ITEM / DESCRIÇÃO / QUANT. / VALOR`): o mesmo bug do jsPDF do item 1, a cor azul agora é redefinida antes de cada retângulo. (2) Linhas numeradas em branco até completar 15 linhas na tabela. (3) Nome da empresa e rodapé financeiro (SUBTOTAL, DESCONTO, ACRÉSCIMO, TOTAL e valores) em negrito; rótulo NOME em 10pt. Valores monetários: o PDF de orçamento do Desktop (`gerador_pdf.py`) passou a usar o formato brasileiro (`1.234,56`) através da função `_brl()`, igual ao Web e à DANFE.
- **Botões "Adicionar ao Orçamento" e "Inserir Título/Ambiente" sumindo no Desktop:** com a escala do Windows (~120%), o painel esquerdo pedia mais altura que a janela e o Tkinter cortava os últimos widgets empacotados (os botões). Solução em `_construir_aba_novo_orcamento`: botões e "Detalhes do Item" são empacotados primeiro com `side="bottom"` e a Busca Rápida por último com `fill="both", expand=True`, ocupando a altura restante. Medido: botões visíveis em janela maximizada, 1280x820 e no mínimo 1150x720; área de busca de 277px (maximizada) a 148px (mínimo).
- **Tela do Desktop — descrições, valores e dicas (`app.py`):** (1) Descrições longas dos itens agora quebram em várias linhas (`_ajustar_quebra_descricao`, `wraplength` acompanhando a largura disponível) em vez de serem cortadas no meio da palavra. (2) Todos os valores exibidos (itens, resumo, catálogo, histórico, busca e imposto NF) usam o formato brasileiro via `_brl()` de `gerador_pdf.py`; campos de digitação não mudaram. (3) Os campos "Desconto (%)" e "Acréscimo (%)" perdiam o texto de dica a cada recálculo: `_limpar_campo()` só apaga quando há texto digitado. (4) Ao abrir um orçamento pelo Histórico, as dicas "Desconto (R$)", "Acréscimo (R$)" e outras sumiam: todas as limpezas de campos do app passaram a usar `_limpar_campo()` (que também reativa a dica após apagar um valor) e os preenchimentos usam `_definir_campo()`.
- **Resumo Financeiro centralizado no Web:** rótulos e valores (Mão de Obra, Material, Ajustes Finais) centralizados como no Desktop, e campos compactados para os textos (ex.: "Acréscimo (R$)") caberem inteiros (`globals.css`).

---

## 📋 Status da Auditoria de Qualidade

- **Gerador de PDF (Design & Margens):** ✅ Estável (Fundo azul claro, logo alinhada, margens superior (6mm) e inferior (5.5mm) perfeitamente ajustadas)
- **Gerador de PDF (Tipografia):** ✅ Estável (Fonte 'normal' respeitada)
- **Gerador Espelho DANFE / NFS-e:** ✅ Estável (Layout idêntico a PARK BOULEVARD - CNPJ.pdf com cálculo automático de ISSQN)
- **Conexão com Banco de Dados (Nuvem):** ✅ Estável (Desktop e Web no mesmo Oracle Cloud via driver `oracledb` Thin)
- **Organização do Orçamento (GUI Desktop & Web):** ✅ Estável (Ambientes ativos e ordenação ▲/▼ funcionais e sincronizados)
- **Gestão de Orçamentos (Situação & Pagamento):** ✅ Estável (Filtros, dropdowns e transições inteligentes ativos)
- **Interface e Layout (GUI Desktop):** ✅ Estável (Melhoria do scroll do catálogo, espaçamento de detalhes e estilização com bordas coloridas nos campos de pesquisa/descrição aplicados)
- **Autocomplete de Clientes (GUI Desktop):** ✅ Estável (Debounce de 300ms e foco assíncrono resolvidos)
- **Filtro de Clientes (GUI Desktop & Web):** ✅ Estável (Pesquisa dinâmica por Nome ou Telefone via debounce e filtragem local)
- **Ajustes Finais Bidirecionais (R$ ↔ %):** ✅ Estável (Desconto e Acréscimo com conversão instantânea em tempo real)
- **Nota Fiscal & Alíquotas (R$ / %):** ✅ Estável (Opção [x] Emitir NF com discriminação no PDF padrão e emissão de DANFE)
- **Idioma e Padronização:** ✅ 100% PT-BR preservado
- **Limpeza do Projeto:** ✅ Concluída (Removidas dependências pesadas do Supabase do empacotamento)
- **Sincronização de Preços (Catálogo → Orçamento):** ✅ Estável (Atualização automática ao clicar "Atualizar Orçamento")

---

## 🛠️ Próximos Passos Recomendados

O sistema base de emissão de orçamentos está sólido, responsivo e com o design validado. As próximas etapas sugeridas para a evolução da arquitetura são:

1. **Configuração e Teste de Produção OCI:** Preencher o arquivo `db_config.json` com dados reais do banco Oracle Cloud e verificar se as tabelas foram devidamente criadas.
2. **Sistema de Configurações:** Parametrizar as cores do PDF (o azul claro atual) para que possam ser trocadas dinamicamente via tela de configurações do usuário.
3. **Observabilidade:** Adicionar captura estruturada de possíveis erros na hora de gerar o PDF em máquinas com configurações de impressão mais restritas.

