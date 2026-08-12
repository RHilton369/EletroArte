import os
import sys
from fpdf import FPDF
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from logger_utils import logger

class PDFOrcamento(FPDF):
    def __init__(self, gerador):
        super().__init__(format='A4')
        self.gerador = gerador
        self.set_margins(10, 6, 10)

    def header(self):
        if self.page_no() > 1:
            # Cabeçalho simples da página 2 em diante
            self.set_font("Arial", 'B', 8)
            self.set_text_color(120, 120, 120)
            self.set_xy(10, 5)
            self.cell(100, 4, self.gerador._c(f"EletroArte - Orçamento nº {self.gerador.orcamento_id}"), align='L')
            self.cell(90, 4, self.gerador._c(f"Página {self.page_no()}"), align='R', ln=True)
            self.set_y(9.5)
            
            # Cabeçalho da Tabela
            self.set_fill_color(186, 213, 234) # Azul do cabeçalho
            self.set_text_color(0, 0, 0)
            self.set_font("Arial", 'B', 10)
            self.cell(15, 6.5, self.gerador._c("ITEM"), border=1, align='C', fill=True)
            self.cell(125, 6.5, self.gerador._c("DESCRIÇÃO"), border=1, align='C', fill=True)
            self.cell(20, 6.5, self.gerador._c("QUANT."), border=1, align='C', fill=True)
            self.cell(30, 6.5, self.gerador._c("VALOR"), border=1, align='C', fill=True, ln=True)
            self.set_font("Arial", '', 9) # Reseta fonte padrão de itens

