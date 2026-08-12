import { jsPDF } from 'jspdf';
import { criarLogger } from '@/lib/logger';
import type { ItemOrcamento, EmpresaConfig } from '@/lib/types';

const log = criarLogger('PDFService');

interface DadosPDF {
  cliente: string;
  fichaCliente: Record<string, string>;
  itens: ItemOrcamento[];
  maoDeObra: number;
  material: number;
  subtotal: number;
  desconto: number;
  acrescimo: number;
  total: number;
  empresa: EmpresaConfig;
  orcamentoId?: number | string;
}

function formatarBRL(valor: number): string {
  return valor.toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function carregarLogo(): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new window.Image();
    img.src = '/Logo.png';
    img.onload = () => resolve(img);
    img.onerror = (e) => reject(e);
  });
}

/**
 * Gera e dispara o download de um PDF de orçamento no browser.
 * Reproduz fielmente o layout do gerador_pdf.py original.
 */
export async function gerarPDFOrcamento(dados: DadosPDF): Promise<void> {
  try {
    const pdf = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' });
    const emp = dados.empresa;
    const ficha = dados.fichaCliente;
    const idOrc = dados.orcamentoId ?? 'AUTO';

    // === 1. CABEÇALHO ===
    pdf.setDrawColor(0);
    pdf.setLineWidth(0.6);
    pdf.rect(10, 6, 190, 33);
    pdf.setLineWidth(0.2);

    // Logo
    try {
      const imgLogo = await carregarLogo();
      pdf.addImage(imgLogo, 'PNG', 15, 11, 55, 23);
    } catch (e) {
      pdf.setFont('helvetica', 'bold');
      pdf.setFontSize(8);
      pdf.text('[ LOGO ]', 42, 22, { align: 'center' });
    }

    // Dados da empresa
    pdf.setFontSize(12);
    pdf.setTextColor(180, 0, 0);
    pdf.text(emp.nome ?? 'NOME DA EMPRESA', 135, 13, { align: 'center' });

    pdf.setTextColor(0, 0, 0);
    pdf.setFontSize(9);
    pdf.setFont('helvetica', 'bold');
    pdf.text(emp.cnpj ?? '', 135, 18, { align: 'center' });

    pdf.setFont('helvetica', 'normal');
    pdf.setFontSize(8.5);
    const linhasEmp = [emp.end_linha1, emp.end_linha2, emp.telefone, emp.email].filter(Boolean);
    let yEmp = 22;
    for (const linha of linhasEmp) {
      pdf.text(linha ?? '', 135, yEmp, { align: 'center' });
      yEmp += 4;
    }

    // === 2. DATAS E ID ===
    const hoje = new Date();
    const validade = new Date(hoje);
    validade.setDate(validade.getDate() + 30);

    const strHoje = hoje.toLocaleDateString('pt-BR');
    const strVal = validade.toLocaleDateString('pt-BR');

    pdf.setLineWidth(0.6);
    pdf.rect(10, 41, 190, 7);
    pdf.setLineWidth(0.2);

    pdf.setFontSize(10);
    pdf.setFont('helvetica', 'bold');

    let xPos = 10;
    const campos = [
      { label: 'Orçamento nº:', valor: String(idOrc), wLabel: 30, wValor: 20 },
      { label: 'Emitido em:', valor: strHoje, wLabel: 30, wValor: 35 },
      { label: 'Válido até:', valor: strVal, wLabel: 30, wValor: 45 },
    ];

    for (const campo of campos) {
      pdf.setFont('helvetica', 'bold');
      pdf.text(campo.label, xPos + campo.wLabel / 2, 45.8, { align: 'center' });
      pdf.line(xPos + campo.wLabel, 41, xPos + campo.wLabel, 48);
      xPos += campo.wLabel;
      pdf.setFont('helvetica', 'normal');
      pdf.text(campo.valor, xPos + campo.wValor / 2, 45.8, { align: 'center' });
      if (campo.valor !== strVal) pdf.line(xPos + campo.wValor, 41, xPos + campo.wValor, 48);
      xPos += campo.wValor;
    }

    // === 3. DADOS DO CLIENTE ===
    let yCliente = 50;
    pdf.setLineWidth(0.6);
    pdf.rect(10, yCliente, 190, 38.5);
    pdf.setLineWidth(0.2);

    pdf.setFillColor(186, 213, 234);
    pdf.setFont('helvetica', 'bold');
    pdf.setFontSize(10);
    pdf.rect(10, yCliente, 190, 5.5, 'FD');
    pdf.text('CLIENTE', 105, yCliente + 4, { align: 'center' });
    yCliente += 5.5;

    type CelulaLabel = { tipo: 'label'; texto: string; w: number };
    type CelulaValor = { tipo: 'valor'; texto: string; w: number };
    type CelulaPDF = CelulaLabel | CelulaValor;

    const linhasCliente: CelulaPDF[][] = [
      [{ tipo: 'label', texto: 'NOME', w: 35 }, { tipo: 'valor', texto: ficha.nome ?? dados.cliente, w: 155 }],
      [
        { tipo: 'label', texto: 'TELEFONE', w: 35 }, { tipo: 'valor', texto: ficha.telefone ?? '', w: 35 },
        { tipo: 'label', texto: 'E-MAIL', w: 25 }, { tipo: 'valor', texto: ficha.email ?? '', w: 95 },
      ],
      [{ tipo: 'label', texto: 'CPF/CNPJ', w: 35 }, { tipo: 'valor', texto: ficha.cpf_cnpj ?? '', w: 155 }],
      [
        { tipo: 'label', texto: 'ENDEREÇO', w: 35 }, { tipo: 'valor', texto: ficha.endereco ?? '', w: 115 },
        { tipo: 'label', texto: 'CEP', w: 15 }, { tipo: 'valor', texto: ficha.cep ?? '', w: 25 },
      ],
      [
        { tipo: 'label', texto: 'BAIRRO', w: 35 }, { tipo: 'valor', texto: ficha.bairro ?? '', w: 45 },
        { tipo: 'label', texto: 'CIDADE', w: 15 }, { tipo: 'valor', texto: ficha.cidade ?? '', w: 45 },
        { tipo: 'label', texto: 'ESTADO', w: 20 }, { tipo: 'valor', texto: ficha.estado ?? '', w: 30 },
      ],
    ];

    for (const linha of linhasCliente) {
      let x = 10;
      for (const celula of linha) {
        if (celula.tipo === 'label') {
          pdf.setFont('helvetica', 'bold');
          pdf.setFontSize(9);
          pdf.rect(x, yCliente, celula.w, 6.6);
          pdf.text(celula.texto, x + celula.w / 2, yCliente + 4.5, { align: 'center' });
        } else {
          pdf.setFont('helvetica', 'normal');
          pdf.setFontSize(9);
          pdf.rect(x, yCliente, celula.w, 6.6);
          pdf.text(celula.texto.substring(0, 45), x + 2, yCliente + 4.5);
        }
        x += celula.w;
      }
      yCliente += 6.6;
    }

    // === 4. TABELA DE ITENS ===
    let yTab = yCliente + 4;
    pdf.setFillColor(186, 213, 234);
    pdf.setFont('helvetica', 'bold');
    pdf.setFontSize(10);
    pdf.rect(10, yTab, 190, 5.5, 'FD');
    pdf.text('ORÇAMENTO', 105, yTab + 4, { align: 'center' });
    yTab += 5.5;

    const colsHeader = [
      { label: 'ITEM', w: 15 },
      { label: 'DESCRIÇÃO', w: 125 },
      { label: 'QUANT.', w: 20 },
      { label: 'VALOR', w: 30 },
    ];

    let xH = 10;
    pdf.setFont('helvetica', 'normal');
    for (const col of colsHeader) {
      pdf.setFillColor(186, 213, 234);
      pdf.rect(xH, yTab, col.w, 6.5, 'FD');
      pdf.text(col.label, xH + col.w / 2, yTab + 4.5, { align: 'center' });
      xH += col.w;
    }
    yTab += 6.5;

    pdf.setFontSize(9);
    let contador = 1;

    // Função utilitária para desenhar o cabeçalho de novas páginas da tabela
    const desenharCabecalhoSeguintes = () => {
      pdf.addPage();
      pdf.setFont('helvetica', 'bold');
      pdf.setFontSize(8);
      pdf.setTextColor(120, 120, 120);
      pdf.text(`EletroArte - Orçamento nº ${idOrc}`, 10, 6);
      pdf.text(`Página ${pdf.getNumberOfPages()}`, 200, 6, { align: 'right' });
      
      let yNew = 9.5;
      pdf.setTextColor(0, 0, 0);
      pdf.setFontSize(10);
      let xH2 = 10;
      for (const col of colsHeader) {
        pdf.setFillColor(186, 213, 234);
        pdf.rect(xH2, yNew, col.w, 6.5, 'FD');
        pdf.text(col.label, xH2 + col.w / 2, yNew + 4.5, { align: 'center' });
        xH2 += col.w;
      }
      return yNew + 6.5;
    };

    for (const item of dados.itens) {
      // Quebra de página automática baseada em margem otimizada de 286mm (5.5mm da base)
      if (yTab > 286) {
        yTab = desenharCabecalhoSeguintes();
        pdf.setFontSize(9);
      }

      if (item.tipo === 'Ambiente') {
        // Evita cabeçalho de ambiente órfão no final da folha (276mm)
        if (yTab > 276) {
          yTab = desenharCabecalhoSeguintes();
        }
        pdf.setFont('helvetica', 'bold');
        pdf.setTextColor(0, 0, 255);
        pdf.rect(10, yTab, 15, 5.5); pdf.rect(25, yTab, 125, 5.5);
        pdf.rect(150, yTab, 20, 5.5); pdf.rect(170, yTab, 30, 5.5);
        pdf.text(item.descricao, 72, yTab + 4, { align: 'center' });
        pdf.setTextColor(0, 0, 0);
        pdf.setFont('helvetica', 'normal');
      } else {
        pdf.setFont('helvetica', 'normal');
        pdf.rect(10, yTab, 15, 5.5); pdf.rect(25, yTab, 125, 5.5);
        pdf.rect(150, yTab, 20, 5.5); pdf.rect(170, yTab, 30, 5.5);
        pdf.text(String(contador), 17.5, yTab + 4, { align: 'center' });
        pdf.text(` ${item.descricao.substring(0, 65)}`, 27, yTab + 4);
        const qtdStr = Number.isInteger(item.quantidade) ? String(item.quantidade) : String(item.quantidade);
        pdf.text(qtdStr, 160, yTab + 4, { align: 'center' });
        pdf.text(`R$ ${formatarBRL(item.valor_total)}`, 198, yTab + 4, { align: 'right' });
        contador++;
      }
      yTab += 5.5;
    }

    // Linhas em branco para preencher visualmente
    const linhasRestantes = Math.max(0, 15 - dados.itens.length);
    for (let i = 0; i < linhasRestantes; i++) {
      if (yTab > 286) break;
      pdf.rect(10, yTab, 15, 5.5); pdf.rect(25, yTab, 125, 5.5);
      pdf.rect(150, yTab, 20, 5.5); pdf.rect(170, yTab, 30, 5.5);
      pdf.text(String(contador), 17.5, yTab + 4, { align: 'center' });
      contador++;
      yTab += 5.5;
    }

    // Verifica se cabe o rodapé financeiro (14mm) + respiro (4mm) + assinaturas (12mm) -> até 291mm
    if (yTab > 262) {
      yTab = desenharCabecalhoSeguintes();
    }

    // === 5. RODAPÉ FINANCEIRO ===
    pdf.setFillColor(225, 235, 245);
    pdf.setFont('helvetica', 'normal');
    pdf.setFontSize(10);

    // Linha 1: SUBTOTAL + DESCONTO
    pdf.rect(10, yTab, 40, 6.5, 'FD');
    pdf.text('SUBTOTAL', 30, yTab + 4.5, { align: 'center' });
    pdf.rect(50, yTab, 15, 6.5);
    pdf.text('R$', 57.5, yTab + 4.5, { align: 'center' });
    pdf.rect(65, yTab, 70, 6.5);
    pdf.text(formatarBRL(dados.subtotal), 100, yTab + 4.5, { align: 'center' });
    pdf.setFillColor(225, 235, 245);
    pdf.rect(135, yTab, 35, 6.5, 'FD');
    pdf.text('DESCONTO', 152.5, yTab + 4.5, { align: 'center' });
    pdf.rect(170, yTab, 30, 6.5);
    if (dados.desconto > 0) pdf.text(formatarBRL(dados.desconto), 185, yTab + 4.5, { align: 'center' });
    yTab += 6.5;

    // Linha 2: ACRÉSCIMO + TOTAL
    pdf.setFillColor(225, 235, 245);
    pdf.rect(10, yTab, 40, 7.5, 'FD');
    pdf.text('ACRÉSCIMO', 30, yTab + 5, { align: 'center' });
    pdf.rect(50, yTab, 85, 7.5);
    if (dados.acrescimo > 0) pdf.text(formatarBRL(dados.acrescimo), 92.5, yTab + 5, { align: 'center' });
    pdf.setFillColor(225, 235, 245);
    pdf.rect(135, yTab, 35, 7.5, 'FD');
    pdf.text('TOTAL', 152.5, yTab + 5, { align: 'center' });
    pdf.setFillColor(255, 255, 0);
    pdf.setFontSize(12);
    pdf.setFont('helvetica', 'normal');
    pdf.rect(170, yTab, 30, 7.5, 'FD');
    pdf.text(`R$ ${formatarBRL(dados.total)}`, 185, yTab + 5, { align: 'center' });

    // === 6. ASSINATURAS ===
    let yAssin = yTab + 16;
    if (yAssin < 281.5) yAssin = 281.5;

    pdf.setLineWidth(0.3);
    pdf.setFontSize(10);
    pdf.setFont('helvetica', 'normal');

    pdf.line(20, yAssin, 85, yAssin);
    pdf.line(125, yAssin, 190, yAssin);

    pdf.text(emp.nome?.substring(0, 35) ?? 'EMISSOR', 52.5, yAssin + 5, { align: 'center' });
    pdf.text(dados.cliente.substring(0, 35), 157.5, yAssin + 5, { align: 'center' });

    // Dispara download no browser
    pdf.save(`Orcamento_${dados.cliente.replace(/\s+/g, '_')}.pdf`);
    log.info(`PDF do orçamento gerado e baixado para o cliente: ${dados.cliente}`);
  } catch (erro) {
    log.error('Falha fatal ao gerar PDF do orçamento', erro);
    throw erro;
  }
}
