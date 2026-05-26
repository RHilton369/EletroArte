import type { Metadata } from 'next';
import './globals.css';
import Sidebar from '@/components/Sidebar';

export const metadata: Metadata = {
  title: 'EletroArte | Gestão de Orçamentos Profissionais',
  description: 'Sistema de gestão de orçamentos para eletricistas e profissionais técnicos. Elabore propostas, gerencie clientes e gere PDFs profissionais.',
  keywords: ['orçamento', 'eletricista', 'gestão', 'PDF', 'EletroArte'],
};

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="pt-BR">
      <body>
        <div className="app-layout">
          <Sidebar />
          <main className="app-content">
            {children}
          </main>
        </div>
      </body>
    </html>
  );
}
