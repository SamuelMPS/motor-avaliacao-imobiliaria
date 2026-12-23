"""Método comparativo direto de dados de mercado.

Valor estimado = média dos valores unitários homogeneizados x área do
avaliando x fração ideal. Ajuste sobre a média e saneamento da amostra só
entram se informados, e ficam declarados na memória e nas premissas.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .comum import (
    AVISO,
    PREMISSA_IMPOSTO,
    arredondar_valor,
    formatar_moeda,
    formatar_numero,
    fracao_ideal,
    numero,
    positivo,
)
from .homogeneizacao import homogeneizar_dado
from .precisao import avaliar_precisao, avaliar_precisao_fundamentacao

FUNDAMENTO_COMPARATIVO = (
    "ABNT NBR 14653-1, item 7.2.1 (método comparativo direto de dados de "
    "mercado); ABNT NBR 14653-2, Tabelas 3 a 5 (precisão e fundamentação, "
    "quando a caracterização é informada)."
)


def _sanear(valores, z_maximo=2.0, minimo_mantidos=5):
    """Remove, um a um, o valor mais distante da média enquanto |z| > z_maximo.

    Nunca reduz a amostra a menos de minimo_mantidos dados. Devolve
    (índices mantidos, índices removidos). Critério interno declarado:
    a norma manda sanear dados discrepantes, sem fixar este limite.
    """
    mantidos = list(range(len(valores)))
    removidos = []
    while len(mantidos) > minimo_mantidos:
        atuais = [valores[i] for i in mantidos]
        media = sum(atuais) / len(atuais)
        desvio = math.sqrt(
            sum((v - media) ** 2 for v in atuais) / (len(atuais) - 1)
        )
        if desvio == 0:
            break
        pior = max(mantidos, key=lambda i: abs(valores[i] - media))
        if abs(valores[pior] - media) / desvio <= z_maximo:
            break
        mantidos.remove(pior)
        removidos.append(pior)
    return mantidos, removidos


@dataclass(frozen=True)
class ResultadoComparativo:
    valores_unitarios_homogeneizados: tuple
    dados_considerados: int
    dados_excluidos_saneamento: tuple
    media_unitario: float
    ajuste_media_pct: float | None
    media_unitario_ajustada: float
    area_avaliando: float
    fracao_ideal_pct: float
    area_equivalente: float
    valor_estimado: float
    valor_adotado: float
    arredondamento_aplicado: bool
    precisao: object
    precisao_fundamentacao: object | None
    memoria: tuple
    premissas: tuple
    fundamento: str
    aviso: str = AVISO


def avaliar_comparativo(
    amostra,
    area_avaliando,
    *,
    fracao_ideal_pct=100.0,
    ajuste_media_pct=None,
    saneamento=False,
    caracterizacao=None,
    arredondar=False,
) -> ResultadoComparativo:
    """Avalia pelo método comparativo direto.

    amostra: lista de DadoMercado. area_avaliando em m².
    fracao_ideal_pct: percentual da fração ideal avaliada (padrão 100%,
    declarado na memória). ajuste_media_pct: ajuste percentual sobre a
    média, só aplicado se informado (por exemplo, -10 para fator oferta).
    saneamento: se True, remove dados discrepantes pelo critério declarado
    na memória. caracterizacao ("vistoria", "informada" ou "paradigma"):
    se informada, o resultado traz também o grau de fundamentação; sem ela,
    só a precisão estatística é calculada e a ausência fica declarada.
    arredondar: se True, arredonda o valor final dentro do limite de 1%.
    """
    dados = list(amostra or [])
    if not dados:
        raise ValueError(
            "A amostra está vazia: informe pelo menos um dado de mercado."
        )
    area = positivo("área do avaliando", area_avaliando)
    fracao = fracao_ideal("fração ideal", fracao_ideal_pct)
    ajuste = None
    if ajuste_media_pct is not None:
        ajuste = numero("ajuste_media_pct", ajuste_media_pct)
        if ajuste <= -100:
            raise ValueError(
                "'ajuste_media_pct' deve ser maior que -100 (%); "
                f"recebido: {ajuste:g}."
            )
    if not isinstance(saneamento, bool):
        raise ValueError(f"'saneamento' deve ser True ou False; recebido: {saneamento!r}.")
    if not isinstance(arredondar, bool):
        raise ValueError(f"'arredondar' deve ser True ou False; recebido: {arredondar!r}.")

    homogeneizados = [homogeneizar_dado(d) for d in dados]
    valores = [h.valor_unitario_homogeneizado for h in homogeneizados]

    memoria = []
    premissas = []
    for i, (dado, h) in enumerate(zip(dados, homogeneizados), start=1):
        rotulo = dado.identificacao or f"dado {i}"
        if h.fatores:
            descricao = " x ".join(
                f"{nome} {formatar_numero(fator, 4)}" for nome, fator in h.fatores
            )
            memoria.append(
                f"{rotulo}: {formatar_moeda(dado.valor)} / "
                f"{formatar_numero(dado.area)} m² = "
                f"{formatar_moeda(h.valor_unitario_original, '/m²')}; fatores "
                f"{descricao} (conjunto {formatar_numero(h.fator_conjunto, 4)}); "
                f"unitário homogeneizado "
                f"{formatar_moeda(h.valor_unitario_homogeneizado, '/m²')}."
            )
        else:
            memoria.append(
                f"{rotulo}: {formatar_moeda(dado.valor)} / "
                f"{formatar_numero(dado.area)} m² = "
                f"{formatar_moeda(h.valor_unitario_homogeneizado, '/m²')}; "
                "nenhum fator informado, nenhum ajuste presumido."
            )

    if saneamento:
        mantidos, removidos = _sanear(valores)
        if removidos:
            nomes = ", ".join(
                dados[i].identificacao or f"dado {i + 1}" for i in removidos
            )
            memoria.append(
                "Saneamento aplicado (critério interno declarado: remove, um a "
                "um, o dado com |z| acima de 2,00 em relação à média, sem "
                f"reduzir a amostra a menos de 5 dados). Excluído(s): {nomes}."
            )
        else:
            memoria.append(
                "Saneamento solicitado e nenhum dado excluído pelo critério "
                "declarado (|z| acima de 2,00, mantendo pelo menos 5 dados)."
            )
        premissas.append(
            "Saneamento da amostra aplicado a pedido de quem chama, pelo "
            "critério declarado na memória."
        )
    else:
        mantidos, removidos = list(range(len(dados))), []
        memoria.append("Saneamento não aplicado: todos os dados entram na média.")
        premissas.append("Saneamento não aplicado, por não ter sido solicitado.")

    valores_considerados = [valores[i] for i in mantidos]
    dados_considerados = [dados[i] for i in mantidos]
    media = sum(valores_considerados) / len(valores_considerados)
    soma = " + ".join(formatar_numero(v) for v in valores_considerados)
    memoria.append(
        f"Média dos valores unitários homogeneizados: ({soma}) / "
        f"{len(valores_considerados)} = {formatar_moeda(media, '/m²')}."
    )

    if ajuste is None:
        media_ajustada = media
        memoria.append(
            "Nenhum ajuste sobre a média informado: média aplicada sem ajuste."
        )
        premissas.append("Ajuste sobre a média não informado e não presumido.")
    else:
        media_ajustada = media * (1 + ajuste / 100.0)
        memoria.append(
            f"Ajuste sobre a média informado: {formatar_numero(ajuste)}%; "
            f"{formatar_moeda(media, '/m²')} x "
            f"{formatar_numero(1 + ajuste / 100.0, 4)} = "
            f"{formatar_moeda(media_ajustada, '/m²')}."
        )
        premissas.append(
            "Ajuste sobre a média informado por quem chama; a justificativa "
            "do percentual é de quem chama."
        )

    area_equivalente = area * fracao / 100.0
    if fracao == 100.0:
        memoria.append(
            f"Fração ideal de 100,00%: área de aplicação de "
            f"{formatar_numero(area)} m²."
        )
    else:
        memoria.append(
            f"Fração ideal de {formatar_numero(fracao)}% sobre "
            f"{formatar_numero(area)} m²: área equivalente de "
            f"{formatar_numero(area_equivalente)} m²."
        )
    premissas.append(
        f"Fração ideal considerada: {formatar_numero(fracao)}%."
    )

    valor_estimado = media_ajustada * area_equivalente
    memoria.append(
        f"Valor estimado: {formatar_moeda(media_ajustada, '/m²')} x "
        f"{formatar_numero(area_equivalente)} m² = "
        f"{formatar_moeda(valor_estimado)}."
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

    precisao_fundamentacao = None
    if caracterizacao is not None:
        precisao_fundamentacao = avaliar_precisao_fundamentacao(
            dados_considerados,
            caracterizacao=caracterizacao,
            valor_final_unitario=valor_adotado / area_equivalente,
            ajuste_media_pct=ajuste,
        )
        precisao = precisao_fundamentacao.precisao
        memoria.extend(precisao_fundamentacao.memoria)
        premissas.extend(precisao_fundamentacao.premissas)
    else:
        precisao = avaliar_precisao(valores_considerados)
        memoria.extend(precisao.memoria)
        memoria.append(
            "Grau de fundamentação não avaliado: caracterização do avaliando "
            "não informada."
        )
        premissas.append(
            "Fundamentação não avaliada por ausência de caracterização "
            "declarada; só a precisão estatística foi calculada."
        )
    premissas.append(PREMISSA_IMPOSTO)

    return ResultadoComparativo(
        valores_unitarios_homogeneizados=tuple(valores_considerados),
        dados_considerados=len(dados_considerados),
        dados_excluidos_saneamento=tuple(removidos),
        media_unitario=media,
        ajuste_media_pct=ajuste,
        media_unitario_ajustada=media_ajustada,
        area_avaliando=area,
        fracao_ideal_pct=fracao,
        area_equivalente=area_equivalente,
        valor_estimado=valor_estimado,
        valor_adotado=valor_adotado,
        arredondamento_aplicado=arredondamento_aplicado,
        precisao=precisao,
        precisao_fundamentacao=precisao_fundamentacao,
        memoria=tuple(memoria),
        premissas=tuple(dict.fromkeys(premissas)),
        fundamento=FUNDAMENTO_COMPARATIVO,
    )
