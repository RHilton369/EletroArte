import os
import sys
from fpdf import FPDF
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from logger_utils import logger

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
        pdf = FPDF(format='A4')
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=15)
        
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
        self._tracar_borda_escura(pdf, 10, 10, 190, 35)
        
        if os.path.exists(caminho_logo):
            try:
                pdf.image(caminho_logo, x=15, y=12, w=55)
            except Exception as e:
                pdf.set_xy(15, 12); pdf.set_font("Arial", 'B', 10)
                pdf.cell(55, 30, "[ LOGO ]", border=1, align='C')
        else:
             pdf.set_xy(15, 12); pdf.set_font("Arial", 'B', 8)
             pdf.cell(55, 30, "[ LOGO.PNG ]", border=1, align='C')

        pdf.set_xy(75, 12)
        pdf.set_font("Arial", 'B', 12); pdf.set_text_color(180, 0, 0) # Vermelho conforme modelo
        pdf.cell(120, 6, self._c(self.emp.get('nome', 'NOME DA EMPRESA')), align='C', ln=True)
        
        pdf.set_font("Arial", 'B', 9); pdf.set_text_color(0, 0, 0)
        pdf.set_x(75); pdf.cell(120, 5, self._c(self.emp.get('cnpj', 'CNPJ: 00.000.000/0001-00')), align='C', ln=True)
        
        pdf.set_font("Arial", '', 8.5)
        pdf.set_x(75); pdf.cell(120, 4.5, self._c(self.emp.get('end_linha1', '')), align='C', ln=True)
        pdf.set_x(75); pdf.cell(120, 4.5, self._c(self.emp.get('end_linha2', '')), align='C', ln=True)
        pdf.set_x(75); pdf.cell(120, 4.5, self._c(self.emp.get('telefone', '')), align='C', ln=True)
        pdf.set_x(75); pdf.cell(120, 4.5, self._c(self.emp.get('email', '')), align='C', ln=True)
        
        # 2. SEÇÃO DE DATAS E ID
        pdf.set_y(48)
        validez = datetime.now() + timedelta(days=30)
        str_hoje = datetime.now().strftime("%d/%m/%Y")
        str_val = validez.strftime("%d/%m/%Y")
        
        self._tracar_borda_escura(pdf, 10, 48, 190, 8)
        pdf.set_xy(10, 48); pdf.set_font("Arial", 'B', 10)
        pdf.cell(30, 8, "Orçamento nº:", border='R', align='C'); pdf.set_font("Arial", '', 10)
        pdf.cell(20, 8, str(self.orcamento_id), border='R', align='C'); pdf.set_font("Arial", 'B', 10)
        pdf.cell(30, 8, "Emitido em:", border='R', align='C'); pdf.set_font("Arial", '', 10)
        pdf.cell(35, 8, str_hoje, border='R', align='C'); pdf.set_font("Arial", 'B', 10)
        pdf.cell(30, 8, "Válido até:", border='R', align='C'); pdf.set_font("Arial", '', 10)
        pdf.cell(45, 8, str_val, align='C')
        
        # 3. DADOS DO CLIENTE
        pdf.set_y(60)
        self._tracar_borda_escura(pdf, 10, 60, 190, 41)
        pdf.set_fill_color(186, 213, 234)
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 6, "CLIENTE", border=1, align='C', fill=True, ln=True)
        
        pdf.cell(35, 7, "NOME", border=1, align='C'); pdf.set_font("Arial", '', 9)
        pdf.cell(155, 7, self._c(self.ficha.get("nome", self.cliente)), border=1, align='L', ln=True)
        
        pdf.set_font("Arial", 'B', 9); pdf.cell(35, 7, "TELEFONE", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(35, 7, self._c(self.ficha.get("telefone", "")), border=1, align='C')
        pdf.set_font("Arial", 'B', 9); pdf.cell(25, 7, "E-MAIL", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.set_text_color(0, 0, 255)
        pdf.cell(95, 7, self._c(self.ficha.get("email", "")), border=1, align='C', ln=True); pdf.set_text_color(0, 0, 0)
        
        pdf.set_font("Arial", 'B', 9); pdf.cell(35, 7, "CPF/CNPJ", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(155, 7, self._c(self.ficha.get("cpf_cnpj", "")), border=1, align='L', ln=True)
        
        pdf.set_font("Arial", 'B', 9); pdf.cell(35, 7, "ENDEREÇO", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(115, 7, self._c(self.ficha.get("endereco", "")), border=1, align='L')
        pdf.set_font("Arial", 'B', 9); pdf.cell(15, 7, "CEP", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(25, 7, self._c(self.ficha.get("cep", "")), border=1, align='C', ln=True)
        
        pdf.set_font("Arial", 'B', 9); pdf.cell(35, 7, "BAIRRO", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(45, 7, self._c(self.ficha.get("bairro", "")), border=1, align='C')
        pdf.set_font("Arial", 'B', 9); pdf.cell(15, 7, "CIDADE", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(45, 7, self._c(self.ficha.get("cidade", "")), border=1, align='C')
        pdf.set_font("Arial", 'B', 9); pdf.cell(20, 7, "ESTADO", border=1, align='C')
        pdf.set_font("Arial", '', 9); pdf.cell(30, 7, self._c(self.ficha.get("estado", "")), border=1, align='C', ln=True)
        
        # 4. TABELA DE ORÇAMENTO
        pdf.ln(6)
        y_tab = pdf.get_y()
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(190, 6, "ORÇAMENTO", border=1, align='C', fill=True, ln=True)
        
        pdf.cell(15, 7, "ITEM", border=1, align='C', fill=True)
        pdf.cell(125, 7, "DESCRIÇÃO", border=1, align='C', fill=True)
        pdf.cell(20, 7, "QUANT.", border=1, align='C', fill=True)
        pdf.cell(30, 7, "VALOR", border=1, align='C', fill=True, ln=True)
        
        pdf.set_font("Arial", '', 9)
        contador = 1
        for item in self.itens:
            if item['tipo'] == "Ambiente":
                pdf.set_font("Arial", 'B', 10); pdf.set_text_color(0, 0, 255) # Azul para ambientes
                pdf.cell(15, 6, "", border='LRB', align='C')
                pdf.cell(125, 6, f"{self._c(item['descricao'])}", border='LRB', align='C')
                pdf.cell(20, 6, "", border='LRB', align='C')
                pdf.cell(30, 6, "", border='LRB', align='C', ln=True)
                pdf.set_text_color(0, 0, 0); pdf.set_font("Arial", '', 9)
            else:
                pdf.cell(15, 6, str(contador), border='LRB', align='C')
                pdf.cell(125, 6, f" {self._c(item['descricao'][:65])}", border='LRB', align='L')
                
                qtd = item['quantidade']
                qtd_str = str(int(qtd)) if qtd.is_integer() else f"{qtd}"
                pdf.cell(20, 6, qtd_str, border='LRB', align='C')
                pdf.cell(30, 6, f"R$ {item['valor_total']:,.2f}", border='LRB', align='R', ln=True)
                contador += 1

        # Linhas em branco para preencher a tabela visualmente
        linhas_restantes = 15 - len(self.itens)
        for i in range(max(0, linhas_restantes)):
            pdf.cell(15, 6, str(contador), border='LRB', align='C')
            pdf.cell(125, 6, "", border='LRB', align='L'); pdf.cell(20, 6, "", border='LRB', align='C'); pdf.cell(30, 6, "", border='LRB', align='C', ln=True)
            contador += 1

        # 5. RODAPÉ FINANCEIRO (ESTILO GRID EXCEL CONFORME IMAGEM)
        pdf.set_fill_color(225, 235, 245) # Azul acinzentado claro para labels
        pdf.set_font("Arial", 'B', 10)
        
        # Linha 1: SUBTOTAL e DESCONTO
        pdf.cell(40, 7, "SUBTOTAL", border=1, align='C', fill=True)
        pdf.set_font("Arial", 'B', 10) # Negrito no R$ e no Valor
        pdf.cell(15, 7, "R$", border=1, align='C')
        pdf.cell(70, 7, f"{self.subtotal:,.2f}", border=1, align='C')
        
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(35, 7, "DESCONTO", border=1, align='C', fill=True)
        pdf.set_font("Arial", 'B', 10)
        v_desc = f"{self.desconto:,.2f}" if self.desconto > 0 else ""
        pdf.cell(30, 7, v_desc, border=1, align='C', ln=True)
        
        # Linha 2: ACRÉSCIMO e TOTAL
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(40, 8, "ACRÉSCIMO", border=1, align='C', fill=True)
        pdf.set_font("Arial", 'B', 10)
        v_acr = f"{self.acrescimo:,.2f}" if self.acrescimo > 0 else ""
        pdf.cell(85, 8, v_acr, border=1, align='C')
        
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(35, 8, "TOTAL", border=1, align='C', fill=True)
        
        pdf.set_fill_color(255, 255, 0) # AMARELO VIBRANTE
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(30, 8, f"R$ {self.total:,.2f}", border=1, align='C', fill=True, ln=True)
        
        # 6. ASSINATURAS
        y_atual = pdf.get_y()
        if y_atual < 250: pdf.set_y(250) # Garante que as assinaturas fiquem no fundo
            
        pdf.set_line_width(0.3)
        pdf.cell(70, 5, "_"*38, align='C')
        pdf.cell(50, 5, "", align='C')
        pdf.cell(70, 5, "_"*38, align='C', ln=True)
        
        pdf.set_font("Arial", '', 10)
        pdf.cell(70, 6, self._c(self.emp.get('nome', 'EMISSOR'))[:35], align='C')
        pdf.cell(50, 6, "", align='C')
        pdf.cell(70, 6, self._c(self.cliente)[:35], align='C', ln=True)
        
        try:
            pdf.output(caminho_salvamento)
            logger.info(f"PDF gerado com sucesso: {caminho_salvamento}")
            return True
        except Exception as e:
            logger.error(f"Erro fatal ao gravar PDF: {e}")
            raise
