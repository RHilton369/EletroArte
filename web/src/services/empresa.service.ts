import { supabase } from '@/lib/supabase';
import { criarLogger } from '@/lib/logger';
import type { EmpresaConfig } from '@/lib/types';

const log = criarLogger('EmpresaService');

/** Recupera as configurações da empresa (registro singleton ID=1). */
export async function obterDadosEmpresa(): Promise<EmpresaConfig> {
  const { data, error } = await supabase
    .from('empresa_config')
    .select('nome, cnpj, end_linha1, end_linha2, telefone, email')
    .eq('id', 1)
    .maybeSingle();

  if (error) {
    log.error('Falha ao obter dados da empresa', error);
    return {};
  }

  return data ?? {};
}

/** Atualiza os dados da empresa (upsert com ID fixo 1). */
export async function salvarDadosEmpresa(dados: EmpresaConfig): Promise<boolean> {
  const { error } = await supabase
    .from('empresa_config')
    .upsert({
      id: 1,
      nome: dados.nome ?? '',
      cnpj: dados.cnpj ?? '',
      end_linha1: dados.end_linha1 ?? '',
      end_linha2: dados.end_linha2 ?? '',
      telefone: dados.telefone ?? '',
      email: dados.email ?? '',
      updated_at: new Date().toISOString(),
    });

  if (error) {
    log.error('Falha ao salvar dados da empresa', error);
    return false;
  }

  return true;
}
