"""Grau de precisão e de fundamentação, tratamento por fatores.

Critérios das Tabelas 3 a 5 da ABNT NBR 14653-2 (edição 2011), citados sem
reproduzir o texto da norma:

- Tabela 3, fundamentação: item 1 caracterização do avaliando, item 2
  quantidade mínima de dados, item 3 identificação dos dados de mercado,
  item 4 intervalo admissível de ajuste do conjunto de fatores.
- Tabela 4, enquadramento: pontos mínimos e itens obrigatórios por grau.
- Tabela 5, precisão: amplitude do intervalo de confiança de 80% em torno
  da média (até 30% Grau III, até 40% Grau II, até 50% Grau I).

Sem enquadramento em grau de fundamentação, a precisão também fica sem
classificação. Coeficiente de variação e maior ajuste individual são
diagnóstico informativo, não critério de grau.
"""

from __future__ import annotations

import math
from dataclasses import dataclass

from .comum import (
    AVISO,
    PREMISSA_IMPOSTO,
    formatar_moeda,
    formatar_numero,
    numero,
    positivo,
)
from .homogeneizacao import DadoMercado, homogeneizar_dado

FUNDAMENTO_PRECISAO = (
    "ABNT NBR 14653-2, Tabelas 3 a 5 (graus de fundamentação e de precisão "
    "no tratamento por fatores)."
)

SEM_CLASSIFICACAO = "Sem classificação"
GRAUS = ("III", "II", "I")
ORDEM = {"III": 3, "II": 2, "I": 1}
PONTOS = {"III": 3, "II": 2, "I": 1}

LIMITE_AMPLITUDE_PCT = {"III": 30.0, "II": 40.0, "I": 50.0}
MINIMO_DADOS = {"III": 12, "II": 5, "I": 3}
INTERVALO_AJUSTE = {"III": (0.80, 1.25), "II": (0.50, 2.00), "I": (0.40, 2.50)}
INTERVALO_AMOSTRA_PEQUENA = (0.80, 1.25)
ENQUADRAMENTO = {
    "III": {"pontos": 10, "obrig": {2, 4}, "grau_obrig": "III", "grau_demais": "II"},
    "II": {"pontos": 6, "obrig": {2, 4}, "grau_obrig": "II", "grau_demais": "I"},
    "I": {"pontos": 4, "obrig": {1, 2, 3, 4}, "grau_obrig": "I", "grau_demais": "I"},
}

CARACTERIZACOES = ("vistoria", "informada", "paradigma")

# t de Student bicaudal de 80%, por graus de liberdade. Entre entradas da
# tabela, usa-se a de grau de liberdade inferior (valor mais conservador).
_T90 = {
    1: 3.078, 2: 1.886, 3: 1.638, 4: 1.533, 5: 1.476, 6: 1.440, 7: 1.415,
    8: 1.397, 9: 1.383, 10: 1.372, 11: 1.363, 12: 1.356, 13: 1.350, 14: 1.345,
    15: 1.341, 16: 1.337, 17: 1.333, 18: 1.330, 19: 1.328, 20: 1.325,
    21: 1.323, 22: 1.321, 23: 1.319, 24: 1.318, 25: 1.316, 26: 1.315,
    27: 1.314, 28: 1.313, 29: 1.311, 30: 1.310,
    40: 1.303, 60: 1.296, 120: 1.289,
}
_T90_INFINITO = 1.282


def _t90(graus_liberdade: int):
    if graus_liberdade < 1:
        return None
    if graus_liberdade > 120:
        return _T90_INFINITO
    return _T90[max(k for k in _T90 if k <= graus_liberdade)]


def _rotulo(grau) -> str:
    return f"Grau {grau}" if grau else SEM_CLASSIFICACAO


def grau_precisao(amplitude_pct):
    """Tabela 5: grau a partir da amplitude do intervalo de confiança de 80%."""
    if amplitude_pct is None:
        return None
    amplitude = positivo("amplitude_pct", amplitude_pct) if amplitude_pct else 0.0
    for grau in GRAUS:
        if amplitude <= LIMITE_AMPLITUDE_PCT[grau]:
            return grau
    return None


@dataclass(frozen=True)
class ResultadoPrecisao:
    n: int
    media: float | None
    desvio_padrao: float | None
    coeficiente_variacao_pct: float | None
    t: float | None
    limite_inferior: float | None
    limite_superior: float | None
    amplitude_pct: float | None
    grau: str | None
    rotulo: str
    motivo: str
    memoria: tuple
    premissas: tuple
    fundamento: str
    aviso: str = AVISO


