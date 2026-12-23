"""Método evolutivo: terreno mais edificação, com fator de comercialização.

Terreno: área x valor-base por m² informado por quem chama x fatores
nomeados; a parcela não aproveitável, quando há, entra com valor próprio
obrigatório; o fator redutor, explícito, incide sobre a soma das parcelas.
Edificação: área x custo por m² informado, menos a depreciação de
Ross-Heidecke calculada da idade, da vida útil e do coeficiente de
Heidecke, todos informados. Nenhuma tabela de valores mora na biblioteca.
O fator de comercialização é obrigatório: sem padrão silencioso.
"""

from __future__ import annotations

from dataclasses import dataclass

from .comum import (
    AVISO,
    PREMISSA_IMPOSTO,
    arredondar_valor,
    formatar_moeda,
    formatar_numero,
    fracao_ideal,
    nao_negativo,
    percentual_0_100,
    positivo,
)
from .homogeneizacao import validar_fatores

FUNDAMENTO_EVOLUTIVO = (
    "ABNT NBR 14653-1, item 7.2.3 (método evolutivo) e item 7.3.2 "
    "(quantificação de custo da edificação), com depreciação por "
    "Ross-Heidecke."
)


def depreciacao_ross_heidecke(
    idade_anos, vida_util_anos, coeficiente_heidecke_pct
) -> float:
    """Percentual de depreciação de Ross-Heidecke, de 0 a 100.

    Com x = idade / vida útil, a parcela de Ross é 0,5 x (x + x²) e a
    depreciação total é Ross + (1 - Ross) x coeficiente de Heidecke.
    Idade zero: sem depreciação. Idade igual ou acima da vida útil:
    depreciação de 100%.
    """
    idade = nao_negativo("idade da edificação (anos)", idade_anos)
    vida = positivo("vida útil (anos)", vida_util_anos)
    coeficiente = percentual_0_100(
        "coeficiente de Heidecke", coeficiente_heidecke_pct
    ) / 100.0
    if idade <= 0:
        return 0.0
    if idade >= vida:
        return 100.0
    x = idade / vida
    ross = 0.5 * (x + x ** 2)
    return (ross + (1 - ross) * coeficiente) * 100.0


@dataclass(frozen=True)
class ResultadoEvolutivo:
    area_terreno: float
    valor_base_m2_terreno: float
    fatores_terreno: tuple
    fator_conjunto_terreno: float
    valor_m2_area_aproveitavel: float
    percentual_area_nao_aproveitavel: float
    area_aproveitavel: float
    area_nao_aproveitavel: float
    valor_m2_area_nao_aproveitavel: float | None
    fator_redutor: float
    valor_terreno: float
    area_edificacao: float
    custo_m2_edificacao: float | None
    valor_bruto_edificacao: float
    depreciacao_pct: float
    valor_edificacao: float
    soma_componentes: float
    fracao_ideal_pct: float
    valor_proporcional_fracao: float
    fator_comercializacao: float
    valor_estimado: float
    valor_adotado: float
    arredondamento_aplicado: bool
    memoria: tuple
    premissas: tuple
    fundamento: str
    aviso: str = AVISO


