'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import type { ItemOrcamento, ItemCatalogo, Cliente, ResumoFinanceiro, EmpresaConfig } from '@/lib/types';
import { pesquisarCatalogo } from '@/services/catalogo.service';
import { obterClientes, obterClientePorNome } from '@/services/clientes.service';
import { salvarOrcamento, obterOrcamentoPorId, obterItensDoOrcamento } from '@/services/orcamentos.service';
import { obterDadosEmpresa } from '@/services/empresa.service';
import { gerarPDFOrcamento } from '@/services/pdf.service';
import { criarLogger } from '@/lib/logger';

const log = criarLogger('OrcamentosPage');

function calcularResumo(itens: ItemOrcamento[], desconto: number, acrescimo: number): ResumoFinanceiro {
  let totalMaoDeObra = 0;
  let totalMateriais = 0;

  for (const item of itens) {
    const tipoUpper = item.tipo.toUpperCase();
    if (tipoUpper.includes('SERVIÇO') || tipoUpper.includes('SERVI')) {
      totalMaoDeObra += item.valor_total;
    } else if (item.tipo !== 'Ambiente') {
      totalMateriais += item.valor_total;
    }
  }

  const subtotal = totalMaoDeObra + totalMateriais;
  const totalGeral = subtotal - desconto + acrescimo;

  return {
    total_mao_de_obra: Math.round(totalMaoDeObra * 100) / 100,
    total_materiais: Math.round(totalMateriais * 100) / 100,
    subtotal: Math.round(subtotal * 100) / 100,
    desconto: Math.round(desconto * 100) / 100,
    acrescimo: Math.round(acrescimo * 100) / 100,
    total_geral: Math.round(totalGeral * 100) / 100,
    quantidade_itens: itens.length,
  };
}

