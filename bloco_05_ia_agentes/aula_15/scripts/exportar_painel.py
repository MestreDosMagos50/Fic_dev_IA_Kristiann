"""Empacota as medições para o painel abrir por duplo clique, inclusive offline."""
import json
from pathlib import Path

aula = Path(__file__).resolve().parents[1]
fontes = {"fechamentos":"fechamentos", "rodadas":"rodadas", "agenda":"agendamento-e-backup"}
dados = {chave: json.loads((aula / "resultados" / (nome + ".json")).read_text()) for chave, nome in fontes.items()}
(aula / "interface/dados.js").write_text("window.AULA15 = " + json.dumps(dados, ensure_ascii=False, indent=2) + ";\n")
