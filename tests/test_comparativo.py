"""Casos-ouro do método comparativo e da homogeneização.

Cada conta esperada foi conferida à mão e está escrita no comentário do
teste. Todos os dados são sintéticos, inventados para o teste.
"""

import unittest

from motor_avaliacao import (
    AVISO,
    DadoMercado,
    arredondar_valor,
    avaliar_comparativo,
    homogeneizar,
)


class TestHomogeneizacao(unittest.TestCase):
    def test_com_fatores_nomeados(self):
        # Conta à mão: 400.000 / 100 m² = 4.000/m².
        # Fatores: 0,90 x 1,10 = 0,99. Homogeneizado: 4.000 x 0,99 = 3.960/m².
        r = homogeneizar(400_000, 100, {"oferta": 0.90, "localizacao": 1.10})
        self.assertAlmostEqual(r.valor_unitario_original, 4_000.0)
        self.assertAlmostEqual(r.fator_conjunto, 0.99)
        self.assertAlmostEqual(r.valor_unitario_homogeneizado, 3_960.0)
        self.assertEqual(r.aviso, AVISO)
        self.assertIn("7.2.1", r.fundamento)

    def test_sem_fator_declara_ausencia(self):
        # Conta à mão: 360.000 / 100 m² = 3.600/m², sem ajuste algum.
        r = homogeneizar(360_000, 100)
        self.assertAlmostEqual(r.fator_conjunto, 1.0)
        self.assertAlmostEqual(r.valor_unitario_homogeneizado, 3_600.0)
        self.assertTrue(any("Nenhum fator informado" in linha for linha in r.memoria))
        self.assertTrue(any("Ausência de fatores" in p for p in r.premissas))


class TestComparativo(unittest.TestCase):
    def test_simples(self):
        # Conta à mão: unitários 300.000/100 = 3.000; 330.000/110 = 3.000;
        # 280.000/100 = 2.800. Média: 8.800/3 = 2.933,333.../m².
        # Valor: 2.933,333... x 120 m² = 352.000.
        amostra = [
            DadoMercado(valor=300_000, area=100),
            DadoMercado(valor=330_000, area=110),
            DadoMercado(valor=280_000, area=100),
        ]
        r = avaliar_comparativo(amostra, area_avaliando=120)
        self.assertAlmostEqual(r.media_unitario, 8_800 / 3)
        self.assertAlmostEqual(r.valor_estimado, 352_000.0)
        self.assertAlmostEqual(r.valor_adotado, 352_000.0)
        self.assertIsNone(r.ajuste_media_pct)
        self.assertEqual(r.dados_excluidos_saneamento, ())
        self.assertEqual(r.aviso, AVISO)
        self.assertIn("7.2.1", r.fundamento)
        self.assertTrue(any("352.000" in linha for linha in r.memoria))
        self.assertTrue(any("fora do escopo" in p for p in r.premissas))

    def test_com_fatores_e_ausencia_declarada(self):
        # Conta à mão: dado A homogeneizado 3.960/m² (teste acima);
        # dado B sem fatores: 3.600/m². Média: 7.560/2 = 3.780/m².
        # Valor: 3.780 x 50 m² = 189.000.
        amostra = [
            DadoMercado(
                valor=400_000, area=100,
                fatores={"oferta": 0.90, "localizacao": 1.10},
                identificacao="dado A",
            ),
            DadoMercado(valor=360_000, area=100, identificacao="dado B"),
        ]
        r = avaliar_comparativo(amostra, area_avaliando=50)
        self.assertAlmostEqual(r.media_unitario, 3_780.0)
        self.assertAlmostEqual(r.valor_estimado, 189_000.0)
        self.assertTrue(any("nenhum ajuste presumido" in linha for linha in r.memoria))

    def test_fracao_ideal(self):
        # Conta à mão: mesma média do teste simples, 8.800/3 por m²;
        # área equivalente: 120 x 50% = 60 m².
        # Valor: 8.800/3 x 60 = 176.000.
        amostra = [
            DadoMercado(valor=300_000, area=100),
            DadoMercado(valor=330_000, area=110),
            DadoMercado(valor=280_000, area=100),
        ]
        r = avaliar_comparativo(amostra, area_avaliando=120, fracao_ideal_pct=50)
        self.assertAlmostEqual(r.area_equivalente, 60.0)
        self.assertAlmostEqual(r.valor_estimado, 176_000.0)

    def test_ajuste_sobre_a_media_so_se_informado(self):
        # Conta à mão: unitários 3.000 e 3.000, média 3.000/m².
        # Sem ajuste informado: 3.000 x 100 = 300.000.
        # Com ajuste de -10%: 3.000 x 0,90 = 2.700/m²; 2.700 x 100 = 270.000.
        amostra = [
            DadoMercado(valor=300_000, area=100),
            DadoMercado(valor=330_000, area=110),
        ]
        sem = avaliar_comparativo(amostra, area_avaliando=100)
        self.assertAlmostEqual(sem.valor_estimado, 300_000.0)
        com = avaliar_comparativo(amostra, area_avaliando=100, ajuste_media_pct=-10)
        self.assertAlmostEqual(com.media_unitario_ajustada, 2_700.0)
        self.assertAlmostEqual(com.valor_estimado, 270_000.0)

    def test_saneamento_declarado(self):
        # Conta à mão: unitários 3.000 (cinco dados) e 9.000 (um dado).
        # Sem saneamento: média (15.000 + 9.000)/6 = 4.000/m².
        # Com saneamento: média inicial 4.000, desvio amostral
        # raiz((5 x 1.000² + 5.000²)/5) = raiz(6.000.000) = 2.449,49;
        # z do dado discrepante: 5.000/2.449,49 = 2,04 > 2,00, sai.
        # Restam cinco dados de 3.000: média 3.000/m²; valor 300.000.
        amostra = [DadoMercado(valor=300_000, area=100) for _ in range(5)]
        amostra.append(DadoMercado(valor=900_000, area=100, identificacao="discrepante"))
        sem = avaliar_comparativo(amostra, area_avaliando=100)
        self.assertAlmostEqual(sem.media_unitario, 4_000.0)
        com = avaliar_comparativo(amostra, area_avaliando=100, saneamento=True)
        self.assertEqual(com.dados_excluidos_saneamento, (5,))
        self.assertAlmostEqual(com.media_unitario, 3_000.0)
        self.assertAlmostEqual(com.valor_estimado, 300_000.0)
        self.assertTrue(any("Saneamento aplicado" in linha for linha in com.memoria))


