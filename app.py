import customtkinter as ctk
from tkinter import messagebox, filedialog
import os
import sys
from typing import Optional, Dict, List, Any

from orcamento_misto import OrcamentoAtual
from database import BancoDadosOrcamento
from logger_utils import logger
from gerador_pdf import GeradorPDFOrcamento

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

        # Estado do Sistema
        self.orcamento_atual = OrcamentoAtual()
        self.db = BancoDadosOrcamento()
        self.id_edicao_atual: Optional[int] = None
        self.id_edicao_cliente: Optional[int] = None
        self.id_edicao_catalogo: Optional[int] = None
        self.idx_edicao_item: Optional[int] = None
        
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
        self.frame_form = ctk.CTkFrame(self.aba_novo, width=480, fg_color="#2b2b2b")
        self.frame_form.pack(side="left", fill="y", padx=(10, 10), pady=10)
        
        self.entrada_cliente = ctk.CTkComboBox(self.frame_form, width=450, height=40, font=self.font_entry)
        self.entrada_cliente.pack(pady=(20, 10), padx=15)
        self.entrada_cliente.set("Orçamento Avulso")
        
        # --- Destaque Busca Rápida ---
        self.frame_busca_destaque = ctk.CTkFrame(self.frame_form, fg_color=("#1a365d", "#1a365d"), corner_radius=8)
        self.frame_busca_destaque.pack(pady=10, padx=10, fill="x")

        ctk.CTkLabel(self.frame_busca_destaque, text="🔍 Busca Rápida no Catálogo", text_color="#F8E9A1", font=self.font_subtitulo).pack(pady=(15, 0))
        
        self.entrada_pesquisa = ctk.CTkEntry(self.frame_busca_destaque, placeholder_text="Digite o nome do item...", width=430, height=40, font=self.font_entry)
        self.entrada_pesquisa.pack(pady=(5, 5), padx=15)
        self.entrada_pesquisa.bind("<KeyRelease>", self._ao_digitar_pesquisa)
        
        self.scroll_pesquisa = ctk.CTkScrollableFrame(self.frame_busca_destaque, width=410, height=200, fg_color=("#11223b", "#11223b"))
        self.scroll_pesquisa.pack(pady=(0, 15), padx=15)
        
        # --- Destaque Detalhes do Item ---
        self.frame_detalhes_destaque = ctk.CTkFrame(self.frame_form, fg_color=("#331818", "#331818"), corner_radius=8)
        self.frame_detalhes_destaque.pack(pady=10, padx=10, fill="x")

        self.lbl_adicao_ref = ctk.CTkLabel(self.frame_detalhes_destaque, text="Detalhes do Item", font=self.font_label)
        self.lbl_adicao_ref.pack(pady=(10,0))
        self.entrada_desc = ctk.CTkEntry(self.frame_detalhes_destaque, placeholder_text="Descrição completa", width=430, height=38, font=self.font_entry)
        self.entrada_desc.pack(pady=5, padx=15)
        self.entrada_tipo = ctk.CTkComboBox(self.frame_detalhes_destaque, values=["Serviço (Mão de Obra)", "Material (Produto)"], width=430, height=38, font=self.font_entry)
        self.entrada_tipo.pack(pady=5, padx=15)
        self.entrada_qtd = ctk.CTkEntry(self.frame_detalhes_destaque, placeholder_text="Qtd", width=430, height=38, font=self.font_entry)
        self.entrada_qtd.pack(pady=5, padx=15)
        self.entrada_valor = ctk.CTkEntry(self.frame_detalhes_destaque, placeholder_text="Preço Unitário", width=430, height=38, font=self.font_entry)
        self.entrada_valor.pack(pady=(5, 15), padx=15)
        
        ctk.CTkButton(self.frame_form, text="+ Adicionar ao Orçamento", font=self.font_btn, 
                      command=self.adicionar_item_carrinho).pack(pady=10, padx=15, fill="x")
        
        ctk.CTkButton(self.frame_form, text="➡ Inserir Título/Ambiente (Ex: SALA)", 
                      font=self.font_btn, fg_color="#5E35B1", hover_color="#4527A0", 
                      command=self.adicionar_ambiente).pack(pady=(0, 10), padx=15, fill="x")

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
        self.entrada_desconto = ctk.CTkEntry(frame_resumo, placeholder_text="Desconto (R$)", width=240, height=38, font=self.font_entry, fg_color="#331818")
        self.entrada_desconto.pack(pady=6, padx=15)
        self.entrada_desconto.bind("<KeyRelease>", self._ao_alterar_financeiro)

        self.entrada_acrescimo = ctk.CTkEntry(frame_resumo, placeholder_text="Acréscimo (R$)", width=240, height=38, font=self.font_entry, fg_color="#1A2F1D")
        self.entrada_acrescimo.pack(pady=6, padx=15)
        self.entrada_acrescimo.bind("<KeyRelease>", self._ao_alterar_financeiro)

        self.lbl_total_geral = ctk.CTkLabel(frame_resumo, text="TOTAL:\nR$ 0,00", text_color="#F8E9A1", font=self.font_total)
        self.lbl_total_geral.pack(pady=(15, 20))

        self.btn_salvar = ctk.CTkButton(frame_resumo, text="Gravar Orçamento", font=self.font_btn, fg_color="#28A745", hover_color="#218838", command=self.salvar_orcamento)
        self.btn_salvar.pack(pady=10, padx=15, fill="x")
        
        ctk.CTkButton(frame_resumo, text="📄 Gerar Recibo PDF", font=self.font_btn, fg_color="#E07A5F", hover_color="#C46045", command=self.exportar_pdf).pack(pady=(0, 10), padx=15, fill="x")
        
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
        
        ctk.CTkButton(frame_central, text="🔄 Atualizar Tudo", width=150, height=40, font=self.font_btn, command=lambda: self.atualizar_historico()).pack(side="left", padx=15)
        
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
        self.scroll_cli = ctk.CTkScrollableFrame(frame_list_cli, fg_color="transparent")
        self.scroll_cli.pack(fill="both", expand=True, padx=5, pady=5)
        self._recarregar_tela_clientes()
        
    def _resetar_form_cli(self) -> None:
        self.id_edicao_cliente = None
        entradas = [self.form_cli_nome, self.form_cli_tel, self.form_cli_email, self.form_cli_cpf, 
                    self.form_cli_end, self.form_cli_cep, self.form_cli_bairro, self.form_cli_cidade, self.form_cli_estado]
        for entry in entradas:
            entry.delete(0, 'end')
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
            self._recarregar_tela_clientes()
            self._atualizar_combo_clientes()
            messagebox.showinfo("Sucesso", "Ficha do cliente atualizada com sucesso!")
        else:
            messagebox.showerror("Erro", "Falha ao gravar dados no banco de dados. Verifique os logs.")

    def puxar_edicao_cliente(self, cli: Dict[str, Any]) -> None:
        self._resetar_form_cli()
        self.id_edicao_cliente = cli['id']
        self.form_cli_nome.insert(0, cli.get('nome', ''))
        self.form_cli_tel.insert(0, cli.get('telefone', ''))
        self.form_cli_email.insert(0, cli.get('email', ''))
        self.form_cli_cpf.insert(0, cli.get('cpf_cnpj', ''))
        self.form_cli_end.insert(0, cli.get('endereco', ''))
        self.form_cli_cep.insert(0, cli.get('cep', ''))
        self.form_cli_bairro.insert(0, cli.get('bairro', ''))
        self.form_cli_cidade.insert(0, cli.get('cidade', ''))
        self.form_cli_estado.insert(0, cli.get('estado', ''))
        
        self.btn_salvar_cli.configure(text="Salvar Alterações", fg_color="#C46045", hover_color="#A3462D")
        self.btn_cancelar_cli.pack(pady=5, padx=15, fill="x")

    def excluir_cliente_gui(self, id_bd: int) -> None:
        if messagebox.askyesno("Confirmar", "Deseja excluir permanentemente este cliente?"):
            if self.db.excluir_cliente(id_bd):
                if self.id_edicao_cliente == id_bd: self._resetar_form_cli()
                self._recarregar_tela_clientes()
                self._atualizar_combo_clientes()
            else:
                messagebox.showerror("Erro", "Falha ao excluir cliente.")

    def _recarregar_tela_clientes(self) -> None:
        for w in self.scroll_cli.winfo_children(): w.destroy()
        lista_clientes = self.db.obter_clientes()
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
        self.form_cat_desc.delete(0, 'end')
        self.form_cat_valor.delete(0, 'end')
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
        self.form_cat_desc.delete(0, 'end'); self.form_cat_desc.insert(0, reg['descricao'])
        self.form_cat_desc.icursor('end') # Posiciona cursor no final
        self.form_cat_desc.focus_set()    # Dá foco ao campo
        self.form_cat_tipo.set(reg['tipo'])
        self.form_cat_valor.delete(0, 'end'); self.form_cat_valor.insert(0, str(reg['valor_unitario']))
        self.btn_salvar_cat.configure(text="Salvar Alteração", fg_color="#C46045", hover_color="#A3462D")
        self.btn_duplicar_cat.pack(pady=(0, 10), padx=15, fill="x")
        self.btn_cancelar_cat.pack(pady=5, padx=15, fill="x")

    def _recarregar_tela_catalogo(self, filtro: Optional[str] = None) -> None:
        for w in self.scroll_cat.winfo_children(): w.destroy()
        
        catalogo = self.db.obter_catalogo_completo()
        if filtro:
            palavras = filtro.lower().split()
            catalogo = [reg for reg in catalogo if all(p in reg['descricao'].lower() for p in palavras)]
            
        for reg in catalogo:
            card = ctk.CTkFrame(self.scroll_cat, fg_color="#1a202c" if "SERVI" in reg['tipo'].upper() else "#2d3748", corner_radius=5)
            card.pack(fill="x", pady=2, padx=5)
            
            ctk.CTkLabel(card, text=f"🔧 {reg['descricao']}\n{reg['tipo']}", justify="left", anchor="w", font=self.font_label).pack(side="left", fill="x", expand=True, padx=15, pady=8)
            
            ctk.CTkButton(card, text="✕", fg_color="#990000", width=40, height=32, font=self.font_btn, command=lambda r=reg: self.excluir_catalogo(r['id'])).pack(side="right", padx=(5, 10), pady=6)
            ctk.CTkButton(card, text="✏️", fg_color="#1F6AA5", width=40, height=32, font=self.font_btn, command=lambda r=reg: self.puxar_edicao_catalogo(r)).pack(side="right", padx=(5, 5), pady=6)
            ctk.CTkLabel(card, text=f"R$ {reg['valor_unitario']:,.2f}", font=self.font_subtitulo, text_color="#A8D0E6").pack(side="right", padx=15)

    def _construir_aba_empresa(self) -> None:
        """Configurações da Folha Timbrada."""
        frame_form_emp = ctk.CTkFrame(self.aba_emp, width=500)
        frame_form_emp.pack(fill="y", expand=True, padx=20, pady=20)
        ctk.CTkLabel(frame_form_emp, text="Configurações da Empresa (PDF)", font=self.font_titulo, text_color="#A8D0E6").pack(pady=15)
        
        self.form_emp_nome = ctk.CTkEntry(frame_form_emp, placeholder_text="Nome da Empresa / Eletricista", width=450, height=40, font=self.font_entry)
        self.form_emp_nome.pack(pady=5, padx=20)
        self.form_emp_cnpj = ctk.CTkEntry(frame_form_emp, placeholder_text="CNPJ ou CPF", width=450, height=40, font=self.font_entry)
        self.form_emp_cnpj.pack(pady=5, padx=20)
        self.form_emp_e1 = ctk.CTkEntry(frame_form_emp, placeholder_text="Endereço Linha 1", width=450, height=40, font=self.font_entry)
        self.form_emp_e1.pack(pady=5, padx=20)
        self.form_emp_e2 = ctk.CTkEntry(frame_form_emp, placeholder_text="Endereço Linha 2", width=450, height=40, font=self.font_entry)
        self.form_emp_e2.pack(pady=5, padx=20)
        self.form_emp_tel = ctk.CTkEntry(frame_form_emp, placeholder_text="Telefone", width=450, height=40, font=self.font_entry)
        self.form_emp_tel.pack(pady=5, padx=20)
        self.form_emp_email = ctk.CTkEntry(frame_form_emp, placeholder_text="E-mail", width=450, height=40, font=self.font_entry)
        self.form_emp_email.pack(pady=5, padx=20)
        
        ctk.CTkButton(frame_form_emp, text="Salvar Configurações", height=50, font=self.font_btn, fg_color="#E07A5F", hover_color="#C46045", command=self.salvar_aba_empresa).pack(pady=25, padx=20, fill="x")
        self._recarregar_dados_empresa()

    def _recarregar_dados_empresa(self) -> None:
        dados = self.db.obter_dados_empresa()
        if dados:
            self.form_emp_nome.delete(0, 'end'); self.form_emp_nome.insert(0, dados.get('nome',''))
            self.form_emp_cnpj.delete(0, 'end'); self.form_emp_cnpj.insert(0, dados.get('cnpj',''))
            self.form_emp_e1.delete(0, 'end'); self.form_emp_e1.insert(0, dados.get('end_linha1',''))
            self.form_emp_e2.delete(0, 'end'); self.form_emp_e2.insert(0, dados.get('end_linha2',''))
            self.form_emp_tel.delete(0, 'end'); self.form_emp_tel.insert(0, dados.get('telefone',''))
            self.form_emp_email.delete(0, 'end'); self.form_emp_email.insert(0, dados.get('email',''))

    def salvar_aba_empresa(self) -> None:
        dados = {
            "nome": self.form_emp_nome.get().strip(),
            "cnpj": self.form_emp_cnpj.get().strip(),
            "end_linha1": self.form_emp_e1.get().strip(),
            "end_linha2": self.form_emp_e2.get().strip(),
            "telefone": self.form_emp_tel.get().strip(),
            "email": self.form_emp_email.get().strip()
        }
        if self.db.salvar_dados_empresa(dados): 
            messagebox.showinfo("Sucesso", "Dados da empresa salvos!")
        else: 
            messagebox.showerror("Erro", "Falha ao salvar dados da empresa.")

    def _atualizar_combo_clientes(self) -> None:
        nomes = [c['nome'] for c in self.db.obter_clientes()]
        if not nomes: nomes = ["Orçamento Avulso"]
        self.entrada_cliente.configure(values=nomes)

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
            lbl = ctk.CTkLabel(self.scroll_pesquisa, text=f"  {reg['descricao']} - R$ {reg['valor_unitario']:.2f}",
                anchor="w", justify="left", fg_color="#3a3a3a", text_color="#DDDDDD", 
                font=self.font_pesquisa, height=35, corner_radius=2)
            lbl.pack(fill="x", pady=2, padx=5)
            lbl.bind("<Button-1>", lambda e, r=reg: self.autocompletar_formulario(r))
            lbl.bind("<Enter>", lambda e, w=lbl: w.configure(fg_color="#4a4a4a"))
            lbl.bind("<Leave>", lambda e, w=lbl: w.configure(fg_color="#3a3a3a"))
            
    def autocompletar_formulario(self, registro: Dict[str, Any]) -> None:
        self.entrada_desc.delete(0, 'end'); self.entrada_desc.insert(0, registro["descricao"])
        self.entrada_tipo.set(registro["tipo"])
        self.entrada_valor.delete(0, 'end'); self.entrada_valor.insert(0, str(registro["valor_unitario"]))
        self.entrada_qtd.focus_set()

    def adicionar_ambiente(self) -> None:
        desc = self.entrada_desc.get().strip().upper()
        if not desc: return messagebox.showwarning("Incompleto", "Digite o Nome do Ambiente!")
        self.orcamento_atual.adicionar_item(desc, "Ambiente", 0, 0)
        self.atualizar_visualizacao_carrinho()
        self.entrada_desc.delete(0, 'end')

    def _obter_posicao_insercao_ambiente(self) -> int:
        """Localiza a posição correta para inserir um novo item dentro do último ambiente criado.
        Percorre a lista de trás para frente até achar o próximo cabeçalho de Ambiente,
        e retorna a posição logo após o último item daquele grupo."""
        itens = self.orcamento_atual.itens
        if not itens:
            return 0

        # Encontra o índice do último Ambiente na lista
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
        
        # Re-inserção na posição original (edição) ou inserção no final do ambiente atual
        if self.idx_edicao_item is not None:
            posicao = self.idx_edicao_item
            self.idx_edicao_item = None
            self.lbl_adicao_ref.configure(text="Detalhes do Item")
        else:
            posicao = self._obter_posicao_insercao_ambiente()

        self.orcamento_atual.inserir_item(posicao, desc, tipo_combo, qtd, val)
        self.atualizar_visualizacao_carrinho()
        self.entrada_desc.delete(0, 'end'); self.entrada_qtd.delete(0, 'end'); 
        self.entrada_valor.delete(0, 'end'); self.entrada_pesquisa.delete(0, 'end')
        for w in self.scroll_pesquisa.winfo_children(): w.destroy()
        self.entrada_pesquisa.focus_set()

    def reidratar_orcamento_antigo(self, id_bd: int, nome_cliente: str, desc: float = 0.0, acres: float = 0.0) -> None:
        self.orcamento_atual.carregar_lista_externa(self.db.obter_itens_do_orcamento(id_bd))
        
        self.entrada_desconto.delete(0, 'end')
        if desc > 0: self.entrada_desconto.insert(0, str(desc))
        self.entrada_acrescimo.delete(0, 'end')
        if acres > 0: self.entrada_acrescimo.insert(0, str(acres))
        
        self.atualizar_visualizacao_carrinho()
        self.id_edicao_atual = id_bd
        self.entrada_cliente.set(str(nome_cliente))
        self.btn_salvar.configure(text="Atualizar Orçamento", fg_color="#C46045", hover_color="#A3462D")
        self.abas.set("🌟 Elaborar Orçamento")

    def remover_idx_carrinho(self, index: int) -> None:
        self.orcamento_atual.remover_item(index)
        self.atualizar_visualizacao_carrinho()

    def puxar_item_para_edicao(self, index: int) -> None:
        item = self.orcamento_atual.itens[index]
        self.entrada_desc.delete(0, 'end'); self.entrada_desc.insert(0, item['descricao'])
        if item['tipo'] == "Ambiente": return self.remover_idx_carrinho(index)
        self.entrada_tipo.set(item['tipo'])
        qtd = item['quantidade']
        self.entrada_qtd.delete(0, 'end'); self.entrada_qtd.insert(0, str(int(qtd) if qtd.is_integer() else qtd))
        self.entrada_valor.delete(0, 'end'); self.entrada_valor.insert(0, str(item['valor_unitario']))
        # Preserva posição original para re-inserção no mesmo lugar
        self.idx_edicao_item = index
        self.lbl_adicao_ref.configure(text="✏️ Editando Item (posição será mantida)")
        self.remover_idx_carrinho(index); self.entrada_qtd.focus_set()

    def atualizar_visualizacao_carrinho(self) -> None:
        for w in self.scroll_carrinho.winfo_children(): w.destroy()
        for idx, item in enumerate(self.orcamento_atual.itens):
            cor_fundo = "#1a365d" if item['tipo'] == "Ambiente" else "#333333"
            card = ctk.CTkFrame(self.scroll_carrinho, fg_color=cor_fundo, corner_radius=5)
            card.pack(fill="x", pady=2, padx=5)
            
            lbl_txt = f"📂 [ {item['descricao']} ]" if item['tipo'] == "Ambiente" else f"{item['quantidade']}x | {item['descricao']}\n{item['tipo']}"
            ctk.CTkLabel(card, text=lbl_txt, justify="left", anchor="w", font=ctk.CTkFont(size=16, weight="bold") if item['tipo'] == "Ambiente" else self.font_label).pack(side="left", fill="x", expand=True, padx=15, pady=8)
            
            ctk.CTkButton(card, text="✕", fg_color="#990000", hover_color="#FF3333", width=35, height=30, font=self.font_btn, command=lambda i=idx: self.remover_idx_carrinho(i)).pack(side="right", padx=(5, 10), pady=10)
            ctk.CTkButton(card, text="✏️", fg_color="#1F6AA5", hover_color="#144870", width=35, height=30, font=self.font_btn, command=lambda i=idx: self.puxar_item_para_edicao(i)).pack(side="right", padx=(5, 5), pady=10)
            
            if item['tipo'] != "Ambiente":
                ctk.CTkLabel(card, text=f"R$ {item['valor_total']:,.2f}", font=ctk.CTkFont(size=16, weight="bold"), text_color="#A8D0E6").pack(side="right", padx=15)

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
        self.lbl_mao_obra.configure(text=f"Mão de Obra:\nR$ {r['total_mao_de_obra']:,.2f}")
        self.lbl_material.configure(text=f"Material:\nR$ {r['total_materiais']:,.2f}")
        self.lbl_total_geral.configure(text=f"TOTAL:\nR$ {r['total_geral']:,.2f}")

    def limpar_sessao(self) -> None:
        self.orcamento_atual.limpar()
        self.entrada_desconto.delete(0, 'end'); self.entrada_acrescimo.delete(0, 'end')
        self.atualizar_visualizacao_carrinho(); self.entrada_cliente.set("Orçamento Avulso")
        self.id_edicao_atual = None
        self.idx_edicao_item = None
        self.lbl_adicao_ref.configure(text="Detalhes do Item")
        self.btn_salvar.configure(text="Gravar Orçamento", fg_color="#28A745", hover_color="#218838")

    def salvar_orcamento(self) -> None:
        d, a = self.get_valores_ajuste()
        resumo = self.orcamento_atual.obter_resumo(desconto=d, acrescimo=a)
        if resumo['detalhes']['quantidade_itens'] == 0: 
            return messagebox.showerror("Vazio", "Não é possível salvar um orçamento sem itens.")
        cliente = self.entrada_cliente.get().strip() or "Orçamento Avulso"
        
        id_db = self.db.salvar_orcamento(
            origem_arquivo=cliente, mao_de_obra=resumo["total_mao_de_obra"], material=resumo["total_materiais"],
            total=resumo["total_geral"], itens=self.orcamento_atual.itens, id_edicao=self.id_edicao_atual,
            desconto=d, acrescimo=a
        )
        if id_db:
            messagebox.showinfo("Sucesso", f"Orçamento #{id_db} gravado com sucesso!"); 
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
            
        gerador = GeradorPDFOrcamento(
            cliente=cliente_nome, ficha_cliente=ficha_cli, 
            itens=self.orcamento_atual.itens, 
            mao_de_obra=resumo["total_mao_de_obra"], material=resumo["total_materiais"],
            subtotal=resumo["subtotal"], desconto=d, acrescimo=a, total=resumo["total_geral"],
            empresa_dict=self.db.obter_dados_empresa(),
            orcamento_id=self.id_edicao_atual
        )
        try:
            gerador.gerar_arquivo(caminho_arquivo)
            messagebox.showinfo("Sucesso", f"PDF gerado com sucesso!\n{caminho_arquivo}")
        except Exception as e: 
            logger.error(f"Erro ao gerar PDF: {e}")
            messagebox.showerror("Erro PDF", f"Falha ao gerar documento: {str(e)}")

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
        if filtro:
            palavras = filtro.lower().split()
            registros = [r for r in registros if all(p in r['arquivo'].lower() for p in palavras)]
            
        for reg in registros:
            card = ctk.CTkFrame(self.scroll_hist, fg_color="#2b2b2b", corner_radius=5)
            card.pack(fill="x", pady=4, padx=10)
            ctk.CTkLabel(card, text=f"#{reg['id']} - {reg['data']}\nCliente: {reg['arquivo']}", justify="left", anchor="w", font=self.font_label).pack(side="left", fill="x", expand=True, padx=15, pady=10)
            
            ctk.CTkButton(card, text="✕", fg_color="#990000", hover_color="#FF3333", width=40, height=35, font=self.font_btn, command=lambda r=reg: self.excluir_historico(r['id'])).pack(side="right", padx=(5, 15), pady=8)
            ctk.CTkButton(card, text="✏️", fg_color="#6c757d", hover_color="#5a6268", width=40, height=35, font=self.font_btn, command=lambda r=reg: self.reidratar_orcamento_antigo(r['id'], r['arquivo'], float(r.get('desconto') or 0), float(r.get('acrescimo') or 0))).pack(side="right", padx=5, pady=8)
            ctk.CTkLabel(card, text=f"R$ {reg['total']:,.2f}", font=self.font_subtitulo, text_color="#A8D0E6").pack(side="right", padx=15, pady=8)

if __name__ == "__main__":
    try:
        app = AppOrcamento()
        app.mainloop()
    except Exception as e:
        logger.critical(f"Falha fatal na aplicação: {e}")
        messagebox.showerror("Erro Fatal", f"Ocorreu um erro inesperado: {e}")
