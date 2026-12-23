"""Casos-ouro de precisão e fundamentação, e erros de entrada.

Contas conferidas à mão nos comentários. Dados sintéticos, inventados
para o teste; fonte, data e localização são textos fictícios.
"""

import unittest

from motor_avaliacao import (
    DadoMercado,
    avaliar_comparativo,
    avaliar_evolutivo,
    avaliar_precisao,
    avaliar_precisao_fundamentacao,
    grau_precisao,
    homogeneizar,
)


def dado_completo(fatores=None, foto=True):
    return DadoMercado(
        valor=300_000,
        area=100,
        fatores={"oferta": 0.95} if fatores is None else fatores,
        fonte="fonte fictícia de teste",
        data="2026-01-01",
        localizacao="bairro fictício de teste",
        foto=foto,
    )


class TestPrecisao(unittest.TestCase):
    def test_amplitude_conferida_a_mao(self):
        # Conta à mão: valores 2.800, 3.000 e 3.200. Média: 3.000.
        # Desvio amostral: raiz((200² + 0 + 200²)/2) = 200.
        # t de 80% com 2 graus de liberdade: 1,886.
        # Erro: 1,886 x 200 / raiz(3) = 217,79.
        # Amplitude: 2 x 217,79 / 3.000 x 100 = 14,52% -> Grau III (até 30%).
        r = avaliar_precisao([2_800, 3_000, 3_200])
        self.assertAlmostEqual(r.media, 3_000.0)
        self.assertAlmostEqual(r.desvio_padrao, 200.0)
        self.assertAlmostEqual(r.amplitude_pct, 14.52, places=2)
        self.assertEqual(r.grau, "III")

    def test_limites_da_tabela_5(self):
        self.assertEqual(grau_precisao(30), "III")
        self.assertEqual(grau_precisao(40), "II")
        self.assertEqual(grau_precisao(50), "I")
        self.assertIsNone(grau_precisao(50.01))

    def test_um_dado_nao_tem_precisao(self):
        r = avaliar_precisao([3_000])
        self.assertIsNone(r.grau)
        self.assertIsNone(r.amplitude_pct)


class TestFundamentacao(unittest.TestCase):
    def test_grau_iii_completo(self):
        # Conta à mão: 12 dados completos com foto, caracterização por
        # vistoria, fator conjunto 0,95 em todos (dentro de 0,80 a 1,25).
        # Itens 1 a 4 em Grau III: 3 + 3 + 3 + 3 = 12 pontos.
        # Unitário homogeneizado de cada dado: 3.000 x 0,95 = 2.850;
        # média 2.850, desvio 0, amplitude 0% -> precisão Grau III.
        amostra = [dado_completo() for _ in range(12)]
        r = avaliar_precisao_fundamentacao(amostra, caracterizacao="vistoria")
        self.assertEqual(r.grau_fundamentacao, "III")
        self.assertEqual(r.pontos, 12)
        self.assertEqual(r.precisao.grau, "III")
        self.assertAlmostEqual(r.precisao.media, 2_850.0)
        self.assertIn("Tabelas 3 a 5", r.fundamento)

    def test_grau_ii_cinco_dados(self):
        # Conta à mão: 5 dados completos sem foto, caracterização informada.
        # Item 1: II (2 pontos). Item 2: 5 dados -> II (2 pontos).
        # Item 3: fonte, data e localização, sem foto/vistoria -> II (2).
        # Item 4: fator 0,95 dentro de 0,80 a 1,25 -> III (3 pontos).
        # Total: 9 pontos. Grau III exige 10: enquadra em Grau II.
        amostra = [dado_completo(foto=False) for _ in range(5)]
        r = avaliar_precisao_fundamentacao(amostra, caracterizacao="informada")
        self.assertEqual([req.grau for req in r.requisitos], ["II", "II", "II", "III"])
        self.assertEqual(r.pontos, 9)
        self.assertEqual(r.grau_fundamentacao, "II")

    def test_ajuste_sobre_media_rebaixa_grau_iii(self):
        # Mesma amostra do Grau III, mas com ajuste de -10% sobre a média:
        # o valor final deixa de ser a estimativa pontual e o grau cai a II.
        amostra = [dado_completo() for _ in range(12)]
        r = avaliar_precisao_fundamentacao(
            amostra, caracterizacao="vistoria", ajuste_media_pct=-10
        )
        self.assertEqual(r.grau_fundamentacao, "II")

    def test_dado_incompleto_sem_classificacao(self):
        # Sem fonte, data e localização, o item 3 fica sem grau e não há
        # enquadramento; a precisão também fica sem classificação.
        amostra = [
            DadoMercado(valor=300_000, area=100, fatores={"oferta": 0.95})
            for _ in range(12)
        ]
        r = avaliar_precisao_fundamentacao(amostra, caracterizacao="vistoria")
        self.assertIsNone(r.requisitos[2].grau)
        self.assertIsNone(r.grau_fundamentacao)
        self.assertIsNone(r.precisao.grau)

    def test_sem_homogeneizacao_item_4_sem_grau(self):
        # Todos os fatores conjuntos iguais a 1,00: sem tratamento por
        # fatores, o item 4 não enquadra e não há grau de fundamentação.
        amostra = [dado_completo(fatores={}) for _ in range(12)]
        r = avaliar_precisao_fundamentacao(amostra, caracterizacao="vistoria")
        self.assertIsNone(r.requisitos[3].grau)
        self.assertIsNone(r.grau_fundamentacao)

    def test_comparativo_com_caracterizacao(self):
        # O comparativo com caracterização informada carrega precisão e
        # fundamentação no mesmo resultado.
        amostra = [dado_completo(foto=False) for _ in range(5)]
        r = avaliar_comparativo(
            amostra, area_avaliando=100, caracterizacao="informada"
        )
        self.assertIsNotNone(r.precisao_fundamentacao)
        self.assertEqual(r.precisao_fundamentacao.grau_fundamentacao, "II")
        # Média 2.850/m² x 100 m² = 285.000.
        self.assertAlmostEqual(r.valor_estimado, 285_000.0)


