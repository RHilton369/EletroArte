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
  emitirNf?: boolean;
  aliquotaNf?: number;
  valorImpostoNf?: number;
}

export interface DadosDanfePDF {
  cliente: string;
  fichaCliente: Record<string, string>;
  itens: ItemOrcamento[];
  totalServicos: number;
  empresa: EmpresaConfig;
  orcamentoId?: number | string;
  aliquotaNf?: number;
  numeroNf?: string;
  chaveAcesso?: string;
}

function formatarBRL(valor: number): string {
  return valor.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function carregarLogo(): Promise<HTMLImageElement> {
  return new Promise((resolve, reject) => {
    const img = new window.Image();
    img.src = '/Logo.png';
    img.onload = () => resolve(img);
    img.onerror = (e) => reject(e);
  });
}

export async function gerarPDFOrcamento(dados: DadosPDF): Promise<void> {
  try {
    const pdf = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' });
    const emp = dados.empresa;
    const ficha = dados.fichaCliente;
    const idOrc = dados.orcamentoId ?? 'AUTO';

    pdf.setDrawColor(0);
    pdf.setLineWidth(0.6);
    pdf.rect(10, 6, 190, 33);
    pdf.setLineWidth(0.2);

    try {
      const imgLogo = await carregarLogo();
      pdf.addImage(imgLogo, 'PNG', 15, 11, 55, 23);
    } catch (e) {
      pdf.setFont('helvetica', 'bold');
      pdf.setFontSize(8);
      pdf.text('[ LOGO ]', 42, 22, { align: 'center' });
    }

    pdf.setFont('helvetica', 'bold');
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

    for (const c of campos) {
      pdf.setFont('helvetica', 'bold');
      pdf.text(c.label, xPos + c.wLabel / 2, 45.5, { align: 'center' });
      xPos += c.wLabel;

      pdf.setFont('helvetica', 'normal');
      pdf.text(c.valor, xPos + c.wValor / 2, 45.5, { align: 'center' });
      xPos += c.wValor;

      if (xPos < 200) pdf.line(xPos, 41, xPos, 48);
    }

    pdf.setLineWidth(0.6);
    pdf.rect(10, 50, 190, 38.5);
    pdf.setLineWidth(0.2);

    pdf.setFillColor(186, 213, 234);
    pdf.rect(10, 50, 190, 5.5, 'FD');
    pdf.setFont('helvetica', 'bold');
    pdf.setFontSize(10);
    pdf.text('CLIENTE', 105, 54, { align: 'center' });

    pdf.setFontSize(9);
    const camposCliente = [
      { y: 55.5, h: 6.6, label: 'NOME', val: ficha.nome ?? dados.cliente, flex: true },
      { y: 62.1, h: 6.6, split: true },
      { y: 68.7, h: 6.6, label: 'CPF/CNPJ', val: ficha.cpf_cnpj ?? '', flex: true },
      { y: 75.3, h: 6.6, ender: true },
      { y: 81.9, h: 6.6, bairro: true },
    ];

    for (const l of camposCliente) {
      if (l.flex) {
        pdf.rect(10, l.y, 35, l.h);
        pdf.setFont('helvetica', 'bold');
        pdf.setFontSize(l.label === 'NOME' ? 10 : 9);
        pdf.text(l.label!, 27.5, l.y + 4.5, { align: 'center' });
        pdf.setFontSize(9);

        pdf.rect(45, l.y, 155, l.h);
        pdf.setFont('helvetica', 'normal');
        pdf.text(l.val!, 48, l.y + 4.5);
      } else if (l.split) {
        pdf.rect(10, l.y, 35, l.h);
        pdf.setFont('helvetica', 'bold');
        pdf.text('TELEFONE', 27.5, l.y + 4.5, { align: 'center' });
        pdf.rect(45, l.y, 35, l.h);
        pdf.setFont('helvetica', 'normal');
        pdf.text(ficha.telefone ?? '', 62.5, l.y + 4.5, { align: 'center' });

        pdf.rect(80, l.y, 25, l.h);
        pdf.setFont('helvetica', 'bold');
        pdf.text('E-MAIL', 92.5, l.y + 4.5, { align: 'center' });
        pdf.rect(105, l.y, 95, l.h);
        pdf.setFont('helvetica', 'normal');
        pdf.setTextColor(0, 0, 255);
        pdf.text(ficha.email ?? '', 152.5, l.y + 4.5, { align: 'center' });
        pdf.setTextColor(0, 0, 0);
      } else if (l.ender) {
        pdf.rect(10, l.y, 35, l.h);
        pdf.setFont('helvetica', 'bold');
        pdf.text('ENDEREÇO', 27.5, l.y + 4.5, { align: 'center' });
        pdf.rect(45, l.y, 115, l.h);
        pdf.setFont('helvetica', 'normal');
        pdf.text(ficha.endereco ?? '', 48, l.y + 4.5);

        pdf.rect(160, l.y, 15, l.h);
        pdf.setFont('helvetica', 'bold');
        pdf.text('CEP', 167.5, l.y + 4.5, { align: 'center' });
        pdf.rect(175, l.y, 25, l.h);
        pdf.setFont('helvetica', 'normal');
        pdf.text(ficha.cep ?? '', 187.5, l.y + 4.5, { align: 'center' });
      } else if (l.bairro) {
        pdf.rect(10, l.y, 35, l.h);
        pdf.setFont('helvetica', 'bold');
        pdf.text('BAIRRO', 27.5, l.y + 4.5, { align: 'center' });
        pdf.rect(45, l.y, 45, l.h);
        pdf.setFont('helvetica', 'normal');
        pdf.text(ficha.bairro ?? '', 67.5, l.y + 4.5, { align: 'center' });

        pdf.rect(90, l.y, 15, l.h);
        pdf.setFont('helvetica', 'bold');
        pdf.text('CIDADE', 97.5, l.y + 4.5, { align: 'center' });
        pdf.rect(105, l.y, 45, l.h);
        pdf.setFont('helvetica', 'normal');
        pdf.text(ficha.cidade ?? '', 127.5, l.y + 4.5, { align: 'center' });

        pdf.rect(150, l.y, 20, l.h);
        pdf.setFont('helvetica', 'bold');
        pdf.text('ESTADO', 160, l.y + 4.5, { align: 'center' });
        pdf.rect(170, l.y, 30, l.h);
        pdf.setFont('helvetica', 'normal');
        pdf.text(ficha.estado ?? '', 185, l.y + 4.5, { align: 'center' });
      }
    }

    let yTab = 93.5;

    const desenharCabecalhoTabela = (y: number) => {
      pdf.setFillColor(186, 213, 234);
      pdf.rect(10, y, 190, 5.5, 'FD');
      pdf.setFont('helvetica', 'bold');
      pdf.setFontSize(10);
      pdf.text('ORÇAMENTO', 105, y + 4, { align: 'center' });

      // O jsPDF troca a cor de preenchimento para preto após cada pdf.text() (ver AGENTS.md item 1):
      // a cor azul precisa ser redefinida ANTES de cada retângulo, senão as colunas saem pretas.
      const yCol = y + 5.5;
      const colunas: Array<[number, number, string]> = [
        [10, 15, 'ITEM'], [25, 125, 'DESCRIÇÃO'], [150, 20, 'QUANT.'], [170, 30, 'VALOR'],
      ];
      for (const [x, w, rotulo] of colunas) {
        pdf.setFillColor(186, 213, 234);
        pdf.rect(x, yCol, w, 6.5, 'FD');
        pdf.text(rotulo, x + w / 2, yCol + 4.5, { align: 'center' });
      }

      pdf.setFont('helvetica', 'normal');
      pdf.setFontSize(9);
      return yCol + 6.5;
    };

    const desenharCabecalhoSeguintes = () => {
      pdf.addPage();
      pdf.setFont('helvetica', 'bold');
      pdf.setFontSize(8);
      pdf.setTextColor(120, 120, 120);
      pdf.text(`EletroArte - Orçamento nº ${idOrc}`, 10, 5);
      pdf.text(`Página ${pdf.getNumberOfPages()}`, 200, 5, { align: 'right' });
      pdf.setTextColor(0, 0, 0);

      const yNext = desenharCabecalhoTabela(6);
      return yNext;
    };

    yTab = desenharCabecalhoTabela(yTab);

    let contador = 1;
    for (const item of dados.itens) {
      if (item.tipo === 'Ambiente') {
        if (yTab > 276) {
          yTab = desenharCabecalhoSeguintes();
        }
        pdf.rect(10, yTab, 15, 5.5); pdf.rect(25, yTab, 125, 5.5);
        pdf.rect(150, yTab, 20, 5.5); pdf.rect(170, yTab, 30, 5.5);

        pdf.setFont('helvetica', 'bold');
        pdf.setTextColor(0, 0, 255);
        pdf.text(item.descricao, 87.5, yTab + 4, { align: 'center' });
        pdf.setTextColor(0, 0, 0);
        pdf.setFont('helvetica', 'normal');
      } else {
        if (yTab > 286) {
          yTab = desenharCabecalhoSeguintes();
        }
        pdf.rect(10, yTab, 15, 5.5); pdf.rect(25, yTab, 125, 5.5);
        pdf.rect(150, yTab, 20, 5.5); pdf.rect(170, yTab, 30, 5.5);

        pdf.text(String(contador), 17.5, yTab + 4, { align: 'center' });
        pdf.text(` ${item.descricao.substring(0, 65)}`, 26, yTab + 4);

        const qtdStr = Number.isInteger(item.quantidade) ? String(item.quantidade) : String(item.quantidade);
        pdf.text(qtdStr, 160, yTab + 4, { align: 'center' });
        pdf.text(`R$ ${formatarBRL(item.valor_total)}`, 198, yTab + 4, { align: 'right' });

        contador++;
      }
      yTab += 5.5;
    }

    // Linhas numeradas em branco até completar 15 linhas na tabela (mesma regra do Desktop)
    const linhasRestantes = 15 - dados.itens.length;
    for (let i = 0; i < linhasRestantes && yTab <= 286; i++) {
      pdf.rect(10, yTab, 15, 5.5); pdf.rect(25, yTab, 125, 5.5);
      pdf.rect(150, yTab, 20, 5.5); pdf.rect(170, yTab, 30, 5.5);
      pdf.text(String(contador), 17.5, yTab + 4, { align: 'center' });
      contador++;
      yTab += 5.5;
    }

    if (dados.emitirNf) {
      if (yTab > 260) yTab = desenharCabecalhoSeguintes();
      pdf.setFont('helvetica', 'italic');
      pdf.setFontSize(8);
      pdf.setTextColor(80, 80, 80);
      pdf.text(`* Este orçamento inclui emissão de Nota Fiscal (Alíquota de ${(dados.aliquotaNf ?? 6).toFixed(2)}%: R$ ${formatarBRL(dados.valorImpostoNf ?? 0)}).`, 10, yTab + 4);
      pdf.setTextColor(0, 0, 0);
      yTab += 6;
    }

    if (yTab > 262) {
      yTab = desenharCabecalhoSeguintes();
    }

    pdf.setFillColor(225, 235, 245);
    pdf.setFont('helvetica', 'bold');
    pdf.setFontSize(10);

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
    pdf.setFont('helvetica', 'bold');
    pdf.rect(170, yTab, 30, 7.5, 'FD');
    pdf.text(`R$ ${formatarBRL(dados.total)}`, 185, yTab + 5, { align: 'center' });

    let yAssin = yTab + 16;
    if (yAssin < 281.5) yAssin = 281.5;

    pdf.setLineWidth(0.3);
    pdf.setFontSize(10);
    pdf.setFont('helvetica', 'normal');

    pdf.line(20, yAssin, 85, yAssin);
    pdf.line(125, yAssin, 190, yAssin);

    pdf.text(emp.nome?.substring(0, 35) ?? 'EMISSOR', 52.5, yAssin + 5, { align: 'center' });
    pdf.text(dados.cliente.substring(0, 35), 157.5, yAssin + 5, { align: 'center' });

    pdf.save(`Orcamento_${dados.cliente.replace(/\s+/g, '_')}.pdf`);
    log.info(`PDF do orçamento gerado e baixado para o cliente: ${dados.cliente}`);
  } catch (erro) {
    log.error('Falha fatal ao gerar PDF do orçamento', erro);
    throw erro;
  }
}

const CODE128_PATTERNS = [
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
];
const STOP_PATTERN = '2331112';

function desenharCodigoBarras128(pdf: jsPDF, chave: string, xCentro: number, y: number, altura: number, larguraMax = 69.0): void {
  const digits = chave.replace(/\D/g, '').padStart(44, '0').substring(0, 44);
  let checksum = 105;
  const encoded = [CODE128_PATTERNS[105]];
  for (let i = 0; i < 44; i += 2) {
    const val = parseInt(digits.substring(i, i + 2), 10);
    checksum += val * ((i / 2) + 1);
    encoded.push(CODE128_PATTERNS[val]);
  }
  encoded.push(CODE128_PATTERNS[checksum % 103]);
  encoded.push(STOP_PATTERN);
  const pat = encoded.join('');
  const totalUnits = pat.split('').reduce((sum, c) => sum + parseInt(c, 10), 0);
  const unitW = larguraMax / totalUnits;
  let currX = xCentro - (larguraMax / 2.0);
  let isBar = true;
  pdf.setFillColor(0, 0, 0);
  for (const c of pat) {
    const wMod = parseInt(c, 10) * unitW;
    if (isBar) {
      pdf.rect(currX, y, wMod, altura, 'F');
    }
    currX += wMod;
    isBar = !isBar;
  }
}

/**
 * Gera e dispara o download do espelho DANFE / NFS-e no layout oficial.
 */
export async function gerarPDFDanfe(dados: DadosDanfePDF): Promise<void> {
  try {
    const pdf = new jsPDF({ orientation: 'portrait', unit: 'mm', format: 'a4' });
    const emp = dados.empresa;
    const ficha = dados.fichaCliente;
    const idOrc = dados.orcamentoId ?? 1;
    const numNf = dados.numeroNf ?? String(idOrc).padStart(9, '0');
    const aliqNf = dados.aliquotaNf ?? 6.0;
    const valIssqn = (dados.totalServicos * aliqNf) / 100.0;
    const dtEmissao = new Date().toLocaleDateString('pt-BR');
    const hrEmissao = new Date().toLocaleTimeString('pt-BR', { hour: '2-digit', minute: '2-digit' });

    let chave = dados.chaveAcesso;
    if (!chave) {
      const dt = new Date().toISOString().substring(2, 7).replace('-', '');
      const cnpjLimpo = (emp.cnpj ?? '20807241000154').replace(/\D/g, '').padStart(14, '0');
      chave = `53${dt}${cnpjLimpo}55001${numNf.substring(0, 9).padStart(9, '0')}03070301`;
    }
    const cFmt = chave.match(/.{1,4}/g)?.join(' ') ?? chave;

    // 1. TOPO RECEBIMENTO (CANHOTO)
    pdf.setLineWidth(0.3);
    pdf.rect(8, 6, 145, 12);
    pdf.setFontSize(5.5); pdf.setFont('helvetica', 'normal');
    pdf.text(`RECEBEMOS DE ${emp.nome ?? 'RAIMUNDO HILTON OLIVEIRA'} OS PRODUTOS/SERVIÇOS CONSTANTES DA NOTA FISCAL INDICADA AO LADO`, 9, 10);
    pdf.line(8, 11.5, 153, 11.5);
    pdf.line(50, 11.5, 50, 18);
    pdf.text('DATA DE RECEBIMENTO', 9, 16);
    pdf.text('IDENTIFICAÇÃO E ASSINATURA DO RECEBEDOR', 51, 16);

    pdf.rect(154, 6, 48, 12);
    pdf.setFontSize(8); pdf.setFont('helvetica', 'bold');
    pdf.text('NF-e', 178, 9.5, { align: 'center' });
    pdf.setFontSize(9);
    pdf.text(`Nº ${numNf}`, 178, 13.5, { align: 'center' });
    pdf.setFontSize(7); pdf.setFont('helvetica', 'normal');
    pdf.text('SÉRIE: 1', 178, 17, { align: 'center' });

    // LINHA PONTILHADA DE DESTAQUE DO CANHOTO (Y = 19.5mm)
    pdf.setLineWidth(0.2);
    pdf.setLineDashPattern([1, 1], 0);
    pdf.line(8, 19.5, 202, 19.5);
    pdf.setLineDashPattern([], 0);

    // 2. EMITENTE E DANFE
    pdf.setLineWidth(0.3);
    pdf.rect(8, 21, 85, 27);
    pdf.setFontSize(8.5); pdf.setFont('helvetica', 'bold');
    pdf.text(emp.nome ?? 'RAIMUNDO HILTON OLIVEIRA', 50.5, 26, { align: 'center' });
    pdf.setFontSize(6); pdf.setFont('helvetica', 'normal');
    pdf.text(emp.end_linha1 ?? 'ST CHÁCARA 129, B - LOJA 04 - SETOR HABITACIONAL', 50.5, 30.5, { align: 'center' });
    pdf.text(emp.end_linha2 ?? '(VICENTE PIRES), BRASÍLIA, DF - CEP:72001-800', 50.5, 33.5, { align: 'center' });
    pdf.text(`Fone/Fax: Tel: ${emp.telefone ?? '(61)99123-2518 / 99833-2518'}`, 50.5, 36.5, { align: 'center' });

    // DANFE central
    pdf.rect(94, 21, 32, 27);
    pdf.setFontSize(11); pdf.setFont('helvetica', 'bold');
    pdf.text('DANFE', 110, 25.5, { align: 'center' });
    pdf.setFontSize(5.5); pdf.setFont('helvetica', 'normal');
    pdf.text('Documento Auxiliar da Nota\nFiscal Eletrônica\n0 - Entrada\n1 - Saída', 110, 28.5, { align: 'center' });
    pdf.rect(116, 32.5, 8, 4.5);
    pdf.setFontSize(9); pdf.setFont('helvetica', 'bold');
    pdf.text('1', 120, 36, { align: 'center' });

    pdf.setFontSize(8);
    pdf.text(`Nº ${numNf}`, 110, 40.5, { align: 'center' });
    pdf.setFontSize(6.5); pdf.setFont('helvetica', 'normal');
    pdf.text('SÉRIE: 1', 110, 43.5, { align: 'center' });
    pdf.text('Página 1 de 1', 110, 46.5, { align: 'center' });

    // Controle do Fisco, Código de Barras & Chave de Acesso
    pdf.rect(127, 21, 75, 27);
    pdf.setFontSize(4.8); pdf.setFont('helvetica', 'normal');
    pdf.text('CONTROLE DO FISCO', 129, 23.5);

    // Código de Barras Code 128
    desenharCodigoBarras128(pdf, chave, 164.5, 24.2, 6.5, 69.0);

    // Retângulo interno para CHAVE DE ACESSO
    pdf.rect(129, 31.5, 71, 7.2);
    pdf.setFontSize(4.8); pdf.setFont('helvetica', 'normal');
    pdf.text('CHAVE DE ACESSO', 131, 33.5);
    pdf.setFontSize(7.0); pdf.setFont('helvetica', 'bold');
    pdf.text(cFmt, 164.5, 37.2, { align: 'center' });
    pdf.setFontSize(5.5); pdf.setFont('times', 'normal');
    pdf.text('Consulta de autenticidade no portal nacional da\nNF-e www.nfe.fazenda.gov.br/portal ou no site\nda Sefaz Autorizadora', 164.5, 41.5, { align: 'center' });

    // 3. NATUREZA DA OPERAÇÃO
    pdf.rect(8, 49, 194, 10);
    pdf.line(8, 54, 202, 54);
    // Row 1 divider at X=124: NATUREZA DA OPERAÇÃO | PROTOCOLO DE AUTORIZAÇÃO DE USO
    pdf.line(124, 49, 124, 54);
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('NATUREZA DA OPERAÇÃO', 9, 51.5);
    pdf.setFontSize(7.5); pdf.setFont('helvetica', 'bold'); pdf.text('PRESTAÇÃO DE SERVIÇO', 9, 53.5);

    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('PROTOCOLO DE AUTORIZAÇÃO DE USO', 125, 51.5);
    pdf.setFontSize(7.5); pdf.setFont('helvetica', 'bold'); pdf.text(`353220016175471 - ${dtEmissao} ${hrEmissao}`, 163, 53.5, { align: 'center' });

    // Row 2 dividers at X=72 and X=124: INSCRIÇÃO ESTADUAL | INSCRIÇÃO ESTADUAL DO SUBST. TRIB. | CNPJ/CPF
    pdf.line(72, 54, 72, 59); pdf.line(124, 54, 124, 59);
    const cnpjEmpLimpo = (emp.cnpj ?? '20.807.241/0001-54').replace(/CNPJ:/i, '').trim();
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('INSCRIÇÃO ESTADUAL', 9, 56.5);
    pdf.setFontSize(7); pdf.text((emp.inscricao_estadual ?? '0771984200111').replace(/\D/g, ''), 9, 58.5);
    pdf.setFontSize(5); pdf.text('INSCRIÇÃO ESTADUAL DO SUBST. TRIB.', 73, 56.5);
    pdf.setFontSize(5); pdf.text('CNPJ / CPF', 125, 56.5);
    pdf.setFontSize(7.5); pdf.setFont('helvetica', 'bold'); pdf.text(cnpjEmpLimpo, 125, 58.5);

    // 4. DESTINATÁRIO / REMETENTE
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold');
    pdf.text('DESTINATÁRIO/REMETENTE', 8, 62);
    pdf.rect(8, 63, 194, 19);
    pdf.line(8, 69.3, 202, 69.3); pdf.line(8, 75.6, 202, 75.6);
    
    // Linhas verticais por linha
    pdf.line(135, 63, 135, 69.3); pdf.line(168, 63, 168, 69.3);
    pdf.line(100, 69.3, 100, 75.6); pdf.line(142, 69.3, 142, 75.6); pdf.line(168, 69.3, 168, 75.6);
    pdf.line(88, 75.6, 88, 82); pdf.line(124, 75.6, 124, 82); pdf.line(138, 75.6, 138, 82); pdf.line(168, 75.6, 168, 82);

    const nomeCli = (ficha.nome ?? dados.cliente).replace(/ _ /g, ' - ').trim();
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('NOME/RAZÃO SOCIAL', 9, 65.5);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text(nomeCli, 9, 68.5);
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('CNPJ/CPF', 136, 65.5);
    pdf.setFontSize(7); pdf.text(ficha.cpf_cnpj ?? '', 136, 68.5);
    pdf.setFontSize(5); pdf.text('DATA DA EMISSÃO', 169, 65.5);
    pdf.setFontSize(7); pdf.text(dtEmissao, 169, 68.5);

    pdf.setFontSize(5); pdf.text('ENDEREÇO', 9, 71.8);
    pdf.setFontSize(7); pdf.text(ficha.endereco ?? '', 9, 74.8);
    pdf.setFontSize(5); pdf.text('BAIRRO/DISTRITO', 101, 71.8);
    pdf.setFontSize(7); pdf.text(ficha.bairro ?? '', 101, 74.8);
    pdf.setFontSize(5); pdf.text('CEP', 143, 71.8);
    pdf.setFontSize(7); pdf.text(ficha.cep ?? '', 143, 74.8);
    pdf.setFontSize(5); pdf.text('DATA DE ENTRADA/SAÍDA', 169, 71.8);
    pdf.setFontSize(7); pdf.text(dtEmissao, 169, 74.8);

    pdf.setFontSize(5); pdf.text('MUNÍCIPIO', 9, 78.1);
    pdf.setFontSize(7); pdf.text(ficha.cidade ?? 'BRASÍLIA', 9, 81.1);
    pdf.setFontSize(5); pdf.text('FONE/FAX', 89, 78.1);
    pdf.setFontSize(7); pdf.text(ficha.telefone ?? '', 89, 81.1);
    pdf.setFontSize(5); pdf.text('UF', 125, 78.1);
    pdf.setFontSize(7); pdf.text(ficha.estado ?? 'DF', 125, 81.1);
    pdf.setFontSize(5); pdf.text('INSCRIÇÃO ESTADUAL', 139, 78.1);
    pdf.setFontSize(5); pdf.text('HORA DE ENTRADA/SAÍDA', 169, 78.1);
    pdf.setFontSize(7); pdf.text(hrEmissao, 169, 81.1);

    // 5. FATURA
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('FATURA', 8, 85);
    pdf.rect(8, 85.5, 194, 6);
    pdf.setFontSize(6.5); pdf.setFont('helvetica', 'normal');
    pdf.text(`/ Num.: ${idOrc} / V. Orig.: ${formatarBRL(dados.totalServicos)} / V. Desc.: 0,00 / V. Liq.: ${formatarBRL(dados.totalServicos)}`, 9, 89.5);

    // 6. CÁLCULO DO IMPOSTO — 2 Linhas conforme DANFE oficial
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('CÁLCULO DO IMPOSTO', 8, 94.5);
    pdf.rect(8, 95.5, 194, 13);
    pdf.line(8, 102, 202, 102);
    // Row 1: 5 colunas
    const wC = 194 / 5.0;
    for (let i = 1; i < 5; i++) pdf.line(8 + i * wC, 95.5, 8 + i * wC, 102);
    const hImp = ['BASE DE CÁLCULO DO ICMS', 'VALOR DO ICMS', 'BASE DE CÁLCULO ICMS ST', 'VALOR DO ICMS ST', 'VALOR TOTAL DOS PRODUTOS'];
    const vImp = ['0,00', '0,00', '0,00', '0,00', '0,00'];
    for (let i = 0; i < 5; i++) {
      pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text(hImp[i], 9 + i * wC, 98);
      pdf.setFontSize(7); pdf.text(vImp[i], 8 + (i + 1) * wC - 2, 101, { align: 'right' });
    }
    // Row 2: 6 colunas
    const wC2 = 194 / 6.0;
    for (let i = 1; i < 6; i++) pdf.line(8 + i * wC2, 102, 8 + i * wC2, 108.5);
    const hImp2 = ['VALOR DO FRETE', 'VALOR DO SEGURO', 'DESCONTO', 'OUTRAS DESPESAS ACESSÓRIAS', 'VALOR DO IPI', 'VALOR TOTAL DA NOTA'];
    const vImp2 = ['0,00', '0,00', '0,00', '0,00', '0,00', formatarBRL(dados.totalServicos)];
    for (let i = 0; i < 6; i++) {
      pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text(hImp2[i], 9 + i * wC2, 104.5);
      pdf.setFontSize(7); pdf.text(vImp2[i], 8 + (i + 1) * wC2 - 2, 107.5, { align: 'right' });
    }

    // 7. TRANSPORTADOR/VOLUMES TRANSPORTADOS
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('TRANSPORTADOR/VOLUMES TRANSPORTADOS', 8, 112);
    pdf.rect(8, 113, 194, 18);
    pdf.line(8, 119, 202, 119); pdf.line(8, 125, 202, 125);
    // Row 1 verticals
    [63, 98, 123, 153, 168].forEach(x => pdf.line(x, 113, x, 119));
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal');
    pdf.text('RAZÃO SOCIAL', 9, 115.5);
    pdf.text('FRETE POR CONTA', 64, 115.5);
    pdf.setFontSize(7); pdf.text('9 - Sem Frete', 64, 118);
    pdf.setFontSize(5); pdf.text('CÓDIGO ANTT', 99, 115.5);
    pdf.text('PLACA DO VEÍCULO', 124, 115.5);
    pdf.text('UF', 154, 115.5);
    pdf.text('CNPJ/CPF', 169, 115.5);
    // Row 2 verticals
    [108, 163, 178].forEach(x => pdf.line(x, 119, x, 125));
    pdf.text('ENDEREÇO', 9, 121.5);
    pdf.text('MUNICÍPIO', 109, 121.5);
    pdf.text('UF', 164, 121.5);
    pdf.text('INSCRIÇÃO ESTADUAL', 179, 121.5);
    // Row 3 verticals
    const wR3 = 194 / 6.0;
    for (let i = 1; i < 6; i++) pdf.line(8 + i * wR3, 125, 8 + i * wR3, 131);
    ['QUANTIDADE', 'ESPÉCIE', 'MARCA', 'NUMERAÇÃO', 'PESO BRUTO', 'PESO LÍQUIDO'].forEach((lbl, i) => {
      pdf.text(lbl, 9 + i * wR3, 127.5);
    });

    // 8. DADOS DO PRODUTO/SERVIÇO — 14 colunas calibradas para 194mm exatos
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('DADOS DO PRODUTO/SERVIÇO', 8, 134);
    let yIt = 135;
    const cw = [10, 52, 11, 7, 9, 8, 12, 15, 16, 11, 11, 10, 11, 11];
    const clLabels = ['CÓDIGO', 'DESCRIÇÃO DO PRODUTO/SERVIÇO', 'NCM/SH', 'CST', 'CFOP', 'UNID.', 'QTD.', 'VLR. UNIT.', 'VLR. TOTAL', 'BC ICMS', 'VLR. ICMS', 'VLR. IPI', 'ALÍQ.\nICMS', 'ALÍQ.\nIPI'];
    pdf.setFillColor(240, 240, 240);
    pdf.setFontSize(4.5); pdf.setFont('helvetica', 'bold');
    let cx = 8;
    cw.forEach((w, idx) => {
      pdf.rect(cx, yIt, w, 5, 'FD');
      const label = clLabels[idx];
      if (label.includes('\n')) {
        const parts = label.split('\n');
        pdf.text(parts[0], cx + w / 2, yIt + 1.8, { align: 'center' });
        pdf.text(parts[1], cx + w / 2, yIt + 3.8, { align: 'center' });
      } else {
        pdf.text(label, cx + w / 2, yIt + 3.2, { align: 'center' });
      }
      cx += w;
    });
    yIt += 5;

    pdf.setFontSize(6.5); pdf.setFont('helvetica', 'normal');
    let itemCod = 112;
    for (const item of dados.itens) {
      if (item.tipo === 'Ambiente') continue;
      if (yIt > 240) pdf.addPage();

      const qtdNum = Number(item.quantidade) || 1;
      const qtdStr = qtdNum.toFixed(4).replace('.', ',');
      const vUnit = Number(item.valor_unitario) || 0;
      const vUnitStr = vUnit.toFixed(4).replace('.', ',');

      const vals = [String(itemCod), item.descricao.substring(0, 40), '00', '', '5933', 'UN',
        qtdStr, vUnitStr, formatarBRL(item.valor_total), '', '', '', '', ''];
      const aligns: Array<'center' | 'left' | 'right'> = ['center', 'left', 'center', 'center', 'center', 'center', 'right', 'right', 'right', 'right', 'right', 'right', 'center', 'center'];

      let rx = 8;
      cw.forEach((w, idx) => {
        pdf.rect(rx, yIt, w, 5);
        const al = aligns[idx];
        const xPos = al === 'left' ? rx + 1 : al === 'right' ? rx + w - 1 : rx + w / 2;
        pdf.text(vals[idx], xPos, yIt + 3.5, { align: al });
        rx += w;
      });

      yIt += 5;
      itemCod++;
    }

    // 9. CÁLCULO DO ISSQN (Posicionado no rodapé da folha como no modelo original)
    const yIss = Math.max(yIt + 4, 246);
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('CÁLCULO DO ISSQN', 8, yIss);
    const yIssBox = yIss + 3;
    pdf.rect(8, yIssBox, 194, 9);
    pdf.line(56, yIssBox, 56, yIssBox + 9);
    pdf.line(105, yIssBox, 105, yIssBox + 9);
    pdf.line(154, yIssBox, 154, yIssBox + 9);

    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('INSCRIÇÃO MUNICIPAL', 9, yIssBox + 3.5);
    pdf.setFontSize(7); pdf.text((emp.inscricao_municipal ?? '0771984200111').replace(/\D/g, ''), 9, yIssBox + 7);

    pdf.setFontSize(5); pdf.text('VALOR TOTAL DOS SERVIÇOS', 57, yIssBox + 3.5);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text(formatarBRL(dados.totalServicos), 103, yIssBox + 7, { align: 'right' });

    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('BASE DE CÁLCULO DO ISSQN', 106, yIssBox + 3.5);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text(formatarBRL(dados.totalServicos), 152, yIssBox + 7, { align: 'right' });

    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('VALOR DO ISSQN', 155, yIssBox + 3.5);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text(formatarBRL(valIssqn), 200, yIssBox + 7, { align: 'right' });

    // 10. DADOS ADICIONAIS (Ocupa o espaço restante até o final da folha)
    const yAdd = yIssBox + 11;
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('DADOS ADICIONAIS', 8, yAdd);
    const yAddBox = yAdd + 3;
    pdf.rect(8, yAddBox, 194, 26);
    pdf.line(105, yAddBox, 105, yAddBox + 26);

    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('INFORMAÇÕES COMPLEMENTARES', 9, yAddBox + 3.5);
    pdf.setFontSize(6.5);
    pdf.text(`* SERVIÇOS DE MANUTENÇÃO E INSTALAÇÃO ELÉTRICA\nTotal aproximado de tributos federais, estaduais e municipais: ${formatarBRL(valIssqn)}`, 9, yAddBox + 7.5);

    pdf.setFontSize(5); pdf.text('RESERVADO AO FISCO', 106, yAddBox + 3.5);

    pdf.save(`DANFE_${numNf}_${dados.cliente.replace(/\s+/g, '_')}.pdf`);
    log.info(`DANFE gerado e baixado para o cliente: ${dados.cliente}`);
  } catch (erro) {
    log.error('Falha ao gerar DANFE PDF', erro);
    throw erro;
  }
}
