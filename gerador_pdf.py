import os
import sys
from fpdf import FPDF
from datetime import datetime, timedelta
from typing import Dict, List, Any, Optional
from logger_utils import logger

def _brl(valor: float) -> str:
    """Formata valor no padrão brasileiro (1.234,56), igual ao PDF da versão Web."""
    return f"{float(valor or 0):,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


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
                 empresa_dict: Optional[Dict[str, Any]] = None, orcamento_id: Optional[int] = None,
                 emitir_nf: bool = False, aliquota_nf: float = 6.0, valor_imposto_nf: float = 0.0):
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
        self.emitir_nf = emitir_nf
        self.aliquota_nf = aliquota_nf
        self.valor_imposto_nf = valor_imposto_nf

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
                pdf.cell(30, 5.5, f"R$ {_brl(item['valor_total'])}", border='LRB', align='R', ln=True)
                contador += 1

        # Linhas em branco para preencher a tabela visualmente
        linhas_restantes = 15 - len(self.itens)
        for i in range(max(0, linhas_restantes)):
            if pdf.get_y() > 286:
                break
            pdf.cell(15, 5.5, str(contador), border='LRB', align='C')
            pdf.cell(125, 5.5, "", border='LRB', align='L'); pdf.cell(20, 5.5, "", border='LRB', align='C'); pdf.cell(30, 5.5, "", border='LRB', align='C', ln=True)
            contador += 1

        # Nota de Nota Fiscal se aplicável
        if self.emitir_nf:
            if pdf.get_y() > 260: pdf.add_page()
            pdf.set_font("Arial", 'I', 8)
            pdf.set_text_color(80, 80, 80)
            pdf.cell(190, 4.5, self._c(f"* Este orçamento inclui emissão de Nota Fiscal (Alíquota de {self.aliquota_nf:.2f}%: R$ {_brl(self.valor_imposto_nf)})."), align='L', ln=True)
            pdf.set_text_color(0, 0, 0)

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
        pdf.cell(70, 6.5, _brl(self.subtotal), border=1, align='C')
        
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(35, 6.5, "DESCONTO", border=1, align='C', fill=True)
        pdf.set_font("Arial", 'B', 10)
        v_desc = _brl(self.desconto) if self.desconto > 0 else ""
        pdf.cell(30, 6.5, v_desc, border=1, align='C', ln=True)
        
        # Linha 2: ACRÉSCIMO e TOTAL
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(40, 7.5, "ACRÉSCIMO", border=1, align='C', fill=True)
        pdf.set_font("Arial", 'B', 10)
        v_acr = _brl(self.acrescimo) if self.acrescimo > 0 else ""
        pdf.cell(85, 7.5, v_acr, border=1, align='C')
        
        pdf.set_font("Arial", 'B', 10)
        pdf.cell(35, 7.5, "TOTAL", border=1, align='C', fill=True)
        
        pdf.set_fill_color(255, 255, 0) # AMARELO VIBRANTE
        pdf.set_font("Arial", 'B', 12)
        pdf.cell(30, 7.5, f"R$ {_brl(self.total)}", border=1, align='C', fill=True, ln=True)
        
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


CODE128_PATTERNS = [
    '212222', '222122', '222221', '121223', '121322', '131222', '122213', '122312', '132212', '221213',
    '221312', '231212', '112232', '122132', '122231', '113222', '123122', '123221', '223211', '221132',
    '221231', '213212', '223112', '312131', '311222', '321122', '321221', '312212', '322112', '322211',
    '212123', '212321', '232121', '111323', '131123', '131321', '112313', '132113', '132311', '211313',
    '231113', '231311', '112133', '112331', '132131', '113123', '113321', '133121', '313121', '211331',
    '231131', '213113', '213311', '213131', '311123', '311321', '331121', '312113', '312311', '332111',
    '314111', '221411', '431111', '111224', '111422', '121124', '121421', '141122', '141221', '112214',
    '112412', '122114', '122411', '142112', '142211', '241211', '221114', '413111', '241112', '134111',
    '111242', '121142', '121241', '114212', '124112', '124211', '411212', '421112', '421211', '212141',
    '214121', '412121', '111143', '111341', '131141', '114113', '114311', '411113', '411311', '113141',
    '114131', '311141', '411131', '211412', '211214', '211232'
]
STOP_PATTERN = '2331112'

