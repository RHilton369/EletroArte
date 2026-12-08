/**
 * Interfaces TypeScript centralizadas para o domínio do EletroArte.
 * Reflete o esquema Oracle Cloud (OCI) compartilhado com o Desktop, com tipagem estrita.
 */

export interface Cliente {
  id?: number;
  nome: string;
  telefone?: string;
  endereco?: string;
  email?: string;
  cpf_cnpj?: string;
  cep?: string;
  bairro?: string;
  cidade?: string;
  estado?: string;
  created_at?: string;
}

export interface ItemCatalogo {
  id?: number;
  descricao: string;
  tipo: string;
  valor_unitario: number;
  created_at?: string;
}

export interface ItemOrcamento {
  id?: number;
  orcamento_id?: number;
  descricao: string;
  tipo: string;
  quantidade: number;
  valor_unitario: number;
  valor_total: number;
}

export interface HistoricoOrcamento {
  id?: number;
  data_registro?: string;
  origem_arquivo?: string;
  total_mao_de_obra?: number;
  total_material?: number;
  total_geral?: number;
  valor_desconto?: number;
  valor_acrescimo?: number;
  situacao?: string;
  forma_pagamento?: string;
  emitir_nf?: boolean;
  aliquota_nf?: number;
  valor_imposto_nf?: number;
  numero_nf?: string;
  chave_acesso_nf?: string;
}

export interface EmpresaConfig {
  id?: number;
  nome?: string;
  cnpj?: string;
  end_linha1?: string;
  end_linha2?: string;
  telefone?: string;
  email?: string;
  inscricao_municipal?: string;
  inscricao_estadual?: string;
  aliquota_padrao_nf?: number;
  updated_at?: string;
}

/** Estado transitório do carrinho de orçamento no frontend */
export interface ResumoFinanceiro {
  total_mao_de_obra: number;
  total_materiais: number;
  subtotal: number;
  desconto: number;
  acrescimo: number;
  total_geral: number;
  quantidade_itens: number;
}
