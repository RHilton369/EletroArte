import { supabase } from '@/lib/supabase';
import { criarLogger } from '@/lib/logger';
import type { ItemCatalogo } from '@/lib/types';

const log = criarLogger('CatalogoService');

/** Retorna todos os itens do catálogo ordenados por descrição. */
export async function obterCatalogoCompleto(): Promise<ItemCatalogo[]> {
  const { data, error } = await supabase
    .from('catalogo_itens')
    .select('id, descricao, tipo, valor_unitario')
    .order('descricao', { ascending: true });

  if (error) {
    log.error('Falha ao obter catálogo completo', error);
    return [];
  }

  return data ?? [];
}

/** Busca itens no catálogo filtrando por múltiplos termos (AND logic, client-side). */
export async function pesquisarCatalogo(termo: string): Promise<ItemCatalogo[]> {
  const termoLimpo = termo.toLowerCase().trim();
  if (!termoLimpo) return [];

  const palavras = termoLimpo.split(/\s+/);
  const catalogo = await obterCatalogoCompleto();

  // Filtro em memória para consistência com acentuação e múltiplos termos
  const resultados = catalogo.filter((item) =>
    palavras.every((p) => item.descricao.toLowerCase().includes(p))
  );

  return resultados.slice(0, 20);
}

/** Salva ou atualiza um item no catálogo. */
export async function salvarItemCatalogo(
  descricao: string,
  tipo: string,
  valor: number,
  idEdicao?: number
): Promise<boolean> {
  if (idEdicao) {
    const { error } = await supabase
      .from('catalogo_itens')
      .update({ descricao, tipo, valor_unitario: valor })
      .eq('id', idEdicao);

    if (error) {
      log.error('Falha ao atualizar item no catálogo', error);
      return false;
    }
    return true;
  }

  const { error } = await supabase
    .from('catalogo_itens')
    .insert({ descricao, tipo, valor_unitario: valor });

  if (error) {
    log.error('Falha ao inserir item no catálogo', error);
    return false;
  }
  return true;
}

/** Remove permanentemente um item do catálogo. */
export async function excluirItemCatalogo(itemId: number): Promise<boolean> {
  const { error } = await supabase
    .from('catalogo_itens')
    .delete()
    .eq('id', itemId);

  if (error) {
    log.error(`Falha ao excluir item do catálogo ID ${itemId}`, error);
    return false;
  }
  return true;
}
