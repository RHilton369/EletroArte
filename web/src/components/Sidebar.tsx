'use client';

import Link from 'next/link';
import { usePathname } from 'next/navigation';

interface ItemNav {
  href: string;
  icone: string;
  label: string;
}

const ROTAS_NAVEGACAO: ItemNav[] = [
  { href: '/orcamentos', icone: '🌟', label: 'Elaborar Orçamento' },
  { href: '/historico', icone: '📚', label: 'Histórico' },
  { href: '/clientes', icone: '👥', label: 'Clientes' },
  { href: '/catalogo', icone: '🛒', label: 'Catálogo' },
  { href: '/configuracoes', icone: '⚙️', label: 'Configurações' },
];

export default function Sidebar() {
  const pathname = usePathname();

  return (
    <aside className="sidebar">
      <div className="sidebar-logo">
        <span style={{ fontSize: '1.8rem' }}>⚡</span>
        <h1>EletroArte</h1>
      </div>

      <nav>
        {ROTAS_NAVEGACAO.map((rota) => {
          const ativo = pathname === rota.href;
          return (
            <Link
              key={rota.href}
              href={rota.href}
              className={`sidebar-nav-link ${ativo ? 'active' : ''}`}
            >
              <span className="sidebar-nav-icon">{rota.icone}</span>
              {rota.label}
            </Link>
          );
        })}
      </nav>

      <div style={{ marginTop: 'auto', padding: '16px 12px', borderTop: '1px solid var(--border)' }}>
        <p style={{ fontSize: '0.75rem', color: 'var(--text-muted)', textAlign: 'center' }}>
          © 2026 EletroArte
        </p>
      </div>
    </aside>
  );
}
