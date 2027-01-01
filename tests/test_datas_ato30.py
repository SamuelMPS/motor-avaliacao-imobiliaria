import unittest
from datetime import date

from motor_avaliacao.datas_ato30 import (
    CNPJ_PESSOA_FISICA_INICIO,
    DATA_BASE_REDUTOR_AJUSTE,
    IPTU_VENAL_DATA,
    NOTA_DATAS_ATO_30,
    PRIMEIRA_ALIENACAO_REDUTOR,
    TRANSACOES_EQUIVALENTES_FIM,
    TRANSACOES_EQUIVALENTES_INICIO,
)


class TestDatasAto30(unittest.TestCase):
    def test_datas_deslocadas_e_excecao(self):
        self.assertEqual(DATA_BASE_REDUTOR_AJUSTE, date(2027, 2, 28))
        self.assertEqual(PRIMEIRA_ALIENACAO_REDUTOR, date(2027, 3, 1))
        self.assertEqual(TRANSACOES_EQUIVALENTES_INICIO, date(2026, 9, 1))
        self.assertEqual(TRANSACOES_EQUIVALENTES_FIM, date(2027, 2, 28))
        self.assertEqual(CNPJ_PESSOA_FISICA_INICIO, date(2027, 3, 1))
        # Exceção do art. 3º: IPTU simplificado não se desloca.
        self.assertEqual(IPTU_VENAL_DATA, date(2027, 1, 1))
        self.assertIn("nº 30/2026", NOTA_DATAS_ATO_30)


if __name__ == "__main__":
    unittest.main()
