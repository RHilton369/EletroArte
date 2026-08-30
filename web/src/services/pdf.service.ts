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
        pdf.text(l.label!, 27.5, l.y + 4.5, { align: 'center' });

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

      const yCol = y + 5.5;
      pdf.rect(10, yCol, 15, 6.5, 'FD');
      pdf.text('ITEM', 17.5, yCol + 4.5, { align: 'center' });

      pdf.rect(25, yCol, 125, 6.5, 'FD');
      pdf.text('DESCRIÇÃO', 87.5, yCol + 4.5, { align: 'center' });

      pdf.rect(150, yCol, 20, 6.5, 'FD');
      pdf.text('QUANT.', 160, yCol + 4.5, { align: 'center' });

      pdf.rect(170, yCol, 30, 6.5, 'FD');
      pdf.text('VALOR', 185, yCol + 4.5, { align: 'center' });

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
    pdf.setFont('helvetica', 'normal');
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
    pdf.setFont('helvetica', 'normal');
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

    pdf.setLineWidth(0.3);
    pdf.rect(8, 6, 145, 12);
    pdf.setFontSize(6);
    pdf.text(`RECEBEMOS DE ${emp.nome ?? 'RAIMUNDO HILTON DA SILVA OLIVEIRA'} OS PRODUTOS/SERVIÇOS CONSTANTES DA NOTA FISCAL INDICADA AO LADO`, 9, 10);
    pdf.line(8, 12, 153, 12);
    pdf.line(55, 12, 55, 18);
    pdf.text('DATA DE RECEBIMENTO', 9, 16);
    pdf.text('IDENTIFICAÇÃO E ASSINATURA DO RECEBEDOR', 57, 16);

    pdf.rect(154, 6, 48, 12);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold');
    pdf.text('NFS-e', 178, 9, { align: 'center' });
    pdf.setFontSize(8);
    pdf.text(`Nº ${numNf}`, 178, 13, { align: 'center' });
    pdf.setFontSize(7); pdf.setFont('helvetica', 'normal');
    pdf.text('SÉRIE: 1', 178, 17, { align: 'center' });

    pdf.setLineWidth(0.1);
    pdf.line(8, 20, 202, 20);

    pdf.setLineWidth(0.3);
    pdf.rect(8, 22, 85, 27);
    pdf.setFontSize(9); pdf.setFont('helvetica', 'bold');
    pdf.text(emp.nome ?? 'RAIMUNDO HILTON DA SILVA OLIVEIRA', 50.5, 26, { align: 'center' });
    pdf.setFontSize(7); pdf.setFont('helvetica', 'normal');
    pdf.text(`${emp.end_linha1 ?? ''} ${emp.end_linha2 ?? ''}`, 50.5, 32, { align: 'center' });
    pdf.text(`Fone: ${emp.telefone ?? ''}`, 50.5, 37, { align: 'center' });

    pdf.rect(94, 22, 32, 27);
    pdf.setFontSize(10); pdf.setFont('helvetica', 'bold');
    pdf.text('DANFE', 110, 26, { align: 'center' });
    pdf.setFontSize(6); pdf.setFont('helvetica', 'normal');
    pdf.text('Documento Auxiliar da Nota\nFiscal Eletrônica', 110, 30, { align: 'center' });
    pdf.text('0 - Entrada\n1 - Saída', 110, 36, { align: 'center' });
    pdf.rect(116, 35, 8, 5.5);
    pdf.setFontSize(10); pdf.setFont('helvetica', 'bold');
    pdf.text('1', 120, 39.5, { align: 'center' });

    pdf.setFontSize(7);
    pdf.text(`Nº ${numNf}`, 110, 43.5, { align: 'center' });
    pdf.text('SÉRIE: 1', 110, 46.5, { align: 'center' });

    pdf.rect(127, 22, 75, 27);
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold');
    pdf.text('CHAVE DE ACESSO', 129, 25);
    pdf.setFontSize(7);
    const cFmt = `${chave.substring(0,4)} ${chave.substring(4,8)} ${chave.substring(8,12)} ${chave.substring(12,16)} ${chave.substring(16,20)} ${chave.substring(20,24)} ${chave.substring(24,28)} ${chave.substring(28,32)} ${chave.substring(32,36)} ${chave.substring(36,40)} ${chave.substring(40)}`;
    pdf.text(cFmt, 164.5, 29, { align: 'center' });
    pdf.setFontSize(5.5); pdf.setFont('helvetica', 'normal');
    pdf.text('Consulta de autenticidade no portal nacional da NF-e\nwww.nfe.fazenda.gov.br/portal ou no site da Sefaz Autorizadora', 164.5, 33, { align: 'center' });
    pdf.line(127, 39, 202, 39);
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold');
    pdf.text('PROTOCOLO DE AUTORIZAÇÃO DE USO', 129, 42);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'normal');
    pdf.text(`353220016175471 - ${dtEmissao} 14:04`, 164.5, 46, { align: 'center' });

    pdf.rect(8, 50, 194, 10);
    pdf.line(8, 55, 202, 55);
    pdf.line(75, 50, 75, 60); pdf.line(115, 50, 115, 60);
    pdf.setFontSize(5); pdf.text('NATUREZA DA OPERAÇÃO', 9, 53);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text('PRESTAÇÃO DE SERVIÇO', 9, 58.5);
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('INSCRIÇÃO ESTADUAL', 76, 53);
    pdf.setFontSize(7); pdf.text(emp.inscricao_estadual ?? '0771984200111', 76, 58.5);
    pdf.setFontSize(5); pdf.text('CNPJ / CPF', 116, 53);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text(emp.cnpj ?? '20.807.241/0001-54', 116, 58.5);

    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold');
    pdf.text('DESTINATÁRIO / REMETENTE', 8, 63);
    pdf.rect(8, 64, 194, 18);
    pdf.line(8, 70, 202, 70); pdf.line(8, 76, 202, 76);
    pdf.line(135, 64, 135, 82); pdf.line(170, 64, 170, 82);

    const nomeCli = (ficha.nome ?? dados.cliente).replace(/ _ /g, ' - ').trim();
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('NOME / RAZÃO SOCIAL', 9, 66);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text(nomeCli, 9, 69);
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('CNPJ / CPF', 136, 66);
    pdf.setFontSize(7); pdf.text(ficha.cpf_cnpj ?? '', 136, 69);
    pdf.setFontSize(5); pdf.text('DATA DA EMISSÃO', 171, 66);
    pdf.setFontSize(7); pdf.text(dtEmissao, 171, 69);

    pdf.setFontSize(5); pdf.text('ENDEREÇO', 9, 72);
    pdf.setFontSize(7); pdf.text(ficha.endereco ?? '', 9, 75);
    pdf.setFontSize(5); pdf.text('BAIRRO / DISTRITO', 101, 72);
    pdf.setFontSize(7); pdf.text(ficha.bairro ?? '', 101, 75);
    pdf.setFontSize(5); pdf.text('CEP', 136, 72);
    pdf.setFontSize(7); pdf.text(ficha.cep ?? '', 136, 75);
    pdf.setFontSize(5); pdf.text('DATA ENTRADA/SAÍDA', 171, 72);
    pdf.setFontSize(7); pdf.text(dtEmissao, 171, 75);

    pdf.setFontSize(5); pdf.text('MUNICÍPIO', 9, 78);
    pdf.setFontSize(7); pdf.text(ficha.cidade ?? 'Brasilia', 9, 81);
    pdf.setFontSize(5); pdf.text('FONE / FAX', 101, 78);
    pdf.setFontSize(7); pdf.text(ficha.telefone ?? '', 101, 81);
    pdf.setFontSize(5); pdf.text('UF', 131, 78);
    pdf.setFontSize(7); pdf.text(ficha.estado ?? 'DF', 131, 81);
    pdf.setFontSize(5); pdf.text('HORA DE SAÍDA', 171, 78);
    pdf.setFontSize(7); pdf.text(hrEmissao, 171, 81);

    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('CÁLCULO DO IMPOSTO', 8, 85);
    pdf.rect(8, 86, 194, 12);
    pdf.line(8, 92, 202, 92);
    const wC = 194 / 5;
    for (let i = 1; i < 5; i++) pdf.line(8 + i * wC, 86, 8 + i * wC, 98);

    const hImp = ['BASE DE CÁLCULO DO ICMS', 'VALOR DO ICMS', 'BASE DE CÁLCULO ICMS ST', 'VALOR DO ICMS ST', 'VALOR TOTAL DOS PRODUTOS'];
    const vImp = ['0,00', '0,00', '0,00', '0,00', formatarBRL(dados.totalServicos)];
    for (let i = 0; i < 5; i++) {
      pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text(hImp[i], 9 + i * wC, 89);
      pdf.setFontSize(7); pdf.text(vImp[i], 9 + (i + 1) * wC - 2, 95, { align: 'right' });
    }

    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('DADOS DO PRODUTO / SERVIÇO', 8, 101);
    let yIt = 102;
    pdf.setFillColor(240, 240, 240);
    pdf.setFontSize(5.5);
    pdf.rect(8, yIt, 12, 4, 'FD'); pdf.text('CÓDIGO', 14, yIt + 3, { align: 'center' });
    pdf.rect(20, yIt, 90, 4, 'FD'); pdf.text('DESCRIÇÃO DO PRODUTO / SERVIÇO', 65, yIt + 3, { align: 'center' });
    pdf.rect(110, yIt, 12, 4, 'FD'); pdf.text('NCM/SH', 116, yIt + 3, { align: 'center' });
    pdf.rect(122, yIt, 10, 4, 'FD'); pdf.text('CFOP', 127, yIt + 3, { align: 'center' });
    pdf.rect(132, yIt, 10, 4, 'FD'); pdf.text('UNID', 137, yIt + 3, { align: 'center' });
    pdf.rect(142, yIt, 12, 4, 'FD'); pdf.text('QTD.', 148, yIt + 3, { align: 'center' });
    pdf.rect(154, yIt, 20, 4, 'FD'); pdf.text('VLR. UNIT.', 164, yIt + 3, { align: 'center' });
    pdf.rect(174, yIt, 20, 4, 'FD'); pdf.text('VLR. TOTAL', 184, yIt + 3, { align: 'center' });
    pdf.rect(194, yIt, 8, 4, 'FD'); pdf.text('ALIQ%', 198, yIt + 3, { align: 'center' });
    yIt += 4;

    pdf.setFontSize(7); pdf.setFont('helvetica', 'normal');
    let itemCod = 112;
    for (const item of dados.itens) {
      if (item.tipo === 'Ambiente') continue;
      if (yIt > 240) pdf.addPage();
      pdf.rect(8, yIt, 12, 5); pdf.text(String(itemCod), 14, yIt + 3.5, { align: 'center' });
      pdf.rect(20, yIt, 90, 5); pdf.text(item.descricao.substring(0, 55), 22, yIt + 3.5);
      pdf.rect(110, yIt, 12, 5); pdf.text('00', 116, yIt + 3.5, { align: 'center' });
      pdf.rect(122, yIt, 10, 5); pdf.text('5933', 127, yIt + 3.5, { align: 'center' });
      pdf.rect(132, yIt, 10, 5); pdf.text('UN', 137, yIt + 3.5, { align: 'center' });
      pdf.rect(142, yIt, 12, 5); pdf.text(String(item.quantidade), 148, yIt + 3.5, { align: 'center' });
      pdf.rect(154, yIt, 20, 5); pdf.text(formatarBRL(item.valor_unitario), 172, yIt + 3.5, { align: 'right' });
      pdf.rect(174, yIt, 20, 5); pdf.text(formatarBRL(item.valor_total), 192, yIt + 3.5, { align: 'right' });
      pdf.rect(194, yIt, 8, 5); pdf.text(`${Math.round(aliqNf)}%`, 198, yIt + 3.5, { align: 'center' });
      yIt += 5;
      itemCod++;
    }

    yIt += 3;
    if (yIt > 250) pdf.addPage();
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('CÁLCULO DO ISSQN', 8, yIt);
    yIt += 1;
    pdf.rect(8, yIt, 194, 9);
    pdf.line(65, yIt, 65, yIt + 9); pdf.line(130, yIt, 130, yIt + 9);

    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('INSCRIÇÃO MUNICIPAL', 9, yIt + 3);
    pdf.setFontSize(7); pdf.text(emp.inscricao_municipal ?? '0771984200111', 9, yIt + 7);

    pdf.setFontSize(5); pdf.text('VALOR TOTAL DOS SERVIÇOS', 66, yIt + 3);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text(`R$ ${formatarBRL(dados.totalServicos)}`, 128, yIt + 7, { align: 'right' });

    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('VALOR DO ISSQN', 131, yIt + 3);
    pdf.setFontSize(7); pdf.setFont('helvetica', 'bold'); pdf.text(`R$ ${formatarBRL(valIssqn)}`, 200, yIt + 7, { align: 'right' });

    yIt += 11;
    pdf.setFontSize(6); pdf.setFont('helvetica', 'bold'); pdf.text('DADOS ADICIONAIS', 8, yIt);
    yIt += 1;
    pdf.rect(8, yIt, 194, 18);
    pdf.setFontSize(5); pdf.setFont('helvetica', 'normal'); pdf.text('INFORMAÇÕES COMPLEMENTARES', 9, yIt + 3);
    pdf.setFontSize(6.5);
    pdf.text(`* SERVIÇOS DE MANUTENÇÃO E INSTALAÇÃO ELÉTRICA\nTotal aproximado de tributos municipais/estaduais (${aliqNf.toFixed(2)}%): R$ ${formatarBRL(valIssqn)}\nDocumento de Espelho DANFE emitido pelo sistema EletroArte para simples conferência/prestação de contas.`, 9, yIt + 7);

    pdf.save(`DANFE_${numNf}_${dados.cliente.replace(/\s+/g, '_')}.pdf`);
    log.info(`DANFE gerado e baixado para o cliente: ${dados.cliente}`);
  } catch (erro) {
    log.error('Falha ao gerar DANFE PDF', erro);
    throw erro;
  }
}
