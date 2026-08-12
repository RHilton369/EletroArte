'use client';

import { useState, useEffect, useCallback } from 'react';
import { useRouter } from 'next/navigation';
import type { HistoricoOrcamento, ItemOrcamento } from '@/lib/types';
import { obterHistorico, obterItensDoOrcamento, deletarOrcamento } from '@/services/orcamentos.service';
import ModalConfirmacao from '@/components/ModalConfirmacao';

function formatarBRL(valor: number): string {
  return valor.toLocaleString('pt-BR', { minimumFractionDigits: 2, maximumFractionDigits: 2 });
}

function formatarData(iso: string): string {
  try {
    return new Date(iso).toLocaleDateString('pt-BR', {
      day: '2-digit', month: '2-digit', year: 'numeric',
      hour: '2-digit', minute: '2-digit',
    });
  } catch {
    return iso;
  }
}

export default function HistoricoPage() {
  const router = useRouter();
  const [registros, setRegistros] = useState<HistoricoOrcamento[]>([]);
  const [filtro, setFiltro] = useState('');
  const [modalExcluir, setModalExcluir] = useState<number | null>(null);
  const [toast, setToast] = useState<{ tipo: 'success' | 'error'; msg: string } | null>(null);

  const carregarHistorico = useCallback(async () => {
    const dados = await obterHistorico();
    setRegistros(dados);
  }, []);

  useEffect(() => {
    carregarHistorico();
  }, [carregarHistorico]);

  const registrosFiltrados = filtro
    ? registros.filter((r) => {
        const palavras = filtro.toLowerCase().split(/\s+/);
        return palavras.every((p) => (r.origem_arquivo ?? '').toLowerCase().includes(p));
      })
    : registros;

  const handleExcluir = useCallback(async () => {
    if (modalExcluir === null) return;

    const sucesso = await deletarOrcamento(modalExcluir);
    if (sucesso) {
      setToast({ tipo: 'success', msg: `Orçamento #${modalExcluir} excluído.` });
      await carregarHistorico();
    } else {
      setToast({ tipo: 'error', msg: 'Falha ao excluir registro.' });
    }
    setModalExcluir(null);
    setTimeout(() => setToast(null), 3000);
  }, [modalExcluir, carregarHistorico]);

  return (
    <>
      <div className="page-header">
        <h1 className="page-title">📚 Histórico</h1>
        <p className="page-subtitle">Consulta e gerenciamento de orçamentos salvos</p>
      </div>

      <div style={{ display: 'flex', gap: '12px', marginBottom: '24px', alignItems: 'center', justifyContent: 'center' }}>
        <div className="search-bar" style={{ flex: '0 1 450px' }}>
          <span className="search-bar-icon">🔎</span>
          <input
            id="input-busca-historico"
            type="text"
            className="form-input"
            placeholder="Pesquisar por cliente..."
            value={filtro}
            onChange={(e) => setFiltro(e.target.value)}
          />
        </div>
        <button id="btn-atualizar-historico" className="btn btn-primary" onClick={carregarHistorico}>
          🔄 Atualizar
        </button>
      </div>

      <div className="items-list">
        {registrosFiltrados.length === 0 && (
          <div className="empty-state">
            <div className="empty-state-icon">📭</div>
            <p className="empty-state-text">Nenhum orçamento encontrado</p>
          </div>
        )}

        {registrosFiltrados.map((reg) => (
          <div key={reg.id} className="data-card">
            <div className="data-card-info">
              <div className="data-card-primary">
                #{reg.id} — {reg.origem_arquivo ?? 'Avulso'}
              </div>
              <div className="data-card-secondary">
                {formatarData(reg.data_registro ?? '')}
              </div>
            </div>
            <div className="data-card-value" style={{ marginRight: '16px' }}>
              R$ {formatarBRL(reg.total_geral ?? 0)}
            </div>
            <div className="data-card-actions">
              <button
                className="btn btn-icon btn-ghost"
                style={{ backgroundColor: 'var(--border)' }}
                onClick={() => router.push(`/orcamentos?id=${reg.id}`)}
                title="Editar/Visualizar"
              >
                👁️
              </button>
              <button
                className="btn btn-icon btn-danger"
                onClick={() => setModalExcluir(reg.id!)}
                title="Excluir"
              >
                ✕
              </button>
            </div>
          </div>
        ))}
      </div>

      {modalExcluir !== null && (
        <ModalConfirmacao
          titulo="Confirmar Exclusão"
          mensagem={`Deseja excluir permanentemente o orçamento #${modalExcluir}?`}
          textoBotaoConfirmar="Excluir"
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
