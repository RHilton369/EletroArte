# ⚡ EletroArte: Sistema de Gestão de Orçamentos Profissionais

![Versão](https://img.shields.io/badge/Vers%C3%A3o-3.1.0-gold?style=for-the-badge) ![Status](https://img.shields.io/badge/Status-Auditado_e_Otimizado-green?style=for-the-badge) ![Python](https://img.shields.io/badge/Python-3.x-blue?style=for-the-badge&logo=python)

O **EletroArte** é uma ferramenta de alta performance desenvolvida para eletricistas e profissionais técnicos que buscam elevar o nível de suas propostas comerciais. O sistema une agilidade técnica com uma apresentação visual impecável para o cliente final.

---

## 💎 Auditoria Técnica & Refatoração (v3.1)

O sistema passou por uma auditoria completa de arquitetura focada em **Clean Code** e **Atomicidade de Dados**.

### ✅ Checklist Oficial de Implementações:
- [x] **Transações Interativas Universais:** Todos os controladores de banco de dados (`database.py`) agora utilizam controle explícito de `BEGIN TRANSACTION`, `COMMIT` e `ROLLBACK`. Isso garante que operações complexas (salvar orçamentos, clientes, itens do catálogo) sejam 100% atômicas. Zero risco de dados corrompidos.
- [x] **Fail Fast & Early Returns:** Lógicas de validação em `app.py` isoladas e antecipadas para evitar aninhamento complexo (Anti-pattern Hadouken) e agilizar o processamento.
- [x] **Tratativa Robusta de Exceções:** Ausência de erros silenciosos. Todos os fluxos operam com blocos `try/except` repassando rastros descritivos via `logger_utils.py` estruturado em formato apropriado.
- [x] **Portabilidade e Executável Universal:** Script `build_exe.ps1` configurado para compilar o banco de dados dinamicamente usando `PyInstaller`, atualizando atalhos de Área de Trabalho e protegendo dados persistentes do usuário durante upgrades.

---

## 🛠️ Tecnologias Utilizadas

- **Interface Visual:** CustomTkinter (Design Moderno Dark Mode)
- **Banco de Dados:** SQLite3 com Transações Atômicas Explícitas
- **Relatórios & Motor de Impressão:** FPDF (Engine de alta fidelidade visual)
- **Observabilidade:** Python Standard Logging (Formatador Estruturado)

---

## 🚀 Como Instalar e Executar

### 1. Utilizando o Executável (Método Recomendado)
O sistema pode ser instalado ou levado em Pen Drives.
1. Localize a pasta gerada `dist/EletroArte/`.
2. Clique no atalho da sua Área de Trabalho **ou** execute o `EletroArte.exe`.
*Os dados são salvos localmente na mesma pasta do executável, garantindo privacidade.*

### 2. Rodando via Código Fonte (Desenvolvimento)
Para auditar, rodar ou alterar o sistema nativamente:
```bash
# 1. Instalar as dependências rigorosas:
pip install customtkinter fpdf pyinstaller

# 2. Iniciar o servidor local:
python app.py
```

### 3. Gerar um Novo Build (.exe)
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
3.  **👥 Clientes:** Cadastro (CRM) sanitizado.
4.  **🛒 Catálogo:** Tabela de preços com duplicação interativa.
5.  **⚙️ Configurações:** Parametrização em banco para a folha timbrada dos PDFs.

---
© 2026 EletroArte - Excelência em cada conexão.