def avaliar_precisao(valores_unitarios) -> ResultadoPrecisao:
    """Precisão estatística dos valores unitários homogeneizados (Tabela 5)."""
    valores = [
        positivo("valor unitário", v) for v in (valores_unitarios or [])
    ]
    n = len(valores)
    premissas = (
        "Intervalo de confiança de 80% em torno da média, com t de Student "
        "de n - 1 graus de liberdade.",
        PREMISSA_IMPOSTO,
    )
    if n < 2:
        motivo = "São necessários pelo menos 2 dados para estimar a precisão."
        return ResultadoPrecisao(
            n=n, media=valores[0] if valores else None, desvio_padrao=None,
            coeficiente_variacao_pct=None, t=None, limite_inferior=None,
            limite_superior=None, amplitude_pct=None, grau=None,
            rotulo=SEM_CLASSIFICACAO, motivo=motivo,
            memoria=(motivo,), premissas=premissas,
            fundamento=FUNDAMENTO_PRECISAO,
        )
    media = sum(valores) / n
    desvio = math.sqrt(sum((v - media) ** 2 for v in valores) / (n - 1))
    t = _t90(n - 1)
    erro = t * desvio / math.sqrt(n)
    inferior, superior = media - erro, media + erro
    amplitude = (superior - inferior) / media * 100.0
    cv = desvio / media * 100.0
    grau = grau_precisao(amplitude)
    motivo = ""
    if grau is None:
        motivo = (
            "Amplitude acima de 50%: sem classificação quanto à precisão; "
            "é necessária justificativa com base no diagnóstico do mercado "
            "(Tabela 5)."
        )
    memoria = (
        f"Dados utilizados: {n}; média dos valores unitários homogeneizados: "
        f"{formatar_moeda(media, '/m²')}; desvio-padrão amostral: "
        f"{formatar_moeda(desvio, '/m²')} (coeficiente de variação de "
        f"{formatar_numero(cv)}%, apenas diagnóstico).",
        f"Intervalo de confiança de 80% (t = {formatar_numero(t, 3)} com "
        f"{n - 1} grau(s) de liberdade): de {formatar_moeda(inferior, '/m²')} "
        f"a {formatar_moeda(superior, '/m²')}; amplitude de "
        f"{formatar_numero(amplitude)}% em torno da média.",
        f"Grau de precisão (Tabela 5: até 30% III, até 40% II, até 50% I): "
        f"{_rotulo(grau)}.",
    )
    return ResultadoPrecisao(
        n=n, media=media, desvio_padrao=desvio, coeficiente_variacao_pct=cv,
        t=t, limite_inferior=inferior, limite_superior=superior,
        amplitude_pct=amplitude, grau=grau, rotulo=_rotulo(grau),
        motivo=motivo, memoria=memoria, premissas=premissas,
        fundamento=FUNDAMENTO_PRECISAO,
    )



@dataclass(frozen=True)
class RequisitoFundamentacao:
    item: int
    nome: str
    detalhe: str
    grau: str | None


@dataclass(frozen=True)
class ResultadoPrecisaoFundamentacao:
    precisao: ResultadoPrecisao
    grau_fundamentacao: str | None
    rotulo_fundamentacao: str
    requisitos: tuple
    pontos: int
    pontos_maximos: int
    requisitos_atendidos: int
    maior_ajuste_pct: float
    valor_final_coincide: bool | None
    memoria: tuple
    premissas: tuple
    fundamento: str
    aviso: str = AVISO


def _grau_caracterizacao(caracterizacao: str):
    mapa = {
        "vistoria": ("III", "Caracterização completa quanto a todos os fatores analisados, por vistoria do imóvel avaliando."),
        "informada": ("II", "Caracterização completa quanto aos fatores utilizados no tratamento, sem vistoria declarada."),
        "paradigma": ("I", "Adoção de situação paradigma, com considerações hipotéticas a explicitar."),
    }
    return mapa[caracterizacao]


def _grau_quantidade(n: int):
    detalhe = (
        f"{n} dado(s) efetivamente utilizado(s); mínimo Grau III: "
        f"{MINIMO_DADOS['III']}, Grau II: {MINIMO_DADOS['II']}, "
        f"Grau I: {MINIMO_DADOS['I']}."
    )
    for grau in GRAUS:
        if n >= MINIMO_DADOS[grau]:
            return grau, detalhe
    return None, detalhe


def _completo(dado: DadoMercado) -> bool:
    return bool(dado.fonte and dado.data and dado.localizacao)