class TestArredondamento(unittest.TestCase):
    def test_dentro_de_um_por_cento(self):
        # Conta à mão: 123.456 arredonda para o milhar: 123.000.
        # Variação: 456/123.456 = 0,37%, dentro do limite de 1%: aplica.
        r = arredondar_valor(123_456)
        self.assertTrue(r.aplicado)
        self.assertEqual(r.valor_adotado, 123_000.0)
        self.assertAlmostEqual(r.variacao_pct, 456 / 123_456 * 100)

    def test_fora_de_um_por_cento_mantem_original(self):
        # Conta à mão: 144 arredondaria para a dezena: 140.
        # Variação: 4/144 = 2,78%, acima do limite de 1%: mantém 144.
        r = arredondar_valor(144)
        self.assertFalse(r.aplicado)
        self.assertEqual(r.valor_adotado, 144.0)
        self.assertAlmostEqual(r.variacao_pct, 4 / 144 * 100)

    def test_arredondamento_no_comparativo(self):
        # Conta à mão: média 8.800/3 por m², área de 42 m²:
        # valor 8.800/3 x 42 = 123.200. Arredondado ao milhar: 123.000,
        # variação de 200/123.200 = 0,16%, dentro de 1%: adota 123.000.
        amostra = [
            DadoMercado(valor=300_000, area=100),
            DadoMercado(valor=330_000, area=110),
            DadoMercado(valor=280_000, area=100),
        ]
        r = avaliar_comparativo(amostra, area_avaliando=42, arredondar=True)
        self.assertAlmostEqual(r.valor_estimado, 123_200.0)
        self.assertTrue(r.arredondamento_aplicado)
        self.assertEqual(r.valor_adotado, 123_000.0)


if __name__ == "__main__":
    unittest.main()