function formatarBRL(valor: number): string {
  return valor.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

export default function OrcamentosPage() {
  const [itens, setItens] = useState<ItemOrcamento[]>([]);
  const [clientes, setClientes] = useState<Cliente[]>([]);
  const [clienteSelecionado, setClienteSelecionado] = useState('Orçamento Avulso');

  // Campos do formulário de item
  const [descricao, setDescricao] = useState('');
  const [tipo, setTipo] = useState('Serviço (Mão de Obra)');
  const [quantidade, setQuantidade] = useState('');
  const [valorUnitario, setValorUnitario] = useState('');

  // Busca no catálogo
  const [termoBusca, setTermoBusca] = useState('');
  const [resultadosBusca, setResultadosBusca] = useState<ItemCatalogo[]>([]);
  const timerBuscaRef = useRef<NodeJS.Timeout | null>(null);

  // Ajustes financeiros e Nota Fiscal
  const [descontoStr, setDescontoStr] = useState('');
  const [descontoPctStr, setDescontoPctStr] = useState('');
  const [acrescimoStr, setAcrescimoStr] = useState('');
  const [acrescimoPctStr, setAcrescimoPctStr] = useState('');
  const [emitirNf, setEmitirNf] = useState(false);
  const [aliquotaNfStr, setAliquotaNfStr] = useState('6.0');
  const [margemPctStr, setMargemPctStr] = useState('');

  // Edição
  const [idEdicaoAtual, setIdEdicaoAtual] = useState<number | undefined>(undefined);
  const [idxEdicaoItem, setIdxEdicaoItem] = useState<number | undefined>(undefined);

  // Seleção de ambiente ativo de destino
  const [ambienteAtivoNome, setAmbienteAtivoNome] = useState<string | null>(null);

  const obterPosicaoInsercaoAmbiente = (itensAtuais: ItemOrcamento[]): number => {
    if (itensAtuais.length === 0) return 0;
    
    if (ambienteAtivoNome) {
      const idxAmbiente = itensAtuais.findIndex(it => it.tipo === 'Ambiente' && it.descricao === ambienteAtivoNome);
      if (idxAmbiente !== -1) {
        for (let i = idxAmbiente + 1; i < itensAtuais.length; i++) {
          if (itensAtuais[i].tipo === 'Ambiente') {
            return i;
          }
        }
        return itensAtuais.length;
      }
    }

    // Comportamento padrão: encontra o último ambiente na lista
    let ultimoAmbienteIdx = -1;
    for (let i = itensAtuais.length - 1; i >= 0; i--) {
      if (itensAtuais[i].tipo === 'Ambiente') {
        ultimoAmbienteIdx = i;
        break;
      }
    }

    if (ultimoAmbienteIdx === -1) return itensAtuais.length;

    for (let i = ultimoAmbienteIdx + 1; i < itensAtuais.length; i++) {
      if (itensAtuais[i].tipo === 'Ambiente') {
        return i;
      }
    }
    return itensAtuais.length;
  };

  const moverItem = useCallback((index: number, direcao: number) => {
    setItens((prev) => {
      if (index < 0 || index >= prev.length) return prev;
      
      const copia = [...prev];
      const itemAtual = copia[index];
      const novoIndex = index + direcao;

      if (novoIndex >= 0 && novoIndex < copia.length) {
        if (itemAtual.tipo !== 'Ambiente' && novoIndex === 0 && copia[0].tipo === 'Ambiente') {
          return prev;
        }
        copia[index] = copia[novoIndex];
        copia[novoIndex] = itemAtual;
      }

      return copia;
    });
  }, []);

  // Feedback
  const [toast, setToast] = useState<{ tipo: 'success' | 'error'; msg: string } | null>(null);

  const subtotal = itens.reduce((acc, it) => it.tipo === 'Ambiente' ? acc : acc + it.valor_total, 0);
  const desconto = parseFloat(descontoStr.replace(',', '.') || '0') || 0;
  const acrescimo = parseFloat(acrescimoStr.replace(',', '.') || '0') || 0;
  const resumo = calcularResumo(itens, desconto, acrescimo);
  const aliqNf = parseFloat(aliquotaNfStr.replace(',', '.') || '6.0') || 6.0;
  const impostoNfVal = (resumo.subtotal * aliqNf) / 100;

  const handleDescontoReaisChange = (valStr: string) => {
    setDescontoStr(valStr);
    const val = parseFloat(valStr.replace(',', '.')) || 0;
    if (subtotal > 0 && val > 0) {
      const pct = (val / subtotal) * 100;
      setDescontoPctStr(String(Math.round(pct * 100) / 100));
    } else {
      setDescontoPctStr('');
    }
  };

  const handleDescontoPctChange = (pctStr: string) => {
    setDescontoPctStr(pctStr);
    const pct = parseFloat(pctStr.replace(',', '.')) || 0;
    if (subtotal > 0 && pct > 0) {
      const val = (subtotal * pct) / 100;
      setDescontoStr(String(Math.round(val * 100) / 100));
    } else {
      setDescontoStr('');
    }
  };

  const handleAcrescimoReaisChange = (valStr: string) => {
    setAcrescimoStr(valStr);
    const val = parseFloat(valStr.replace(',', '.')) || 0;
    if (subtotal > 0 && val > 0) {
      const pct = (val / subtotal) * 100;
      setAcrescimoPctStr(String(Math.round(pct * 100) / 100));
    } else {
      setAcrescimoPctStr('');
    }
  };

  const handleAcrescimoPctChange = (pctStr: string) => {
    setAcrescimoPctStr(pctStr);
    const pct = parseFloat(pctStr.replace(',', '.')) || 0;
    if (subtotal > 0 && pct > 0) {
      const val = (subtotal * pct) / 100;
      setAcrescimoStr(String(Math.round(val * 100) / 100));
    } else {
      setAcrescimoStr('');
    }
  };

  useEffect(() => {
    obterClientes().then(setClientes);
  }, []);

  useEffect(() => {
    const searchParams = new URLSearchParams(window.location.search);
    const idUrl = searchParams.get('id');
    
    if (idUrl && !idEdicaoAtual) {
      const id = parseInt(idUrl, 10);
      if (!isNaN(id)) {
        Promise.all([
          obterOrcamentoPorId(id),
          obterItensDoOrcamento(id)
        ]).then(([mestre, itensDb]) => {
          if (mestre) {
            setIdEdicaoAtual(mestre.id);
            setClienteSelecionado(mestre.origem_arquivo ?? 'Orçamento Avulso');
            setDescontoStr(mestre.valor_desconto ? String(mestre.valor_desconto) : '');
            setAcrescimoStr(mestre.valor_acrescimo ? String(mestre.valor_acrescimo) : '');
            setEmitirNf(!!mestre.emitir_nf);
            if (mestre.aliquota_nf) setAliquotaNfStr(String(mestre.aliquota_nf));
            if (itensDb && itensDb.length > 0) {
              setItens(itensDb);
              const sub = itensDb.reduce((acc, it) => it.tipo === 'Ambiente' ? acc : acc + it.valor_total, 0);
              if (sub > 0 && mestre.valor_desconto) {
                const pct = (mestre.valor_desconto / sub) * 100;
                setDescontoPctStr(String(Math.round(pct * 100) / 100));
              }
              if (sub > 0 && mestre.valor_acrescimo) {
                const pct = (mestre.valor_acrescimo / sub) * 100;
                setAcrescimoPctStr(String(Math.round(pct * 100) / 100));
              }
            }
            
            window.history.replaceState({}, '', '/orcamentos');
            setToast({ tipo: 'success', msg: `Orçamento #${id} carregado para edição.` });
            setTimeout(() => setToast(null), 3000);
          }
        });
      }
    }
  }, [idEdicaoAtual]);

  const exibirToast = useCallback((tipo: 'success' | 'error', msg: string) => {
    setToast({ tipo, msg });
    setTimeout(() => setToast(null), 3000);
  }, []);

  /**
   * Aplica permanentemente a Margem (%) sobre o valor unitário de cada item (exceto Ambientes).
   * Mesma regra do Desktop (`_aplicar_porcentagem_nos_itens`): novo = unitário × (1 + %/100),
   * arredondado em 2 casas; valor total = quantidade × novo unitário. Aceita % negativa.
   */
  const aplicarMargemNosItens = useCallback(() => {
    const txt = margemPctStr.replace(',', '.').trim();
    if (!txt) return exibirToast('error', 'Digite o valor da porcentagem (%).');
    const pct = Number(txt);
    if (Number.isNaN(pct)) return exibirToast('error', 'Valor de porcentagem inválido.');
    if (pct === 0) return exibirToast('error', 'A porcentagem não pode ser zero.');

    const qtdAplicados = itens.filter((it) => it.tipo !== 'Ambiente').length;
    if (qtdAplicados === 0) return exibirToast('error', 'Nenhum item encontrado para aplicar a porcentagem.');

    const arred2 = (v: number) => Math.round(v * 100) / 100;
    setItens((prev) =>
      prev.map((it) => {
        if (it.tipo === 'Ambiente') return it;
        const novoUnit = arred2(it.valor_unitario * (1 + pct / 100));
        return { ...it, valor_unitario: novoUnit, valor_total: arred2(it.quantidade * novoUnit) };
      })
    );
    setMargemPctStr('');
    const sinal = pct > 0 ? '+' : '';
    exibirToast('success', `Margem de ${sinal}${pct.toFixed(2)}% aplicada em ${qtdAplicados} item(ns).`);
  }, [margemPctStr, itens, exibirToast]);

  const aoBuscarCatalogo = useCallback((termo: string) => {
    setTermoBusca(termo);
    if (timerBuscaRef.current) clearTimeout(timerBuscaRef.current);
    if (termo.trim().length < 2) {
      setResultadosBusca([]);
      return;
    }
    timerBuscaRef.current = setTimeout(async () => {
      const resultados = await pesquisarCatalogo(termo);
      setResultadosBusca(resultados);
    }, 400);
  }, []);

  const autocompletar = useCallback((item: ItemCatalogo) => {
    setDescricao(item.descricao);
    setTipo(item.tipo);
    setValorUnitario(String(item.valor_unitario));
    setResultadosBusca([]);
    setTermoBusca('');
  }, []);

  const adicionarItem = useCallback(() => {
    if (!descricao.trim() || !quantidade || !valorUnitario) {
      exibirToast('error', 'Preencha descrição, quantidade e valor.');
      return;
    }

    const qtd = parseFloat(quantidade.replace(',', '.'));
    const val = parseFloat(valorUnitario.replace(',', '.'));

    if (isNaN(qtd) || isNaN(val)) {
      exibirToast('error', 'Quantidade e valor devem ser números.');
      return;
    }

    const novoItem: ItemOrcamento = {
      descricao: descricao.trim(),
      tipo,
      quantidade: qtd,
      valor_unitario: val,
      valor_total: Math.round(qtd * val * 100) / 100,
    };

    setItens((prev) => {
      const copia = [...prev];
      if (idxEdicaoItem !== undefined && idxEdicaoItem >= 0 && idxEdicaoItem < copia.length) {
        copia[idxEdicaoItem] = novoItem;
      } else {
        const posicao = obterPosicaoInsercaoAmbiente(prev);
        copia.splice(posicao, 0, novoItem);
      }
      return copia;
    });

    setDescricao('');
    setQuantidade('');
    setValorUnitario('');
    setTermoBusca('');
    setResultadosBusca([]);
    setIdxEdicaoItem(undefined);
  }, [descricao, tipo, quantidade, valorUnitario, idxEdicaoItem, exibirToast, ambienteAtivoNome]);

  const adicionarAmbiente = useCallback(() => {
    if (!descricao.trim()) {
      exibirToast('error', 'Digite o nome do ambiente.');
      return;
    }
    const nomeAmb = descricao.trim().toUpperCase();

    setItens((prev) => {
      const copia = [...prev];
      if (idxEdicaoItem !== undefined && idxEdicaoItem >= 0 && idxEdicaoItem < copia.length) {
        copia[idxEdicaoItem] = {
          ...copia[idxEdicaoItem],
          descricao: nomeAmb,
        };
      } else {
        const amb: ItemOrcamento = {
          descricao: nomeAmb,
          tipo: 'Ambiente',
          quantidade: 0,
          valor_unitario: 0,
          valor_total: 0,
        };
        copia.push(amb);
      }
      return copia;
    });

    setDescricao('');
    setIdxEdicaoItem(undefined);
  }, [descricao, idxEdicaoItem, exibirToast]);

  const removerItem = useCallback((idx: number) => {
    setIdxEdicaoItem((prevEd) => {
      if (prevEd === idx) return undefined;
      if (prevEd !== undefined && prevEd > idx) return prevEd - 1;
      return prevEd;
    });
    setItens((prev) => prev.filter((_, i) => i !== idx));
  }, []);

  const editarItem = useCallback((idx: number) => {
    const item = itens[idx];
    if (!item) return;
    if (item.tipo === 'Ambiente') {
      setDescricao(item.descricao);
      setIdxEdicaoItem(idx);
      return;
    }
    setDescricao(item.descricao);
    setTipo(item.tipo);
    setQuantidade(String(item.quantidade));
    setValorUnitario(String(item.valor_unitario));
    setIdxEdicaoItem(idx);
  }, [itens]);

  const limparSessao = useCallback(() => {
    setItens([]);
    setDescontoStr('');
    setDescontoPctStr('');
    setAcrescimoStr('');
    setAcrescimoPctStr('');
    setMargemPctStr('');
    setClienteSelecionado('Orçamento Avulso');
    setIdEdicaoAtual(undefined);
    setIdxEdicaoItem(undefined);
    setDescricao('');
    setQuantidade('');
    setValorUnitario('');
    setAmbienteAtivoNome(null);
    setEmitirNf(false);
  }, []);

  const handleSalvar = useCallback(async () => {
    if (resumo.quantidade_itens === 0) {
      exibirToast('error', 'Não é possível salvar um orçamento sem itens.');
      return;
    }

    const idDb = await salvarOrcamento(
      clienteSelecionado || 'Orçamento Avulso',
      resumo.total_mao_de_obra,
      resumo.total_materiais,
      resumo.total_geral,
      itens,
      idEdicaoAtual,
      desconto,
      acrescimo,
      emitirNf,
      aliqNf,
      impostoNfVal
    );

    if (idDb) {
      exibirToast('success', `Orçamento #${idDb} gravado com sucesso!`);
      limparSessao();
    } else {
      exibirToast('error', 'Falha ao gravar orçamento. Verifique os logs.');
    }
  }, [resumo, itens, clienteSelecionado, idEdicaoAtual, desconto, acrescimo, emitirNf, aliqNf, impostoNfVal, exibirToast, limparSessao]);

  const handleGerarPDF = useCallback(async () => {
    if (resumo.quantidade_itens === 0) {
      exibirToast('error', 'Adicione itens antes de gerar o PDF.');
      return;
    }

    const fichaCliente = await obterClientePorNome(clienteSelecionado);
    const empresa = await obterDadosEmpresa();

    try {
      await gerarPDFOrcamento({
        cliente: clienteSelecionado || 'Orçamento Avulso',
        fichaCliente: (fichaCliente as unknown as Record<string, string>) ?? {},
        itens,
        maoDeObra: resumo.total_mao_de_obra,
        material: resumo.total_materiais,
        subtotal: resumo.subtotal,
        desconto,
        acrescimo,
        total: resumo.total_geral,
        empresa,
        orcamentoId: idEdicaoAtual,
        emitirNf,
        aliquotaNf: aliqNf,
        valorImpostoNf: impostoNfVal,
      });
      exibirToast('success', 'PDF gerado com sucesso!');
    } catch (erro) {
      log.error('Falha ao gerar PDF', erro);
      exibirToast('error', 'Falha ao gerar PDF.');
    }
  }, [resumo, itens, clienteSelecionado, idEdicaoAtual, desconto, acrescimo, emitirNf, aliqNf, impostoNfVal, exibirToast]);

  const handleGerarDanfe = useCallback(async () => {
    if (resumo.quantidade_itens === 0) {
      exibirToast('error', 'Adicione itens antes de gerar a DANFE.');
      return;
    }

    const fichaCliente = await obterClientePorNome(clienteSelecionado);
    const empresa = await obterDadosEmpresa();

    try {
      const { gerarPDFDanfe } = await import('@/services/pdf.service');
      await gerarPDFDanfe({
        cliente: clienteSelecionado || 'Orçamento Avulso',
        fichaCliente: (fichaCliente as unknown as Record<string, string>) ?? {},
        itens,
        totalServicos: resumo.subtotal,
        empresa,
        orcamentoId: idEdicaoAtual,
        aliquotaNf: aliqNf,
      });
      exibirToast('success', 'DANFE gerado com sucesso!');
    } catch (erro) {
      log.error('Falha ao gerar DANFE', erro);
      exibirToast('error', 'Falha ao gerar DANFE.');
    }
  }, [resumo, itens, clienteSelecionado, idEdicaoAtual, aliqNf, exibirToast]);

  return (
    <>
      <div className="page-header">
        <h1 className="page-title">🌟 Elaborar Orçamento</h1>
        <p className="page-subtitle">Monte propostas profissionais com busca rápida no catálogo</p>
      </div>

      <div className="layout-orcamento">
        {/* PAINEL ESQUERDO: Formulário */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          {/* Seletor de Cliente */}
          <div className="card">
            <div className="form-group">
              <label className="form-label" htmlFor="select-cliente">Cliente</label>
              <select
                id="select-cliente"
                className="form-select"
                value={clienteSelecionado}
                onChange={(e) => setClienteSelecionado(e.target.value)}
              >
                <option value="Orçamento Avulso">Orçamento Avulso</option>
                {clientes.map((c) => (
                  <option key={c.id} value={c.nome}>{c.nome}</option>
                ))}
              </select>
            </div>
          </div>

          {/* Busca Rápida no Catálogo */}
          <div className="card" style={{ borderColor: 'rgba(31, 106, 165, 0.3)' }}>
            <h3 className="card-title" style={{ color: 'var(--accent-gold)' }}>🔍 Busca Rápida no Catálogo</h3>
            <div className="search-bar">
              <span className="search-bar-icon">🔎</span>
              <input
                id="input-busca-catalogo"
                type="text"
                className="form-input"
                placeholder="Digite o nome do item..."
                value={termoBusca}
                onChange={(e) => aoBuscarCatalogo(e.target.value)}
              />
            </div>
            {/* Área fixa de resultados (sempre visível, como no Desktop) */}
            <div className="search-results">
              {resultadosBusca.length > 0 ? (
                resultadosBusca.map((item) => (
                  <div
                    key={item.id}
                    className="search-result-item"
                    onClick={() => autocompletar(item)}
                    title={`${item.descricao} — R$ ${formatarBRL(item.valor_unitario)}`}
                  >
                    <span className="search-result-desc">{item.descricao}</span>
                    <span className="search-result-preco">R$ {formatarBRL(item.valor_unitario)}</span>
                  </div>
                ))
              ) : (
                <div className="search-results-vazio">
                  {termoBusca.trim() ? 'Nenhum item encontrado no catálogo.' : 'Os itens pesquisados aparecem aqui.'}
                </div>
              )}
            </div>
          </div>

          {/* Detalhes do Item */}
          <div className="card" style={{ borderColor: 'rgba(224, 122, 95, 0.3)' }}>
            <h3 className="card-title">
              {idxEdicaoItem !== undefined ? '✏️ Editando Item' : 'Detalhes do Item'}
            </h3>
            <div className="form-group">
              <input id="input-descricao" type="text" className="form-input" placeholder="Descrição completa" value={descricao} onChange={(e) => setDescricao(e.target.value)} />
            </div>
            <div className="form-group">
              <select id="select-tipo" className="form-select" value={tipo} onChange={(e) => setTipo(e.target.value)}>
                <option>Serviço (Mão de Obra)</option>
                <option>Material (Produto)</option>
              </select>
            </div>
            <div className="grid-2">
              <div className="form-group">
                <input id="input-quantidade" type="text" className="form-input" placeholder="Qtd" value={quantidade} onChange={(e) => setQuantidade(e.target.value)} />
              </div>
              <div className="form-group">
                <input id="input-valor" type="text" className="form-input" placeholder="Preço Unitário" value={valorUnitario} onChange={(e) => setValorUnitario(e.target.value)} />
              </div>
            </div>
            <button id="btn-adicionar-item" className="btn btn-primary btn-full" onClick={adicionarItem} style={{ marginBottom: '8px' }}>
              + Adicionar ao Orçamento
            </button>
            <button id="btn-adicionar-ambiente" className="btn btn-purple btn-full" onClick={adicionarAmbiente}>
              ➡ Inserir Título/Ambiente
            </button>
          </div>
        </div>

        {/* PAINEL CENTRAL: Itens */}
        <div className="card" style={{ minHeight: '500px' }}>
          <h3 className="card-title">Itens do Orçamento Atual</h3>
          <div className="items-list">
            {itens.length === 0 && (
              <div className="empty-state">
                <div className="empty-state-icon">📋</div>
                <p className="empty-state-text">Nenhum item adicionado ainda</p>
              </div>
            )}
            {itens.map((item, idx) => {
              const estaAtivo = item.tipo === 'Ambiente' && item.descricao === ambienteAtivoNome;
              return (
                <div key={idx} className={`data-card ${item.tipo === 'Ambiente' ? 'item-ambiente' : ''} ${estaAtivo ? 'item-ambiente-ativo' : ''}`}>
                  <div className="data-card-info">
                    <div className="data-card-primary">
                      {item.tipo === 'Ambiente' ? (estaAtivo ? `📌 [ ${item.descricao} ]` : `📂 [ ${item.descricao} ]`) : item.descricao}
                    </div>
                    {item.tipo !== 'Ambiente' && (
                      <div className="data-card-secondary">
                        {item.quantidade}x · {item.tipo}
                      </div>
                    )}
                  </div>
                  {item.tipo !== 'Ambiente' && (
                    <div className="data-card-value">R$ {formatarBRL(item.valor_total)}</div>
                  )}
                  <div className="data-card-actions" style={{ alignItems: 'center' }}>
                    {item.tipo === 'Ambiente' && (
                      <button
                        className={`btn ${estaAtivo ? 'btn-success' : 'btn-primary'}`}
                        style={{ fontSize: '11px', padding: '6px 12px', height: '32px', display: 'flex', alignItems: 'center', gap: '4px' }}
                        onClick={() => setAmbienteAtivoNome(estaAtivo ? null : item.descricao)}
                      >
                        🎯 {estaAtivo ? 'Ativo' : 'Inserir Aqui'}
                      </button>
                    )}
                    {idx > 0 && (
                      <button className="btn btn-icon" style={{ background: '#4A5568', color: '#FFF', width: '32px', height: '32px' }} onClick={() => moverItem(idx, -1)} title="Subir">▲</button>
                    )}
                    {idx < itens.length - 1 && (
                      <button className="btn btn-icon" style={{ background: '#4A5568', color: '#FFF', width: '32px', height: '32px' }} onClick={() => moverItem(idx, 1)} title="Descer">▼</button>
                    )}
                    <button className="btn btn-icon btn-primary" style={{ width: '32px', height: '32px' }} onClick={() => editarItem(idx)} title="Editar">✏️</button>
                    <button className="btn btn-icon btn-danger" style={{ width: '32px', height: '32px' }} onClick={() => removerItem(idx)} title="Remover">✕</button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>

        {/* PAINEL DIREITO: Resumo Financeiro */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '16px' }}>
          <div className="resumo-panel">
            <h3 className="card-title" style={{ textAlign: 'center' }}>Resumo Financeiro</h3>

            <div style={{ marginBottom: '20px' }}>
              <div className="resumo-label">Mão de Obra</div>
              <div className="resumo-valor">R$ {formatarBRL(resumo.total_mao_de_obra)}</div>
            </div>
            <div style={{ marginBottom: '20px' }}>
              <div className="resumo-label">Material</div>
              <div className="resumo-valor">R$ {formatarBRL(resumo.total_materiais)}</div>
            </div>

            <div style={{ borderTop: '1px solid var(--border)', paddingTop: '16px', marginBottom: '16px' }}>
              <label className="form-label">Ajustes Finais</label>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px', marginBottom: '8px' }}>
                <input
                  id="input-desconto"
                  type="text"
                  className="form-input"
                  placeholder="Desconto (R$)"
                  value={descontoStr}
                  onChange={(e) => handleDescontoReaisChange(e.target.value)}
                  style={{ background: 'rgba(51, 24, 24, 0.5)', borderColor: '#CD7F32' }}
                />
                <input
                  id="input-desconto-pct"
                  type="text"
                  className="form-input"
                  placeholder="Desconto (%)"
                  value={descontoPctStr}
                  onChange={(e) => handleDescontoPctChange(e.target.value)}
                  style={{ background: 'rgba(51, 24, 24, 0.5)', borderColor: '#CD7F32' }}
                />
              </div>
              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '8px' }}>
                <input
                  id="input-acrescimo"
                  type="text"
                  className="form-input"
                  placeholder="Acréscimo (R$)"
                  value={acrescimoStr}
                  onChange={(e) => handleAcrescimoReaisChange(e.target.value)}
                  style={{ background: 'rgba(26, 47, 29, 0.5)', borderColor: '#28A745' }}
                />
                <input
                  id="input-acrescimo-pct"
                  type="text"
                  className="form-input"
                  placeholder="Acréscimo (%)"
                  value={acrescimoPctStr}
                  onChange={(e) => handleAcrescimoPctChange(e.target.value)}
                  style={{ background: 'rgba(26, 47, 29, 0.5)', borderColor: '#28A745' }}
                />
              </div>

              {/* Margem (%) aplicada sobre o valor unitário de todos os itens (igual ao Desktop) */}
              <div style={{ display: 'grid', gridTemplateColumns: '1fr auto', gap: '8px', marginTop: '8px' }}>
                <input
                  id="input-margem-pct"
                  type="text"
                  className="form-input"
                  placeholder="Margem (%)"
                  value={margemPctStr}
                  onChange={(e) => setMargemPctStr(e.target.value)}
                  onKeyDown={(e) => { if (e.key === 'Enter') aplicarMargemNosItens(); }}
                  style={{ borderColor: 'var(--accent-blue)' }}
                />
                <button
                  id="btn-aplicar-margem"
                  className="btn btn-primary"
                  onClick={aplicarMargemNosItens}
                  title="Aplica a porcentagem no valor unitário de todos os itens"
                >
                  Aplicar %
                </button>
              </div>

              {/* Opção de Nota Fiscal */}
              <div style={{ marginTop: '14px', paddingTop: '12px', borderTop: '1px solid var(--border)' }}>
                <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', gap: '8px' }}>
                  <label style={{ display: 'flex', alignItems: 'center', gap: '8px', cursor: 'pointer', color: 'var(--accent-blue)', fontWeight: 'bold', fontSize: '14px' }}>
                    <input
                      type="checkbox"
                      checked={emitirNf}
                      onChange={(e) => setEmitirNf(e.target.checked)}
                      style={{ width: '16px', height: '16px', cursor: 'pointer' }}
                    />
                    Emitir NF?
                  </label>
                  <input
                    type="text"
                    className="form-input"
                    placeholder="Alíq. (%)"
                    value={aliquotaNfStr}
                    onChange={(e) => setAliquotaNfStr(e.target.value)}
                    style={{ width: '85px', textAlign: 'center', padding: '6px' }}
                  />
                </div>
                {emitirNf && (
                  <div style={{ fontSize: '13px', color: 'var(--accent-gold)', textAlign: 'center', marginTop: '6px', fontWeight: 'bold' }}>
                    Imposto NF ({aliqNf}%): R$ {formatarBRL(impostoNfVal)}
                  </div>
                )}
              </div>
            </div>

            <div style={{ textAlign: 'center', padding: '16px 0', borderTop: '1px solid var(--border)' }}>
              <div className="resumo-label">TOTAL</div>
              <div className="resumo-total">R$ {formatarBRL(resumo.total_geral)}</div>
            </div>
          </div>

          <button id="btn-salvar-orcamento" className="btn btn-success btn-full" onClick={handleSalvar} style={{ padding: '14px' }}>
            {idEdicaoAtual ? 'Atualizar Orçamento' : 'Gravar Orçamento'}
          </button>
          <button id="btn-gerar-pdf" className="btn btn-coral btn-full" onClick={handleGerarPDF} style={{ padding: '14px' }}>
            📄 Gerar Recibo PDF
          </button>
          <button id="btn-gerar-danfe" className="btn btn-primary btn-full" onClick={handleGerarDanfe} style={{ padding: '14px', background: '#1E3A8A' }}>
            📄 Espelho DANFE (NF-e)
          </button>
          <button id="btn-limpar-sessao" className="btn btn-danger btn-full" onClick={limparSessao}>
            Esvaziar Lista
          </button>
        </div>
      </div>

      {/* Toast */}
      {toast && (
        <div className={`toast toast-${toast.tipo}`}>
          {toast.tipo === 'success' ? '✅' : '❌'} {toast.msg}
        </div>
      )}
    </>
  );
}