class TestErrosDeEntrada(unittest.TestCase):
    def test_homogeneizacao_invalida(self):
        casos = [
            (0, 100, None),            # valor zero
            (-1, 100, None),           # valor negativo
            (300_000, 0, None),        # área zero
            (300_000, -100, None),     # área negativa
            (300_000, 100, {"oferta": 0}),     # fator zero
            (300_000, 100, {"oferta": -0.9}),  # fator negativo
            ("300000", 100, None),     # texto no lugar de número
        ]
        for valor, area, fatores in casos:
            with self.subTest(valor=valor, area=area, fatores=fatores):
                with self.assertRaises(ValueError):
                    homogeneizar(valor, area, fatores)

    def test_comparativo_invalido(self):
        dado = DadoMercado(valor=300_000, area=100)
        with self.assertRaises(ValueError):
            avaliar_comparativo([], area_avaliando=100)  # amostra vazia
        with self.assertRaises(ValueError):
            avaliar_comparativo([dado], area_avaliando=0)
        with self.assertRaises(ValueError):
            avaliar_comparativo([dado], area_avaliando=100, fracao_ideal_pct=0)
        with self.assertRaises(ValueError):
            avaliar_comparativo([dado], area_avaliando=100, fracao_ideal_pct=101)
        with self.assertRaises(ValueError):
            avaliar_comparativo([dado], area_avaliando=100, ajuste_media_pct=-100)
        with self.assertRaises(ValueError):
            avaliar_comparativo([dado], area_avaliando=100, caracterizacao="outra")

    def test_evolutivo_invalido(self):
        base = dict(
            area_terreno=500,
            valor_base_m2_terreno=1_000,
            fator_redutor=1.0,
            fator_comercializacao=1.0,
        )
        casos = [
            dict(base, area_terreno=0),
            dict(base, valor_base_m2_terreno=-1),
            dict(base, fator_redutor=0),
            dict(base, fator_comercializacao=0),
            dict(base, percentual_area_nao_aproveitavel=101),
            dict(base, percentual_area_nao_aproveitavel=-1),
            # Percentual maior que zero sem valor próprio: erro, sem presunção.
            dict(base, percentual_area_nao_aproveitavel=20),
            dict(base, fracao_ideal_pct=0),
            dict(base, fracao_ideal_pct=150),
            # Edificação sem todos os parâmetros: erro, sem tabela presumida.
            dict(base, area_edificacao=100),
            dict(base, area_edificacao=100, custo_m2_edificacao=2_000),
            dict(
                base, area_edificacao=100, custo_m2_edificacao=2_000,
                idade_edificacao_anos=-1, vida_util_anos=50,
                coeficiente_heidecke_pct=10,
            ),
            dict(
                base, area_edificacao=100, custo_m2_edificacao=2_000,
                idade_edificacao_anos=10, vida_util_anos=0,
                coeficiente_heidecke_pct=10,
            ),
            dict(
                base, area_edificacao=100, custo_m2_edificacao=2_000,
                idade_edificacao_anos=10, vida_util_anos=50,
                coeficiente_heidecke_pct=101,
            ),
        ]
        for kwargs in casos:
            with self.subTest(kwargs=kwargs):
                with self.assertRaises(ValueError):
                    avaliar_evolutivo(**kwargs)

    def test_precisao_fundamentacao_invalida(self):
        with self.assertRaises(ValueError):
            avaliar_precisao_fundamentacao([], caracterizacao="vistoria")
        with self.assertRaises(ValueError):
            avaliar_precisao_fundamentacao(
                [dado_completo()], caracterizacao="desconhecida"
            )


if __name__ == "__main__":
    unittest.main()
