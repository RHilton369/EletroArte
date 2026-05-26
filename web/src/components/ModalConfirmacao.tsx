'use client';

interface PropsModalConfirmacao {
  titulo: string;
  mensagem: string;
  textoBotaoConfirmar?: string;
  textoBotaoCancelar?: string;
  aoConfirmar: () => void;
  aoCancelar: () => void;
}

export default function ModalConfirmacao({
  titulo,
  mensagem,
  textoBotaoConfirmar = 'Confirmar',
  textoBotaoCancelar = 'Cancelar',
  aoConfirmar,
  aoCancelar,
}: PropsModalConfirmacao) {
  return (
    <div className="modal-overlay" onClick={aoCancelar}>
      <div className="modal-content" onClick={(e) => e.stopPropagation()}>
        <h3 className="modal-title">{titulo}</h3>
        <p className="modal-text">{mensagem}</p>
        <div className="modal-actions">
          <button className="btn btn-ghost" onClick={aoCancelar} id="modal-cancelar">
            {textoBotaoCancelar}
          </button>
          <button className="btn btn-danger" onClick={aoConfirmar} id="modal-confirmar">
            {textoBotaoConfirmar}
          </button>
        </div>
      </div>
    </div>
  );
}
