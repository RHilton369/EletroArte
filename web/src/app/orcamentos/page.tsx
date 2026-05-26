'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import type { ItemOrcamento, ItemCatalogo, Cliente, ResumoFinanceiro, EmpresaConfig } from '@/lib/types';
import { pesquisarCatalogo } from '@/services/catalogo.service';
import { obterClientes, obterClientePorNome } from '@/services/clientes.service';
import { salvarOrcamento } from '@/services/orcamentos.service';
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

  // Ajustes financeiros
  const [descontoStr, setDescontoStr] = useState('');
  const [acrescimoStr, setAcrescimoStr] = useState('');

  // Edição
  const [idEdicaoAtual, setIdEdicaoAtual] = useState<number | undefined>(undefined);
  const [idxEdicaoItem, setIdxEdicaoItem] = useState<number | undefined>(undefined);

  // Feedback
  const [toast, setToast] = useState<{ tipo: 'success' | 'error'; msg: string } | null>(null);

  const desconto = parseFloat(descontoStr.replace(',', '.') || '0') || 0;
  const acrescimo = parseFloat(acrescimoStr.replace(',', '.') || '0') || 0;
  const resumo = calcularResumo(itens, desconto, acrescimo);

  useEffect(() => {
    obterClientes().then(setClientes);
  }, []);

  const exibirToast = useCallback((tipo: 'success' | 'error', msg: string) => {
    setToast({ tipo, msg });
    setTimeout(() => setToast(null), 3000);
  }, []);

  // Busca com debounce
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
      if (idxEdicaoItem !== undefined) {
        const copia = [...prev];
        copia.splice(idxEdicaoItem, 0, novoItem);
        return copia;
      }
      return [...prev, novoItem];
    });

    setDescricao('');
    setQuantidade('');
    setValorUnitario('');
    setTermoBusca('');
    setResultadosBusca([]);
    setIdxEdicaoItem(undefined);
  }, [descricao, tipo, quantidade, valorUnitario, idxEdicaoItem, exibirToast]);

  const adicionarAmbiente = useCallback(() => {
    if (!descricao.trim()) {
      exibirToast('error', 'Digite o nome do ambiente.');
      return;
    }
    const amb: ItemOrcamento = {
      descricao: descricao.trim().toUpperCase(),
      tipo: 'Ambiente',
      quantidade: 0,
      valor_unitario: 0,
      valor_total: 0,
    };
    setItens((prev) => [...prev, amb]);
    setDescricao('');
  }, [descricao, exibirToast]);

  const removerItem = useCallback((idx: number) => {
    setItens((prev) => prev.filter((_, i) => i !== idx));
  }, []);

  const editarItem = useCallback((idx: number) => {
    const item = itens[idx];
    if (item.tipo === 'Ambiente') {
      setDescricao(item.descricao);
      removerItem(idx);
      return;
    }
    setDescricao(item.descricao);
    setTipo(item.tipo);
    setQuantidade(String(item.quantidade));
    setValorUnitario(String(item.valor_unitario));
    setIdxEdicaoItem(idx);
    setItens((prev) => prev.filter((_, i) => i !== idx));
  }, [itens, removerItem]);

  const limparSessao = useCallback(() => {
    setItens([]);
    setDescontoStr('');
    setAcrescimoStr('');
    setClienteSelecionado('Orçamento Avulso');
    setIdEdicaoAtual(undefined);
    setIdxEdicaoItem(undefined);
    setDescricao('');
    setQuantidade('');
    setValorUnitario('');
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
      acrescimo
    );

    if (idDb) {
      exibirToast('success', `Orçamento #${idDb} gravado com sucesso!`);
      limparSessao();
    } else {
      exibirToast('error', 'Falha ao gravar orçamento. Verifique os logs.');
    }
  }, [resumo, itens, clienteSelecionado, idEdicaoAtual, desconto, acrescimo, exibirToast, limparSessao]);

  const handleGerarPDF = useCallback(async () => {
    if (resumo.quantidade_itens === 0) {
      exibirToast('error', 'Adicione itens antes de gerar o PDF.');
      return;
    }

    const fichaCliente = await obterClientePorNome(clienteSelecionado);
    const empresa = await obterDadosEmpresa();

    try {
      gerarPDFOrcamento({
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
      });
      exibirToast('success', 'PDF gerado com sucesso!');
    } catch (erro) {
      log.error('Falha ao gerar PDF', erro);
      exibirToast('error', 'Falha ao gerar PDF.');
    }
  }, [resumo, itens, clienteSelecionado, idEdicaoAtual, desconto, acrescimo, exibirToast]);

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
            {resultadosBusca.length > 0 && (
              <div className="search-results">
                {resultadosBusca.map((item) => (
                  <div
                    key={item.id}
                    className="search-result-item"
                    onClick={() => autocompletar(item)}
                  >
                    {item.descricao} — R$ {formatarBRL(item.valor_unitario)}
                  </div>
                ))}
              </div>
            )}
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
            {itens.map((item, idx) => (
              <div key={idx} className={`data-card ${item.tipo === 'Ambiente' ? 'item-ambiente' : ''}`}>
                <div className="data-card-info">
                  <div className="data-card-primary">
                    {item.tipo === 'Ambiente' ? `📂 [ ${item.descricao} ]` : item.descricao}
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
                <div className="data-card-actions">
                  <button className="btn btn-icon btn-primary" onClick={() => editarItem(idx)} title="Editar">✏️</button>
                  <button className="btn btn-icon btn-danger" onClick={() => removerItem(idx)} title="Remover">✕</button>
                </div>
              </div>
            ))}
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
              <div className="form-group">
                <input id="input-desconto" type="text" className="form-input" placeholder="Desconto (R$)" value={descontoStr} onChange={(e) => setDescontoStr(e.target.value)} style={{ background: 'rgba(51, 24, 24, 0.5)' }} />
              </div>
              <div className="form-group">
                <input id="input-acrescimo" type="text" className="form-input" placeholder="Acréscimo (R$)" value={acrescimoStr} onChange={(e) => setAcrescimoStr(e.target.value)} style={{ background: 'rgba(26, 47, 29, 0.5)' }} />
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
