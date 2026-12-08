import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import sys
from typing import Optional, Dict, List, Any

from orcamento_misto import OrcamentoAtual
from database import BancoDadosOrcamento
from logger_utils import logger
from gerador_pdf import GeradorPDFOrcamento, _brl

# Configurações globais de tema
ctk.set_appearance_mode("Dark")
ctk.set_default_color_theme("blue")

class AppOrcamento(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("EletroArte | Gestão de Orçamentos Profissionais")
        self.geometry("1280x820")
        self.minsize(1150, 720)
        self.resizable(True, True)

        # Ícone oficial da janela
        try:
            if getattr(sys, 'frozen', False):
                base_dir = getattr(sys, '_MEIPASS', os.path.dirname(sys.executable))
                icon_path = os.path.join(base_dir, "icone_EletroArte.ico")
                if not os.path.exists(icon_path):
                    icon_path = os.path.join(os.path.dirname(sys.executable), "icone_EletroArte.ico")
            else:
                icon_path = os.path.join(os.path.dirname(os.path.abspath(__file__)), "icone_EletroArte.ico")
            
            if os.path.exists(icon_path):
                self.iconbitmap(icon_path)
        except Exception as e:
            logger.warning(f"Não foi possível carregar o ícone da janela: {e}")

        # Estado do Sistema
        self.orcamento_atual = OrcamentoAtual()
        self.db = BancoDadosOrcamento()
        self.id_edicao_atual: Optional[int] = None
        self.id_edicao_cliente: Optional[int] = None
        self.id_edicao_catalogo: Optional[int] = None
        self.idx_edicao_item: Optional[int] = None
        self.ambiente_ativo_nome: Optional[str] = None
        self._bloqueio_sync_financeiro: bool = False
        
        self._definir_fontes()
        self._configurar_interface()
        logger.info("Sistema inicializado com sucesso.")

    def _definir_fontes(self) -> None:
        """Padroniza as fontes do sistema para escala e legibilidade."""
        self.font_tabs = ctk.CTkFont(size=18, weight="bold")
        self.font_titulo = ctk.CTkFont(size=20, weight="bold")
        self.font_subtitulo = ctk.CTkFont(size=16, weight="bold")
        self.font_label = ctk.CTkFont(size=15)
        self.font_entry = ctk.CTkFont(size=16)
        self.font_total = ctk.CTkFont(size=28, weight="bold")
        self.font_btn = ctk.CTkFont(size=15, weight="bold")
        self.font_pesquisa = ctk.CTkFont(size=14)

    def _configurar_interface(self) -> None:
        """Monta a estrutura de abas principal."""
        self.abas = ctk.CTkTabview(self, segmented_button_fg_color="#2b2b2b", 
                                   segmented_button_selected_color="#1F6AA5", 
                                   segmented_button_selected_hover_color="#144870")
        self.abas._segmented_button.configure(font=self.font_tabs)
        self.abas.pack(fill="both", expand=True, padx=20, pady=10)
        
        self.aba_novo = self.abas.add("🌟 Elaborar Orçamento")
        self.aba_hist = self.abas.add("📚 Histórico")
        self.aba_cli = self.abas.add("👥 Clientes")
        self.aba_cat = self.abas.add("🛒 Catálogo")
        self.aba_emp = self.abas.add("⚙️ Configurações")
        
        self._construir_aba_novo_orcamento()
        self._construir_aba_historico()
        self._construir_aba_clientes()
        self._construir_aba_catalogo()
        self._construir_aba_empresa()
        self._atualizar_combo_clientes()

    def _construir_aba_novo_orcamento(self) -> None:
        """Interface para criação de novos orçamentos."""
        # 1. Painel de Entrada (Esquerda)
        self.frame_form = ctk.CTkFrame(self.aba_novo, width=500, fg_color="#2b2b2b")
        self.frame_form.pack(side="left", fill="y", padx=(10, 10), pady=10)
        
        self.entrada_cliente = ctk.CTkComboBox(self.frame_form, width=470, height=40, font=self.font_entry)
        self.entrada_cliente.pack(pady=(15, 10), padx=15)
        self.entrada_cliente.set("Orçamento Avulso")
        self.entrada_cliente.bind("<KeyRelease>", self._ao_digitar_cliente)
        
        # --- Destaque Busca Rápida ---
        self.frame_busca_destaque = ctk.CTkFrame(self.frame_form, fg_color=("#1a365d", "#1a365d"), corner_radius=8)
        # O pack deste frame é feito no FINAL do método (ver comentário "ORDEM DE EMPACOTAMENTO").

        ctk.CTkLabel(self.frame_busca_destaque, text="🔍 Busca Rápida no Catálogo", text_color="#F8E9A1", font=self.font_subtitulo).pack(pady=(8, 0))
        
        self.entrada_pesquisa = ctk.CTkEntry(self.frame_busca_destaque, placeholder_text="Digite o nome do item...", width=450, height=40, font=self.font_entry,
                                                 fg_color="#1e293b", text_color="#e2e8f0", placeholder_text_color="#94a3b8",
                                                 border_color="#D4A017", border_width=2)
        self.entrada_pesquisa.pack(pady=(5, 4), padx=15, fill="x")
        self.entrada_pesquisa.bind("<KeyRelease>", self._ao_digitar_pesquisa)
        
        self.scroll_pesquisa = ctk.CTkScrollableFrame(self.frame_busca_destaque, width=450, height=300, fg_color=("#11223b", "#11223b"))
        self.scroll_pesquisa.pack(pady=(0, 8), padx=15, fill="both", expand=True)
        
        # --- Destaque Detalhes do Item ---
        self.frame_detalhes_destaque = ctk.CTkFrame(self.frame_form, fg_color=("#331818", "#331818"), corner_radius=8)

        self.lbl_adicao_ref = ctk.CTkLabel(self.frame_detalhes_destaque, text="Detalhes do Item", font=self.font_label)
        self.lbl_adicao_ref.pack(pady=(8, 0))
        self.entrada_desc = ctk.CTkEntry(self.frame_detalhes_destaque, placeholder_text="Descrição completa", width=450, height=38, font=self.font_entry,
                                           fg_color="#2d1b1b", text_color="#e2e8f0", placeholder_text_color="#94a3b8",
                                           border_color="#CD7F32", border_width=2)
        self.entrada_desc.pack(pady=3, padx=15, fill="x")
        self.entrada_tipo = ctk.CTkComboBox(self.frame_detalhes_destaque, values=["Serviço (Mão de Obra)", "Material (Produto)"], width=450, height=38, font=self.font_entry)
        self.entrada_tipo.pack(pady=3, padx=15, fill="x")
        self.entrada_qtd = ctk.CTkEntry(self.frame_detalhes_destaque, placeholder_text="Qtd", width=450, height=38, font=self.font_entry)
        self.entrada_qtd.pack(pady=3, padx=15, fill="x")
        self.entrada_valor = ctk.CTkEntry(self.frame_detalhes_destaque, placeholder_text="Preço Unitário", width=450, height=38, font=self.font_entry)
        self.entrada_valor.pack(pady=(3, 10), padx=15, fill="x")
        
        btn_adicionar = ctk.CTkButton(self.frame_form, text="+ Adicionar ao Orçamento", font=self.font_btn, 
                                      command=self.adicionar_item_carrinho)
        btn_ambiente = ctk.CTkButton(self.frame_form, text="➡ Inserir Título/Ambiente (Ex: SALA)", 
                                     font=self.font_btn, fg_color="#5E35B1", hover_color="#4527A0", 
                                     command=self.adicionar_ambiente)

        # ORDEM DE EMPACOTAMENTO: o Tkinter corta primeiro o que foi empacotado por último.
        # Por isso os botões e os "Detalhes do Item" são empacotados ANTES, ancorados embaixo (side="bottom"),
        # e a Busca Rápida por último com expand=True: ela ocupa a altura que sobrar (encolhe em telas
        # baixas ou com escala do Windows alta, cresce em telas grandes) e os botões nunca somem.
        btn_ambiente.pack(side="bottom", pady=(0, 10), padx=15, fill="x")
        btn_adicionar.pack(side="bottom", pady=8, padx=15, fill="x")
        self.frame_detalhes_destaque.pack(side="bottom", pady=(12, 0), padx=10, fill="x")
        self.frame_busca_destaque.pack(side="top", pady=10, padx=10, fill="both", expand=True)

        # 2. Área Central (Itens)
        frame_lista = ctk.CTkFrame(self.aba_novo)
        frame_lista.pack(side="left", fill="both", expand=True, padx=10, pady=10)
        ctk.CTkLabel(frame_lista, text="Itens do Orçamento Atual", font=self.font_titulo).pack(pady=10)
        self.scroll_carrinho = ctk.CTkScrollableFrame(frame_lista, fg_color="transparent")
        self.scroll_carrinho.pack(fill="both", expand=True, padx=5, pady=5)
        
        # 3. Painel de Fechamento (Direita)
        frame_resumo = ctk.CTkFrame(self.aba_novo, width=280)
        frame_resumo.pack(side="right", fill="y", padx=(10, 10), pady=10)
        
        ctk.CTkLabel(frame_resumo, text="Resumo Financeiro", font=self.font_titulo).pack(pady=10)
        self.lbl_mao_obra = ctk.CTkLabel(frame_resumo, text="Mão de Obra:\nR$ 0,00", text_color="#A8D0E6", font=self.font_subtitulo)
        self.lbl_mao_obra.pack(pady=(15, 8))
        self.lbl_material = ctk.CTkLabel(frame_resumo, text="Material:\nR$ 0,00", text_color="#A8D0E6", font=self.font_subtitulo)
        self.lbl_material.pack(pady=8)
        
        ctk.CTkLabel(frame_resumo, text="Ajustes Finais", font=self.font_subtitulo).pack(pady=(15, 0))
        
        # Linha de Desconto: R$ e %
        frame_desc_row = ctk.CTkFrame(frame_resumo, fg_color="transparent")
        frame_desc_row.pack(pady=4, padx=15, fill="x")
        self.entrada_desconto = ctk.CTkEntry(frame_desc_row, placeholder_text="Desconto (R$)", height=38, font=self.font_entry,
                                             fg_color="#331818", border_color="#CD7F32", border_width=1)
        self.entrada_desconto.pack(side="left", fill="x", expand=True, padx=(0, 3))
        self.entrada_desconto.bind("<KeyRelease>", self._ao_digitar_desconto_reais)

        self.entrada_desconto_pct = ctk.CTkEntry(frame_desc_row, placeholder_text="Desconto (%)", height=38, font=self.font_entry,
                                                 fg_color="#331818", border_color="#CD7F32", border_width=1)
        self.entrada_desconto_pct.pack(side="right", fill="x", expand=True, padx=(3, 0))
        self.entrada_desconto_pct.bind("<KeyRelease>", self._ao_digitar_desconto_pct)

        # Linha de Acréscimo: R$ e %
        frame_acres_row = ctk.CTkFrame(frame_resumo, fg_color="transparent")
        frame_acres_row.pack(pady=4, padx=15, fill="x")
        self.entrada_acrescimo = ctk.CTkEntry(frame_acres_row, placeholder_text="Acréscimo (R$)", height=38, font=self.font_entry,
                                              fg_color="#1A2F1D", border_color="#28A745", border_width=1)
        self.entrada_acrescimo.pack(side="left", fill="x", expand=True, padx=(0, 3))
        self.entrada_acrescimo.bind("<KeyRelease>", self._ao_digitar_acrescimo_reais)

        self.entrada_acrescimo_pct = ctk.CTkEntry(frame_acres_row, placeholder_text="Acréscimo (%)", height=38, font=self.font_entry,
                                                  fg_color="#1A2F1D", border_color="#28A745", border_width=1)
        self.entrada_acrescimo_pct.pack(side="right", fill="x", expand=True, padx=(3, 0))
        self.entrada_acrescimo_pct.bind("<KeyRelease>", self._ao_digitar_acrescimo_pct)

        # Campo de porcentagem para distribuir nos itens
        frame_pct = ctk.CTkFrame(frame_resumo, fg_color="transparent")
        frame_pct.pack(pady=(10, 0), padx=15, fill="x")
        self.entrada_porcentagem = ctk.CTkEntry(frame_pct, placeholder_text="Margem (%)", width=145, height=38,
            font=self.font_entry, fg_color="#1A2A3A", border_color="#4A90D9", border_width=2)
        self.entrada_porcentagem.pack(side="left")
        ctk.CTkButton(frame_pct, text="Aplicar %", width=85, height=38, font=self.font_btn,
            fg_color="#4A90D9", hover_color="#3670B0", command=self._aplicar_porcentagem_nos_itens).pack(side="right")

        # Seção de Nota Fiscal
        frame_nf_row = ctk.CTkFrame(frame_resumo, fg_color="transparent")
        frame_nf_row.pack(pady=(10, 2), padx=15, fill="x")
        self.chk_emitir_nf_var = ctk.BooleanVar(value=False)
        self.chk_emitir_nf = ctk.CTkCheckBox(frame_nf_row, text="Emitir NF?", variable=self.chk_emitir_nf_var,
                                              font=self.font_btn, text_color="#A8D0E6", command=self._ao_alterar_financeiro)
        self.chk_emitir_nf.pack(side="left", padx=(0, 5))
        self.entrada_aliquota_nf = ctk.CTkEntry(frame_nf_row, placeholder_text="Alíq (%)", width=85, height=36, font=self.font_entry,
                                                fg_color="#1e293b", border_color="#D4A017", border_width=1)
        self.entrada_aliquota_nf.insert(0, "6.0")
        self.entrada_aliquota_nf.pack(side="right")
        self.entrada_aliquota_nf.bind("<KeyRelease>", self._ao_alterar_financeiro)

        self.lbl_imposto_nf = ctk.CTkLabel(frame_resumo, text="", text_color="#F8E9A1", font=self.font_pesquisa)
        self.lbl_imposto_nf.pack(pady=(0, 4))

        self.lbl_total_geral = ctk.CTkLabel(frame_resumo, text="TOTAL:\nR$ 0,00", text_color="#F8E9A1", font=self.font_total)
        self.lbl_total_geral.pack(pady=(10, 15))

        self.btn_salvar = ctk.CTkButton(frame_resumo, text="Gravar Orçamento", font=self.font_btn, fg_color="#28A745", hover_color="#218838", command=self.salvar_orcamento)
        self.btn_salvar.pack(pady=8, padx=15, fill="x")
        
        ctk.CTkButton(frame_resumo, text="📄 Gerar Recibo PDF", font=self.font_btn, fg_color="#E07A5F", hover_color="#C46045", command=self.exportar_pdf).pack(pady=(0, 6), padx=15, fill="x")
        
        ctk.CTkButton(frame_resumo, text="📄 Espelho DANFE (NF-e)", font=self.font_btn, fg_color="#1E3A8A", hover_color="#1D4ED8", command=self.exportar_danfe_pdf_direto).pack(pady=(0, 6), padx=15, fill="x")

        ctk.CTkButton(frame_resumo, text="Esvaziar Lista", font=self.font_btn, fg_color="#DC3545", hover_color="#C82333", command=self.limpar_sessao).pack(pady=5, padx=15, fill="x")

    def _construir_aba_historico(self) -> None:
        """Aba de consulta de orçamentos passados."""
        frame_busc = ctk.CTkFrame(self.aba_hist, fg_color="transparent")
        frame_busc.pack(fill="x", padx=20, pady=(20, 0))
        
        frame_central = ctk.CTkFrame(frame_busc, fg_color="transparent")
        frame_central.pack(anchor="center")
        
        self.entrada_busca_hist = ctk.CTkEntry(frame_central, placeholder_text="🔎 Pesquisar por cliente...", width=450, height=40, font=self.font_entry)
        self.entrada_busca_hist.pack(side="left", padx=0)
        self.entrada_busca_hist.bind("<KeyRelease>", self._agendar_busca_historico)
        
        # Filtro de Situação no topo do histórico
        self.filtro_status = ctk.CTkComboBox(frame_central, values=["Todos", "Aguardando", "Aprovado", "Concluído", "Desistiu"], width=200, height=40, font=self.font_entry, command=lambda v: self.atualizar_historico())
        self.filtro_status.set("Todos")
        self.filtro_status.pack(side="left", padx=(15, 0))
        
        ctk.CTkButton(frame_central, text="🔄 Atualizar Tudo", width=150, height=40, font=self.font_btn, command=lambda: self.atualizar_historico()).pack(side="left", padx=(15, 0))
        
        self.scroll_hist = ctk.CTkScrollableFrame(self.aba_hist)
        self.scroll_hist.pack(fill="both", expand=True, padx=20, pady=(10, 20))
        self.atualizar_historico()

    def _agendar_busca_historico(self, event: Any) -> None:
        if hasattr(self, '_timer_hist'): self.after_cancel(self._timer_hist)
        self._timer_hist = self.after(500, lambda: self.atualizar_historico(filtro=self.entrada_busca_hist.get()))

    def _construir_aba_clientes(self) -> None:
        """Gestão de CRM local."""
        frame_form_cli = ctk.CTkFrame(self.aba_cli, width=350)
        frame_form_cli.pack(side="left", fill="y", padx=10, pady=10)
        ctk.CTkLabel(frame_form_cli, text="Cadastro de Cliente", font=self.font_titulo).pack(pady=10)
        
        self.form_cli_nome = ctk.CTkEntry(frame_form_cli, placeholder_text="NOME (Obrigatório)", width=400, height=38, font=self.font_entry)
        self.form_cli_nome.pack(pady=3, padx=20)
        self.form_cli_tel = ctk.CTkEntry(frame_form_cli, placeholder_text="TELEFONE", width=400, height=38, font=self.font_entry)
        self.form_cli_tel.pack(pady=3, padx=20)
        self.form_cli_email = ctk.CTkEntry(frame_form_cli, placeholder_text="E-MAIL", width=400, height=38, font=self.font_entry)
        self.form_cli_email.pack(pady=3, padx=20)
        self.form_cli_cpf = ctk.CTkEntry(frame_form_cli, placeholder_text="CPF/CNPJ", width=400, height=38, font=self.font_entry)
        self.form_cli_cpf.pack(pady=3, padx=20)
        self.form_cli_end = ctk.CTkEntry(frame_form_cli, placeholder_text="ENDEREÇO", width=400, height=38, font=self.font_entry)
        self.form_cli_end.pack(pady=3, padx=20)
        self.form_cli_cep = ctk.CTkEntry(frame_form_cli, placeholder_text="CEP", width=400, height=38, font=self.font_entry)
        self.form_cli_cep.pack(pady=3, padx=20)
        self.form_cli_bairro = ctk.CTkEntry(frame_form_cli, placeholder_text="BAIRRO", width=400, height=38, font=self.font_entry)
        self.form_cli_bairro.pack(pady=3, padx=20)
        self.form_cli_cidade = ctk.CTkEntry(frame_form_cli, placeholder_text="CIDADE", width=400, height=38, font=self.font_entry)
        self.form_cli_cidade.pack(pady=3, padx=20)
        self.form_cli_estado = ctk.CTkEntry(frame_form_cli, placeholder_text="ESTADO (Sigla)", width=400, height=38, font=self.font_entry)
        self.form_cli_estado.pack(pady=3, padx=20)
        
        self.btn_salvar_cli = ctk.CTkButton(frame_form_cli, text="Gravar Cliente", height=40, font=self.font_btn, fg_color="#1F6AA5", command=self.salvar_novo_cliente)
        self.btn_salvar_cli.pack(pady=10, padx=15, fill="x")
        self.btn_cancelar_cli = ctk.CTkButton(frame_form_cli, text="Cancelar Edição", height=35, font=self.font_btn, fg_color="#6c757d", command=self._resetar_form_cli)
        self.btn_cancelar_cli.pack(pady=0, padx=15, fill="x")
        self.btn_cancelar_cli.pack_forget()
        
        frame_list_cli = ctk.CTkFrame(self.aba_cli)
        frame_list_cli.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        ctk.CTkLabel(frame_list_cli, text="Clientes Cadastrados", font=self.font_subtitulo).pack(pady=10)
        
        # Campo de Pesquisa Dinâmica de Clientes
        self.entrada_busca_cli = ctk.CTkEntry(frame_list_cli, placeholder_text="🔎 Pesquisar por cliente (nome ou telefone)...", width=400, height=40, font=self.font_entry)
        self.entrada_busca_cli.pack(pady=(0, 10), anchor="center")
        self.entrada_busca_cli.bind("<KeyRelease>", self._agendar_busca_clientes)
        
        self.scroll_cli = ctk.CTkScrollableFrame(frame_list_cli, fg_color="transparent")
        self.scroll_cli.pack(fill="both", expand=True, padx=5, pady=5)
        self._recarregar_tela_clientes()
        
    def _resetar_form_cli(self) -> None:
        self.id_edicao_cliente = None
        entradas = [self.form_cli_nome, self.form_cli_tel, self.form_cli_email, self.form_cli_cpf, 
                    self.form_cli_end, self.form_cli_cep, self.form_cli_bairro, self.form_cli_cidade, self.form_cli_estado]
        for entry in entradas:
            self._limpar_campo(entry)
        self.btn_salvar_cli.configure(text="Gravar Cliente", fg_color="#1F6AA5", hover_color="#144870")
        self.btn_cancelar_cli.pack_forget()
    
    def salvar_novo_cliente(self) -> None:
        dados = {
            "id": self.id_edicao_cliente,
            "nome": self.form_cli_nome.get().strip(),
            "telefone": self.form_cli_tel.get().strip(),
            "email": self.form_cli_email.get().strip(),
            "cpf_cnpj": self.form_cli_cpf.get().strip(),
            "endereco": self.form_cli_end.get().strip(),
            "cep": self.form_cli_cep.get().strip(),
            "bairro": self.form_cli_bairro.get().strip(),
            "cidade": self.form_cli_cidade.get().strip(),
            "estado": self.form_cli_estado.get().strip(),
        }
        if not dados["nome"]: 
            return messagebox.showerror("Validação", "O Nome do Cliente é Obrigatório.")
            
        if self.db.salvar_cliente(dados):
            self._resetar_form_cli()
            filtro_atual = self.entrada_busca_cli.get() if hasattr(self, 'entrada_busca_cli') else None
            self._recarregar_tela_clientes(filtro_atual)
            self._atualizar_combo_clientes()
            messagebox.showinfo("Sucesso", "Ficha do cliente atualizada com sucesso!")
        else:
            messagebox.showerror("Erro", "Falha ao gravar dados no banco de dados. Verifique os logs.")

    def puxar_edicao_cliente(self, cli: Dict[str, Any]) -> None:
        self._resetar_form_cli()
        self.id_edicao_cliente = cli['id']
        self.form_cli_nome.insert(0, cli.get('nome') or '')
        self.form_cli_tel.insert(0, cli.get('telefone') or '')
        self.form_cli_email.insert(0, cli.get('email') or '')
        self.form_cli_cpf.insert(0, cli.get('cpf_cnpj') or '')
        self.form_cli_end.insert(0, cli.get('endereco') or '')
        self.form_cli_cep.insert(0, cli.get('cep') or '')
        self.form_cli_bairro.insert(0, cli.get('bairro') or '')
        self.form_cli_cidade.insert(0, cli.get('cidade') or '')
        self.form_cli_estado.insert(0, cli.get('estado') or '')
        
        self.btn_salvar_cli.configure(text="Salvar Alterações", fg_color="#C46045", hover_color="#A3462D")
        self.btn_cancelar_cli.pack(pady=5, padx=15, fill="x")

    def excluir_cliente_gui(self, id_bd: int) -> None:
        if messagebox.askyesno("Confirmar", "Deseja excluir permanentemente este cliente?"):
            if self.db.excluir_cliente(id_bd):
                if self.id_edicao_cliente == id_bd: self._resetar_form_cli()
                filtro_atual = self.entrada_busca_cli.get() if hasattr(self, 'entrada_busca_cli') else None
                self._recarregar_tela_clientes(filtro_atual)
                self._atualizar_combo_clientes()
            else:
                messagebox.showerror("Erro", "Falha ao excluir cliente.")

    def _agendar_busca_clientes(self, event: Any) -> None:
        """Agenda a filtragem dinâmica de clientes na tela com debounce de 300ms."""
        if hasattr(self, '_timer_cli'):
            self.after_cancel(self._timer_cli)
        self._timer_cli = self.after(300, lambda: self._recarregar_tela_clientes(filtro=self.entrada_busca_cli.get()))

    def _recarregar_tela_clientes(self, filtro: Optional[str] = None) -> None:
        for w in self.scroll_cli.winfo_children(): w.destroy()
        lista_clientes = self.db.obter_clientes()
        
        if filtro:
            filtro = filtro.lower().strip()
            palavras = filtro.split()
            lista_clientes = [
                cli for cli in lista_clientes
                if all(p in cli.get('nome', '').lower() or p in cli.get('telefone', '').lower() for p in palavras)
            ]
            
        for cli in lista_clientes:
            card = ctk.CTkFrame(self.scroll_cli, fg_color="#2b2b2b", corner_radius=5)
            card.pack(fill="x", pady=2, padx=5)
            ctk.CTkLabel(card, text=f"👤 {cli.get('nome','')}", font=self.font_subtitulo, anchor="w").pack(side="left", padx=15, pady=8, fill="x", expand=True)
            if cli.get('telefone'): ctk.CTkLabel(card, text=f"📞 {cli.get('telefone','')}", font=self.font_label).pack(side="left", padx=10)
            
            ctk.CTkButton(card, text="✕", fg_color="#990000", width=40, height=32, font=self.font_btn, command=lambda c=cli: self.excluir_cliente_gui(c['id'])).pack(side="right", padx=(5, 10), pady=8)
            ctk.CTkButton(card, text="✏️", fg_color="#1F6AA5", width=40, height=32, font=self.font_btn, command=lambda c=cli: self.puxar_edicao_cliente(c)).pack(side="right", padx=(5, 5), pady=8)

    def _construir_aba_catalogo(self) -> None:
        """Aba de gestão de preços base."""
        frame_form_cat = ctk.CTkFrame(self.aba_cat, width=350)
        frame_form_cat.pack(side="left", fill="y", padx=10, pady=10)
        ctk.CTkLabel(frame_form_cat, text="Cadastro de Item", font=self.font_titulo).pack(pady=10)
        
        self.form_cat_desc = ctk.CTkEntry(frame_form_cat, placeholder_text="Descrição Oficial", width=320, height=40, font=self.font_entry)
        self.form_cat_desc.pack(pady=5, padx=10)
        self.form_cat_tipo = ctk.CTkComboBox(frame_form_cat, values=["Serviço (Mão de Obra)", "Material (Produto)"], width=320, height=40, font=self.font_entry)
        self.form_cat_tipo.pack(pady=5, padx=10)
        self.form_cat_valor = ctk.CTkEntry(frame_form_cat, placeholder_text="Valor Unitário", width=320, height=40, font=self.font_entry)
        self.form_cat_valor.pack(pady=5, padx=10)
        
        self.btn_salvar_cat = ctk.CTkButton(frame_form_cat, text="Gravar Item", height=40, font=self.font_btn, fg_color="#28A745", command=self.salvar_item_catalogo)
        self.btn_salvar_cat.pack(pady=15, padx=15, fill="x")

        self.btn_duplicar_cat = ctk.CTkButton(frame_form_cat, text="✨ Duplicar como Novo", height=38, font=self.font_btn, fg_color="#5E35B1", hover_color="#4527A0", command=self.duplicar_item_catalogo)
        self.btn_duplicar_cat.pack(pady=(0, 10), padx=15, fill="x")
        self.btn_duplicar_cat.pack_forget()
        
        self.btn_cancelar_cat = ctk.CTkButton(frame_form_cat, text="Cancelar Edição", height=35, font=self.font_btn, fg_color="#6c757d", command=self._resetar_form_cat)
        self.btn_cancelar_cat.pack(pady=0, padx=15, fill="x")
        self.btn_cancelar_cat.pack_forget()
        
        frame_list_cat = ctk.CTkFrame(self.aba_cat)
        frame_list_cat.pack(side="right", fill="both", expand=True, padx=10, pady=10)
        ctk.CTkLabel(frame_list_cat, text="Catálogo de Preços", font=self.font_subtitulo).pack(pady=10)
        
        self.entrada_busca_cat = ctk.CTkEntry(frame_list_cat, placeholder_text="🔎 Pesquisar item...", width=400, height=40, font=self.font_entry)
        self.entrada_busca_cat.pack(pady=(0, 10), anchor="center")
        self.entrada_busca_cat.bind("<KeyRelease>", self._agendar_busca_catalogo)
        
        self.scroll_cat = ctk.CTkScrollableFrame(frame_list_cat, fg_color="transparent")
        self.scroll_cat.pack(fill="both", expand=True, padx=5, pady=5)
        self._recarregar_tela_catalogo()

    def _agendar_busca_catalogo(self, event: Any) -> None:
        if hasattr(self, '_timer_cat'): self.after_cancel(self._timer_cat)
        self._timer_cat = self.after(500, lambda: self._recarregar_tela_catalogo(filtro=self.entrada_busca_cat.get()))

    def _resetar_form_cat(self) -> None:
        self.id_edicao_catalogo = None
        self._limpar_campo(self.form_cat_desc)
        self._limpar_campo(self.form_cat_valor)
        self.btn_salvar_cat.configure(text="Gravar Item", fg_color="#28A745", hover_color="#218838")
        self.btn_duplicar_cat.pack_forget()
        self.btn_cancelar_cat.pack_forget()

    def salvar_item_catalogo(self) -> None:
        desc = self.form_cat_desc.get().strip()
        tipo = self.form_cat_tipo.get()
        valor_str = self.form_cat_valor.get().replace(",", ".")
        if not desc or not valor_str: 
            return messagebox.showwarning("Incompleto", "Preencha descrição e valor unitário.")
        try: 
            val = float(valor_str)
        except ValueError: 
            return messagebox.showerror("Erro", "Valor unitário deve ser numérico.")
        
        if self.db.salvar_item_catalogo(desc, tipo, val, self.id_edicao_catalogo):
            messagebox.showinfo("Sucesso", "Item gravado no catálogo!")
            self._resetar_form_cat()
            self._recarregar_tela_catalogo()
        else:
            messagebox.showerror("Erro", "Falha ao gravar item no banco.")

    def excluir_catalogo(self, id_db: int) -> None:
        if messagebox.askyesno("Confirmar", "Deseja remover este item do catálogo?"):
            if self.db.excluir_item_catalogo(id_db):
                if self.id_edicao_catalogo == id_db: self._resetar_form_cat()
                self._recarregar_tela_catalogo()

    def duplicar_item_catalogo(self) -> None:
        """Reseta o ID de edição para salvar o conteúdo atual como um novo registro."""
        self.id_edicao_catalogo = None
        self.salvar_item_catalogo()

    def puxar_edicao_catalogo(self, reg: Dict[str, Any]) -> None:
        self.id_edicao_catalogo = reg['id']
        self._definir_campo(self.form_cat_desc, reg.get('descricao') or '')
        self.form_cat_desc.icursor('end') # Posiciona cursor no final
        self.form_cat_desc.focus_set()    # Dá foco ao campo
        self.form_cat_tipo.set(reg.get('tipo') or '')
        self._definir_campo(self.form_cat_valor, str(reg.get('valor_unitario') or '0.00'))
        self.btn_salvar_cat.configure(text="Salvar Alteração", fg_color="#C46045", hover_color="#A3462D")
        self.btn_duplicar_cat.pack(pady=(0, 10), padx=15, fill="x")
        self.btn_cancelar_cat.pack(pady=5, padx=15, fill="x")

    def _recarregar_tela_catalogo(self, filtro: Optional[str] = None) -> None:
        for w in self.scroll_cat.winfo_children(): w.destroy()
        
        # Se não passou filtro explícito, pega o que estiver digitado na busca
        if filtro is None and hasattr(self, 'entrada_busca_cat'):
            filtro = self.entrada_busca_cat.get()

        catalogo = self.db.obter_catalogo_completo()
        if filtro:
            palavras = filtro.lower().strip().split()
            if palavras:
                catalogo = [reg for reg in catalogo if all(p in reg['descricao'].lower() for p in palavras)]
            
        for reg in catalogo:
            card = ctk.CTkFrame(self.scroll_cat, fg_color="#1a202c" if "SERVI" in reg['tipo'].upper() else "#2d3748", corner_radius=5)
            card.pack(fill="x", pady=2, padx=5)
            
            ctk.CTkLabel(card, text=f"🔧 {reg['descricao']}\n{reg['tipo']}", justify="left", anchor="w", font=self.font_label).pack(side="left", fill="x", expand=True, padx=15, pady=8)
            
            ctk.CTkButton(card, text="✕", fg_color="#990000", width=40, height=32, font=self.font_btn, command=lambda r=reg: self.excluir_catalogo(r['id'])).pack(side="right", padx=(5, 10), pady=6)
            ctk.CTkButton(card, text="✏️", fg_color="#1F6AA5", width=40, height=32, font=self.font_btn, command=lambda r=reg: self.puxar_edicao_catalogo(r)).pack(side="right", padx=(5, 5), pady=6)
            ctk.CTkLabel(card, text=f"R$ {_brl(reg['valor_unitario'])}", font=self.font_subtitulo, text_color="#A8D0E6").pack(side="right", padx=15)

    def _construir_aba_empresa(self) -> None:
        """Configurações da Folha Timbrada e Nota Fiscal."""
        frame_form_emp = ctk.CTkFrame(self.aba_emp, width=500)
        frame_form_emp.pack(fill="y", expand=True, padx=20, pady=20)
        ctk.CTkLabel(frame_form_emp, text="Configurações da Empresa (PDF & NF)", font=self.font_titulo, text_color="#A8D0E6").pack(pady=15)
        
        self.form_emp_nome = ctk.CTkEntry(frame_form_emp, placeholder_text="Nome da Empresa / Eletricista", width=450, height=40, font=self.font_entry)
        self.form_emp_nome.pack(pady=4, padx=20)
        self.form_emp_cnpj = ctk.CTkEntry(frame_form_emp, placeholder_text="CNPJ ou CPF", width=450, height=40, font=self.font_entry)
        self.form_emp_cnpj.pack(pady=4, padx=20)
        self.form_emp_e1 = ctk.CTkEntry(frame_form_emp, placeholder_text="Endereço Linha 1", width=450, height=40, font=self.font_entry)
        self.form_emp_e1.pack(pady=4, padx=20)
        self.form_emp_e2 = ctk.CTkEntry(frame_form_emp, placeholder_text="Endereço Linha 2", width=450, height=40, font=self.font_entry)
        self.form_emp_e2.pack(pady=4, padx=20)
        self.form_emp_tel = ctk.CTkEntry(frame_form_emp, placeholder_text="Telefone", width=450, height=40, font=self.font_entry)
        self.form_emp_tel.pack(pady=4, padx=20)
        self.form_emp_email = ctk.CTkEntry(frame_form_emp, placeholder_text="E-mail", width=450, height=40, font=self.font_entry)
        self.form_emp_email.pack(pady=4, padx=20)
        self.form_emp_im = ctk.CTkEntry(frame_form_emp, placeholder_text="Inscrição Municipal (IM)", width=450, height=40, font=self.font_entry)
        self.form_emp_im.pack(pady=4, padx=20)
        self.form_emp_ie = ctk.CTkEntry(frame_form_emp, placeholder_text="Inscrição Estadual (IE)", width=450, height=40, font=self.font_entry)
        self.form_emp_ie.pack(pady=4, padx=20)
        self.form_emp_aliq = ctk.CTkEntry(frame_form_emp, placeholder_text="Alíquota Padrão NF (%) - ex: 6.0", width=450, height=40, font=self.font_entry)
        self.form_emp_aliq.pack(pady=4, padx=20)
        
        ctk.CTkButton(frame_form_emp, text="Salvar Configurações", height=50, font=self.font_btn, fg_color="#E07A5F", hover_color="#C46045", command=self.salvar_aba_empresa).pack(pady=20, padx=20, fill="x")
        self._recarregar_dados_empresa()

    def _recarregar_dados_empresa(self) -> None:
        dados = self.db.obter_dados_empresa()
        if dados:
            self._definir_campo(self.form_emp_nome, dados.get('nome') or '')
            self._definir_campo(self.form_emp_cnpj, dados.get('cnpj') or '')
            self._definir_campo(self.form_emp_e1, dados.get('end_linha1') or '')
            self._definir_campo(self.form_emp_e2, dados.get('end_linha2') or '')
            self._definir_campo(self.form_emp_tel, dados.get('telefone') or '')
            self._definir_campo(self.form_emp_email, dados.get('email') or '')
            self._definir_campo(self.form_emp_im, dados.get('inscricao_municipal') or '')
            self._definir_campo(self.form_emp_ie, dados.get('inscricao_estadual') or '')
            self._definir_campo(self.form_emp_aliq, str(dados.get('aliquota_padrao_nf') or '6.0'))

    def salvar_aba_empresa(self) -> None:
        try: aliq = float(self.form_emp_aliq.get().replace(",", ".").strip() or "6.0")
        except: aliq = 6.0
        dados = {
            "nome": self.form_emp_nome.get().strip(),
            "cnpj": self.form_emp_cnpj.get().strip(),
            "end_linha1": self.form_emp_e1.get().strip(),
            "end_linha2": self.form_emp_e2.get().strip(),
            "telefone": self.form_emp_tel.get().strip(),
            "email": self.form_emp_email.get().strip(),
            "inscricao_municipal": self.form_emp_im.get().strip(),
            "inscricao_estadual": self.form_emp_ie.get().strip(),
            "aliquota_padrao_nf": aliq
        }
        if self.db.salvar_dados_empresa(dados): 
            messagebox.showinfo("Sucesso", "Dados da empresa e configurações fiscais salvos!")
        else: 
            messagebox.showerror("Erro", "Falha ao salvar dados da empresa.")

    def _atualizar_combo_clientes(self) -> None:
        self._todos_clientes_nomes = [c['nome'] for c in self.db.obter_clientes()]
        nomes = self._todos_clientes_nomes.copy()
        if not nomes: nomes = ["Orçamento Avulso"]
        self.entrada_cliente.configure(values=nomes)

    def _ao_digitar_cliente(self, event: Any = None) -> None:
        """Agenda a filtragem dinâmica de clientes com debounce para evitar travamentos de foco."""
        if event and event.keysym in ("Up", "Down", "Left", "Right", "Return", "Tab", "Escape", "Caps_Lock", "Shift_L", "Shift_R", "Control_L", "Control_R", "Alt_L", "Alt_R"):
            return

        if hasattr(self, '_timer_cliente'):
            self.after_cancel(self._timer_cliente)
        self._timer_cliente = self.after(300, self._filtrar_clientes_db)

    def _filtrar_clientes_db(self) -> None:
        """Executa a filtragem de clientes no banco e atualiza o dropdown de forma não-bloqueante."""
        if not hasattr(self, '_todos_clientes_nomes'):
            self._todos_clientes_nomes = [c['nome'] for c in self.db.obter_clientes()]
            
        termo = self.entrada_cliente.get().strip().lower()
        if not termo or termo == "orçamento avulso":
            nomes = self._todos_clientes_nomes.copy()
            if not nomes: nomes = ["Orçamento Avulso"]
            self.entrada_cliente.configure(values=nomes)
            # Fecha o menu dropdown atual se ele estiver na tela
            if hasattr(self.entrada_cliente, '_dropdown_menu') and self.entrada_cliente._dropdown_menu is not None:
                try:
                    self.entrada_cliente._dropdown_menu.unpost()
                except Exception:
                    pass
            return

        filtrados = [n for n in self._todos_clientes_nomes if termo in n.lower()]
        if not filtrados:
            filtrados = ["Orçamento Avulso"]
            
        self.entrada_cliente.configure(values=filtrados)
        
        # Oculta o dropdown temporariamente para re-renderização
        if hasattr(self.entrada_cliente, '_dropdown_menu') and self.entrada_cliente._dropdown_menu is not None:
            try:
                self.entrada_cliente._dropdown_menu.unpost()
            except Exception:
                pass
        
        # Abre o dropdown de forma assíncrona e recupera o foco no campo de texto principal
        if hasattr(self.entrada_cliente, '_open_dropdown_menu'):
            try:
                self.entrada_cliente._open_dropdown_menu()
                # Devolve o foco de digitação após 50ms para garantir que o Toplevel do windows foi criado e focado pelo SO
                self.after(50, self._devolver_foco_cliente)
            except Exception:
                pass

    def _devolver_foco_cliente(self) -> None:
        """Devolve o foco de digitação de forma robusta e reposiciona o cursor no fim do texto."""
        try:
            self.entrada_cliente._entry.focus_set()
            self.entrada_cliente._entry.icursor('end')
        except Exception:
            pass

    # == LÓGICA DE ORÇAMENTO == 
    def _ao_digitar_pesquisa(self, event: Any) -> None:
        if hasattr(self, '_timer_pesq'): self.after_cancel(self._timer_pesq)
        self._timer_pesq = self.after(400, self._executar_pesquisa_db)

    def _executar_pesquisa_db(self) -> None:
        termo = self.entrada_pesquisa.get().strip()
        for w in self.scroll_pesquisa.winfo_children():
            try: w.destroy()
            except: pass
        
        if len(termo) < 2: return
        resultados = self.db.pesquisar_catalogo(termo)
        for reg in resultados:
            lbl = ctk.CTkLabel(self.scroll_pesquisa, text=f"  {reg['descricao']} - R$ {_brl(reg['valor_unitario'])}",
                anchor="w", justify="left", fg_color="#3a3a3a", text_color="#DDDDDD", 
                font=self.font_pesquisa, height=28, corner_radius=2)
            lbl.pack(fill="x", pady=1, padx=5)
            
            # Handler unificado de clique para autocompletar
            handler_clique = lambda e, r=reg: self.autocompletar_formulario(r)
            lbl.bind("<Button-1>", handler_clique)
            if hasattr(lbl, "_label"):
                lbl._label.bind("<Button-1>", handler_clique)
                
            # Handlers de hover unificados para efeito visual consistente
            on_enter = lambda e, w=lbl: w.configure(fg_color="#4a4a4a")
            on_leave = lambda e, w=lbl: w.configure(fg_color="#3a3a3a")
            
            lbl.bind("<Enter>", on_enter)
            lbl.bind("<Leave>", on_leave)
            if hasattr(lbl, "_label"):
                lbl._label.bind("<Enter>", on_enter)
                lbl._label.bind("<Leave>", on_leave)
            
    def autocompletar_formulario(self, registro: Dict[str, Any]) -> None:
        self._definir_campo(self.entrada_desc, registro["descricao"])
        self.entrada_tipo.set(registro["tipo"])
        self._definir_campo(self.entrada_valor, str(registro["valor_unitario"]))
        self.entrada_qtd.focus_set()

    def adicionar_ambiente(self) -> None:
        desc = self.entrada_desc.get().strip().upper()
        if not desc: return messagebox.showwarning("Incompleto", "Digite o Nome do Ambiente!")
        
        if self.idx_edicao_item is not None and 0 <= self.idx_edicao_item < len(self.orcamento_atual.itens):
            self.orcamento_atual.itens[self.idx_edicao_item]['descricao'] = desc
            self.idx_edicao_item = None
            self.lbl_adicao_ref.configure(text="Detalhes do Item")
        else:
            self.orcamento_atual.adicionar_item(desc, "Ambiente", 0, 0)
            
        self.atualizar_visualizacao_carrinho()
        self._limpar_campo(self.entrada_desc)

    def _obter_posicao_insercao_ambiente(self) -> int:
        """Localiza a posição correta para inserir um novo item.
        Se houver um ambiente selecionado ativo, insere após o último item dele.
        Caso contrário, insere após o último item do último ambiente da lista."""
        itens = self.orcamento_atual.itens
        if not itens:
            return 0

        # Se houver um ambiente ativo selecionado, tenta inserir nele
        if self.ambiente_ativo_nome:
            idx_ambiente = None
            for i, it in enumerate(itens):
                if it['tipo'] == 'Ambiente' and it['descricao'] == self.ambiente_ativo_nome:
                    idx_ambiente = i
                    break
            
            if idx_ambiente is not None:
                for i in range(idx_ambiente + 1, len(itens)):
                    if itens[i]['tipo'] == 'Ambiente':
                        return i
                return len(itens)

        # Encontra o índice do último Ambiente na lista (comportamento padrão)
        ultimo_ambiente_idx: Optional[int] = None
        for i in range(len(itens) - 1, -1, -1):
            if itens[i]['tipo'] == 'Ambiente':
                ultimo_ambiente_idx = i
                break

        if ultimo_ambiente_idx is None:
            return len(itens)

        # Encontra o final do grupo desse ambiente (até o próximo Ambiente ou fim da lista)
        for i in range(ultimo_ambiente_idx + 1, len(itens)):
            if itens[i]['tipo'] == 'Ambiente':
                return i

        return len(itens)

    def adicionar_item_carrinho(self) -> None:
        desc = self.entrada_desc.get().strip()
        tipo_combo = self.entrada_tipo.get().strip()
        qtd_txt = self.entrada_qtd.get().replace(",", ".")
        val_txt = self.entrada_valor.get().replace(",", ".")

        if not desc or not qtd_txt or not val_txt: 
            return messagebox.showwarning("Incompleto", "Preencha descrição, quantidade e valor.")
        try:
            qtd = float(qtd_txt); val = float(val_txt)
        except ValueError: 
            return messagebox.showerror("Erro", "Quantidade e valor devem ser números.")
        
        # Edição in-place do item na mesma posição ou inserção no ambiente ativo/final
        if self.idx_edicao_item is not None and 0 <= self.idx_edicao_item < len(self.orcamento_atual.itens):
            self.orcamento_atual.itens[self.idx_edicao_item] = {
                "descricao": desc,
                "tipo": tipo_combo,
                "quantidade": qtd,
                "valor_unitario": val,
                "valor_total": round(qtd * val, 2)
            }
            self.orcamento_atual._recalcular_totais()
            self.idx_edicao_item = None
            self.lbl_adicao_ref.configure(text="Detalhes do Item")
        else:
            posicao = self._obter_posicao_insercao_ambiente()
            self.orcamento_atual.inserir_item(posicao, desc, tipo_combo, qtd, val)

        self.atualizar_visualizacao_carrinho()
        self._limpar_campo(self.entrada_desc); self._limpar_campo(self.entrada_qtd); 
        self._limpar_campo(self.entrada_valor); self._limpar_campo(self.entrada_pesquisa)
        for w in self.scroll_pesquisa.winfo_children(): w.destroy()
        self.entrada_pesquisa.focus_set()

    def reidratar_orcamento_antigo(self, id_bd: int, nome_cliente: str, desc: float = 0.0, acres: float = 0.0, emitir_nf: bool = False, aliquota_nf: float = 6.0) -> None:
        self.orcamento_atual.carregar_lista_externa(self.db.obter_itens_do_orcamento(id_bd))
        
        self._limpar_campo(self.entrada_desconto)
        if desc > 0: self.entrada_desconto.insert(0, str(desc))
        self._limpar_campo(self.entrada_acrescimo)
        if acres > 0: self.entrada_acrescimo.insert(0, str(acres))
        
        self.chk_emitir_nf_var.set(emitir_nf)
        self._limpar_campo(self.entrada_aliquota_nf)
        self.entrada_aliquota_nf.insert(0, str(aliquota_nf))

        self.atualizar_visualizacao_carrinho()
        self.id_edicao_atual = id_bd
        self.entrada_cliente.set(str(nome_cliente))
        self.btn_salvar.configure(text="Atualizar Orçamento", fg_color="#C46045", hover_color="#A3462D")
        self.abas.set("🌟 Elaborar Orçamento")

    def remover_idx_carrinho(self, index: int) -> None:
        if self.idx_edicao_item == index:
            self.idx_edicao_item = None
            self.lbl_adicao_ref.configure(text="Detalhes do Item")
        elif self.idx_edicao_item is not None and self.idx_edicao_item > index:
            self.idx_edicao_item -= 1

        self.orcamento_atual.remover_item(index)
        self.atualizar_visualizacao_carrinho()

    def definir_ambiente_ativo(self, nome: str) -> None:
        """Define ou limpa o ambiente ativo selecionado para novas inserções."""
        if self.ambiente_ativo_nome == nome:
            self.ambiente_ativo_nome = None
        else:
            self.ambiente_ativo_nome = nome
        self.atualizar_visualizacao_carrinho()

    def mover_item(self, index: int, direcao: int) -> None:
        """Troca a posição do item ou ambiente com a linha adjacente na direção fornecida (-1 para subir, 1 para descer)."""
        itens = self.orcamento_atual.itens
        if not (0 <= index < len(itens)):
            return

        novo_index = index + direcao
        if 0 <= novo_index < len(itens):
            item_atual = itens[index]
            # Se for um item comum tentando subir para a posição 0 enquanto o primeiro item é um Ambiente, bloqueia
            if item_atual['tipo'] != 'Ambiente' and novo_index == 0 and itens[0]['tipo'] == 'Ambiente':
                return
            
            itens[index], itens[novo_index] = itens[novo_index], itens[index]
            if self.idx_edicao_item == index:
                self.idx_edicao_item = novo_index
            elif self.idx_edicao_item == novo_index:
                self.idx_edicao_item = index

        self.orcamento_atual._recalcular_totais()
        self.atualizar_visualizacao_carrinho()

    def puxar_item_para_edicao(self, index: int) -> None:
        if not (0 <= index < len(self.orcamento_atual.itens)): return
        item = self.orcamento_atual.itens[index]
        self._definir_campo(self.entrada_desc, item['descricao'])
        self.idx_edicao_item = index

        if item['tipo'] == "Ambiente":
            self.lbl_adicao_ref.configure(text=f"✏️ Editando Ambiente #{index + 1} (posição mantida)")
            self.entrada_desc.focus_set()
            return

        self.entrada_tipo.set(item['tipo'])
        qtd = item['quantidade']
        self._definir_campo(self.entrada_qtd, str(int(qtd) if qtd.is_integer() else qtd))
        self._definir_campo(self.entrada_valor, str(item['valor_unitario']))
        self.lbl_adicao_ref.configure(text=f"✏️ Editando Item #{index + 1} (posição mantida)")
        self.entrada_qtd.focus_set()

    @staticmethod
    def _limpar_campo(campo: ctk.CTkEntry) -> None:
        """Limpa um CTkEntry sem apagar o texto de dica (placeholder).

        O CTkEntry.get() devolve "" enquanto a dica está visível; só apagamos quando há texto digitado.
        Chamar delete() com a dica visível apagava a própria dica (ex.: "Desconto (%)" sumia).
        """
        if campo.get():
            campo.delete(0, 'end')
            # Sem foco no campo, a dica só voltaria ao sair dele; reativa já.
            if campo.focus_get() is not campo._entry:
                campo._activate_placeholder()

    def _definir_campo(self, campo: ctk.CTkEntry, texto: Any) -> None:
        """Substitui o conteúdo de um CTkEntry preservando a dica (placeholder) quando o texto é vazio."""
        self._limpar_campo(campo)
        texto = "" if texto is None else str(texto)
        if texto:
            campo.insert(0, texto)

    def _ajustar_quebra_descricao(self, label: ctk.CTkLabel) -> None:
        """Define o wraplength da descrição conforme a largura disponível (convertida da escala do Windows).

        Usa a largura do CTkLabel externo (definida pelo pack, independente do texto) e guarda o último
        valor aplicado, evitando um ciclo infinito de reajustes entre largura e quebra de linha.
        """
        escala = ctk.ScalingTracker.get_widget_scaling(label)
        nova = max(80, int((label.winfo_width() - 10) / escala))
        if getattr(label, "_quebra_atual", None) != nova:
            label._quebra_atual = nova
            label.configure(wraplength=nova)

    def atualizar_visualizacao_carrinho(self) -> None:
        for w in self.scroll_carrinho.winfo_children(): w.destroy()
        for idx, item in enumerate(self.orcamento_atual.itens):
            # Se for ambiente ativo de inserção, destaca com azul escuro vibrante, senão azul sóbrio (ou cinza para itens)
            esta_ativo = item['tipo'] == "Ambiente" and item['descricao'] == self.ambiente_ativo_nome
            cor_fundo = "#1E3A8A" if esta_ativo else ("#1a365d" if item['tipo'] == "Ambiente" else "#333333")
            card = ctk.CTkFrame(self.scroll_carrinho, fg_color=cor_fundo, corner_radius=5)
            card.pack(fill="x", pady=2, padx=5)
            
            if item['tipo'] == "Ambiente":
                marcador = "📌 " if esta_ativo else "📂 "
                lbl_txt = f"{marcador}[ {item['descricao']} ]"
            else:
                lbl_txt = f"{item['quantidade']}x | {item['descricao']}\n{item['tipo']}"

            # Botões de controle à direita (ordem: Excluir, Editar, Descer, Subir, Ações Específicas)
            ctk.CTkButton(card, text="✕", fg_color="#990000", hover_color="#FF3333", width=35, height=30, font=self.font_btn, command=lambda i=idx: self.remover_idx_carrinho(i)).pack(side="right", padx=(5, 10), pady=10)
            ctk.CTkButton(card, text="✏️", fg_color="#1F6AA5", hover_color="#144870", width=35, height=30, font=self.font_btn, command=lambda i=idx: self.puxar_item_para_edicao(i)).pack(side="right", padx=(5, 5), pady=10)
            
            # Botões de Reordenação
            if idx < len(self.orcamento_atual.itens) - 1:
                ctk.CTkButton(card, text="▼", fg_color="#4A5568", hover_color="#718096", width=30, height=30, font=self.font_btn, command=lambda i=idx: self.mover_item(i, 1)).pack(side="right", padx=(2, 2), pady=10)
            if idx > 0:
                ctk.CTkButton(card, text="▲", fg_color="#4A5568", hover_color="#718096", width=30, height=30, font=self.font_btn, command=lambda i=idx: self.mover_item(i, -1)).pack(side="right", padx=(2, 2), pady=10)
            
            # Botão de seleção de ambiente ativo
            if item['tipo'] == "Ambiente":
                btn_texto = "🎯 Ativo" if esta_ativo else "🎯 Inserir Aqui"
                btn_cor = "#28A745" if esta_ativo else "#1F6AA5"
                btn_hover = "#218838" if esta_ativo else "#144870"
                ctk.CTkButton(card, text=btn_texto, fg_color=btn_cor, hover_color=btn_hover, width=95, height=30, font=self.font_btn, command=lambda nome=item['descricao']: self.definir_ambiente_ativo(nome)).pack(side="right", padx=10, pady=10)
            
            if item['tipo'] != "Ambiente":
                ctk.CTkLabel(card, text=f"R$ {_brl(item['valor_total'])}", font=ctk.CTkFont(size=16, weight="bold"), text_color="#A8D0E6").pack(side="right", padx=15)

            # A descrição é empacotada POR ÚLTIMO: o Tkinter reserva primeiro o espaço dos botões e do valor,
            # e a descrição ocupa apenas o que sobrar. Assim o valor (R$) nunca é cortado em linhas longas.
            lbl_desc = ctk.CTkLabel(card, text=lbl_txt, justify="left", anchor="w", font=ctk.CTkFont(size=16, weight="bold") if item['tipo'] == "Ambiente" else self.font_label)
            lbl_desc.pack(side="left", fill="x", expand=True, padx=15, pady=8)
            # Nomes longos quebram em mais linhas em vez de serem cortados no meio da palavra:
            # o limite de quebra acompanha a largura real que sobrou para a descrição.
            lbl_desc.bind("<Configure>", lambda e, l=lbl_desc: self._ajustar_quebra_descricao(l))

        self._recalcular_campos_porcentagem()
        self._ao_alterar_financeiro()

    def get_valores_ajuste(self) -> tuple:
        try: d = float(self.entrada_desconto.get().replace(",", ".") or "0")
        except: d = 0.0
        try: a = float(self.entrada_acrescimo.get().replace(",", ".") or "0")
        except: a = 0.0
        return d, a

    def _ao_alterar_financeiro(self, event: Any = None) -> None:
        d, a = self.get_valores_ajuste()
        r = self.orcamento_atual.obter_resumo(desconto=d, acrescimo=a)
        self.lbl_mao_obra.configure(text=f"Mão de Obra:\nR$ {_brl(r['total_mao_de_obra'])}")
        self.lbl_material.configure(text=f"Material:\nR$ {_brl(r['total_materiais'])}")
        self.lbl_total_geral.configure(text=f"TOTAL:\nR$ {_brl(r['total_geral'])}")

        if hasattr(self, 'chk_emitir_nf_var') and self.chk_emitir_nf_var.get():
            subtotal = r['subtotal']
            try: aliq = float(self.entrada_aliquota_nf.get().replace(",", ".").strip() or "6.0")
            except: aliq = 6.0
            imposto = (subtotal * aliq) / 100.0
            self.lbl_imposto_nf.configure(text=f"Imposto NF ({aliq:.1f}%): R$ {_brl(imposto)}")
        elif hasattr(self, 'lbl_imposto_nf'):
            self.lbl_imposto_nf.configure(text="")

    def _ao_digitar_desconto_reais(self, event: Any = None) -> None:
        """Calcula o percentual (%) correspondente quando o usuário digita o desconto em R$."""
        if getattr(self, '_bloqueio_sync_financeiro', False):
            return
        self._bloqueio_sync_financeiro = True
        try:
            txt = self.entrada_desconto.get().replace(",", ".").strip()
            subtotal = self.orcamento_atual.total_servicos + self.orcamento_atual.total_produtos
            if txt:
                try:
                    val = float(txt)
                    if subtotal > 0 and val > 0:
                        pct = (val / subtotal) * 100
                        pct_str = f"{pct:.2f}".rstrip('0').rstrip('.') if pct != int(pct) else f"{int(pct)}"
                        self._limpar_campo(self.entrada_desconto_pct)
                        self.entrada_desconto_pct.insert(0, pct_str)
                    elif val == 0:
                        self._limpar_campo(self.entrada_desconto_pct)
                except ValueError:
                    pass
            else:
                self._limpar_campo(self.entrada_desconto_pct)
        finally:
            self._bloqueio_sync_financeiro = False
        self._ao_alterar_financeiro()

    def _ao_digitar_desconto_pct(self, event: Any = None) -> None:
        """Calcula o valor em R$ correspondente quando o usuário digita o desconto em %."""
        if getattr(self, '_bloqueio_sync_financeiro', False):
            return
        self._bloqueio_sync_financeiro = True
        try:
            txt = self.entrada_desconto_pct.get().replace(",", ".").strip()
            subtotal = self.orcamento_atual.total_servicos + self.orcamento_atual.total_produtos
            if txt:
                try:
                    pct = float(txt)
                    if subtotal > 0 and pct > 0:
                        val = (subtotal * pct) / 100
                        val_str = f"{val:.2f}".rstrip('0').rstrip('.') if val != int(val) else f"{int(val)}"
                        self._limpar_campo(self.entrada_desconto)
                        self.entrada_desconto.insert(0, val_str)
                    elif pct == 0:
                        self._limpar_campo(self.entrada_desconto)
                except ValueError:
                    pass
            else:
                self._limpar_campo(self.entrada_desconto)
        finally:
            self._bloqueio_sync_financeiro = False
        self._ao_alterar_financeiro()

    def _ao_digitar_acrescimo_reais(self, event: Any = None) -> None:
        """Calcula o percentual (%) correspondente quando o usuário digita o acréscimo em R$."""
        if getattr(self, '_bloqueio_sync_financeiro', False):
            return
        self._bloqueio_sync_financeiro = True
        try:
            txt = self.entrada_acrescimo.get().replace(",", ".").strip()
            subtotal = self.orcamento_atual.total_servicos + self.orcamento_atual.total_produtos
            if txt:
                try:
                    val = float(txt)
                    if subtotal > 0 and val > 0:
                        pct = (val / subtotal) * 100
                        pct_str = f"{pct:.2f}".rstrip('0').rstrip('.') if pct != int(pct) else f"{int(pct)}"
                        self._limpar_campo(self.entrada_acrescimo_pct)
                        self.entrada_acrescimo_pct.insert(0, pct_str)
                    elif val == 0:
                        self._limpar_campo(self.entrada_acrescimo_pct)
                except ValueError:
                    pass
            else:
                self._limpar_campo(self.entrada_acrescimo_pct)
        finally:
            self._bloqueio_sync_financeiro = False
        self._ao_alterar_financeiro()

    def _ao_digitar_acrescimo_pct(self, event: Any = None) -> None:
        """Calcula o valor em R$ correspondente quando o usuário digita o acréscimo em %."""
        if getattr(self, '_bloqueio_sync_financeiro', False):
            return
        self._bloqueio_sync_financeiro = True
        try:
            txt = self.entrada_acrescimo_pct.get().replace(",", ".").strip()
            subtotal = self.orcamento_atual.total_servicos + self.orcamento_atual.total_produtos
            if txt:
                try:
                    pct = float(txt)
                    if subtotal > 0 and pct > 0:
                        val = (subtotal * pct) / 100
                        val_str = f"{val:.2f}".rstrip('0').rstrip('.') if val != int(val) else f"{int(val)}"
                        self._limpar_campo(self.entrada_acrescimo)
                        self.entrada_acrescimo.insert(0, val_str)
                    elif pct == 0:
                        self._limpar_campo(self.entrada_acrescimo)
                except ValueError:
                    pass
            else:
                self._limpar_campo(self.entrada_acrescimo)
        finally:
            self._bloqueio_sync_financeiro = False
        self._ao_alterar_financeiro()

    def _recalcular_campos_porcentagem(self) -> None:
        """Atualiza os campos de porcentagem quando o carrinho/subtotal é alterado externamente."""
        if getattr(self, '_bloqueio_sync_financeiro', False):
            return
        self._bloqueio_sync_financeiro = True
        try:
            subtotal = self.orcamento_atual.total_servicos + self.orcamento_atual.total_produtos
            # Desconto
            txt_d = self.entrada_desconto.get().replace(",", ".").strip()
            if txt_d:
                try:
                    d_val = float(txt_d)
                    if subtotal > 0 and d_val > 0:
                        pct_d = (d_val / subtotal) * 100
                        pct_d_str = f"{pct_d:.2f}".rstrip('0').rstrip('.') if pct_d != int(pct_d) else f"{int(pct_d)}"
                        self._limpar_campo(self.entrada_desconto_pct)
                        self.entrada_desconto_pct.insert(0, pct_d_str)
                    elif d_val == 0:
                        self._limpar_campo(self.entrada_desconto_pct)
                except ValueError:
                    pass
            else:
                self._limpar_campo(self.entrada_desconto_pct)

            # Acréscimo
            txt_a = self.entrada_acrescimo.get().replace(",", ".").strip()
            if txt_a:
                try:
                    a_val = float(txt_a)
                    if subtotal > 0 and a_val > 0:
                        pct_a = (a_val / subtotal) * 100
                        pct_a_str = f"{pct_a:.2f}".rstrip('0').rstrip('.') if pct_a != int(pct_a) else f"{int(pct_a)}"
                        self._limpar_campo(self.entrada_acrescimo_pct)
                        self.entrada_acrescimo_pct.insert(0, pct_a_str)
                    elif a_val == 0:
                        self._limpar_campo(self.entrada_acrescimo_pct)
                except ValueError:
                    pass
            else:
                self._limpar_campo(self.entrada_acrescimo_pct)
        finally:
            self._bloqueio_sync_financeiro = False

    def _aplicar_porcentagem_nos_itens(self) -> None:
        """Aplica permanentemente a porcentagem digitada sobre o valor_unitario de cada item do orçamento."""
        txt = self.entrada_porcentagem.get().replace(",", ".").strip()
        if not txt:
            return messagebox.showwarning("Incompleto", "Digite o valor da porcentagem (%).")
        try:
            pct = float(txt)
        except ValueError:
            return messagebox.showerror("Erro", "Valor de porcentagem inválido.")
        if pct == 0:
            return messagebox.showwarning("Inválido", "A porcentagem não pode ser zero.")

        itens = self.orcamento_atual.itens
        qtd_aplicados = 0
        for item in itens:
            if item['tipo'] == 'Ambiente':
                continue
            antigo = item['valor_unitario']
            novo = round(antigo * (1 + pct / 100), 2)
            item['valor_unitario'] = novo
            item['valor_total'] = round(item['quantidade'] * novo, 2)
            qtd_aplicados += 1

        if qtd_aplicados > 0:
            self.orcamento_atual._recalcular_totais()
            self.atualizar_visualizacao_carrinho()
            self._limpar_campo(self.entrada_porcentagem)
            sinal = "+" if pct > 0 else ""
            messagebox.showinfo("Aplicado", f"Margem de {sinal}{pct:.2f}% aplicada em {qtd_aplicados} item(ns).")
        else:
            messagebox.showwarning("Vazio", "Nenhum item encontrado para aplicar a porcentagem.")

    def limpar_sessao(self) -> None:
        self.orcamento_atual.limpar()
        self._limpar_campo(self.entrada_desconto); self._limpar_campo(self.entrada_desconto_pct)
        self._limpar_campo(self.entrada_acrescimo); self._limpar_campo(self.entrada_acrescimo_pct)
        self._limpar_campo(self.entrada_porcentagem)
        if hasattr(self, 'chk_emitir_nf_var'): self.chk_emitir_nf_var.set(False)
        if hasattr(self, 'lbl_imposto_nf'): self.lbl_imposto_nf.configure(text="")
        self.atualizar_visualizacao_carrinho(); self.entrada_cliente.set("Orçamento Avulso")
        self.id_edicao_atual = None
        self.idx_edicao_item = None
        self.ambiente_ativo_nome = None
        self.lbl_adicao_ref.configure(text="Detalhes do Item")
        self.btn_salvar.configure(text="Gravar Orçamento", fg_color="#28A745", hover_color="#218838")
        self._atualizar_combo_clientes()

    def _atualizar_precos_do_catalogo(self) -> int:
        """Percorre todos os itens do orçamento atual e atualiza valor_unitario e valor_total
        com base nos preços mais recentes do catálogo. Retorna a quantidade de itens atualizados."""
        catalogo = self.db.obter_catalogo_completo()
        # Monta dicionário indexado por descrição (lowercase) para busca rápida
        mapa_precos: Dict[str, Dict[str, Any]] = {}
        for reg in catalogo:
            chave = reg['descricao'].strip().lower()
            mapa_precos[chave] = reg

        itens_atualizados = 0
        for item in self.orcamento_atual.itens:
            if item['tipo'] == 'Ambiente':
                continue
            chave_item = item['descricao'].strip().lower()
            if chave_item in mapa_precos:
                novo_valor = mapa_precos[chave_item]['valor_unitario']
                if novo_valor != item['valor_unitario']:
                    item['valor_unitario'] = novo_valor
                    item['valor_total'] = round(item['quantidade'] * novo_valor, 2)
                    itens_atualizados += 1

        if itens_atualizados > 0:
            self.orcamento_atual._recalcular_totais()
            self.atualizar_visualizacao_carrinho()

        return itens_atualizados

    def salvar_orcamento(self) -> None:
        d, a = self.get_valores_ajuste()
        resumo = self.orcamento_atual.obter_resumo(desconto=d, acrescimo=a)
        if resumo['detalhes']['quantidade_itens'] == 0: 
            return messagebox.showerror("Vazio", "Não é possível salvar um orçamento sem itens.")
        cliente = self.entrada_cliente.get().strip() or "Orçamento Avulso"

        # Se estiver no modo de edição (Atualizar Orçamento), sincroniza preços do catálogo
        qtd_atualizada = 0
        if self.id_edicao_atual is not None:
            qtd_atualizada = self._atualizar_precos_do_catalogo()
            if qtd_atualizada > 0:
                resumo = self.orcamento_atual.obter_resumo(desconto=d, acrescimo=a)

        emitir_nf_val = 1 if self.chk_emitir_nf_var.get() else 0
        try: aliq_val = float(self.entrada_aliquota_nf.get().replace(",", ".").strip() or "6.0")
        except: aliq_val = 6.0
        subtotal_val = resumo["subtotal"]
        imposto_val = (subtotal_val * aliq_val) / 100.0 if emitir_nf_val else 0.0

        id_db = self.db.salvar_orcamento(
            origem_arquivo=cliente, mao_de_obra=resumo["total_mao_de_obra"], material=resumo["total_materiais"],
            total=resumo["total_geral"], itens=self.orcamento_atual.itens, id_edicao=self.id_edicao_atual,
            desconto=d, acrescimo=a, emitir_nf=emitir_nf_val, aliquota_nf=aliq_val, valor_imposto_nf=imposto_val
        )
        if id_db:
            msg = f"Orçamento #{id_db} gravado com sucesso!"
            if qtd_atualizada > 0:
                msg += f"\n\n📦 {qtd_atualizada} item(ns) tiveram os preços atualizados pelo Catálogo."
            messagebox.showinfo("Sucesso", msg)
            self.limpar_sessao(); self.atualizar_historico(); self.abas.set("📚 Histórico")
        else: 
            messagebox.showerror("Erro", "Falha ao gravar orçamento. Verifique os logs.")

    def exportar_pdf(self) -> None:
        d, a = self.get_valores_ajuste()
        resumo = self.orcamento_atual.obter_resumo(desconto=d, acrescimo=a)
        if resumo['detalhes']['quantidade_itens'] == 0: 
            return messagebox.showerror("Vazio", "Adicione itens antes de gerar o PDF.")
        cliente_nome = self.entrada_cliente.get().strip() or "Orçamento Avulso"
        ficha_cli = self.db.obter_cliente_por_nome(cliente_nome)
        
        caminho_arquivo = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], title="Salvar Orçamento", initialfile=f"Orcamento_{cliente_nome}.pdf")
        if not caminho_arquivo: return
            
        emitir_nf_val = self.chk_emitir_nf_var.get()
        try: aliq_val = float(self.entrada_aliquota_nf.get().replace(",", ".").strip() or "6.0")
        except: aliq_val = 6.0
        subtotal_val = resumo["subtotal"]
        imposto_val = (subtotal_val * aliq_val) / 100.0 if emitir_nf_val else 0.0

        gerador = GeradorPDFOrcamento(
            cliente=cliente_nome, ficha_cliente=ficha_cli, 
            itens=self.orcamento_atual.itens, 
            mao_de_obra=resumo["total_mao_de_obra"], material=resumo["total_materiais"],
            subtotal=resumo["subtotal"], desconto=d, acrescimo=a, total=resumo["total_geral"],
            empresa_dict=self.db.obter_dados_empresa(),
            orcamento_id=self.id_edicao_atual,
            emitir_nf=emitir_nf_val, aliquota_nf=aliq_val, valor_imposto_nf=imposto_val
        )
        try:
            gerador.gerar_arquivo(caminho_arquivo)
            messagebox.showinfo("Sucesso", f"PDF gerado com sucesso!\n{caminho_arquivo}")
        except Exception as e: 
            logger.error(f"Erro ao gerar PDF: {e}")
            messagebox.showerror("Erro PDF", f"Falha ao gerar documento: {str(e)}")

    def exportar_danfe_pdf_direto(self) -> None:
        d, a = self.get_valores_ajuste()
        resumo = self.orcamento_atual.obter_resumo(desconto=d, acrescimo=a)
        if resumo['detalhes']['quantidade_itens'] == 0: 
            return messagebox.showerror("Vazio", "Adicione itens antes de gerar o DANFE.")
        cliente_nome = self.entrada_cliente.get().strip() or "Orçamento Avulso"
        ficha_cli = self.db.obter_cliente_por_nome(cliente_nome)
        emp_dict = self.db.obter_dados_empresa()
        
        caminho_arquivo = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], title="Salvar Espelho DANFE", initialfile=f"DANFE_{cliente_nome}.pdf")
        if not caminho_arquivo: return

        try: aliq_val = float(self.entrada_aliquota_nf.get().replace(",", ".").strip() or "6.0")
        except: aliq_val = 6.0

        from gerador_pdf import GeradorPDFDanfe
        gerador = GeradorPDFDanfe(
            cliente=cliente_nome, ficha_cliente=ficha_cli, 
            itens=self.orcamento_atual.itens, 
            total_servicos=resumo["subtotal"],
            empresa_dict=emp_dict,
            orcamento_id=self.id_edicao_atual or 1,
            aliquota_nf=aliq_val
        )
        try:
            gerador.gerar_arquivo(caminho_arquivo)
            messagebox.showinfo("Sucesso", f"Espelho DANFE (NF-e) gerado com sucesso!\n{caminho_arquivo}")
        except Exception as e: 
            logger.error(f"Erro ao gerar DANFE: {e}")
            messagebox.showerror("Erro DANFE", f"Falha ao gerar espelho DANFE: {str(e)}")

    def gerar_danfe_pdf_historico(self, orc_id: int, cliente_nome: str) -> None:
        itens = self.db.obter_itens_do_orcamento(orc_id)
        if not itens:
            return messagebox.showerror("Vazio", "Este orçamento não possui itens cadastrados.")
        ficha_cli = self.db.obter_cliente_por_nome(cliente_nome)
        emp_dict = self.db.obter_dados_empresa()
        caminho = filedialog.asksaveasfilename(defaultextension=".pdf", filetypes=[("PDF", "*.pdf")], title="Salvar Espelho DANFE", initialfile=f"DANFE_{orc_id}_{cliente_nome}.pdf")
        if not caminho: return
        
        total_serv = sum(float(it.get('valor_total', 0)) for it in itens if it.get('tipo') != 'Ambiente')
        aliq_nf = float(emp_dict.get('aliquota_padrao_nf') or 6.0)
        from gerador_pdf import GeradorPDFDanfe
        gerador = GeradorPDFDanfe(
            cliente=cliente_nome, ficha_cliente=ficha_cli, itens=itens, total_servicos=total_serv, empresa_dict=emp_dict, orcamento_id=orc_id, aliquota_nf=aliq_nf
        )
        try:
            gerador.gerar_arquivo(caminho)
            messagebox.showinfo("Sucesso", f"DANFE gerado com sucesso!\n{caminho}")
        except Exception as e:
            logger.error(f"Erro ao gerar DANFE: {e}")
            messagebox.showerror("Erro DANFE", f"Falha ao gerar DANFE: {str(e)}")

    def excluir_historico(self, id_bd: int) -> None:
        if messagebox.askyesno("Confirmar", f"Excluir permanentemente o orçamento #{id_bd}?"):
            if self.db.deletar_orcamento(id_bd):
                self.atualizar_historico()
                if self.id_edicao_atual == id_bd: self.limpar_sessao()
            else:
                messagebox.showerror("Erro", "Falha ao excluir registro histórico.")

    def atualizar_historico(self, filtro: Optional[str] = None) -> None:
        for w in self.scroll_hist.winfo_children(): w.destroy()
        registros = self.db.obter_historico()
        
        # Filtro de texto por cliente
        if filtro:
            palavras = filtro.lower().split()
            registros = [r for r in registros if all(p in r['arquivo'].lower() for p in palavras)]
            
        # Filtro superior por situação
        if hasattr(self, 'filtro_status'):
            status_sel = self.filtro_status.get()
            if status_sel != "Todos":
                registros = [r for r in registros if r.get('situacao') == status_sel]
            
        for reg in registros:
            card = ctk.CTkFrame(self.scroll_hist, fg_color="#2b2b2b", corner_radius=5)
            card.pack(fill="x", pady=4, padx=10)
            
            # Informações do Orçamento (Esquerda)
            ctk.CTkLabel(card, text=f"#{reg['id']} - {reg['data']}\nCliente: {reg['arquivo']}", justify="left", anchor="w", font=self.font_label).pack(side="left", fill="x", expand=True, padx=15, pady=10)
            
            # Elementos de Controle (Direita)
            ctk.CTkButton(card, text="✕", fg_color="#990000", hover_color="#FF3333", width=40, height=35, font=self.font_btn, command=lambda r=reg: self.excluir_historico(r['id'])).pack(side="right", padx=(5, 15), pady=8)
            ctk.CTkButton(card, text="📄 DANFE", fg_color="#1E3A8A", hover_color="#1D4ED8", width=75, height=35, font=self.font_btn, command=lambda r=reg: self.gerar_danfe_pdf_historico(r['id'], r['arquivo'])).pack(side="right", padx=5, pady=8)
            ctk.CTkButton(card, text="✏️", fg_color="#6c757d", hover_color="#5a6268", width=40, height=35, font=self.font_btn, command=lambda r=reg: self.reidratar_orcamento_antigo(r['id'], r['arquivo'], float(r.get('desconto') or 0), float(r.get('acrescimo') or 0), bool(r.get('emitir_nf')), float(r.get('aliquota_nf') or 6.0))).pack(side="right", padx=5, pady=8)
            ctk.CTkLabel(card, text=f"R$ {_brl(reg['total'])}", font=self.font_subtitulo, text_color="#A8D0E6").pack(side="right", padx=15, pady=8)
            
            # Dropdown de Forma de Pagamento
            combo_pag = ctk.CTkComboBox(card, values=["Pendente", "Pix", "Pix Parcelado", "Dinheiro", "Cartão de Crédito", "Cartão de Débito", "Boleto"], width=145, height=35, font=self.font_pesquisa)
            combo_pag.set(reg.get('forma_pagamento') or "Pendente")
            combo_pag.pack(side="right", padx=10, pady=8)
            
            # Dropdown de Situação
            combo_sit = ctk.CTkComboBox(card, values=["Aguardando", "Aprovado", "Concluído", "Desistiu"], width=170, height=35, font=self.font_pesquisa)
            combo_sit.set(reg.get('situacao') or "Aguardando")
            combo_sit.pack(side="right", padx=10, pady=8)
            
            # Funções locais para estilizar cores dinamicamente
            def aplicar_cores_status(status_val, cb=combo_sit):
                if status_val == "Aguardando":
                    cb.configure(fg_color="#332200", border_color="#FF9F43", button_color="#FF9F43", button_hover_color="#E08E33")
                elif status_val == "Aprovado":
                    cb.configure(fg_color="#143314", border_color="#28A745", button_color="#28A745", button_hover_color="#218838")
                elif status_val == "Concluído":
                    cb.configure(fg_color="#0F2A3A", border_color="#17A2B8", button_color="#17A2B8", button_hover_color="#138496")
                elif status_val == "Desistiu":
                    cb.configure(fg_color="#3A1818", border_color="#DC3545", button_color="#DC3545", button_hover_color="#C82333")

            def aplicar_cores_pagamento(pag_val, cb=combo_pag):
                if pag_val == "Pendente":
                    cb.configure(fg_color="#2b2b2b", border_color="#5a6268", button_color="#5a6268", button_hover_color="#484e53")
                elif pag_val == "Pix":
                    cb.configure(fg_color="#0D3B36", border_color="#00B493", button_color="#00B493", button_hover_color="#00967A")
                elif pag_val == "Pix Parcelado":
                    cb.configure(fg_color="#2D1E4A", border_color="#8A2BE2", button_color="#8A2BE2", button_hover_color="#7322BE")
                elif pag_val == "Dinheiro":
                    cb.configure(fg_color="#123815", border_color="#2E7D32", button_color="#2E7D32", button_hover_color="#236327")
                elif pag_val == "Cartão de Crédito":
                    cb.configure(fg_color="#152B47", border_color="#3182CE", button_color="#3182CE", button_hover_color="#2B6CB0")
                elif pag_val == "Cartão de Débito":
                    cb.configure(fg_color="#0F2E38", border_color="#17A2B8", button_color="#17A2B8", button_hover_color="#138496")
                elif pag_val == "Boleto":
                    cb.configure(fg_color="#3D1E0B", border_color="#DD6B20", button_color="#DD6B20", button_hover_color="#C05621")

            aplicar_cores_status(combo_sit.get())
            aplicar_cores_pagamento(combo_pag.get())
            
            # Lógica inteligente de transição de estados
            def ao_mudar_situacao(val, r_id=reg['id'], cb_sit=combo_sit, cb_pag=combo_pag):
                aplicar_cores_status(val, cb_sit)
                if val in ("Aguardando", "Desistiu") and cb_pag.get() != "Pendente":
                    cb_pag.set("Pendente")
                    aplicar_cores_pagamento("Pendente", cb_pag)
                self.db.atualizar_status_pagamento(r_id, val, cb_pag.get())
                
            def ao_mudar_pagamento(val, r_id=reg['id'], cb_sit=combo_sit, cb_pag=combo_pag):
                aplicar_cores_pagamento(val, cb_pag)
                if val != "Pendente" and cb_sit.get() in ("Aguardando", "Desistiu"):
                    cb_sit.set("Aprovado")
                    aplicar_cores_status("Aprovado", cb_sit)
                self.db.atualizar_status_pagamento(r_id, cb_sit.get(), val)
                
            combo_sit.configure(command=ao_mudar_situacao)
            combo_pag.configure(command=ao_mudar_pagamento)

if __name__ == "__main__":
    try:
        app = AppOrcamento()
        app.mainloop()
    except Exception as e:
        logger.critical(f"Falha fatal na aplicação: {e}")
        messagebox.showerror("Erro Fatal", f"Ocorreu um erro inesperado: {e}")
