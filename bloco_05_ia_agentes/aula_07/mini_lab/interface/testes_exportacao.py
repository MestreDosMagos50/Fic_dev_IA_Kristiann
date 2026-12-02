"""Verifica a correspondência entre o retrato da interface e os arquivos locais."""
import json
import tempfile
import unittest
from pathlib import Path

from exportar import BASE, coletar, exportar


class Exportacao(unittest.TestCase):
    def test_fontes_sao_os_quatro_exemplos_originais(self):
        dados = coletar()
        self.assertEqual(4, len(dados['exemplos']))
        for fonte in dados['exemplos'].values():
            self.assertEqual(fonte['codigo'], (BASE.parent/'exemplos_referencia'/fonte['nome']).read_text())

    def test_resultados_correspondem_aos_json(self):
        for rodada in coletar()['rodadas']:
            pasta = BASE/'resultados'/rodada['id']
            self.assertEqual(rodada['manifesto'], json.loads((pasta/'manifesto.json').read_text()))
            for c in rodada['configuracoes']:
                self.assertEqual(c, json.loads((pasta/f"configuracao_{c['codigo']}.json").read_text()))

    def test_snapshot_nao_le_credenciais_e_escapa_script(self):
        with tempfile.TemporaryDirectory() as temp:
            destino = exportar(destino=Path(temp)/'dados.js')
            texto = destino.read_text()
            self.assertTrue(texto.startswith('window.AULA07_DADOS = '))
            self.assertNotIn('</script>', texto)
            self.assertNotIn('.env', coletar()['implementacao'])


if __name__ == '__main__':
    unittest.main(verbosity=2)
