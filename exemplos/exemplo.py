"""Exemplo executável com dados 100% sintéticos e fictícios.

O município citado (Vila Exemplo), os imóveis, os valores, os fatores e os
custos abaixo foram inventados para demonstrar a biblioteca. Não são dados
reais de mercado nem parâmetros de nenhum lugar.

Rode da raiz do repositório:  python3 exemplos/exemplo.py
"""

import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent.parent))

from motor_avaliacao import DadoMercado, avaliar_comparativo, avaliar_evolutivo
from motor_avaliacao.comum import formatar_moeda


def mostrar(titulo, resultado):
    print(f"\n=== {titulo} ===")
    for linha in resultado.memoria:
        print("-", linha)
    print("Premissas:")
    for premissa in resultado.premissas:
        print(" *", premissa)
    print("Fundamento:", resultado.fundamento)
    print("Aviso:", resultado.aviso)
    print("Valor adotado:", formatar_moeda(resultado.valor_adotado))


def main():
    print("Dados sintéticos e fictícios, só para demonstração (Vila Exemplo).")

    # Método comparativo: cinco dados inventados, com fator oferta fictício.
    amostra = [
        DadoMercado(
            valor=valor, area=area, fatores={"oferta": 0.95},
            identificacao=f"dado fictício {i}",
            fonte="fonte fictícia", data="2026-01-01",
            localizacao="bairro fictício de Vila Exemplo", foto=False,
        )
        for i, (valor, area) in enumerate(
            [
                (300_000, 100),
                (330_000, 110),
                (280_000, 100),
                (315_000, 105),
                (290_000, 100),
            ],
            start=1,
        )
    ]
    comparativo = avaliar_comparativo(
        amostra, area_avaliando=120, caracterizacao="informada", arredondar=True
    )
    mostrar("Método comparativo direto (dados fictícios)", comparativo)

    # Método evolutivo: terreno e casa inventados, parâmetros fictícios.
    evolutivo = avaliar_evolutivo(
        area_terreno=500,
        valor_base_m2_terreno=1_000,
        fatores_terreno={"acesso": 1.10},
        percentual_area_nao_aproveitavel=20,
        valor_m2_area_nao_aproveitavel=100,
        fator_redutor=0.95,
        area_edificacao=100,
        custo_m2_edificacao=2_000,
        idade_edificacao_anos=20,
        vida_util_anos=50,
        coeficiente_heidecke_pct=10,
        fator_comercializacao=1.10,
        arredondar=True,
    )
    mostrar("Método evolutivo (dados fictícios)", evolutivo)


if __name__ == "__main__":
    main()
