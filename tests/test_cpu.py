"""Teste rápido em CPU, com vetores conhecidos e sem baixar o modelo."""
import tempfile
import unittest
from pathlib import Path

import torch

from classificar import FILAS, estatisticas, ler_csv, sugerir
from gerar_dados import gravar_dados


class TriagemCPU(unittest.TestCase):
    def test_decisao_e_revisao(self):
        referencia = torch.eye(4)
        alvo = torch.tensor([[1.0, 0.0, 0.0, 0.0], [0.70, 0.71, 0.0, 0.0]])
        primeiro, segundo = sugerir(referencia, FILAS, alvo)
        self.assertEqual(primeiro["fila_sugerida"], "manutenção")
        self.assertEqual(primeiro["revisao_humana"], "não")
        self.assertEqual(segundo["fila_sugerida"], "escala")
        self.assertEqual(segundo["revisao_humana"], "sim")
        _, metricas = estatisticas([{**primeiro, "acertou": "sim"}, {**segundo, "acertou": "não"}])
        self.assertEqual(metricas["acerto"], 0.5)
        self.assertEqual(metricas["revisoes"], 1)

    def test_conjuntos_separados(self):
        with tempfile.TemporaryDirectory() as tmp:
            dados = gravar_dados(Path(tmp))
            referencias = ler_csv(dados / "referencias.csv")
            avaliacao = ler_csv(dados / "avaliacao.csv")
        self.assertEqual(len(referencias), 24)
        self.assertEqual(len(avaliacao), 32)
        self.assertFalse({x["texto"] for x in referencias} & {x["texto"] for x in avaliacao})
        for conjunto in (referencias, avaliacao):
            self.assertEqual({x["fila_rotulada"] for x in conjunto}, set(FILAS))


if __name__ == "__main__":
    unittest.main()
