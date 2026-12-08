'use server';

import { consultar, executar } from '@/lib/oracle';
import { criarLogger } from '@/lib/logger';
import type { Cliente } from '@/lib/types';

const log = criarLogger('ClientesService');

const COLUNAS = 'id, nome, telefone, email, cpf_cnpj, endereco, cep, bairro, cidade, estado';

/** Retorna a lista completa de clientes ordenados por nome (Oracle OCI). */
export async function obterClientes(): Promise<Cliente[]> {
  try {
    return await consultar<Cliente>(`SELECT ${COLUNAS} FROM clientes ORDER BY nome ASC`);
  } catch (erro) {
    log.error('Falha ao obter lista de clientes', erro);
    return [];
  }
}

/** Busca um cliente específico pelo nome exato. */
export async function obterClientePorNome(nome: string): Promise<Cliente | null> {
  try {
    const linhas = await consultar<Cliente>(`SELECT ${COLUNAS} FROM clientes WHERE nome = :nome`, { nome });
    return linhas[0] ?? null;
  } catch (erro) {
    log.error(`Falha ao buscar cliente por nome: ${nome}`, erro);
    return null;
  }
}

/** Salva ou atualiza um cliente no banco de dados. */
export async function salvarCliente(dados: Cliente): Promise<boolean> {
  const binds = {
    nome: dados.nome ?? '',
    telefone: dados.telefone ?? '',
    email: dados.email ?? '',
    cpf_cnpj: dados.cpf_cnpj ?? '',
    endereco: dados.endereco ?? '',
    cep: dados.cep ?? '',
    bairro: dados.bairro ?? '',
    cidade: dados.cidade ?? '',
    estado: dados.estado ?? '',
  };

  try {
    if (dados.id) {
      await executar(
        `UPDATE clientes SET nome = :nome, telefone = :telefone, email = :email, cpf_cnpj = :cpf_cnpj,
           endereco = :endereco, cep = :cep, bairro = :bairro, cidade = :cidade, estado = :estado
         WHERE id = :id`,
        { ...binds, id: dados.id }
      );
    } else {
      await executar(
        `INSERT INTO clientes (nome, telefone, email, cpf_cnpj, endereco, cep, bairro, cidade, estado)
         VALUES (:nome, :telefone, :email, :cpf_cnpj, :endereco, :cep, :bairro, :cidade, :estado)`,
        binds
      );
    }
    return true;
  } catch (erro) {
    log.error('Falha ao salvar cliente', erro);
    return false;
  }
}

/** Remove permanentemente um cliente pelo ID. */
export async function excluirCliente(clienteId: number): Promise<boolean> {
  try {
    await executar('DELETE FROM clientes WHERE id = :id', { id: clienteId });
    return true;
  } catch (erro) {
    log.error(`Falha ao excluir cliente ID ${clienteId}`, erro);
    return false;
  }
}
