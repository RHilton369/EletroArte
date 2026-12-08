'use server';

import { consultar, executar } from '@/lib/oracle';
import { criarLogger } from '@/lib/logger';
import type { EmpresaConfig } from '@/lib/types';

const log = criarLogger('EmpresaService');

/** Recupera as configurações da empresa (registro singleton ID=1) do Oracle OCI. */
export async function obterDadosEmpresa(): Promise<EmpresaConfig> {
  try {
    const linhas = await consultar<EmpresaConfig>(
      `SELECT nome, cnpj, end_linha1, end_linha2, telefone, email,
              inscricao_municipal, inscricao_estadual, aliquota_padrao_nf
       FROM empresa_config WHERE id = 1`
    );
    return linhas[0] ?? {};
  } catch (erro) {
    log.error('Falha ao obter dados da empresa', erro);
    return {};
  }
}

/** Atualiza os dados da empresa (ID fixo 1, cria o registro se não existir). */
export async function salvarDadosEmpresa(dados: EmpresaConfig): Promise<boolean> {
  try {
    await executar(
      `MERGE INTO empresa_config e
       USING (SELECT 1 AS id FROM dual) s ON (e.id = s.id)
       WHEN MATCHED THEN UPDATE SET
         nome = :nome, cnpj = :cnpj, end_linha1 = :end_linha1, end_linha2 = :end_linha2,
         telefone = :telefone, email = :email, inscricao_municipal = :inscricao_municipal,
         inscricao_estadual = :inscricao_estadual, aliquota_padrao_nf = :aliquota_padrao_nf
       WHEN NOT MATCHED THEN INSERT
         (id, nome, cnpj, end_linha1, end_linha2, telefone, email, inscricao_municipal, inscricao_estadual, aliquota_padrao_nf)
         VALUES (1, :nome, :cnpj, :end_linha1, :end_linha2, :telefone, :email, :inscricao_municipal, :inscricao_estadual, :aliquota_padrao_nf)`,
      {
        nome: dados.nome ?? '',
        cnpj: dados.cnpj ?? '',
        end_linha1: dados.end_linha1 ?? '',
        end_linha2: dados.end_linha2 ?? '',
        telefone: dados.telefone ?? '',
        email: dados.email ?? '',
        inscricao_municipal: dados.inscricao_municipal ?? '',
        inscricao_estadual: dados.inscricao_estadual ?? '',
        aliquota_padrao_nf: Number(dados.aliquota_padrao_nf ?? 6),
      }
    );
    return true;
  } catch (erro) {
    log.error('Falha ao salvar dados da empresa', erro);
    return false;
  }
}
