import { createClient, SupabaseClient } from '@supabase/supabase-js';
import { criarLogger } from './logger';

const log = criarLogger('SupabaseClient');

const supabaseUrl: string = process.env.NEXT_PUBLIC_SUPABASE_URL ?? '';
const supabaseAnonKey: string = process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY ?? '';

if (!supabaseUrl || !supabaseAnonKey) {
  log.error('Variáveis de ambiente do Supabase não configuradas. Verifique .env.local');
}

/**
 * Instância singleton do client Supabase.
 * Reutilizada em todos os services para evitar conexões múltiplas.
 */
export const supabase: SupabaseClient = createClient(supabaseUrl, supabaseAnonKey);
