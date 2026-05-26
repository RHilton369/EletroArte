'use client';

import { useState, useEffect, useCallback } from 'react';
import type { EmpresaConfig } from '@/lib/types';
import { obterDadosEmpresa, salvarDadosEmpresa } from '@/services/empresa.service';

export default function ConfiguracoesPage() {
  const [formData, setFormData] = useState<EmpresaConfig>({});
  const [toast, setToast] = useState<{ tipo: 'success' | 'error'; msg: string } | null>(null);

  const carregarDados = useCallback(async () => {
    const dados = await obterDadosEmpresa();
    setFormData(dados);
  }, []);

  useEffect(() => {
    carregarDados();
  }, [carregarDados]);

  const exibirToast = useCallback((tipo: 'success' | 'error', msg: string) => {
    setToast({ tipo, msg });
    setTimeout(() => setToast(null), 3000);
  }, []);

  const atualizarCampo = (campo: keyof EmpresaConfig, valor: string) => {
    setFormData((prev) => ({ ...prev, [campo]: valor }));
  };

  const handleSalvar = useCallback(async () => {
    const sucesso = await salvarDadosEmpresa(formData);
    if (sucesso) {
      exibirToast('success', 'Dados da empresa salvos!');
    } else {
      exibirToast('error', 'Falha ao salvar dados da empresa.');
    }
  }, [formData, exibirToast]);

  const CAMPOS_FORM: { campo: keyof EmpresaConfig; placeholder: string; id: string }[] = [
    { campo: 'nome', placeholder: 'Nome da Empresa / Eletricista', id: 'input-emp-nome' },
    { campo: 'cnpj', placeholder: 'CNPJ ou CPF', id: 'input-emp-cnpj' },
    { campo: 'end_linha1', placeholder: 'Endereço Linha 1', id: 'input-emp-end1' },
    { campo: 'end_linha2', placeholder: 'Endereço Linha 2', id: 'input-emp-end2' },
    { campo: 'telefone', placeholder: 'Telefone', id: 'input-emp-tel' },
    { campo: 'email', placeholder: 'E-mail', id: 'input-emp-email' },
  ];

  return (
    <>
      <div className="page-header">
        <h1 className="page-title">⚙️ Configurações</h1>
        <p className="page-subtitle">Dados da empresa para a folha timbrada dos PDFs</p>
      </div>

      <div style={{ maxWidth: '560px', margin: '0 auto' }}>
        <div className="card">
          <h3 className="card-title" style={{ color: '#A8D0E6', textAlign: 'center' }}>
            Configurações da Empresa (PDF)
          </h3>

          {CAMPOS_FORM.map(({ campo, placeholder, id }) => (
            <div className="form-group" key={campo}>
              <label className="form-label" htmlFor={id}>{placeholder}</label>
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
            id="btn-salvar-empresa"
            className="btn btn-coral btn-full"
            onClick={handleSalvar}
            style={{ padding: '14px', marginTop: '12px' }}
          >
            Salvar Configurações
          </button>
        </div>
      </div>

      {toast && (
        <div className={`toast toast-${toast.tipo}`}>
          {toast.tipo === 'success' ? '✅' : '❌'} {toast.msg}
        </div>
      )}
    </>
  );
}
