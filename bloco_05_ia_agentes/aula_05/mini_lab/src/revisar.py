"""Consulta ou retoma um parecer pendente, sem repetir kickoff nem enviar mensagens."""
import argparse
from pathlib import Path
from config import BASE
from medicao import instrumentar, resumo
from fluxos import TriagemCompleta
from crewai.flow.persistence import SQLiteFlowPersistence
from crewai.flow.async_feedback import HumanFeedbackPending
from executar import salvar

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--banco', type=Path, required=True)
    p.add_argument('--id', required=True)
    p.add_argument('--parecer', help='Texto escrito pelo revisor. Omitir para somente consultar.')
    args = p.parse_args()
    if not args.banco.is_file():
        p.error('Banco não encontrado.')
    banco = SQLiteFlowPersistence(str(args.banco.resolve()))
    estado = banco.load_state(args.id)
    if estado is None:
        p.error('ID não encontrado.')
    print('Protocolo:', estado['protocolo'])
    print('Status:', estado['status'])
    print('Minuta:\n' + estado['resposta'])
    print('Pareceres anteriores:', estado['pareceres'])
    if args.parecer is None:
        return
    if estado['modo_revisao'] == 'simulada':
        p.error('Este fluxo é uma simulação; use um fluxo criado sem --simular-revisao.')
    if banco.load_pending_feedback(args.id) is None:
        p.error('Fluxo não tem parecer pendente. A consulta não reexecuta o atendimento.')
    instrumentar()
    fluxo = TriagemCompleta.from_pending(args.id, persistence=banco)
    resultado = fluxo.resume(args.parecer)
    gravado = banco.load_state(args.id)
    registro = {'estado':fluxo.state.model_dump(mode='json'),
                'estado_lido_sqlite':gravado,
                'historico_completo':gravado['pareceres'] == fluxo.state.pareceres,
                'pendente':isinstance(resultado, HumanFeedbackPending), 'medicao':resumo()}
    arquivo = args.banco.parent / f'parecer_{args.id}_{len(gravado["pareceres"])}.json'
    salvar(arquivo, registro)
    print('Novo status:', gravado['status'])
    print('Registro:', arquivo)

if __name__ == '__main__':
    main()