class GeradorPDFOrcamento:
    def __init__(self, cliente: str, ficha_cliente: Optional[Dict[str, Any]], 
                 itens: List[Dict[str, Any]], mao_de_obra: float, material: float, 
                 subtotal: float, desconto: float, acrescimo: float, total: float, 
                 empresa_dict: Optional[Dict[str, Any]] = None, orcamento_id: Optional[int] = None):
        self.cliente = cliente
        self.ficha = ficha_cliente if ficha_cliente else {}
        self.emp = empresa_dict or {}
        self.itens = itens
        self.mao_de_obra = mao_de_obra
        self.material = material
        self.subtotal = subtotal
        self.desconto = desconto
        self.acrescimo = acrescimo
        self.total = total
        self.orcamento_id = orcamento_id or "AUTO"

    def _tracar_borda_escura(self, pdf: FPDF, x: float, y: float, width: float, height: float, grossura: float = 0.6) -> None:
        pdf.set_line_width(grossura)
        pdf.rect(x, y, width, height)
        pdf.set_line_width(0.2)
        
    def _c(self, val: Any) -> str:
        """Sanitiza e converte strings para o encoding Latin-1 do FPDF."""
        if val is None: return ""
        text = str(val)
        try:
            return text.encode('latin-1', 'replace').decode('latin-1')
        except Exception as e:
            logger.warning(f"Erro ao codificar texto para PDF: {text} - {e}")
            return text

    def gerar_arquivo(self, caminho_salvamento: str) -> bool:
        """Gera o arquivo PDF formatado com os dados do orçamento conforme o modelo original."""
        pdf = PDFOrcamento(self)
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=5.5)
        
        # Resolução de caminhos para ativos
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
            meipass = getattr(sys, '_MEIPASS', base_dir)
            caminho_logo = os.path.join(base_dir, "Logo.png")
            if not os.path.exists(caminho_logo):
                caminho_logo = os.path.join(meipass, "Logo.png")
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            caminho_logo = os.path.join(base_dir, "Logo.png")
        
        # 1. CABEÇALHO (LOGO + DADOS EMPRESA)
        self._tracar_borda_escura(pdf, 10, 6, 190, 33)
        
        if os.path.exists(caminho_logo):
            try:
                pdf.image(caminho_logo, x=15, y=8, w=55)
            except Exception as e:
                pdf.set_xy(15, 8); pdf.set_font("Arial", 'B', 10)
                pdf.cell(55, 29, "[ LOGO ]", border=1, align='C')
        else:
             pdf.set_xy(15, 8); pdf.set_font("Arial", 'B', 8)
             pdf.cell(55, 29, "[ LOGO.PNG ]", border=1, align='C')

        pdf.set_xy(75, 8)
        pdf.set_font("Arial", 'B', 12); pdf.set_text_color(180, 0, 0) # Vermelho conforme modelo
        pdf.cell(120, 5, self._c(self.emp.get('nome', 'NOME DA EMPRESA')), align='C', ln=True)
        
        pdf.set_font("Arial", 'B', 9); pdf.set_text_color(0, 0, 0)
        pdf.set_x(75); pdf.cell(120, 4.5, self._c(self.emp.get('cnpj', 'CNPJ: 00.000.000/0001-00')), align='C', ln=True)
        
        pdf.set_font("Arial", '', 8.5)
        pdf.set_x(75); pdf.cell(120, 4, self._c(self.emp.get('end_linha1', '')), align='C', ln=True)
        pdf.set_x(75); pdf.cell(120, 4, self._c(self.emp.get('end_linha2', '')), align='C', ln=True)
        pdf.set_x(75); pdf.cell(120, 4, self._c(self.emp.get('telefone', '')), align='C', ln=True)
        pdf.set_x(75); pdf.cell(120, 4, self._c(self.emp.get('email', '')), align='C', ln=True)
        
        # 2. SEÇÃO DE DATAS E ID
        pdf.set_y(41)
        validez = datetime.now() + timedelta(days=30)
        str_hoje = datetime.now().strftime("%d/%m/%Y")
        str_val = validez.strftime("%d/%m/%Y")
        
        self._tracar_borda_escura(pdf, 10, 41, 190, 7)
        pdf.set_xy(10, 41); pdf.set_font("Arial", 'B', 10)
        pdf.cell(30, 7, "Orçamento nº:", border='R', align='C'); pdf.set_font("Arial", '', 10)
        pdf.cell(20, 7, str(self.orcamento_id), border='R', align='C'); pdf.set_font("Arial", 'B', 10)
        pdf.cell(30, 7, "Emitido em:", border='R', align='C'); pdf.set_font("Arial", '', 10)
        pdf.cell(35, 7, str_hoje, border='R', align='C'); pdf.set_font("Arial", 'B', 10)
        pdf.cell(30, 7, "Válido até:", border='R', align='C'); pdf.set_font("Arial", '', 10)
        pdf.cell(45, 7, str_val, align='C')
        
        # 3. DADOS DO CLIENTE
        pdf.set_y(50)
        self._tracar_borda_escura(pdf, 10, 50, 190, 38.5)
        pdf.set_fill_color(186, 213, 234)
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 5.5, "CLIENTE", border=1, align='C', fill=True, ln=True)
        
        pdf.cell(35, 6.6, "NOME", border=1, align='C'); pdf.set_font("Arial", '', 9)
        pdf.cell(155, 6.6, self._c(self.ficha.get("nome", self.cliente)), border=1, align='L', ln=True)
        
        pdf.set_font("Arial", 'B', 9); pdf.cell(35, 6.6, "TELEFONE", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(35, 6.6, self._c(self.ficha.get("telefone", "")), border=1, align='C')
        pdf.set_font("Arial", 'B', 9); pdf.cell(25, 6.6, "E-MAIL", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.set_text_color(0, 0, 255)
        pdf.cell(95, 6.6, self._c(self.ficha.get("email", "")), border=1, align='C', ln=True); pdf.set_text_color(0, 0, 0)
        
        pdf.set_font("Arial", 'B', 9); pdf.cell(35, 6.6, "CPF/CNPJ", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(155, 6.6, self._c(self.ficha.get("cpf_cnpj", "")), border=1, align='L', ln=True)
        
        pdf.set_font("Arial", 'B', 9); pdf.cell(35, 6.6, "ENDEREÇO", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(115, 6.6, self._c(self.ficha.get("endereco", "")), border=1, align='L')
        pdf.set_font("Arial", 'B', 9); pdf.cell(15, 6.6, "CEP", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(25, 6.6, self._c(self.ficha.get("cep", "")), border=1, align='C', ln=True)
        
        pdf.set_font("Arial", 'B', 9); pdf.cell(35, 6.6, "BAIRRO", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(45, 6.6, self._c(self.ficha.get("bairro", "")), border=1, align='C')
        pdf.set_font("Arial", 'B', 9); pdf.cell(15, 6.6, "CIDADE", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(45, 6.6, self._c(self.ficha.get("cidade", "")), border=1, align='C')
        pdf.set_font("Arial", 'B', 9); pdf.cell(20, 6.6, "ESTADO", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(30, 6.6, self._c(self.ficha.get("estado", "")), border=1, align='C', ln=True)
        
        # 4. TABELA DE ORÇAMENTO
        pdf.ln(4)
        y_tab = pdf.get_y()
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 5.5, "ORÇAMENTO", border=1, align='C', fill=True, ln=True)
        
        pdf.cell(15, 6.5, "ITEM", border=1, align='C', fill=True)
        pdf.cell(125, 6.5, "DESCRIÇÃO", border=1, align='C', fill=True)
        pdf.cell(20, 6.5, "QUANT.", border=1, align='C', fill=True)
        pdf.cell(30, 6.5, "VALOR", border=1, align='C', fill=True, ln=True)
        
        pdf.set_font("Arial", '', 9)
        contador = 1
        for item in self.itens:
            if item['tipo'] == "Ambiente":
                # Evita cabeçalho de ambiente órfão no final da página (276mm)
                if pdf.get_y() > 276:
                    pdf.add_page()
                pdf.set_font("Arial", 'B', 10); pdf.set_text_color(0, 0, 255) # Azul para ambientes
                pdf.cell(15, 5.5, "", border='LRB', align='C')
                pdf.cell(125, 5.5, f"{self._c(item['descricao'])}", border='LRB', align='C')
                pdf.cell(20, 5.5, "", border='LRB', align='C')
                pdf.cell(30, 5.5, "", border='LRB', align='C', ln=True)
                pdf.set_text_color(0, 0, 0); pdf.set_font("Arial", '', 9)
            else:
                if pdf.get_y() > 286:
                    pdf.add_page()
                pdf.cell(15, 5.5, str(contador), border='LRB', align='C')
                pdf.cell(125, 5.5, f" {self._c(item['descricao'][:65])}", border='LRB', align='L')
                
                qtd = item['quantidade']
                qtd_str = str(int(qtd)) if qtd.is_integer() else f"{qtd}"
                pdf.cell(20, 5.5, qtd_str, border='LRB', align='C')
                pdf.cell(30, 5.5, f"R$ {item['valor_total']:,.2f}", border='LRB', align='R', ln=True)
                contador += 1

        # Linhas em branco para preencher a tabela visualmente
        linhas_restantes = 15 - len(self.itens)
        for i in range(max(0, linhas_restantes)):
            if pdf.get_y() > 286:
                break
            pdf.cell(15, 5.5, str(contador), border='LRB', align='C')
            pdf.cell(125, 5.5, "", border='LRB', align='L'); pdf.cell(20, 5.5, "", border='LRB', align='C'); pdf.cell(30, 5.5, "", border='LRB', align='C', ln=True)
            contador += 1

        # Verifica se cabe o rodapé financeiro (14mm) + respiro (4mm) + assinaturas (12mm) -> até 291mm
        if pdf.get_y() > 262:
            pdf.add_page()

        # 5. RODAPÉ FINANCEIRO (ESTILO GRID EXCEL CONFORME IMAGEM)
        pdf.set_fill_color(225, 235, 245) # Azul acinzentado claro para labels
        pdf.set_font("Arial", 'B', 10)
        
        # Linha 1: SUBTOTAL e DESCONTO
        pdf.cell(40, 6.5, "SUBTOTAL", border=1, align='C', fill=True)
        pdf.set_font("Arial", 'B', 10) # Negrito no R$ e no Valor
        pdf.cell(15, 6.5, "R$", border=1, align='C')
        pdf.cell(70, 6.5, f"{self.subtotal:,.2f}", border=1, align='C')
        
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(35, 6.5, "DESCONTO", border=1, align='C', fill=True)
        pdf.set_font("Arial", 'B', 10)
        v_desc = f"{self.desconto:,.2f}" if self.desconto > 0 else ""
        pdf.cell(30, 6.5, v_desc, border=1, align='C', ln=True)
        
        # Linha 2: ACRÉSCIMO e TOTAL
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(40, 7.5, "ACRÉSCIMO", border=1, align='C', fill=True)
        pdf.set_font("Arial", 'B', 10)
        v_acr = f"{self.acrescimo:,.2f}" if self.acrescimo > 0 else ""
        pdf.cell(85, 7.5, v_acr, border=1, align='C')
        
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(35, 7.5, "TOTAL", border=1, align='C', fill=True)
        
        pdf.set_fill_color(255, 255, 0) # AMARELO VIBRANTE
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(30, 7.5, f"R$ {self.total:,.2f}", border=1, align='C', fill=True, ln=True)
        
        # 6. ASSINATURAS
        y_atual = pdf.get_y()
        if y_atual < 281.5: pdf.set_y(281.5) # Garante que as assinaturas fiquem no fundo (margem inferior de 5.5mm)
            
        pdf.set_line_width(0.3)
        pdf.cell(70, 5, "_"*38, align='C')
        pdf.cell(50, 5, "", align='C')
        pdf.cell(70, 5, "_"*38, align='C', ln=True)
        
        pdf.set_font("Arial", '', 10)
        pdf.cell(70, 5, self._c(self.emp.get('nome', 'EMISSOR'))[:35], align='C')
        pdf.cell(50, 5, "", align='C')
        pdf.cell(70, 5, self._c(self.cliente)[:35], align='C', ln=True)
        
        try:
            pdf.output(caminho_salvamento)
            logger.info(f"PDF gerado com sucesso: {caminho_salvamento}")
            return True
        except Exception as e:
            logger.error(f"Erro fatal ao gravar PDF: {e}")
            raise
