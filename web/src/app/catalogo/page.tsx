'use client';

import { useState, useEffect, useCallback, useRef } from 'react';
import type { ItemCatalogo } from '@/lib/types';
import { obterCatalogoCompleto, salvarItemCatalogo, excluirItemCatalogo } from '@/services/catalogo.service';
import ModalConfirmacao from '@/components/ModalConfirmacao';

function formatarBRL(valor: number): string {
  return valor.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

export default function CatalogoPage() {
  const [catalogo, setCatalogo] = useState<ItemCatalogo[]>([]);
  const [filtro, setFiltro] = useState('');
  const timerRef = useRef<NodeJS.Timeout | null>(null);

  // Formulário
  const [descricao, setDescricao] = useState('');
  const [tipo, setTipo] = useState('Serviço (Mão de Obra)');
  const [valor, setValor] = useState('');
  const [idEdicao, setIdEdicao] = useState<number | undefined>(undefined);

  const [modalExcluir, setModalExcluir] = useState<number | null>(null);
  const [toast, setToast] = useState<{ tipo: 'success' | 'error'; msg: string } | null>(null);

  const carregarCatalogo = useCallback(async () => {
    const dados = await obterCatalogoCompleto();
    setCatalogo(dados);
  }, []);

  useEffect(() => {
    carregarCatalogo();
  }, [carregarCatalogo]);

  const exibirToast = useCallback((tipo: 'success' | 'error', msg: string) => {
    setToast({ tipo, msg });
    setTimeout(() => setToast(null), 3000);
  }, []);

  const resetarForm = useCallback(() => {
    setDescricao('');
    setValor('');
    setIdEdicao(undefined);
  }, []);

  // Filtragem com debounce
  const catalogoFiltrado = (() => {
    if (!filtro.trim()) return catalogo;
    const palavras = filtro.toLowerCase().split(/\s+/);
    return catalogo.filter((item) =>
      palavras.every((p) => item.descricao.toLowerCase().includes(p))
    );
  })();

  const executarSalvamento = async (id: number | undefined) => {
    if (!descricao.trim() || !valor.trim()) {
      exibirToast('error', 'Preencha descrição e valor unitário.');
      return;
    }

    const valorNum = parseFloat(valor.replace(',', '.'));
    if (isNaN(valorNum)) {
      exibirToast('error', 'Valor unitário deve ser numérico.');
      return;
    }

    const sucesso = await salvarItemCatalogo(descricao.trim(), tipo, valorNum, id);

    if (sucesso) {
      exibirToast('success', id ? 'Item gravado no catálogo!' : 'Item duplicado no catálogo!');
      resetarForm();
      await carregarCatalogo();
    } else {
      exibirToast('error', 'Falha ao gravar item no banco.');
    }
  };

  const handleSalvar = useCallback(() => {
    executarSalvamento(idEdicao);
  }, [descricao, tipo, valor, idEdicao, exibirToast, resetarForm, carregarCatalogo]);

  const puxarEdicao = useCallback((reg: ItemCatalogo) => {
    setIdEdicao(reg.id);
    setDescricao(reg.descricao);
    setTipo(reg.tipo);
    setValor(String(reg.valor_unitario));
  }, []);

  const duplicarItem = useCallback(() => {
    executarSalvamento(undefined);
  }, [descricao, tipo, valor, exibirToast, resetarForm, carregarCatalogo]);

  const handleExcluir = useCallback(async () => {
    if (modalExcluir === null) return;

    const sucesso = await excluirItemCatalogo(modalExcluir);
    if (sucesso) {
      if (idEdicao === modalExcluir) resetarForm();
      await carregarCatalogo();
      exibirToast('success', 'Item removido do catálogo.');
    } else {
      exibirToast('error', 'Falha ao excluir item.');
    }
    setModalExcluir(null);
  }, [modalExcluir, idEdicao, resetarForm, carregarCatalogo, exibirToast]);

  return (
    <>
      <div className="page-header">
        <h1 className="page-title">🛒 Catálogo</h1>
        <p className="page-subtitle">Tabela de preços base para serviços e materiais</p>
      </div>

      <div className="layout-form-list">
        {/* Formulário */}
        <div className="card">
          <h3 className="card-title">
            {idEdicao ? '✏️ Editando Item' : 'Cadastro de Item'}
          </h3>

          <div className="form-group">
            <input id="input-cat-desc" type="text" className="form-input" placeholder="Descrição Oficial" value={descricao} onChange={(e) => setDescricao(e.target.value)} />
          </div>
          <div className="form-group">
            <select id="select-cat-tipo" className="form-select" value={tipo} onChange={(e) => setTipo(e.target.value)}>
              <option>Serviço (Mão de Obra)</option>
              <option>Material (Produto)</option>
            </select>
          </div>
          <div className="form-group">
            <input id="input-cat-valor" type="text" className="form-input" placeholder="Valor Unitário" value={valor} onChange={(e) => setValor(e.target.value)} />
          </div>

          <button
            id="btn-salvar-catalogo"
            className={`btn btn-full ${idEdicao ? 'btn-coral' : 'btn-success'}`}
            onClick={handleSalvar}
            style={{ marginBottom: '8px' }}
          >
            {idEdicao ? 'Salvar Alteração' : 'Gravar Item'}
          </button>

          {idEdicao && (
            <>
              <button id="btn-duplicar-catalogo" className="btn btn-purple btn-full" onClick={duplicarItem} style={{ marginBottom: '8px' }}>
                ✨ Duplicar como Novo
              </button>
              <button id="btn-cancelar-edicao-cat" className="btn btn-ghost btn-full" onClick={resetarForm}>
                Cancelar Edição
              </button>
            </>
          )}
        </div>

        {/* Lista */}
        <div>
          <div style={{ display: 'flex', gap: '12px', marginBottom: '16px', alignItems: 'center' }}>
            <h3 className="card-title" style={{ margin: 0 }}>Catálogo de Preços</h3>
            <div className="search-bar" style={{ flex: '0 1 400px' }}>
              <span className="search-bar-icon">🔎</span>
              <input
                id="input-busca-catalogo-page"
                type="text"
                className="form-input"
                placeholder="Pesquisar item..."
                value={filtro}
                onChange={(e) => setFiltro(e.target.value)}
              />
            </div>
          </div>

          <div className="items-list">
            {catalogoFiltrado.length === 0 && (
              <div className="empty-state">
                <div className="empty-state-icon">🛒</div>
                <p className="empty-state-text">Nenhum item no catálogo</p>
              </div>
            )}

            {catalogoFiltrado.map((reg) => {
              const ehServico = reg.tipo.toUpperCase().includes('SERVI');
              return (
                <div
                  key={reg.id}
                  className="data-card"
                  style={{ borderLeft: `3px solid ${ehServico ? 'var(--accent-blue)' : 'var(--accent-coral)'}` }}
                >
                  <div className="data-card-info">
                    <div className="data-card-primary">🔧 {reg.descricao}</div>
                    <div className="data-card-secondary">{reg.tipo}</div>
                  </div>
                  <div className="data-card-value">R$ {formatarBRL(reg.valor_unitario)}</div>
                  <div className="data-card-actions">
                    <button className="btn btn-icon btn-primary" onClick={() => puxarEdicao(reg)} title="Editar">✏️</button>
                    <button className="btn btn-icon btn-danger" onClick={() => setModalExcluir(reg.id!)} title="Excluir">✕</button>
                  </div>
                </div>
              );
            })}
          </div>
        </div>
      </div>

      {modalExcluir !== null && (
        <ModalConfirmacao
          titulo="Confirmar Exclusão"
          mensagem="Deseja remover este item do catálogo?"
          textoBotaoConfirmar="Remover"
          aoConfirmar={handleExcluir}
          aoCancelar={() => setModalExcluir(null)}
        />
      )}

      {toast && (
        <div className={`toast toast-${toast.tipo}`}>
          {toast.tipo === 'success' ? '✅' : '❌'} {toast.msg}
        </div>
      )}
    </>
  );
}
