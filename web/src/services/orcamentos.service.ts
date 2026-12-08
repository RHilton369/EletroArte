'use server';

import { comConexao, consultar, dataAtualFormatoDesktop, oracledb } from '@/lib/oracle';
import { criarLogger } from '@/lib/logger';
import type { HistoricoOrcamento, ItemOrcamento } from '@/lib/types';

const log = criarLogger('OrcamentosService');

type LinhaHistorico = Omit<HistoricoOrcamento, 'emitir_nf'> & { emitir_nf?: number };

/** No Oracle `emitir_nf` é NUMBER(1); a Web trabalha com boolean. */
function normalizarMestre(linha: LinhaHistorico): HistoricoOrcamento {
  return { ...linha, emitir_nf: Number(linha.emitir_nf ?? 0) === 1 };
}

/** Retorna o histórico resumido de orçamentos ordenados por ID decrescente (Oracle OCI). */
export async function obterHistorico(): Promise<HistoricoOrcamento[]> {
  try {
    const linhas = await consultar<LinhaHistorico>(
      `SELECT id, data_registro, origem_arquivo, total_geral, valor_desconto, valor_acrescimo,
              situacao, forma_pagamento, emitir_nf, aliquota_nf, valor_imposto_nf, numero_nf, chave_acesso_nf
       FROM historico_orcamentos ORDER BY id DESC`
    );
    return linhas.map(normalizarMestre);
  } catch (erro) {
    log.error('Falha ao obter histórico de orçamentos', erro);
    return [];
  }
}

/** Recupera os dados mestres de um orçamento específico. */
export async function obterOrcamentoPorId(orcamentoId: number): Promise<HistoricoOrcamento | null> {
  try {
    const linhas = await consultar<LinhaHistorico>(
      'SELECT * FROM historico_orcamentos WHERE id = :id',
      { id: orcamentoId }
    );
    return linhas[0] ? normalizarMestre(linhas[0]) : null;
  } catch (erro) {
    log.error(`Falha ao obter orçamento mestre ${orcamentoId}`, erro);
    return null;
  }
}

/** Recupera todos os itens de um orçamento específico, na ordem em que foram gravados. */
export async function obterItensDoOrcamento(orcamentoId: number): Promise<ItemOrcamento[]> {
  try {
    return await consultar<ItemOrcamento>(
      `SELECT descricao, tipo, quantidade, valor_unitario, valor_total
       FROM itens_orcamento WHERE orcamento_id = :id ORDER BY id ASC`,
      { id: orcamentoId }
    );
  } catch (erro) {
    log.error(`Falha ao obter itens do orçamento ${orcamentoId}`, erro);
    return [];
  }
}

/**
 * Salva ou atualiza um orçamento completo (mestre + itens) em UMA transação Oracle:
 * se qualquer etapa falhar, nada é gravado (rollback automático ao fechar a conexão).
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
  const mestre = {
    origem_arquivo: origemArquivo,
    total_mao_de_obra: maoDeObra,
    total_material: material,
    total_geral: total,
    valor_desconto: desconto,
    valor_acrescimo: acrescimo,
    data_registro: dataAtualFormatoDesktop(),
    emitir_nf: emitirNf ? 1 : 0,
    aliquota_nf: aliquotaNf,
    valor_imposto_nf: valorImpostoNf,
  };

  try {
    return await comConexao(async (conn) => {
      let orcamentoId: number;

      if (idEdicao) {
        await conn.execute(
          `UPDATE historico_orcamentos SET
             origem_arquivo = :origem_arquivo, total_mao_de_obra = :total_mao_de_obra,
             total_material = :total_material, total_geral = :total_geral,
             valor_desconto = :valor_desconto, valor_acrescimo = :valor_acrescimo,
             data_registro = :data_registro, emitir_nf = :emitir_nf,
             aliquota_nf = :aliquota_nf, valor_imposto_nf = :valor_imposto_nf
           WHERE id = :id`,
          { ...mestre, id: idEdicao }
        );
        await conn.execute('DELETE FROM itens_orcamento WHERE orcamento_id = :id', { id: idEdicao });
        orcamentoId = idEdicao;
      } else {
        const r = await conn.execute<{ id_retorno: number[] }>(
          `INSERT INTO historico_orcamentos
             (origem_arquivo, total_mao_de_obra, total_material, total_geral, valor_desconto,
              valor_acrescimo, data_registro, emitir_nf, aliquota_nf, valor_imposto_nf)
           VALUES (:origem_arquivo, :total_mao_de_obra, :total_material, :total_geral, :valor_desconto,
              :valor_acrescimo, :data_registro, :emitir_nf, :aliquota_nf, :valor_imposto_nf)
           RETURNING id INTO :id_retorno`,
          { ...mestre, id_retorno: { type: oracledb.NUMBER, dir: oracledb.BIND_OUT } }
        );
        const outBinds = r.outBinds as { id_retorno: number[] } | undefined;
        orcamentoId = Number(outBinds?.id_retorno[0]);
      }

      if (itens.length > 0) {
        await conn.executeMany(
          `INSERT INTO itens_orcamento (orcamento_id, descricao, tipo, quantidade, valor_unitario, valor_total)
           VALUES (:orcamento_id, :descricao, :tipo, :quantidade, :valor_unitario, :valor_total)`,
          itens.map((item) => ({
            orcamento_id: orcamentoId,
            descricao: item.descricao,
            tipo: item.tipo,
            quantidade: Number(item.quantidade) || 0,
            valor_unitario: Number(item.valor_unitario) || 0,
            valor_total: Number(item.valor_total) || 0,
          }))
        );
      }

      await conn.commit();
      log.info(`Orçamento ${orcamentoId} gravado com sucesso no Oracle Cloud.`);
      return orcamentoId;
    });
  } catch (erro) {
    log.error('FALHA NA TRANSAÇÃO DE ORÇAMENTO (Oracle)', erro);
    return null;
  }
}

/** Exclui um orçamento e seus itens. */
export async function deletarOrcamento(orcamentoId: number): Promise<boolean> {
  try {
    await comConexao(async (conn) => {
      await conn.execute('DELETE FROM itens_orcamento WHERE orcamento_id = :id', { id: orcamentoId });
      await conn.execute('DELETE FROM historico_orcamentos WHERE id = :id', { id: orcamentoId });
      await conn.commit();
    });
    return true;
  } catch (erro) {
    log.error(`Falha ao deletar orçamento ${orcamentoId}`, erro);
    return false;
  }
}