def desenhar_codigo_barras_128(pdf, chave: str, x_centro: float, y: float, altura: float, largura_max: float = 69.0):
    digits = ''.join(filter(str.isdigit, str(chave))).zfill(44)[:44]
    checksum = 105
    encoded = [CODE128_PATTERNS[105]]
    for i in range(0, 44, 2):
        val = int(digits[i:i+2])
        checksum += val * ((i // 2) + 1)
        encoded.append(CODE128_PATTERNS[val])
    encoded.append(CODE128_PATTERNS[checksum % 103])
    encoded.append(STOP_PATTERN)
    pat = ''.join(encoded)
    total_units = sum(int(c) for c in pat)
    unit_w = largura_max / total_units
    start_x = x_centro - (largura_max / 2.0)
    pdf.set_fill_color(0, 0, 0)
    curr_x = start_x
    is_bar = True
    for c in pat:
        w_mod = int(c) * unit_w
        if is_bar:
            pdf.rect(curr_x, y, w_mod, altura, 'F')
        curr_x += w_mod
        is_bar = not is_bar


class GeradorPDFDanfe:
    def __init__(self, cliente: str, ficha_cliente: Optional[Dict[str, Any]], 
                 itens: List[Dict[str, Any]], total_servicos: float,
                 empresa_dict: Optional[Dict[str, Any]] = None, orcamento_id: Optional[int] = None,
                 aliquota_nf: float = 6.0, numero_nf: Optional[str] = None, chave_acesso: Optional[str] = None):
        self.cliente = cliente
        self.ficha = ficha_cliente if ficha_cliente else {}
        self.emp = empresa_dict or {}
        self.itens = itens
        self.total_servicos = total_servicos
        self.orcamento_id = orcamento_id or 1
        self.aliquota_nf = aliquota_nf
        
        num_raw = str(self.orcamento_id).zfill(9)
        self.numero_nf_fmt = f"{num_raw[:3]}.{num_raw[3:6]}.{num_raw[6:]}"
        self.numero_nf = numero_nf or self.numero_nf_fmt

        if not chave_acesso:
            dt = datetime.now().strftime("%y%m")
            cnpj_limpo = ''.join(filter(str.isdigit, str(self.emp.get('cnpj', '20807241000154')))).zfill(14)
            self.chave_acesso = f"53{dt}{cnpj_limpo}55001{num_raw[:9]}03070301"
        else:
            self.chave_acesso = chave_acesso
        self.valor_issqn = (self.total_servicos * self.aliquota_nf) / 100.0

    def _c(self, val: Any) -> str:
        if val is None: return ""
        text = str(val)
        try:
            return text.encode('latin-1', 'replace').decode('latin-1')
        except Exception:
            return text

    def _f(self, val: float) -> str:
        """Formata valor numérico para o padrão de moeda brasileiro (1.234,56)."""
        return f"{val:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")

    def gerar_arquivo(self, caminho_salvamento: str) -> bool:
        """Gera um PDF espelho no formato exato DANFE / NFS-e baseado no modelo PARK BOULEVARD."""
        pdf = FPDF(format='A4')
        pdf.set_margins(8, 6, 8)
        pdf.add_page()
        pdf.set_auto_page_break(auto=True, margin=5.5)

        # 1. TOPO RECEBIMENTO (CANHOTO)
        pdf.set_line_width(0.3)
        pdf.set_font("Arial", '', 5.5)
        pdf.rect(8, 6, 145, 12)
        pdf.set_xy(9, 7)
        pdf.cell(143, 3, self._c(f"RECEBEMOS DE {self.emp.get('nome', 'RAIMUNDO HILTON OLIVEIRA')} OS PRODUTOS/SERVIÇOS CONSTANTES DA NOTA FISCAL INDICADA AO LADO"))
        pdf.line(8, 11.5, 153, 11.5)
        pdf.line(50, 11.5, 50, 18)
        pdf.set_xy(9, 12.5); pdf.cell(40, 4, "DATA DE RECEBIMENTO", align='L')
        pdf.set_xy(51, 12.5); pdf.cell(100, 4, "IDENTIFICAÇÃO E ASSINATURA DO RECEBEDOR", align='L')

        pdf.rect(154, 6, 48, 12)
        pdf.set_xy(154, 7.5); pdf.set_font("Arial", 'B', 8)
        pdf.cell(48, 3, "NF-e", align='C')
        pdf.set_xy(154, 11); pdf.set_font("Arial", 'B', 9)
        pdf.cell(48, 4, self._c(f"Nº {self.numero_nf}"), align='C')
        pdf.set_xy(154, 15); pdf.set_font("Arial", '', 7)
        pdf.cell(48, 3, "SÉRIE: 1", align='C')

        # LINHA PONTILHADA DE DESTAQUE DO CANHOTO (Y = 19.5mm)
        pdf.set_line_width(0.2)
        pdf.dashed_line(8, 19.5, 202, 19.5, dash_length=1, space_length=1)

        # 2. EMITENTE E DANFE
        pdf.set_line_width(0.3)
        pdf.rect(8, 21, 85, 27)
        
        # Resolução do caminho da Logo
        if getattr(sys, 'frozen', False):
            base_dir = os.path.dirname(sys.executable)
            meipass = getattr(sys, '_MEIPASS', base_dir)
            caminho_logo = os.path.join(base_dir, "Logo.png")
            if not os.path.exists(caminho_logo):
                caminho_logo = os.path.join(meipass, "Logo.png")
        else:
            base_dir = os.path.dirname(os.path.abspath(__file__))
            caminho_logo = os.path.join(base_dir, "Logo.png")

        tem_logo = os.path.exists(caminho_logo)
        if tem_logo:
            try:
                pdf.image(caminho_logo, x=9.5, y=23, w=22)
            except Exception as e:
                logger.warning(f"Não foi possível desenhar logo no DANFE: {e}")
                tem_logo = False

        nome_emp = str(self.emp.get('nome') or 'RAIMUNDO HILTON OLIVEIRA')
        end1 = str(self.emp.get('end_linha1') or 'ST CHÁCARA 129, B - LOJA 04 - SETOR HABITACIONAL')
        end2 = str(self.emp.get('end_linha2') or '(VICENTE PIRES), BRASÍLIA, DF - CEP:72001-800')
        tel = str(self.emp.get('telefone') or '(61)99123-2518 / 99833-2518')
        end_txt = f"{end1}\n{end2}\nFone/Fax: Tel: {tel}"

        if tem_logo:
            pdf.set_xy(32, 22.5)
            pdf.set_font("Arial", 'B', 8.5); pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(60, 3.2, self._c(nome_emp), align='C')
            pdf.set_xy(32, 30.5)
            pdf.set_font("Arial", '', 6)
            pdf.multi_cell(60, 2.5, self._c(end_txt), align='C')
        else:
            pdf.set_xy(9, 22.5); pdf.set_font("Arial", 'B', 9); pdf.set_text_color(0, 0, 0)
            pdf.multi_cell(83, 3.5, self._c(nome_emp), align='C')
            pdf.set_font("Arial", '', 6.5)
            pdf.set_xy(9, 31)
            pdf.multi_cell(83, 2.8, self._c(end_txt), align='C')

        # DANFE central (X: 94, Y: 21, W: 32, H: 27)
        pdf.rect(94, 21, 32, 27)
        pdf.set_xy(94, 22); pdf.set_font("Arial", 'B', 11)
        pdf.cell(32, 4, "DANFE", align='C')
        pdf.set_xy(94, 26.5); pdf.set_font("Arial", '', 5.5)
        pdf.multi_cell(32, 2.2, self._c("Documento Auxiliar da Nota\nFiscal Eletrônica\n0 - Entrada\n1 - Saída"), align='C')
        
        pdf.rect(116, 32.5, 8, 4.5)
        pdf.set_xy(116, 32.5); pdf.set_font("Arial", 'B', 9)
        pdf.cell(8, 4.5, "1", align='C')
        
        pdf.set_xy(94, 38); pdf.set_font("Arial", 'B', 8)
        pdf.cell(32, 2.8, self._c(f"Nº {self.numero_nf}"), align='C')
        pdf.set_xy(94, 41); pdf.set_font("Arial", '', 6.5)
        pdf.cell(32, 2.8, "SÉRIE: 1", align='C')
        pdf.set_xy(94, 44); pdf.cell(32, 2.8, "Página 1 de 1", align='C')

        # Controle do Fisco, Código de Barras & Chave de Acesso (X: 127, Y: 21, W: 75, H: 27)
        pdf.rect(127, 21, 75, 27)
        pdf.set_xy(128, 21.8); pdf.set_font("Arial", '', 4.8)
        pdf.cell(73, 2.2, "CONTROLE DO FISCO")

        # Desenha o Código de Barras Code 128 (Y: 24.2 a 30.7, H: 6.5mm)
        desenhar_codigo_barras_128(pdf, self.chave_acesso, x_centro=164.5, y=24.2, altura=6.5, largura_max=69.0)

        # Retângulo interno para CHAVE DE ACESSO
        pdf.rect(129, 31.5, 71, 7.2)
        pdf.set_xy(130, 31.8); pdf.set_font("Arial", '', 4.8)
        pdf.cell(69, 2.0, "CHAVE DE ACESSO")
        pdf.set_xy(129, 34.5); pdf.set_font("Arial", 'B', 7.0)
        c = self.chave_acesso
        c_fmt = " ".join([c[i:i+4] for i in range(0, len(c), 4)])
        pdf.cell(71, 3.5, c_fmt, align='C')
        
        pdf.set_xy(128, 39.5); pdf.set_font("Times", '', 5.5)
        pdf.multi_cell(73, 2.3, self._c("Consulta de autenticidade no portal nacional da\nNF-e www.nfe.fazenda.gov.br/portal ou no site\nda Sefaz Autorizadora"), align='C')

        # 3. NATUREZA DA OPERAÇÃO (Y: 49, H: 10)
        pdf.rect(8, 49, 194, 10)
        pdf.line(8, 54, 202, 54)
        
        # Row 1 divider at X=124: NATUREZA DA OPERAÇÃO | PROTOCOLO DE AUTORIZAÇÃO DE USO
        pdf.line(124, 49, 124, 54)
        pdf.set_xy(9, 49.5); pdf.set_font("Arial", '', 5); pdf.cell(113, 2.2, self._c("NATUREZA DA OPERAÇÃO"))
        pdf.set_xy(9, 51.5); pdf.set_font("Arial", 'B', 7.5); pdf.cell(113, 2.5, self._c("PRESTAÇÃO DE SERVIÇO"))

        data_prot = datetime.now().strftime("%d/%m/%Y %H:%M")
        pdf.set_xy(125, 49.5); pdf.set_font("Arial", '', 5); pdf.cell(75, 2.2, self._c("PROTOCOLO DE AUTORIZAÇÃO DE USO"))
        pdf.set_xy(125, 51.5); pdf.set_font("Arial", 'B', 7.5); pdf.cell(75, 2.5, f"353220016175471 - {data_prot}", align='C')

        # Row 2 dividers at X=72 and X=124: INSCRIÇÃO ESTADUAL | INSCRIÇÃO ESTADUAL DO SUBST. TRIB. | CNPJ/CPF
        pdf.line(72, 54, 72, 59)
        pdf.line(124, 54, 124, 59)

        cnpj_emp = str(self.emp.get('cnpj') or '20.807.241/0001-54')
        cnpj_emp_limpo = cnpj_emp.replace('CNPJ:', '').strip()

        ie_emp = str(self.emp.get('inscricao_estadual') or '0771984200111').replace('.', '').replace('/', '').replace('-', '')
        pdf.set_xy(9, 54.5); pdf.set_font("Arial", '', 5); pdf.cell(61, 2.2, self._c("INSCRIÇÃO ESTADUAL"))
        pdf.set_xy(9, 56.5); pdf.set_font("Arial", '', 7); pdf.cell(61, 2.5, self._c(ie_emp))

        pdf.set_xy(73, 54.5); pdf.set_font("Arial", '', 5); pdf.cell(49, 2.2, self._c("INSCRIÇÃO ESTADUAL DO SUBST. TRIB."))

        pdf.set_xy(125, 54.5); pdf.set_font("Arial", '', 5); pdf.cell(75, 2.2, "CNPJ / CPF")
        pdf.set_xy(125, 56.5); pdf.set_font("Arial", 'B', 7.5); pdf.cell(75, 2.5, self._c(cnpj_emp_limpo))

        # 4. DESTINATÁRIO / REMETENTE (Y: 60, H: 22)
        pdf.set_y(60)
        pdf.set_font("Arial", 'B', 6); pdf.cell(194, 3, "DESTINATÁRIO/REMETENTE", ln=True)
        pdf.rect(8, 63, 194, 19)
        pdf.line(8, 69.3, 202, 69.3); pdf.line(8, 75.6, 202, 75.6)
        
        # Linhas verticais específicas por linha do Destinatário
        # Linha 1: X=135, X=168
        pdf.line(135, 63, 135, 69.3)
        pdf.line(168, 63, 168, 69.3)
        # Linha 2: X=100, X=142, X=168
        pdf.line(100, 69.3, 100, 75.6)
        pdf.line(142, 69.3, 142, 75.6)
        pdf.line(168, 69.3, 168, 75.6)
        # Linha 3: X=88, X=124, X=138, X=168
        pdf.line(88, 75.6, 88, 82)
        pdf.line(124, 75.6, 124, 82)
        pdf.line(138, 75.6, 138, 82)
        pdf.line(168, 75.6, 168, 82)

        cli_nome_raw = (self.ficha.get('nome') if self.ficha else None) or self.cliente or ''
        cli_nome_limpo = str(cli_nome_raw).replace(" _ ", " - ").strip()
        dt_atual = datetime.now().strftime("%d/%m/%Y")
        hr_atual = datetime.now().strftime("%H:%M")

        pdf.set_xy(9, 63.5); pdf.set_font("Arial", '', 5); pdf.cell(125, 2.5, "NOME/RAZÃO SOCIAL")
        pdf.set_xy(9, 66); pdf.set_font("Arial", 'B', 7); pdf.cell(125, 3, self._c(cli_nome_limpo))
        pdf.set_xy(136, 63.5); pdf.set_font("Arial", '', 5); pdf.cell(31, 2.5, "CNPJ/CPF")
        pdf.set_xy(136, 66); pdf.set_font("Arial", '', 7); pdf.cell(31, 3, self._c(str(self.ficha.get('cpf_cnpj') or '')))
        pdf.set_xy(169, 63.5); pdf.set_font("Arial", '', 5); pdf.cell(32, 2.5, "DATA DA EMISSÃO")
        pdf.set_xy(169, 66); pdf.set_font("Arial", '', 7); pdf.cell(32, 3, dt_atual)

        pdf.set_xy(9, 69.8); pdf.set_font("Arial", '', 5); pdf.cell(90, 2.5, "ENDEREÇO")
        pdf.set_xy(9, 72.3); pdf.set_font("Arial", '', 7); pdf.cell(90, 3, self._c(str(self.ficha.get('endereco') or '')))
        pdf.set_xy(101, 69.8); pdf.set_font("Arial", '', 5); pdf.cell(40, 2.5, "BAIRRO/DISTRITO")
        pdf.set_xy(101, 72.3); pdf.set_font("Arial", '', 7); pdf.cell(40, 3, self._c(str(self.ficha.get('bairro') or '')))
        pdf.set_xy(143, 69.8); pdf.set_font("Arial", '', 5); pdf.cell(24, 2.5, "CEP")
        pdf.set_xy(143, 72.3); pdf.set_font("Arial", '', 7); pdf.cell(24, 3, self._c(str(self.ficha.get('cep') or '')))
        pdf.set_xy(169, 69.8); pdf.set_font("Arial", '', 5); pdf.cell(32, 2.5, "DATA DE ENTRADA/SAÍDA")
        pdf.set_xy(169, 72.3); pdf.set_font("Arial", '', 7); pdf.cell(32, 3, dt_atual)

        pdf.set_xy(9, 76.1); pdf.set_font("Arial", '', 5); pdf.cell(78, 2.5, "MUNÍCIPIO")
        pdf.set_xy(9, 78.6); pdf.set_font("Arial", '', 7); pdf.cell(78, 3, self._c(str(self.ficha.get('cidade') or 'BRASÍLIA')))
        pdf.set_xy(89, 76.1); pdf.set_font("Arial", '', 5); pdf.cell(34, 2.5, "FONE/FAX")
        pdf.set_xy(89, 78.6); pdf.set_font("Arial", '', 7); pdf.cell(34, 3, self._c(str(self.ficha.get('telefone') or '')))
        pdf.set_xy(125, 76.1); pdf.set_font("Arial", '', 5); pdf.cell(12, 2.5, "UF")
        pdf.set_xy(125, 78.6); pdf.set_font("Arial", '', 7); pdf.cell(12, 3, self._c(self.ficha.get('estado', 'DF')))
        pdf.set_xy(139, 76.1); pdf.set_font("Arial", '', 5); pdf.cell(28, 2.5, "INSCRIÇÃO ESTADUAL")
        pdf.set_xy(169, 76.1); pdf.set_font("Arial", '', 5); pdf.cell(32, 2.5, "HORA DE ENTRADA/SAÍDA")
        pdf.set_xy(169, 78.6); pdf.set_font("Arial", '', 7); pdf.cell(32, 3, hr_atual)

        # 5. FATURA (Y: 83, H: 8.5)
        pdf.set_y(83)
        pdf.set_font("Arial", 'B', 6); pdf.cell(194, 3, "FATURA", ln=True)
        pdf.rect(8, 85.5, 194, 6)
        pdf.set_xy(9, 87); pdf.set_font("Arial", '', 6.5)
        pdf.cell(192, 3, self._c(f"/ Num.: {self.orcamento_id} / V. Orig.: {self._f(self.total_servicos)} / V. Desc.: 0,00 / V. Liq.: {self._f(self.total_servicos)}"))

        # 6. CÁLCULO DO IMPOSTO (Y: 92.5) — 2 Linhas conforme DANFE oficial
        pdf.set_y(92.5)
        pdf.set_font("Arial", 'B', 6); pdf.cell(194, 3, self._c("CÁLCULO DO IMPOSTO"), ln=True)
        pdf.rect(8, 95.5, 194, 13)
        pdf.line(8, 102, 202, 102)
        # Row 1: 5 colunas (verticais apenas na Row 1)
        w_col = 194 / 5.0
        for i in range(1, 5):
            pdf.line(8 + i*w_col, 95.5, 8 + i*w_col, 102)
        headers_imp = [self._c("BASE DE CÁLCULO DO ICMS"), self._c("VALOR DO ICMS"), self._c("BASE DE CÁLCULO ICMS ST"), self._c("VALOR DO ICMS ST"), "VALOR TOTAL DOS PRODUTOS"]
        vals_imp = ["0,00", "0,00", "0,00", "0,00", "0,00"]
        for i in range(5):
            pdf.set_xy(9 + i*w_col, 96); pdf.set_font("Arial", '', 5); pdf.cell(w_col-2, 2.5, headers_imp[i])
            pdf.set_xy(9 + i*w_col, 98.5); pdf.set_font("Arial", '', 7); pdf.cell(w_col-2, 3, vals_imp[i], align='R')
        # Row 2: 6 colunas (verticais apenas na Row 2)
        w_col2 = 194 / 6.0
        for i in range(1, 6):
            pdf.line(8 + i*w_col2, 102, 8 + i*w_col2, 108.5)
        headers_imp2 = ["VALOR DO FRETE", "VALOR DO SEGURO", "DESCONTO", self._c("OUTRAS DESPESAS ACESSÓRIAS"), "VALOR DO IPI", "VALOR TOTAL DA NOTA"]
        vals_imp2 = ["0,00", "0,00", "0,00", "0,00", "0,00", self._f(self.total_servicos)]
        for i in range(6):
            pdf.set_xy(9 + i*w_col2, 102.5); pdf.set_font("Arial", '', 5); pdf.cell(w_col2-2, 2.5, headers_imp2[i])
            pdf.set_xy(9 + i*w_col2, 105); pdf.set_font("Arial", '', 7); pdf.cell(w_col2-2, 3, vals_imp2[i], align='R')

        # 7. TRANSPORTADOR/VOLUMES TRANSPORTADOS (Y: 110)
        pdf.set_xy(8, 110)
        pdf.set_font("Arial", 'B', 6); pdf.cell(194, 3, "TRANSPORTADOR/VOLUMES TRANSPORTADOS", ln=True)
        pdf.rect(8, 113, 194, 18)
        pdf.line(8, 119, 202, 119)
        pdf.line(8, 125, 202, 125)
        # Row 1 verticals: RAZÃO SOCIAL | FRETE POR CONTA | CÓDIGO ANTT | PLACA VEÍCULO | UF | CNPJ/CPF
        for x in [63, 98, 123, 153, 168]:
            pdf.line(x, 113, x, 119)
        pdf.set_xy(9, 113.5); pdf.set_font("Arial", '', 5); pdf.cell(53, 2.5, self._c("RAZÃO SOCIAL"))
        pdf.set_xy(64, 113.5); pdf.set_font("Arial", '', 5); pdf.cell(33, 2.5, "FRETE POR CONTA")
        pdf.set_xy(64, 116); pdf.set_font("Arial", '', 7); pdf.cell(33, 3, "9 - Sem Frete")
        pdf.set_xy(99, 113.5); pdf.set_font("Arial", '', 5); pdf.cell(23, 2.5, self._c("CÓDIGO ANTT"))
        pdf.set_xy(124, 113.5); pdf.set_font("Arial", '', 5); pdf.cell(28, 2.5, self._c("PLACA DO VEÍCULO"))
        pdf.set_xy(154, 113.5); pdf.set_font("Arial", '', 5); pdf.cell(13, 2.5, "UF")
        pdf.set_xy(169, 113.5); pdf.set_font("Arial", '', 5); pdf.cell(32, 2.5, "CNPJ/CPF")
        # Row 2 verticals: ENDEREÇO | MUNICÍPIO | UF | INSCRIÇÃO ESTADUAL
        for x in [108, 163, 178]:
            pdf.line(x, 119, x, 125)
        pdf.set_xy(9, 119.5); pdf.set_font("Arial", '', 5); pdf.cell(98, 2.5, self._c("ENDEREÇO"))
        pdf.set_xy(109, 119.5); pdf.set_font("Arial", '', 5); pdf.cell(53, 2.5, self._c("MUNICÍPIO"))
        pdf.set_xy(164, 119.5); pdf.set_font("Arial", '', 5); pdf.cell(13, 2.5, "UF")
        pdf.set_xy(179, 119.5); pdf.set_font("Arial", '', 5); pdf.cell(22, 2.5, self._c("INSCRIÇÃO ESTADUAL"))
        # Row 3 verticals: QUANTIDADE | ESPÉCIE | MARCA | NUMERAÇÃO | PESO BRUTO | PESO LÍQUIDO
        w_r3 = 194 / 6.0
        for i in range(1, 6):
            pdf.line(8 + i*w_r3, 125, 8 + i*w_r3, 131)
        for i, lbl in enumerate(["QUANTIDADE", self._c("ESPÉCIE"), "MARCA", self._c("NUMERAÇÃO"), "PESO BRUTO", self._c("PESO LÍQUIDO")]):
            pdf.set_xy(9 + i*w_r3, 125.5); pdf.set_font("Arial", '', 5); pdf.cell(w_r3-2, 2.5, lbl)

        # 8. DADOS DO PRODUTO / SERVIÇO (Y: 132)
        pdf.set_y(132)
        pdf.set_font("Arial", 'B', 6); pdf.cell(194, 3, self._c("DADOS DO PRODUTO/SERVIÇO"), ln=True)

        y_tbl = 135
        # 14 colunas calibradas para exatamente 194mm (X: 8 a 202)
        # 10 + 52 + 11 + 7 + 9 + 8 + 12 + 15 + 16 + 11 + 11 + 10 + 11 + 11 = 194mm
        cw = [10, 52, 11, 7, 9, 8, 12, 15, 16, 11, 11, 10, 11, 11]
        cl = ["CÓDIGO", self._c("DESCRIÇÃO DO PRODUTO/SERVIÇO"), "NCM/SH", "CST", "CFOP",
              "UNID.", "QTD.", "VLR. UNIT.", "VLR. TOTAL", "BC ICMS", "VLR. ICMS", "VLR. IPI", "ALÍQ.\nICMS", "ALÍQ.\nIPI"]
        pdf.set_fill_color(240, 240, 240)
        pdf.set_font("Arial", 'B', 4.5)
        cx = 8
        for w, label in zip(cw, cl):
            pdf.rect(cx, y_tbl, w, 5, 'FD')
            if '\n' in label:
                parts = label.split('\n')
                pdf.set_xy(cx, y_tbl + 0.5); pdf.cell(w, 2, parts[0], align='C')
                pdf.set_xy(cx, y_tbl + 2.5); pdf.cell(w, 2, parts[1], align='C')
            else:
                pdf.set_xy(cx, y_tbl + 1.2); pdf.cell(w, 2.5, label, align='C')
            cx += w

        pdf.set_font("Arial", '', 6.5)
        contador = 112
        y_curr = y_tbl + 5
        for item in self.itens:
            if item.get('tipo') == 'Ambiente':
                continue
            if y_curr > 240:
                pdf.add_page()
                y_curr = 10

            qtd_num = float(item.get('quantidade', 1))
            qtd_str = f"{qtd_num:.4f}".replace('.', ',')
            v_unit = float(item.get('valor_unitario', 0))
            v_unit_str = f"{v_unit:.4f}".replace('.', ',')
            v_tot = float(item.get('valor_total', 0))

            vals = [str(contador), self._c(item['descricao'][:40]), "00", "", "5933", "UN",
                    qtd_str, v_unit_str, self._f(v_tot), "", "", "", "", ""]
            aligns = ['C', 'L', 'C', 'C', 'C', 'C', 'R', 'R', 'R', 'R', 'R', 'R', 'C', 'C']

            cx = 8
            for w, val, al in zip(cw, vals, aligns):
                pdf.rect(cx, y_curr, w, 5)
                pad = 1 if al == 'L' else 0
                rpad = 1 if al == 'R' else 0
                pdf.set_xy(cx + pad, y_curr + 1)
                pdf.cell(w - pad - rpad, 3, val, align=al)
                cx += w

            y_curr += 5
            contador += 1

        # 9. CÁLCULO DO ISSQN (Posicionado no rodapé da folha como no modelo original)
        y_iss = max(y_curr + 4, 246)
        if y_curr > 240:
            pdf.add_page()
            y_iss = 246
        
        pdf.set_xy(8, y_iss); pdf.set_font("Arial", 'B', 6); pdf.cell(194, 3, self._c("CÁLCULO DO ISSQN"), ln=True)
        y_iss_box = y_iss + 3
        pdf.rect(8, y_iss_box, 194, 9)
        pdf.line(56, y_iss_box, 56, y_iss_box+9)
        pdf.line(105, y_iss_box, 105, y_iss_box+9)
        pdf.line(154, y_iss_box, 154, y_iss_box+9)

        im_emp = str(self.emp.get('inscricao_municipal') or '0771984200111').replace('.', '').replace('/', '').replace('-', '')
        pdf.set_xy(9, y_iss_box+1); pdf.set_font("Arial", '', 5); pdf.cell(46, 2.5, self._c("INSCRIÇÃO MUNICIPAL"))
        pdf.set_xy(9, y_iss_box+4); pdf.set_font("Arial", '', 7); pdf.cell(46, 3, self._c(im_emp))
        
        pdf.set_xy(57, y_iss_box+1); pdf.set_font("Arial", '', 5); pdf.cell(47, 2.5, "VALOR TOTAL DOS SERVIÇOS")
        pdf.set_xy(57, y_iss_box+4); pdf.set_font("Arial", 'B', 7); pdf.cell(46, 3, self._f(self.total_servicos), align='R')

        pdf.set_xy(106, y_iss_box+1); pdf.set_font("Arial", '', 5); pdf.cell(47, 2.5, self._c("BASE DE CÁLCULO DO ISSQN"))
        pdf.set_xy(106, y_iss_box+4); pdf.set_font("Arial", 'B', 7); pdf.cell(46, 3, self._f(self.total_servicos), align='R')

        pdf.set_xy(155, y_iss_box+1); pdf.set_font("Arial", '', 5); pdf.cell(46, 2.5, "VALOR DO ISSQN")
        pdf.set_xy(155, y_iss_box+4); pdf.set_font("Arial", 'B', 7); pdf.cell(45, 3, self._f(self.valor_issqn), align='R')

        # 10. DADOS ADICIONAIS (Ocupa o espaço restante até o final da folha)
        y_add = y_iss_box + 11
        pdf.set_xy(8, y_add); pdf.set_font("Arial", 'B', 6); pdf.cell(194, 3, "DADOS ADICIONAIS", ln=True)
        y_add_box = y_add + 3
        pdf.rect(8, y_add_box, 194, 26)
        pdf.line(105, y_add_box, 105, y_add_box + 26)
        
        pdf.set_xy(9, y_add_box+1); pdf.set_font("Arial", '', 5); pdf.cell(95, 2.5, "INFORMAÇÕES COMPLEMENTARES")
        pdf.set_xy(9, y_add_box+4); pdf.set_font("Arial", '', 6.5)
        pdf.multi_cell(95, 3, self._c(f"* SERVIÇOS DE MANUTENÇÃO E INSTALAÇÃO ELÉTRICA\nTotal aproximado de tributos federais, estaduais e municipais: {self._f(self.valor_issqn)}"))

        pdf.set_xy(106, y_add_box+1); pdf.set_font("Arial", '', 5); pdf.cell(95, 2.5, "RESERVADO AO FISCO")

        pdf.output(caminho_salvamento)
        logger.info(f"PDF DANFE gerado com sucesso: {caminho_salvamento}")
        return True
