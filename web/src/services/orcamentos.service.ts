import { supabase } from '@/lib/supabase';
import { criarLogger } from '@/lib/logger';
import type { HistoricoOrcamento, ItemOrcamento } from '@/lib/types';

const log = criarLogger('OrcamentosService');

/** Retorna o histórico resumido de orçamentos ordenados por ID decrescente. */
export async function obterHistorico(): Promise<HistoricoOrcamento[]> {
  const { data, error } = await supabase
    .from('historico_orcamentos')
    .select('id, data_registro, origem_arquivo, total_geral, valor_desconto, valor_acrescimo')
    .order('id', { ascending: false });

  if (error) {
    log.error('Falha ao obter histórico de orçamentos', error);
    return [];
  }

  return data ?? [];
}

/** Recupera os dados mestres de um orçamento específico. */
export async function obterOrcamentoPorId(orcamentoId: number): Promise<HistoricoOrcamento | null> {
  const { data, error } = await supabase
    .from('historico_orcamentos')
    .select('*')
    .eq('id', orcamentoId)
    .single();

  if (error) {
    log.error(`Falha ao obter orçamento mestre ${orcamentoId}`, error);
    return null;
  }
  return data;
}

/** Recupera todos os itens de um orçamento específico. */
export async function obterItensDoOrcamento(orcamentoId: number): Promise<ItemOrcamento[]> {
  const { data, error } = await supabase
    .from('itens_orcamento')
    .select('descricao, tipo, quantidade, valor_unitario, valor_total')
    .eq('orcamento_id', orcamentoId);

  if (error) {
    log.error(`Falha ao obter itens do orçamento ${orcamentoId}`, error);
    return [];
  }

  return data ?? [];
}

/**
 * Salva ou atualiza um orçamento completo (mestre + itens).
 * Sem suporte nativo a transações no supabase-js client,
 * a operação é feita em etapas sequenciais com rollback manual.
 */
export async function salvarOrcamento(
  origemArquivo: string,
  maoDeObra: number,
  material: number,
  total: number,
  itens: ItemOrcamento[],
  idEdicao?: number,
  desconto: number = 0,
  acrescimo: number = 0,
  emitirNf: boolean = false,
  aliquotaNf: number = 6.0,
  valorImpostoNf: number = 0
): Promise<number | null> {
  const dataAtual = new Date().toISOString();

  if (idEdicao) {
    // Atualiza mestre
    const { error: errMestre } = await supabase
      .from('historico_orcamentos')
      .update({
        origem_arquivo: origemArquivo,
        total_mao_de_obra: maoDeObra,
        total_material: material,
        total_geral: total,
        valor_desconto: desconto,
        valor_acrescimo: acrescimo,
        data_registro: dataAtual,
        emitir_nf: emitirNf,
        aliquota_nf: aliquotaNf,
        valor_imposto_nf: valorImpostoNf,
      })
      .eq('id', idEdicao);

    if (errMestre) {
      log.error('Falha ao atualizar mestre do orçamento', errMestre);
      return null;
    }

    // Remove itens antigos (CASCADE garante integridade)
    const { error: errDel } = await supabase
      .from('itens_orcamento')
      .delete()
      .eq('orcamento_id', idEdicao);

    if (errDel) {
      log.error('Falha ao limpar itens antigos do orçamento', errDel);
      return null;
    }

    // Insere novos itens
    if (itens.length > 0) {
      const itensFormatados = itens.map((item) => ({
        orcamento_id: idEdicao,
        descricao: item.descricao,
        tipo: item.tipo,
        quantidade: item.quantidade,
        valor_unitario: item.valor_unitario,
        valor_total: item.valor_total,
      }));

      const { error: errItens } = await supabase
        .from('itens_orcamento')
        .insert(itensFormatados);

      if (errItens) {
        log.error('Falha ao inserir itens atualizados do orçamento', errItens);
        return null;
      }
    }

    log.info(`Orçamento ${idEdicao} atualizado com sucesso.`);
    return idEdicao;
  }

  // Inserção de novo orçamento
  const { data, error: errInsert } = await supabase
    .from('historico_orcamentos')
    .insert({
      data_registro: dataAtual,
      origem_arquivo: origemArquivo,
      total_mao_de_obra: maoDeObra,
      total_material: material,
      total_geral: total,
      valor_desconto: desconto,
      valor_acrescimo: acrescimo,
      emitir_nf: emitirNf,
      aliquota_nf: aliquotaNf,
      valor_imposto_nf: valorImpostoNf,
    })
    .select('id')
    .single();

  if (errInsert || !data) {
    log.error('Falha ao inserir novo orçamento', errInsert);
    return null;
  }

  const novoId = data.id;

  if (itens.length > 0) {
    const itensFormatados = itens.map((item) => ({
      orcamento_id: novoId,
      descricao: item.descricao,
      tipo: item.tipo,
      quantidade: item.quantidade,
      valor_unitario: item.valor_unitario,
      valor_total: item.valor_total,
    }));

    const { error: errItens } = await supabase
      .from('itens_orcamento')
      .insert(itensFormatados);

    if (errItens) {
      log.error('Falha ao inserir itens do novo orçamento', errItens);
      await supabase.from('historico_orcamentos').delete().eq('id', novoId);
      return null;
    }
  }

  log.info(`Orçamento ${novoId} gravado com sucesso.`);
  return novoId;
}

/** Exclui um orçamento e seus itens (CASCADE no banco). */
export async function deletarOrcamento(orcamentoId: number): Promise<boolean> {
  const { error } = await supabase
    .from('historico_orcamentos')
    .delete()
    .eq('id', orcamentoId);

  if (error) {
    log.error(`Falha ao deletar orçamento ${orcamentoId}`, error);
    return false;
  }

  return true;
}
