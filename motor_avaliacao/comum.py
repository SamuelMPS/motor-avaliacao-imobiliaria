"""Base comum: aviso de limite, validação de entrada, formatação e arredondamento.

Nenhum parâmetro de mercado mora aqui. Cada valor, fator, custo e coeficiente
usado no cálculo é informado por quem chama a biblioteca.
"""

from __future__ import annotations

import math
from dataclasses import dataclass
from decimal import Decimal

AVISO = (
    "Apoio à avaliação: este resultado não é laudo oficial, não é valor venal "
    "e não substitui avaliador habilitado nem o procedimento municipal."
)

PREMISSA_IMPOSTO = (
    "Imposto sobre a transmissão fora do escopo: nenhuma alíquota é presumida "
    "ou aplicada por esta biblioteca."
)

FUNDAMENTO_ARREDONDAMENTO = (
    "ABNT NBR 14653-2, item 10.1.2: arredondamento admitido até o limite de "
    "1% sobre o valor central estimado."
)


def numero(nome: str, valor) -> float:
    """Converte int/float/Decimal em float; rejeita texto, booleano, NaN e infinito."""
    if isinstance(valor, bool) or not isinstance(valor, (int, float, Decimal)):
        raise ValueError(f"'{nome}' deve ser um número; recebido: {valor!r}.")
    convertido = float(valor)
    if not math.isfinite(convertido):
        raise ValueError(f"'{nome}' deve ser um número finito; recebido: {valor!r}.")
    return convertido


def positivo(nome: str, valor) -> float:
    convertido = numero(nome, valor)
    if convertido <= 0:
        raise ValueError(f"'{nome}' deve ser maior que zero; recebido: {convertido:g}.")
    return convertido


def nao_negativo(nome: str, valor) -> float:
    convertido = numero(nome, valor)
    if convertido < 0:
        raise ValueError(f"'{nome}' não pode ser negativo; recebido: {convertido:g}.")
    return convertido


def percentual_0_100(nome: str, valor) -> float:
    convertido = numero(nome, valor)
    if not 0 <= convertido <= 100:
        raise ValueError(
            f"'{nome}' deve estar entre 0 e 100 (%); recebido: {convertido:g}."
        )
    return convertido


def fracao_ideal(nome: str, valor) -> float:
    convertido = numero(nome, valor)
    if not 0 < convertido <= 100:
        raise ValueError(
            f"'{nome}' deve ser maior que 0 e no máximo 100 (%); "
            f"recebido: {convertido:g}."
        )
    return convertido


def texto_opcional(nome: str, valor) -> str:
    if valor is None:
        return ""
    if not isinstance(valor, str):
        raise ValueError(f"'{nome}' deve ser texto; recebido: {valor!r}.")
    return valor.strip()


def formatar_numero(valor: float, casas: int = 2) -> str:
    """Formata no padrão brasileiro: 1.234,56."""
    texto = f"{float(valor):,.{casas}f}"
    return texto.replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_moeda(valor: float, sufixo: str = "") -> str:
    return f"R$ {formatar_numero(valor)}{sufixo}"


@dataclass(frozen=True)
class ResultadoArredondamento:
    """Arredondamento por faixa de grandeza, aplicado só dentro do limite de 1%."""

    valor_original: float
    valor_adotado: float
    aplicado: bool
    variacao_pct: float
    memoria: tuple
    premissas: tuple
    fundamento: str
    aviso: str = AVISO


def arredondar_valor(valor) -> ResultadoArredondamento:
    """Arredonda por faixa de grandeza, se a variação ficar dentro de 1%.

    Faixas: a partir de R$ 1.000.000, dezena de milhar; a partir de
    R$ 100.000, milhar; a partir de R$ 10.000, centena; abaixo disso, dezena.
    Se o valor arredondado variar mais de 1% em relação ao original, o valor
    original é mantido e a memória registra o motivo.
    """
    original = positivo("valor", valor)
    if original >= 1_000_000:
        casas, faixa = -4, "dezena de milhar"
    elif original >= 100_000:
        casas, faixa = -3, "milhar"
    elif original >= 10_000:
        casas, faixa = -2, "centena"
    else:
        casas, faixa = -1, "dezena"
    candidato = float(round(original, casas))
    variacao_pct = abs(candidato - original) / original * 100.0
    aplicado = variacao_pct <= 1.0
    adotado = candidato if aplicado else original
    if aplicado:
        linha = (
            f"Arredondamento para a {faixa} mais próxima: "
            f"{formatar_moeda(original)} -> {formatar_moeda(candidato)}; "
            f"variação de {formatar_numero(variacao_pct)}%, dentro do limite "
            "de 1,00%."
        )
    else:
        linha = (
            f"Arredondamento para a {faixa} mais próxima daria "
            f"{formatar_moeda(candidato)}, variação de "
            f"{formatar_numero(variacao_pct)}%, acima do limite de 1,00%; "
            f"mantido o valor original de {formatar_moeda(original)}."
        )
    return ResultadoArredondamento(
        valor_original=original,
        valor_adotado=adotado,
        aplicado=aplicado,
        variacao_pct=variacao_pct,
        memoria=(linha,),
        premissas=(PREMISSA_IMPOSTO,),
        fundamento=FUNDAMENTO_ARREDONDAMENTO,
    )
