/**
 * Camada de conexão com o Oracle Cloud (OCI) — executa SOMENTE no servidor Next.js.
 *
 * Usa as MESMAS credenciais do sistema Desktop (`db_config.json` + pasta `Wallet_EletroArte`
 * na raiz do projeto EletroArte), garantindo uma única fonte de dados para Desktop e Web.
 * Nunca importe este arquivo em componentes 'use client'.
 */
import fs from 'node:fs';
import path from 'node:path';
import oracledb from 'oracledb';
import { criarLogger } from './logger';

const log = criarLogger('OracleOCI');

interface ConfigOracle {
  user: string;
  password: string;
  dsn: string;
  wallet_location?: string;
  wallet_password?: string;
}

/** Pasta raiz do EletroArte (onde ficam db_config.json e a Wallet). Padrão: pasta acima de /web. */
function obterPastaRaiz(): string {
  return process.env.ELETROARTE_RAIZ
    ? path.resolve(process.env.ELETROARTE_RAIZ)
    : path.resolve(process.cwd(), '..');
}

function carregarConfiguracao(): { config: ConfigOracle; walletDir?: string } {
  const raiz = obterPastaRaiz();
  const caminhoConfig = path.join(raiz, 'db_config.json');
  if (!fs.existsSync(caminhoConfig)) {
    throw new Error(`db_config.json não encontrado em ${raiz}`);
  }
  const config = JSON.parse(fs.readFileSync(caminhoConfig, 'utf-8')) as ConfigOracle;

  let walletDir: string | undefined;
  if (config.wallet_location) {
    const candidatos = [
      config.wallet_location,
      path.join(raiz, config.wallet_location),
      path.join(raiz, path.basename(config.wallet_location)),
      path.join(raiz, 'Wallet_EletroArte'),
    ];
    // path.resolve mantém caminhos absolutos e resolve os relativos a partir da raiz.
    walletDir = candidatos.map((c) => path.resolve(raiz, c)).find((c) => fs.existsSync(c));
    if (!walletDir) throw new Error('Pasta da Wallet Oracle não encontrada.');
  }
  return { config, walletDir };
}

// Pool guardado em globalThis para sobreviver ao hot-reload do `next dev`.
const globalOracle = globalThis as unknown as { __poolEletroArte?: Promise<oracledb.Pool> };

function obterPool(): Promise<oracledb.Pool> {
  if (!globalOracle.__poolEletroArte) {
    const { config, walletDir } = carregarConfiguracao();
    globalOracle.__poolEletroArte = oracledb
      .createPool({
        user: config.user,
        password: config.password,
        connectString: config.dsn,
        ...(walletDir && {
          configDir: walletDir,
          walletLocation: walletDir,
          walletPassword: config.wallet_password ?? '',
        }),
        poolMin: 0,
        poolMax: 4,
        poolTimeout: 60,
      })
      .catch((erro: unknown) => {
        globalOracle.__poolEletroArte = undefined;
        log.error('FALHA CRÍTICA DE CONEXÃO COM ORACLE CLOUD', erro);
        throw erro;
      });
  }
  return globalOracle.__poolEletroArte;
}

/** Abre uma conexão do pool, executa `fn` e devolve a conexão (sempre). */
export async function comConexao<T>(fn: (conn: oracledb.Connection) => Promise<T>): Promise<T> {
  const pool = await obterPool();
  const conn = await pool.getConnection();
  try {
    return await fn(conn);
  } finally {
    await conn.close();
  }
}

/**
 * Executa um SELECT e retorna as linhas como objetos com chaves em minúsculas.
 * NULL do Oracle (que também representa string vazia) vira `undefined`,
 * compatível com os campos opcionais de `types.ts`.
 */
export async function consultar<T = Record<string, unknown>>(
  sql: string,
  binds: oracledb.BindParameters = {}
): Promise<T[]> {
  return comConexao(async (conn) => {
    const r = await conn.execute<Record<string, unknown>>(sql, binds, {
      outFormat: oracledb.OUT_FORMAT_OBJECT,
    });
    return (r.rows ?? []).map(
      (linha) =>
        Object.fromEntries(
          Object.entries(linha).map(([k, v]) => [k.toLowerCase(), v === null ? undefined : v])
        ) as T
    );
  });
}

/** Executa um comando DML com commit automático. */
export async function executar(sql: string, binds: oracledb.BindParameters = {}): Promise<void> {
  await comConexao(async (conn) => {
    await conn.execute(sql, binds, { autoCommit: true });
  });
}

/** Data no mesmo formato gravado pelo Desktop: "YYYY-MM-DD HH:MM:SS" (horário local). */
export function dataAtualFormatoDesktop(): string {
  const d = new Date();
  const p = (n: number) => String(n).padStart(2, '0');
  return `${d.getFullYear()}-${p(d.getMonth() + 1)}-${p(d.getDate())} ${p(d.getHours())}:${p(d.getMinutes())}:${p(d.getSeconds())}`;
}

export { oracledb };