def avaliar_evolutivo(
    *,
    area_terreno,
    valor_base_m2_terreno,
    fator_redutor,
    fator_comercializacao,
    fatores_terreno=None,
    percentual_area_nao_aproveitavel=0.0,
    valor_m2_area_nao_aproveitavel=None,
    area_edificacao=0.0,
    custo_m2_edificacao=None,
    idade_edificacao_anos=None,
    vida_util_anos=None,
    coeficiente_heidecke_pct=None,
    fracao_ideal_pct=100.0,
    arredondar=False,
) -> ResultadoEvolutivo:
    """Avalia pelo método evolutivo. Todos os parâmetros são de quem chama.

    Obrigatórios e explícitos: área do terreno, valor-base por m² do
    terreno, fator redutor (1,00 quando não há redução) e fator de
    comercialização (1,00 quando não há ajuste de comercialização).
    fatores_terreno é um mapeamento nome -> fator; sem ele, nenhum ajuste
    é presumido e a ausência é declarada. Se o percentual de área não
    aproveitável for maior que zero, valor_m2_area_nao_aproveitavel é
    obrigatório. Se houver área de edificação, custo por m², idade, vida
    útil e coeficiente de Heidecke são todos obrigatórios.
    """
    area_t = positivo("área do terreno", area_terreno)
    base_m2 = positivo("valor-base por m² do terreno", valor_base_m2_terreno)
    redutor = positivo("fator redutor", fator_redutor)
    fc = positivo("fator de comercializacao", fator_comercializacao)
    fracao = fracao_ideal("fração ideal", fracao_ideal_pct)
    if not isinstance(arredondar, bool):
        raise ValueError(f"'arredondar' deve ser True ou False; recebido: {arredondar!r}.")
    pares = validar_fatores(fatores_terreno, nome="fatores_terreno")
    conjunto = 1.0
    for _, fator in pares:
        conjunto *= fator
    valor_m2_util = base_m2 * conjunto

    perc_nao = percentual_0_100(
        "percentual de área não aproveitável", percentual_area_nao_aproveitavel
    )
    if perc_nao > 0:
        if valor_m2_area_nao_aproveitavel is None:
            raise ValueError(
                "Percentual de área não aproveitável maior que zero exige "
                "'valor_m2_area_nao_aproveitavel' informado: a biblioteca não "
                "presume valor para essa parcela."
            )
        valor_m2_nao = positivo(
            "valor por m² da área não aproveitável",
            valor_m2_area_nao_aproveitavel,
        )
    else:
        if valor_m2_area_nao_aproveitavel is not None:
            raise ValueError(
                "'valor_m2_area_nao_aproveitavel' informado sem percentual de "
                "área não aproveitável maior que zero; informe o percentual "
                "ou retire o valor."
            )
        valor_m2_nao = None
    area_nao = area_t * perc_nao / 100.0
    area_util = area_t - area_nao
    valor_terreno = (
        area_util * valor_m2_util + area_nao * (valor_m2_nao or 0.0)
    ) * redutor

    area_e = nao_negativo("área da edificação", area_edificacao)
    parametros_edificacao = {
        "custo_m2_edificacao": custo_m2_edificacao,
        "idade_edificacao_anos": idade_edificacao_anos,
        "vida_util_anos": vida_util_anos,
        "coeficiente_heidecke_pct": coeficiente_heidecke_pct,
    }
    if area_e > 0:
        faltando = [nome for nome, v in parametros_edificacao.items() if v is None]
        if faltando:
            raise ValueError(
                "Área de edificação maior que zero exige informar: "
                + ", ".join(faltando)
                + ". A biblioteca não presume custo, idade, vida útil nem "
                "coeficiente de Heidecke."
            )
        custo_m2 = positivo("custo por m² da edificação", custo_m2_edificacao)
        idade = nao_negativo("idade da edificação (anos)", idade_edificacao_anos)
        vida = positivo("vida útil (anos)", vida_util_anos)
        coeficiente = percentual_0_100(
            "coeficiente de Heidecke", coeficiente_heidecke_pct
        )
        valor_bruto = area_e * custo_m2
        depreciacao = depreciacao_ross_heidecke(idade, vida, coeficiente)
        valor_edificacao = valor_bruto * (1 - depreciacao / 100.0)
    else:
        informados = [nome for nome, v in parametros_edificacao.items() if v is not None]
        if informados:
            raise ValueError(
                "Parâmetro(s) de edificação informado(s) sem área de "
                "edificação maior que zero: " + ", ".join(informados) + "."
            )
        custo_m2 = None
        idade = vida = coeficiente = None
        valor_bruto = 0.0
        depreciacao = 0.0
        valor_edificacao = 0.0

    soma = valor_terreno + valor_edificacao
    proporcional = soma * fracao / 100.0
    valor_estimado = proporcional * fc

    memoria = []
    premissas = []
    if pares:
        descricao = " x ".join(
            f"{nome} {formatar_numero(fator, 4)}" for nome, fator in pares
        )
        memoria.append(
            f"Terreno: valor-base informado de {formatar_moeda(base_m2, '/m²')} "
            f"x fatores {descricao} (conjunto {formatar_numero(conjunto, 4)}) "
            f"= {formatar_moeda(valor_m2_util, '/m²')} para a área aproveitável."
        )
        premissas.append(
            "Valor-base por m² e fatores do terreno informados por quem chama; "
            "a biblioteca não traz tabela de valores."
        )
    else:
        memoria.append(
            f"Terreno: valor-base informado de {formatar_moeda(base_m2, '/m²')}; "
            "nenhum fator informado, nenhum ajuste presumido."
        )
        premissas.append(
            "Ausência de fatores do terreno declarada; valor-base aplicado "
            "sem ajuste."
        )
    if perc_nao > 0:
        memoria.append(
            f"Área aproveitável: {formatar_numero(area_util)} m² x "
            f"{formatar_moeda(valor_m2_util, '/m²')} = "
            f"{formatar_moeda(area_util * valor_m2_util)}. Área não "
            f"aproveitável ({formatar_numero(perc_nao)}%): "
            f"{formatar_numero(area_nao)} m² x "
            f"{formatar_moeda(valor_m2_nao, '/m²')} (valor próprio informado) "
            f"= {formatar_moeda(area_nao * valor_m2_nao)}."
        )
        premissas.append(
            "Área não aproveitável valorada pelo valor próprio informado, "
            "não pelo valor-base da área aproveitável."
        )
    else:
        memoria.append(
            f"Sem área não aproveitável declarada: {formatar_numero(area_t)} m² "
            f"x {formatar_moeda(valor_m2_util, '/m²')} = "
            f"{formatar_moeda(area_t * valor_m2_util)}."
        )
        premissas.append("Percentual de área não aproveitável de 0,00% declarado.")
    memoria.append(
        f"Fator redutor explícito de {formatar_numero(redutor, 4)} sobre a soma "
        f"das parcelas do terreno: valor do terreno de "
        f"{formatar_moeda(valor_terreno)}."
    )
    premissas.append(
        f"Fator redutor informado por quem chama: {formatar_numero(redutor, 4)}."
    )

    if area_e > 0:
        x = idade / vida if vida else 0.0
        ross = 0.5 * (x + x ** 2) if 0 < idade < vida else (0.0 if idade <= 0 else 1.0)
        memoria.append(
            f"Edificação: {formatar_numero(area_e)} m² x custo informado de "
            f"{formatar_moeda(custo_m2, '/m²')} = "
            f"{formatar_moeda(valor_bruto)} (custo de reprodução novo)."
        )
        memoria.append(
            f"Depreciação Ross-Heidecke: idade de {formatar_numero(idade, 1)} "
            f"ano(s), vida útil de {formatar_numero(vida, 1)} ano(s) "
            f"(x = {formatar_numero(x, 4)}; parcela de Ross de "
            f"{formatar_numero(ross * 100)}%), coeficiente de Heidecke de "
            f"{formatar_numero(coeficiente)}%: depreciação total de "
            f"{formatar_numero(depreciacao)}%."
        )
        memoria.append(
            f"Valor da edificação depreciada: {formatar_moeda(valor_bruto)} x "
            f"(1 - {formatar_numero(depreciacao)}%) = "
            f"{formatar_moeda(valor_edificacao)}."
        )
        premissas.append(
            "Custo por m², idade, vida útil e coeficiente de Heidecke "
            "informados por quem chama; nenhuma tabela de padrão construtivo "
            "ou de conservação mora na biblioteca."
        )
    else:
        memoria.append("Sem edificação declarada: parcela de benfeitoria de R$ 0,00.")
        premissas.append("Área de edificação de 0,00 m² declarada.")

    memoria.append(
        f"Soma dos componentes: {formatar_moeda(valor_terreno)} (terreno) + "
        f"{formatar_moeda(valor_edificacao)} (edificação) = "
        f"{formatar_moeda(soma)}."
    )
    if fracao == 100.0:
        memoria.append("Fração ideal de 100,00%: soma aplicada integralmente.")
    else:
        memoria.append(
            f"Fração ideal de {formatar_numero(fracao)}%: "
            f"{formatar_moeda(soma)} x {formatar_numero(fracao / 100.0, 4)} = "
            f"{formatar_moeda(proporcional)}."
        )
    premissas.append(f"Fração ideal considerada: {formatar_numero(fracao)}%.")
    memoria.append(
        f"Fator de comercialização explícito de {formatar_numero(fc, 4)}: "
        f"{formatar_moeda(proporcional)} x {formatar_numero(fc, 4)} = "
        f"{formatar_moeda(valor_estimado)}."
    )
    premissas.append(
        "Fator de comercialização informado por quem chama, sem padrão da "
        f"biblioteca: {formatar_numero(fc, 4)}."
    )

    valor_adotado = valor_estimado
    arredondamento_aplicado = False
    if arredondar:
        resultado_arr = arredondar_valor(valor_estimado)
        valor_adotado = resultado_arr.valor_adotado
        arredondamento_aplicado = resultado_arr.aplicado
        memoria.extend(resultado_arr.memoria)
        premissas.append(
            "Arredondamento do valor final solicitado, dentro do limite de 1%."
        )
    else:
        memoria.append("Arredondamento não solicitado: valor estimado mantido.")
        premissas.append("Arredondamento não solicitado.")
    premissas.append(PREMISSA_IMPOSTO)

    return ResultadoEvolutivo(
        area_terreno=area_t,
        valor_base_m2_terreno=base_m2,
        fatores_terreno=pares,
        fator_conjunto_terreno=conjunto,
        valor_m2_area_aproveitavel=valor_m2_util,
        percentual_area_nao_aproveitavel=perc_nao,
        area_aproveitavel=area_util,
        area_nao_aproveitavel=area_nao,
        valor_m2_area_nao_aproveitavel=valor_m2_nao,
        fator_redutor=redutor,
        valor_terreno=valor_terreno,
        area_edificacao=area_e,
        custo_m2_edificacao=custo_m2,
        valor_bruto_edificacao=valor_bruto,
        depreciacao_pct=depreciacao,
        valor_edificacao=valor_edificacao,
        soma_componentes=soma,
        fracao_ideal_pct=fracao,
        valor_proporcional_fracao=proporcional,
        fator_comercializacao=fc,
        valor_estimado=valor_estimado,
        valor_adotado=valor_adotado,
        arredondamento_aplicado=arredondamento_aplicado,
        memoria=tuple(memoria),
        premissas=tuple(premissas),
        fundamento=FUNDAMENTO_EVOLUTIVO,
    )
