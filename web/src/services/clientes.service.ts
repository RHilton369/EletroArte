import { supabase } from '@/lib/supabase';
import { criarLogger } from '@/lib/logger';
import type { Cliente } from '@/lib/types';

const log = criarLogger('ClientesService');

/** Retorna a lista completa de clientes ordenados por nome. */
export async function obterClientes(): Promise<Cliente[]> {
  const { data, error } = await supabase
    .from('clientes')
    .select('*')
    .order('nome', { ascending: true });

  if (error) {
    log.error('Falha ao obter lista de clientes', error);
    return [];
  }

  return data ?? [];
}

/** Busca um cliente específico pelo nome exato. */
export async function obterClientePorNome(nome: string): Promise<Cliente | null> {
  const { data, error } = await supabase
    .from('clientes')
    .select('*')
    .eq('nome', nome)
    .maybeSingle();

  if (error) {
    log.error(`Falha ao buscar cliente por nome: ${nome}`, error);
    return null;
  }

  return data;
}

/** Salva ou atualiza um cliente no banco de dados. */
export async function salvarCliente(dados: Cliente): Promise<boolean> {
  if (dados.id) {
    const { error } = await supabase
      .from('clientes')
      .update({
        nome: dados.nome,
        telefone: dados.telefone,
        endereco: dados.endereco,
        email: dados.email,
        cpf_cnpj: dados.cpf_cnpj,
        cep: dados.cep,
        bairro: dados.bairro,
        cidade: dados.cidade,
        estado: dados.estado,
      })
      .eq('id', dados.id);

    if (error) {
      log.error('Falha ao atualizar cliente', error);
      return false;
    }
    return true;
  }

  const { error } = await supabase
    .from('clientes')
    .insert({
      nome: dados.nome,
      telefone: dados.telefone,
      endereco: dados.endereco,
      email: dados.email,
      cpf_cnpj: dados.cpf_cnpj,
      cep: dados.cep,
      bairro: dados.bairro,
      cidade: dados.cidade,
      estado: dados.estado,
    });

  if (error) {
    log.error('Falha ao inserir novo cliente', error);
    return false;
  }
  return true;
}

/** Remove permanentemente um cliente pelo ID. */
export async function excluirCliente(clienteId: number): Promise<boolean> {
  const { error } = await supabase
    .from('clientes')
    .delete()
    .eq('id', clienteId);

  if (error) {
    log.error(`Falha ao excluir cliente ID ${clienteId}`, error);
    return false;
  }
  return true;
}
