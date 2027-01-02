import unittest
from datetime import date

from motor_avaliacao.redutor_ajuste import estimar_redutor_ajuste_ato11


class TestRedutorAjusteAto11(unittest.TestCase):
    def test_simplificada_iptu(self):
        # Conta à mão: valor venal IPTU informado de R$ 800.000,00 é o
        # próprio valor inicial do redutor, data-base 28/02/2027.
        r = estimar_redutor_ajuste_ato11(
            metodo="simplificada_iptu",
            valor_referencia_disponivel=False,
            alienacao_antes_divulgacao_sinter=True,
            valor_mercado_estimado=800000,
        )
        self.assertEqual(r.valor_inicial_redutor, 800000)
        self.assertEqual(r.data_base, date(2027, 2, 28))

    def test_transacoes_equivalentes_mediana_e_janela(self):
        # À mão: mediana de 700, 800 e 900 mil = 800 mil.
        r = estimar_redutor_ajuste_ato11(
            metodo="transacoes_equivalentes",
            valor_referencia_disponivel=False,
            alienacao_antes_divulgacao_sinter=True,
            transacoes_equivalentes=(
                (date(2026, 10, 1), 700000),
                (date(2026, 12, 1), 800000),
                (date(2027, 2, 1), 900000),
            ),
        )
        self.assertEqual(r.valor_inicial_redutor, 800000)
        with self.assertRaises(ValueError):
            estimar_redutor_ajuste_ato11(
                metodo="transacoes_equivalentes",
                valor_referencia_disponivel=False,
                alienacao_antes_divulgacao_sinter=True,
                transacoes_equivalentes=((date(2026, 8, 1), 700000),),
            )

    def test_condicoes_do_ato(self):
        with self.assertRaises(ValueError):
            estimar_redutor_ajuste_ato11(
                metodo="laudo_nbr_14653",
                valor_referencia_disponivel=True,
                alienacao_antes_divulgacao_sinter=True,
                valor_mercado_estimado=800000,
            )


if __name__ == "__main__":
    unittest.main()
