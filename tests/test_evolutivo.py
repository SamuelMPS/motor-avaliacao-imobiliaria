"""Casos-ouro do método evolutivo e da depreciação Ross-Heidecke.

Cada conta esperada foi conferida à mão e está escrita no comentário do
teste. Todos os valores são sintéticos, inventados para o teste.
"""

import unittest

from motor_avaliacao import (
    AVISO,
    avaliar_evolutivo,
    depreciacao_ross_heidecke,
)


class TestRossHeidecke(unittest.TestCase):
    def test_caso_central(self):
        # Conta à mão: idade 20, vida útil 50, x = 0,40.
        # Ross: 0,5 x (0,40 + 0,16) = 0,28.
        # Heidecke de 10%: 0,28 + (1 - 0,28) x 0,10 = 0,28 + 0,072 = 0,352.
        # Depreciação: 35,2%.
        self.assertAlmostEqual(depreciacao_ross_heidecke(20, 50, 10), 35.2)

    def test_extremos(self):
        # Idade zero: sem depreciação, qualquer que seja o coeficiente.
        self.assertEqual(depreciacao_ross_heidecke(0, 50, 30), 0.0)
        # Idade igual ou acima da vida útil: depreciação de 100%.
        self.assertEqual(depreciacao_ross_heidecke(50, 50, 10), 100.0)
        self.assertEqual(depreciacao_ross_heidecke(70, 50, 10), 100.0)


class TestEvolutivo(unittest.TestCase):
    def test_completo_com_ross_heidecke(self):
        # Conta à mão:
        # Terreno: base 1.000/m² x fator acesso 1,10 = 1.100/m²;
        #   500 m² x 1.100 = 550.000; fator redutor 0,95: 522.500.
        # Edificação: 100 m² x 2.000/m² = 200.000; depreciação de 35,2%
        #   (teste acima): 200.000 x 0,648 = 129.600.
        # Soma: 522.500 + 129.600 = 652.100. Fração de 100%.
        # Fator de comercialização 1,10: 652.100 x 1,10 = 717.310.
        r = avaliar_evolutivo(
            area_terreno=500,
            valor_base_m2_terreno=1_000,
            fatores_terreno={"acesso": 1.10},
            fator_redutor=0.95,
            area_edificacao=100,
            custo_m2_edificacao=2_000,
            idade_edificacao_anos=20,
            vida_util_anos=50,
            coeficiente_heidecke_pct=10,
            fator_comercializacao=1.10,
        )
        self.assertAlmostEqual(r.valor_m2_area_aproveitavel, 1_100.0)
        self.assertAlmostEqual(r.valor_terreno, 522_500.0)
        self.assertAlmostEqual(r.valor_bruto_edificacao, 200_000.0)
        self.assertAlmostEqual(r.depreciacao_pct, 35.2)
        self.assertAlmostEqual(r.valor_edificacao, 129_600.0)
        self.assertAlmostEqual(r.soma_componentes, 652_100.0)
        self.assertAlmostEqual(r.valor_estimado, 717_310.0)
        self.assertEqual(r.aviso, AVISO)
        self.assertIn("7.2.3", r.fundamento)
        self.assertIn("7.3.2", r.fundamento)
        self.assertTrue(any("717.310" in linha for linha in r.memoria))

    def test_area_nao_aproveitavel_com_valor_proprio(self):
        # Conta à mão: terreno de 1.000 m², base de 500/m², sem fatores.
        # Não aproveitável: 20% = 200 m² a 100/m² (valor próprio) = 20.000.
        # Aproveitável: 800 m² x 500 = 400.000. Soma: 420.000.
        # Redutor 1,00, sem edificação, comercialização 1,00: 420.000.
        r = avaliar_evolutivo(
            area_terreno=1_000,
            valor_base_m2_terreno=500,
            percentual_area_nao_aproveitavel=20,
            valor_m2_area_nao_aproveitavel=100,
            fator_redutor=1.0,
            fator_comercializacao=1.0,
        )
        self.assertAlmostEqual(r.area_aproveitavel, 800.0)
        self.assertAlmostEqual(r.area_nao_aproveitavel, 200.0)
        self.assertAlmostEqual(r.valor_terreno, 420_000.0)
        self.assertAlmostEqual(r.valor_edificacao, 0.0)
        self.assertAlmostEqual(r.valor_estimado, 420_000.0)
        self.assertTrue(any("nenhum fator informado" in linha for linha in r.memoria))

    def test_fracao_ideal(self):
        # Conta à mão: terreno de 400 m² a 1.000/m² = 400.000, redutor 1,00,
        # sem edificação. Fração ideal de 25%: 100.000.
        # Comercialização de 1,20: 100.000 x 1,20 = 120.000.
        r = avaliar_evolutivo(
            area_terreno=400,
            valor_base_m2_terreno=1_000,
            fator_redutor=1.0,
            fracao_ideal_pct=25,
            fator_comercializacao=1.20,
        )
        self.assertAlmostEqual(r.soma_componentes, 400_000.0)
        self.assertAlmostEqual(r.valor_proporcional_fracao, 100_000.0)
        self.assertAlmostEqual(r.valor_estimado, 120_000.0)

    def test_fator_comercializacao_e_obrigatorio(self):
        # Sem fator de comercialização informado, a chamada nem completa:
        # não existe padrão silencioso.
        with self.assertRaises(TypeError):
            avaliar_evolutivo(
                area_terreno=400,
                valor_base_m2_terreno=1_000,
                fator_redutor=1.0,
            )

    def test_fator_redutor_e_obrigatorio(self):
        with self.assertRaises(TypeError):
            avaliar_evolutivo(
                area_terreno=400,
                valor_base_m2_terreno=1_000,
                fator_comercializacao=1.0,
            )


if __name__ == "__main__":
    unittest.main()
