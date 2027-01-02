"""Valor inicial do redutor de ajuste sem valor de referência.

Método nomeado e opcional do Ato Conjunto RFB/CGIBS nº 11/2026
(09/12/2026, DOU 11/12/2026), lido com o deslocamento de datas do
Ato Conjunto nº 30/2026: data-base em 28/02/2027, primeira alienação
a partir de 01/03/2027 na NF-e ABI modelo 77 e janela de transações
equivalentes de 01/09/2026 a 28/02/2027. Exceção do art. 3º do Ato
nº 30: valor venal do IPTU da estimativa simplificada segue em
01/01/2027 (ou 01/01/2026 atualizado pelo IPCA até 31/12/2026).

Não substitui os métodos comparativo/evolutivo, não gera laudo e não
presume vistoria: método, valor e condições são declarados por quem
chama. A opção só cabe se o valor de referência estiver indisponível
no CIB/Sinter e a alienação ocorrer antes da divulgação dele; é
irretratável da primeira alienação e revisável pela administração
tributária, inclusive se superar em mais de 20% o valor de
referência depois divulgado.
"""

from __future__ import annotations

from dataclasses import dataclass
from datetime import date
from statistics import median

from .datas_ato30 import (
    DATA_BASE_REDUTOR_AJUSTE,
    NOTA_DATAS_ATO_30,
    PRIMEIRA_ALIENACAO_REDUTOR,
    TRANSACOES_EQUIVALENTES_FIM,
    TRANSACOES_EQUIVALENTES_INICIO,
)

METODOS_ATO_11 = (
    "laudo_nbr_14653",
    "simplificada_iptu",
    "simplificada_itbi_itcmd",
    "simplificada_referencia_itbi",
    "simplificada_itr",
    "transacoes_equivalentes",
)


@dataclass(frozen=True)
class ResultadoRedutorAjusteAto11:
    metodo: str
    valor_inicial_redutor: float
    data_base: date
    premissas: tuple[str, ...]
    memoria: tuple[str, ...]


def estimar_redutor_ajuste_ato11(
    *,
    metodo: str,
    valor_referencia_disponivel: bool,
    alienacao_antes_divulgacao_sinter: bool,
    valor_mercado_estimado: float | None = None,
    transacoes_equivalentes: tuple[tuple[date, float], ...] = (),
    caracterizacao: str = "informada",
) -> ResultadoRedutorAjusteAto11:
    if metodo not in METODOS_ATO_11:
        raise ValueError(f"metodo deve ser um de {METODOS_ATO_11}")
    if valor_referencia_disponivel:
        raise ValueError(
            "Ato nº 11 só cabe sem valor de referência disponível no CIB/Sinter"
        )
    if not alienacao_antes_divulgacao_sinter:
        raise ValueError(
            "opção do Ato nº 11 exige alienação antes da divulgação do "
            "valor de referência no Sinter"
        )
    if caracterizacao not in ("vistoria", "informada", "paradigma"):
        raise ValueError("caracterizacao deve ser vistoria, informada ou paradigma")

    memoria: list[str] = []
    if metodo == "transacoes_equivalentes":
        if not transacoes_equivalentes:
            raise ValueError("informe as transações equivalentes com data e valor")
        for data_transacao, valor in transacoes_equivalentes:
            if not (TRANSACOES_EQUIVALENTES_INICIO <= data_transacao <= TRANSACOES_EQUIVALENTES_FIM):
                raise ValueError(
                    "transação equivalente fora da janela de 01/09/2026 a "
                    "28/02/2027 (Ato nº 30/2026, art. 4º)"
                )
            if valor <= 0:
                raise ValueError("valor de transação equivalente deve ser positivo")
        # Estimativa declarada: mediana das transações informadas.
        valor = float(median(v for _, v in transacoes_equivalentes))
        memoria.append(
            f"Mediana de {len(transacoes_equivalentes)} transações "
            f"equivalentes informadas: R$ {valor:,.2f}."
        )
    else:
        if valor_mercado_estimado is None or valor_mercado_estimado <= 0:
            raise ValueError("informe valor_mercado_estimado positivo pelo método escolhido")
        valor = float(valor_mercado_estimado)
        memoria.append(f"Valor de mercado estimado informado: R$ {valor:,.2f}.")

    premissas = (
        f"Método opcional nomeado: {metodo} (Ato Conjunto RFB/CGIBS nº 11/2026).",
        NOTA_DATAS_ATO_30,
        f"Caracterização declarada: {caracterizacao}; vistoria não é presumida.",
        "Opção exercida na primeira alienação a partir de "
        f"{PRIMEIRA_ALIENACAO_REDUTOR.isoformat()}, em campos da NF-e ABI "
        "modelo 77; irretratável da primeira alienação, com revisão fiscal "
        "possível. Nenhum laudo é gerado por esta função.",
    )
    return ResultadoRedutorAjusteAto11(
        metodo=metodo,
        valor_inicial_redutor=round(valor, 2),
        data_base=DATA_BASE_REDUTOR_AJUSTE,
        premissas=premissas,
        memoria=tuple(memoria),
    )
