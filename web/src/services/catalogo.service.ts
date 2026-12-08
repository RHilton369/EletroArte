'use server';

import { consultar, executar } from '@/lib/oracle';
import { criarLogger } from '@/lib/logger';
import type { ItemCatalogo } from '@/lib/types';

const log = criarLogger('CatalogoService');

/** Retorna todos os itens do catálogo ordenados por descrição (Oracle OCI). */
export async function obterCatalogoCompleto(): Promise<ItemCatalogo[]> {
  try {
    return await consultar<ItemCatalogo>(
      'SELECT id, descricao, tipo, valor_unitario FROM catalogo_itens ORDER BY descricao ASC'
    );
  } catch (erro) {
    log.error('Falha ao obter catálogo completo', erro);
    return [];
  }
}

/** Busca itens no catálogo filtrando por múltiplos termos (lógica AND). */
export async function pesquisarCatalogo(termo: string): Promise<ItemCatalogo[]> {
  const termoLimpo = termo.toLowerCase().trim();
  if (!termoLimpo) return [];

  const palavras = termoLimpo.split(/\s+/);
  const catalogo = await obterCatalogoCompleto();

  return catalogo
    .filter((item) => palavras.every((p) => item.descricao.toLowerCase().includes(p)))
    .slice(0, 20);
}

/** Salva ou atualiza um item no catálogo. */
export async function salvarItemCatalogo(
  descricao: string,
  tipo: string,
  valor: number,
  idEdicao?: number
): Promise<boolean> {
  try {
    if (idEdicao) {
      await executar(
        'UPDATE catalogo_itens SET descricao = :descricao, tipo = :tipo, valor_unitario = :valor WHERE id = :id',
        { descricao, tipo, valor, id: idEdicao }
      );
    } else {
      await executar(
        'INSERT INTO catalogo_itens (descricao, tipo, valor_unitario) VALUES (:descricao, :tipo, :valor)',
        { descricao, tipo, valor }
      );
    }
    return true;
  } catch (erro) {
    log.error('Falha ao salvar item no catálogo', erro);
    return false;
  }
}

/** Remove permanentemente um item do catálogo. */
export async function excluirItemCatalogo(itemId: number): Promise<boolean> {
  try {
    await executar('DELETE FROM catalogo_itens WHERE id = :id', { id: itemId });
    return true;
  } catch (erro) {
    log.error(`Falha ao excluir item do catálogo ID ${itemId}`, erro);
    return false;
  }
}