def _grau_identificacao(dados, vistoria: bool):
    if not dados:
        return None, "Nenhum dado considerado."
    incompletos = sum(1 for d in dados if not _completo(d))
    if incompletos:
        return None, (
            f"{incompletos} dado(s) sem fonte, data ou localização completa."
        )
    if vistoria and all(d.foto for d in dados):
        return "III", (
            "Fonte, data, localização e foto de todos os dados, com "
            "características observadas em vistoria."
        )
    return "II", "Fonte, data e localização de todos os dados."


def _grau_ajuste(fatores_conjunto):
    if not fatores_conjunto:
        return None, "Nenhum dado considerado."
    menor, maior = min(fatores_conjunto), max(fatores_conjunto)
    pequena = len(fatores_conjunto) < 5
    detalhe = (
        f"Fatores conjuntos entre {formatar_numero(menor, 4)} e "
        f"{formatar_numero(maior, 4)}."
    )
    if all(math.isclose(f, 1.0, abs_tol=1e-4) for f in fatores_conjunto):
        return None, detalhe + (
            " Nenhuma homogeneização aplicada (todos os fatores iguais a "
            "1,0000); sem tratamento por fatores, não há enquadramento neste "
            "item."
        )
    if pequena:
        detalhe += " Com menos de 5 dados, o intervalo admissível é 0,80 a 1,25."
    for grau in GRAUS:
        a, b = INTERVALO_AMOSTRA_PEQUENA if pequena else INTERVALO_AJUSTE[grau]
        if a <= menor and maior <= b:
            return grau, detalhe
    return None, detalhe + " Fora do intervalo admissível (0,40 a 2,50)."


def _enquadrar(graus_por_item: dict):
    pontos = sum(PONTOS[g] for g in graus_por_item.values() if g)
    for grau in GRAUS:
        regra = ENQUADRAMENTO[grau]
        if pontos < regra["pontos"]:
            continue
        ok = True
        for item, atual in graus_por_item.items():
            minimo = regra["grau_obrig"] if item in regra["obrig"] else regra["grau_demais"]
            if atual is None or ORDEM[atual] < ORDEM[minimo]:
                ok = False
                break
        if ok:
            return grau
    return None


def validar_caracterizacao(caracterizacao) -> str:
    if caracterizacao not in CARACTERIZACOES:
        raise ValueError(
            "'caracterizacao' deve ser 'vistoria', 'informada' ou "
            f"'paradigma'; recebido: {caracterizacao!r}."
        )
    return caracterizacao


