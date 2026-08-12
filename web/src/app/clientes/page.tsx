'use client';

import { useState, useEffect, useCallback } from 'react';
import type { Cliente } from '@/lib/types';
import { obterClientes, salvarCliente, excluirCliente } from '@/services/clientes.service';
import ModalConfirmacao from '@/components/ModalConfirmacao';

export default function ClientesPage() {
  const [clientes, setClientes] = useState<Cliente[]>([]);
  const [formData, setFormData] = useState<Cliente>({ nome: '' });
  const [idEdicao, setIdEdicao] = useState<number | undefined>(undefined);
  const [modalExcluir, setModalExcluir] = useState<number | null>(null);
  const [toast, setToast] = useState<{ tipo: 'success' | 'error'; msg: string } | null>(null);
  const [busca, setBusca] = useState('');

  const clientesFiltrados = clientes.filter((cli) => {
    const termo = busca.toLowerCase().trim();
    if (!termo) return true;
    const palavras = termo.split(/\s+/);
    return palavras.every(
      (p) =>
        (cli.nome && cli.nome.toLowerCase().includes(p)) ||
        (cli.telefone && cli.telefone.toLowerCase().includes(p))
    );
  });

  const carregarClientes = useCallback(async () => {
    const dados = await obterClientes();
    setClientes(dados);
  }, []);

  useEffect(() => {
    carregarClientes();
  }, [carregarClientes]);

  const exibirToast = useCallback((tipo: 'success' | 'error', msg: string) => {
    setToast({ tipo, msg });
    setTimeout(() => setToast(null), 3000);
  }, []);

  const resetarForm = useCallback(() => {
    setFormData({ nome: '' });
    setIdEdicao(undefined);
  }, []);

  const handleSalvar = useCallback(async () => {
    if (!formData.nome.trim()) {
      exibirToast('error', 'O Nome do Cliente é obrigatório.');
      return;
    }

    const dados: Cliente = { ...formData, id: idEdicao };
    const sucesso = await salvarCliente(dados);

    if (sucesso) {
      exibirToast('success', 'Ficha do cliente atualizada com sucesso!');
      resetarForm();
      await carregarClientes();
    } else {
      exibirToast('error', 'Falha ao gravar dados no banco.');
    }
  }, [formData, idEdicao, exibirToast, resetarForm, carregarClientes]);

  const puxarEdicao = useCallback((cli: Cliente) => {
    setFormData({
      nome: cli.nome ?? '',
      telefone: cli.telefone ?? '',
      email: cli.email ?? '',
      cpf_cnpj: cli.cpf_cnpj ?? '',
      endereco: cli.endereco ?? '',
      cep: cli.cep ?? '',
      bairro: cli.bairro ?? '',
      cidade: cli.cidade ?? '',
      estado: cli.estado ?? '',
    });
    setIdEdicao(cli.id);
  }, []);

  const handleExcluir = useCallback(async () => {
    if (modalExcluir === null) return;

    const sucesso = await excluirCliente(modalExcluir);
    if (sucesso) {
      exibirToast('success', 'Cliente excluído com sucesso.');
      if (idEdicao === modalExcluir) resetarForm();
      await carregarClientes();
    } else {
      exibirToast('error', 'Falha ao excluir cliente.');
    }
    setModalExcluir(null);
  }, [modalExcluir, idEdicao, exibirToast, resetarForm, carregarClientes]);

  const atualizarCampo = (campo: keyof Cliente, valor: string) => {
    setFormData((prev) => ({ ...prev, [campo]: valor }));
  };

  const CAMPOS_FORM: { campo: keyof Cliente; placeholder: string; id: string }[] = [
    { campo: 'nome', placeholder: 'NOME (Obrigatório)', id: 'input-cli-nome' },
    { campo: 'telefone', placeholder: 'TELEFONE', id: 'input-cli-telefone' },
    { campo: 'email', placeholder: 'E-MAIL', id: 'input-cli-email' },
    { campo: 'cpf_cnpj', placeholder: 'CPF/CNPJ', id: 'input-cli-cpf' },
    { campo: 'endereco', placeholder: 'ENDEREÇO', id: 'input-cli-endereco' },
    { campo: 'cep', placeholder: 'CEP', id: 'input-cli-cep' },
    { campo: 'bairro', placeholder: 'BAIRRO', id: 'input-cli-bairro' },
    { campo: 'cidade', placeholder: 'CIDADE', id: 'input-cli-cidade' },
    { campo: 'estado', placeholder: 'ESTADO (Sigla)', id: 'input-cli-estado' },
  ];

  return (
    <>
      <div className="page-header">
        <h1 className="page-title">👥 Clientes</h1>
        <p className="page-subtitle">Cadastro e gerenciamento de clientes (CRM)</p>
      </div>

      <div className="layout-form-list">
        {/* Formulário */}
        <div className="card">
          <h3 className="card-title">
            {idEdicao ? '✏️ Editando Cliente' : 'Cadastro de Cliente'}
          </h3>

          {CAMPOS_FORM.map(({ campo, placeholder, id }) => (
            <div className="form-group" key={campo}>
              <input
                id={id}
                type="text"
                className="form-input"
                placeholder={placeholder}
                value={(formData[campo] as string) ?? ''}
                onChange={(e) => atualizarCampo(campo, e.target.value)}
              />
            </div>
          ))}

          <button
            id="btn-salvar-cliente"
            className={`btn btn-full ${idEdicao ? 'btn-coral' : 'btn-primary'}`}
            onClick={handleSalvar}
            style={{ marginBottom: '8px' }}
          >
            {idEdicao ? 'Salvar Alterações' : 'Gravar Cliente'}
          </button>

          {idEdicao && (
            <button id="btn-cancelar-edicao-cli" className="btn btn-ghost btn-full" onClick={resetarForm}>
              Cancelar Edição
            </button>
          )}
        </div>

        {/* Lista */}
        <div>
          <h3 className="card-title" style={{ marginBottom: '16px' }}>Clientes Cadastrados</h3>
          
          <div className="form-group" style={{ marginBottom: '16px' }}>
            <input
              type="text"
              className="form-input"
              placeholder="🔎 Pesquisar por cliente (nome ou telefone)..."
              value={busca}
              onChange={(e) => setBusca(e.target.value)}
            />
          </div>

          <div className="items-list">
            {clientesFiltrados.length === 0 && (
              <div className="empty-state">
                <div className="empty-state-icon">👤</div>
                <p className="empty-state-text">
                  {busca ? 'Nenhum cliente correspondente' : 'Nenhum cliente cadastrado'}
                </p>
              </div>
            )}

            {clientesFiltrados.map((cli) => (
              <div key={cli.id} className="data-card">
                <div className="data-card-info">
                  <div className="data-card-primary">👤 {cli.nome}</div>
                  {cli.telefone && (
                    <div className="data-card-secondary">📞 {cli.telefone}</div>
                  )}
                </div>
                <div className="data-card-actions">
                  <button className="btn btn-icon btn-primary" onClick={() => puxarEdicao(cli)} title="Editar">✏️</button>
                  <button className="btn btn-icon btn-danger" onClick={() => setModalExcluir(cli.id!)} title="Excluir">✕</button>
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {modalExcluir !== null && (
        <ModalConfirmacao
          titulo="Confirmar Exclusão"
          mensagem="Deseja excluir permanentemente este cliente?"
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
