import { redirect } from 'next/navigation';

/**
 * Página raiz redireciona para o módulo principal de orçamentos.
 * Decisão de UX: o eletricista quer elaborar orçamentos imediatamente ao abrir.
 */
export default function Home() {
  redirect('/orcamentos');
}