def avaliar_precisao_fundamentacao(
    amostra,
    *,
    caracterizacao,
    valor_final_unitario=None,
    ajuste_media_pct=None,
    exigir_vistoria_grau_iii=True,
) -> ResultadoPrecisaoFundamentacao:
    """Precisão e fundamentação de uma amostra de DadoMercado (Tabelas 3 a 5).

    caracterizacao é obrigatória e explícita: "vistoria", "informada" ou
    "paradigma". valor_final_unitario, quando informado, é conferido contra
    a média (tolerância de 1%, do limite de arredondamento): divergência, ou
    ajuste sobre a média diferente de zero, rebaixa o Grau III para II.
    Com exigir_vistoria_grau_iii (padrão declarado nas premissas), o Grau III
    também exige caracterização por vistoria.
    """
    caracterizacao = validar_caracterizacao(caracterizacao)
    dados = list(amostra or [])
    if not dados:
        raise ValueError("A amostra está vazia: informe pelo menos um dado de mercado.")
    homogeneizados = [homogeneizar_dado(d) for d in dados]
    valores = [h.valor_unitario_homogeneizado for h in homogeneizados]
    fatores = [h.fator_conjunto for h in homogeneizados]
    vistoria = caracterizacao == "vistoria"

    itens = []
    grau, detalhe = _grau_caracterizacao(caracterizacao)
    itens.append(RequisitoFundamentacao(1, "Caracterização do imóvel avaliando", detalhe, grau))
    grau, detalhe = _grau_quantidade(len(dados))
    itens.append(RequisitoFundamentacao(2, "Quantidade mínima de dados efetivamente utilizados", detalhe, grau))
    grau, detalhe = _grau_identificacao(dados, vistoria)
    itens.append(RequisitoFundamentacao(3, "Identificação dos dados de mercado", detalhe, grau))
    grau, detalhe = _grau_ajuste(fatores)
    itens.append(RequisitoFundamentacao(4, "Intervalo admissível de ajuste do conjunto de fatores", detalhe, grau))
    requisitos = tuple(itens)
    pontos = sum(PONTOS[r.grau] for r in requisitos if r.grau)

    precisao = avaliar_precisao(valores)
    grau_fund = _enquadrar({r.item: r.grau for r in requisitos})

    coincide = None
    if valor_final_unitario is not None:
        valor_final = positivo("valor_final_unitario", valor_final_unitario)
        if precisao.media:
            coincide = math.isclose(valor_final, precisao.media, rel_tol=0.01)
    ajuste = None
    if ajuste_media_pct is not None:
        ajuste = numero("ajuste_media_pct", ajuste_media_pct)
        if ajuste <= -100:
            raise ValueError(
                "'ajuste_media_pct' deve ser maior que -100 (%); "
                f"recebido: {ajuste:g}."
            )

    rebaixado = ""
    if grau_fund == "III" and (
        coincide is False
        or (ajuste is not None and not math.isclose(ajuste, 0.0, abs_tol=1e-4))
        or (exigir_vistoria_grau_iii and not vistoria)
    ):
        grau_fund = "II"
        motivos = []
        if coincide is False:
            motivos.append("valor final divergente da estimativa pontual (média)")
        if ajuste is not None and not math.isclose(ajuste, 0.0, abs_tol=1e-4):
            motivos.append("ajuste aplicado sobre a média")
        if exigir_vistoria_grau_iii and not vistoria:
            motivos.append("caracterização sem vistoria")
        rebaixado = (
            "Enquadramento inicial em Grau III rebaixado para Grau II: "
            + "; ".join(motivos)
            + "."
        )

    if grau_fund is None and precisao.grau is not None:
        precisao = ResultadoPrecisao(
            n=precisao.n, media=precisao.media,
            desvio_padrao=precisao.desvio_padrao,
            coeficiente_variacao_pct=precisao.coeficiente_variacao_pct,
            t=precisao.t, limite_inferior=precisao.limite_inferior,
            limite_superior=precisao.limite_superior,
            amplitude_pct=precisao.amplitude_pct, grau=None,
            rotulo=SEM_CLASSIFICACAO,
            motivo=(
                "Sem enquadramento em grau de fundamentação; a precisão fica "
                "sem classificação, ainda que a amplitude calculada seja "
                f"{formatar_numero(precisao.amplitude_pct)}%."
            ),
            memoria=precisao.memoria, premissas=precisao.premissas,
            fundamento=precisao.fundamento,
        )

    maior_ajuste = max((abs(f - 1.0) * 100 for f in fatores), default=0.0)
    memoria = list(precisao.memoria)
    for r in requisitos:
        memoria.append(
            f"Fundamentação, item {r.item} ({r.nome}): {_rotulo(r.grau)}. {r.detalhe}"
        )
    memoria.append(
        f"Pontos de fundamentação: {pontos} de {3 * len(requisitos)}; "
        f"grau de fundamentação (Tabela 4): {_rotulo(grau_fund)}."
    )
    if rebaixado:
        memoria.append(rebaixado)
    if precisao.motivo:
        memoria.append(precisao.motivo)
    memoria.append(
        f"Diagnóstico (não é critério de grau): coeficiente de variação de "
        f"{formatar_numero(precisao.coeficiente_variacao_pct or 0.0)}% e maior "
        f"ajuste individual de {formatar_numero(maior_ajuste)}%."
    )
    premissas = (
        f"Caracterização do avaliando declarada por quem chama: {caracterizacao}.",
        (
            "Grau III de fundamentação exige vistoria (exigir_vistoria_grau_iii "
            "ligado)."
            if exigir_vistoria_grau_iii
            else "Grau III de fundamentação sem exigência de vistoria "
            "(exigir_vistoria_grau_iii desligado por quem chama)."
        ),
        "Fonte, data, localização e foto são declarações de quem chama; a "
        "biblioteca não confere o dado de mercado.",
        PREMISSA_IMPOSTO,
    )
    return ResultadoPrecisaoFundamentacao(
        precisao=precisao,
        grau_fundamentacao=grau_fund,
        rotulo_fundamentacao=_rotulo(grau_fund),
        requisitos=requisitos,
        pontos=pontos,
        pontos_maximos=3 * len(requisitos),
        requisitos_atendidos=sum(1 for r in requisitos if r.grau is not None),
        maior_ajuste_pct=maior_ajuste,
        valor_final_coincide=coincide,
        memoria=tuple(memoria),
        premissas=premissas,
        fundamento=FUNDAMENTO_PRECISAO,
    )
