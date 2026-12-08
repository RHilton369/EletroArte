# ⚡ EletroArte: Sistema de Gestão de Orçamentos Profissionais

![Versão](https://img.shields.io/badge/Versão-4.0.0-gold?style=for-the-badge) ![Status](https://img.shields.io/badge/Status-Desktop_+_Web-green?style=for-the-badge) ![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python) ![Next.js](https://img.shields.io/badge/Next.js-16-black?style=for-the-badge&logo=next.js) ![Oracle Cloud](https://img.shields.io/badge/Oracle_Cloud-OCI-red?style=for-the-badge&logo=oracle)

O **EletroArte** é uma ferramenta de alta performance desenvolvida para eletricistas e profissionais técnicos que buscam elevar o nível de suas propostas comerciais. O sistema une agilidade técnica com uma apresentação visual impecável para o cliente final.

---

## 🏗️ Arquitetura do Projeto (v4.0)

O projeto opera em **duas plataformas independentes**:

| Plataforma | Stack | Banco de Dados | Status |
|---|---|---|---|
| 🖥️ **Desktop** | Python + CustomTkinter | Oracle Cloud (OCI) | ✅ Estável |
| 🌐 **Web** | Next.js 16 + React | Oracle Cloud (OCI) — mesmo banco do Desktop | ✅ Funcional |

> ✅ **Importante**: Desktop e Web compartilham o mesmo banco Oracle Cloud (OCI). Tudo o que é gravado em um aparece no outro.

---

## 💎 Auditoria Técnica & Refatoração (v3.1)

O sistema passou por uma auditoria completa de arquitetura focada em **Clean Code** e **Atomicidade de Dados**.

### ✅ Checklist Oficial de Implementações:
- [x] **Transações Interativas Universais:** Todos os controladores de banco de dados (`database.py`) agora utilizam controle explícito de `BEGIN TRANSACTION`, `COMMIT` e `ROLLBACK`. Isso garante que operações complexas (salvar orçamentos, clientes, itens do catálogo) sejam 100% atômicas. Zero risco de dados corrompidos.
- [x] **Fail Fast & Early Returns:** Lógicas de validação em `app.py` isoladas e antecipadas para evitar aninhamento complexo (Anti-pattern Hadouken) e agilizar o processamento.
- [x] **Tratativa Robusta de Exceções:** Ausência de erros silenciosos. Todos os fluxos operam com blocos `try/except` repassando rastros descritivos via `logger_utils.py` estruturado em formato apropriado.
- [x] **Portabilidade e Executável Universal:** Script `build_exe.ps1` configurado para compilar o banco de dados dinamicamente usando `PyInstaller`, atualizando atalhos de Área de Trabalho e protegendo dados persistentes do usuário durante upgrades.

### ✅ Evolução v4.0 — Versão Web (Supabase + Next.js):
- [x] **Schema PostgreSQL** (`supabase/schema.sql`) com 5 tabelas, índices GIN, RLS e CASCADE.
- [x] **Services Layer** tipada com TypeScript — zero acesso direto ao banco pelos componentes React.
- [x] **Logger Estruturado Web** com 4 níveis (ERROR/WARN/INFO/DEBUG), supressão de DEBUG em produção.
- [x] **Geração de PDF Client-Side** via `jsPDF`, reproduzindo o layout fiel do `gerador_pdf.py`.
- [x] **Design Premium Dark Mode** com glassmorphism, micro-animações e paleta curada.
- [x] **Repositório GitHub** com `.gitignore` abrangente protegendo dados sensíveis (LGPD).

### ✅ Evolução v4.1 — Atualizações de Usabilidade (Ambas Plataformas):
- [x] **Busca Dinâmica de Clientes:** Implementação de campo de pesquisa em tempo real por Nome ou Telefone na aba Clientes (Desktop com debounce de 300ms e Web com filtragem reativa em memória).

### ✅ Evolução v4.2 — Web no Oracle Cloud e Paridade Desktop ↔ Web:
- [x] **Web conectado ao OCI:** o Web deixou o Supabase e passou a ler e gravar no mesmo Oracle Cloud do Desktop, via Server Functions do Next.js (`web/src/lib/oracle.ts`). O pacote `@supabase/supabase-js` foi removido.
- [x] **Margem (%) no Web:** campo `Margem (%)` + botão `Aplicar %`, com a mesma regra do Desktop.
- [x] **Busca Rápida no Web:** área fixa de resultados com 10 itens visíveis, como no Desktop.
- [x] **Resumo Financeiro do Web centralizado**, igual ao Desktop.
- [x] **PDF do Web igual ao do Desktop:** cabeçalho da tabela sem faixa preta, 15 linhas numeradas e rodapé financeiro em negrito.
- [x] **Formato brasileiro (`R$ 1.234,56`)** em toda a tela do Desktop e no PDF de orçamento.
- [x] **Tela do Desktop:** botões "Adicionar" e "Inserir Título/Ambiente" sempre visíveis (inclusive com escala de 120%), descrições longas quebrando linha em vez de cortadas, e textos de dica dos campos (Desconto, Acréscimo etc.) preservados, inclusive ao abrir um orçamento do Histórico.

---

## 🛠️ Tecnologias Utilizadas

### Desktop
- **Interface Visual:** CustomTkinter (Design Moderno Dark Mode)
- **Banco de Dados:** Oracle Cloud Infrastructure (OCI) via `oracledb` Thin
- **Relatórios & Motor de Impressão:** FPDF (Engine de alta fidelidade visual)
- **Observabilidade:** Python Standard Logging (Formatador JSON Estruturado)

### Web
- **Framework:** Next.js 16 (App Router + TypeScript)
- **Backend:** Server Functions do Next.js + driver `oracledb` (Thin) conectando ao Oracle Cloud (OCI)
- **PDF Engine:** jsPDF (Geração client-side)
- **Design:** CSS puro com Design System Dark Mode Premium
- **Logger:** Módulo estruturado com níveis semânticos

---

## 🚀 Como Instalar e Executar

### 1. Versão Desktop — Executável (Método Recomendado)
O sistema pode ser instalado ou levado em Pen Drives.
1. Localize a pasta gerada `dist/EletroArte/`.
2. Clique no atalho da sua Área de Trabalho **ou** execute o `EletroArte.exe`.
*Os dados são salvos localmente na mesma pasta do executável, garantindo privacidade.*

### 2. Versão Desktop — Código Fonte (Desenvolvimento)
```bash
# 1. Instalar as dependências:
pip install customtkinter fpdf pyinstaller oracledb

# 2. Iniciar o sistema:
python app.py
```

### 3. Versão Web (Next.js + Oracle OCI)
```bash
# 1. Entrar na pasta web:
cd web

# 2. Instalar dependências:
npm install

# 3. Credenciais do banco: o Web lê o MESMO db_config.json e a pasta Wallet_EletroArte
#    da raiz do projeto (pasta acima de /web). Para outro local, defina ELETROARTE_RAIZ.

# 4. As tabelas são criadas automaticamente pelo Desktop (database.py) no primeiro uso.

# 5. Iniciar servidor de desenvolvimento:
npm run dev
```

### 4. Gerar um Novo Build Desktop (.exe)
Sempre que uma alteração no código fonte for feita, você **deve** rodar o construtor:
1. Abra o PowerShell na pasta raiz do projeto.
2. Execute o comando de compilação blindada:
```powershell
.\build_exe.ps1
```
*O script salva seu banco de dados atual, compila a versão atualizada e restaura seus dados na nova versão sem perda, além de reconfigurar seu atalho na Área de Trabalho.*

---

## ⚙️ Módulos do Sistema

1.  **🌟 Elaborar Orçamento:** Fluxo rápido de adição de itens com busca inteligente em tempo real.
2.  **📚 Histórico:** Consulta segura em banco e re-impressão de propostas.
3.  **👥 Clientes:** Cadastro (CRM) sanitizado com filtragem dinâmica em tempo real (Nome/Telefone).
4.  **🛒 Catálogo:** Tabela de preços com duplicação interativa.
5.  **⚙️ Configurações:** Parametrização em banco para a folha timbrada dos PDFs.

---

## 📁 Estrutura do Projeto

```
EletroArte/
├── app.py                  # Interface Desktop (CustomTkinter)
├── database.py             # Camada de dados Oracle Cloud (OCI)
├── db_config.json          # Parâmetros de conexão do banco OCI
├── gerador_pdf.py          # Gerador PDF (FPDF)
├── orcamento_misto.py      # Modelo de estado do orçamento
├── logger_utils.py         # Logger estruturado Python
├── build_exe.ps1           # Script de build do executável
├── supabase/
│   └── schema.sql          # Schema PostgreSQL (Supabase)
└── web/                    # Versão Web (Next.js)
    ├── src/
    │   ├── app/            # Páginas (App Router)
    │   ├── components/     # Componentes React
    │   ├── lib/            # Supabase client, tipos, logger
    │   └── services/       # Camada de dados (CRUD Supabase)
    └── public/             # Assets estáticos
```

---
© 2026 EletroArte - Excelência em cada conexão.
