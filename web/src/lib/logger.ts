/**
 * Logger estruturado para o frontend web do EletroArte.
 * Substitui console.log avulso por interface com níveis semânticos.
 * Em produção, DEBUG é suprimido automaticamente.
 */

type LogLevel = 'ERROR' | 'WARN' | 'INFO' | 'DEBUG';

interface LogEntry {
  timestamp: string;
  level: LogLevel;
  module: string;
  message: string;
  data?: unknown;
}

const IS_PRODUCTION: boolean = process.env.NODE_ENV === 'production';

function formatarEntrada(level: LogLevel, module: string, message: string, data?: unknown): LogEntry {
  return {
    timestamp: new Date().toISOString(),
    level,
    module,
    message,
    ...(data !== undefined && { data }),
  };
}

function emitir(entry: LogEntry): void {
  const prefixo = `[${entry.level}] [${entry.module}] ${entry.message}`;

  switch (entry.level) {
    case 'ERROR':
      console.error(prefixo, entry.data ?? '');
      break;
    case 'WARN':
      console.warn(prefixo, entry.data ?? '');
      break;
    case 'INFO':
      console.info(prefixo, entry.data ?? '');
      break;
    case 'DEBUG':
      // Suprime DEBUG em produção para evitar poluição
      if (!IS_PRODUCTION) {
        console.debug(prefixo, entry.data ?? '');
      }
      break;
  }
}

/**
 * Cria uma instância de logger com módulo identificado.
 * Uso: const log = criarLogger('ClientesService');
 */
export function criarLogger(modulo: string) {
  return {
    error: (message: string, data?: unknown): void => emitir(formatarEntrada('ERROR', modulo, message, data)),
    warn: (message: string, data?: unknown): void => emitir(formatarEntrada('WARN', modulo, message, data)),
    info: (message: string, data?: unknown): void => emitir(formatarEntrada('INFO', modulo, message, data)),
    debug: (message: string, data?: unknown): void => emitir(formatarEntrada('DEBUG', modulo, message, data)),
  };
}
