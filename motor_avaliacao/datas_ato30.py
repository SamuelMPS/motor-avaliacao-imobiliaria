"""Datas deslocadas pelo Ato Conjunto RFB/CGIBS nº 30/2026.

Só data e referência, sem valor de redutor nem método de avaliação:
referências a 31/12/2026 e 01/01/2027 nos Atos Conjuntos nº 11, 21,
22 e 23/2026 leem-se, respectivamente, 28/02/2027 e 01/03/2027
(art. 2º), enquanto perdurarem os efeitos do acordo homologado pelo
STF nas ADIs nº 8.053/DF e nº 8.071/DF (art. 8º).

Exceção (art. 3º): o deslocamento não alcança o art. 8º, inciso I,
alínea "a", e § 1º, do Ato Conjunto nº 11/2026 — valor venal do IPTU
em 01/01/2027 e, se indisponível, em 01/01/2026 atualizado pelo IPCA
até 31/12/2026 ficam como estão.
"""

from __future__ import annotations

from datetime import date

FONTE_ATO_30 = (
    "Ato Conjunto RFB/CGIBS nº 30, de 30/12/2026 (DOU edição extra), "
    "efeitos do acordo homologado pelo STF nas ADIs nº 8.053/DF e "
    "nº 8.071/DF"
)

# Regra geral (art. 2º) para os Atos Conjuntos nº 11, 21, 22 e 23/2026.
DATA_BASE_REDUTOR_AJUSTE = date(2027, 2, 28)  # era 31/12/2026
PRIMEIRA_ALIENACAO_REDUTOR = date(2027, 3, 1)  # era 01/01/2027
# Janela de transações equivalentes do Ato nº 11 (art. 4º do Ato nº 30).
TRANSACOES_EQUIVALENTES_INICIO = date(2026, 9, 1)
TRANSACOES_EQUIVALENTES_FIM = date(2027, 2, 28)
# CNPJ de pessoa física contribuinte/responsável (art. 6º).
CNPJ_PESSOA_FISICA_INICIO = date(2027, 3, 1)
# Exceção do art. 3º: datas do IPTU simplificado não se deslocam.
IPTU_VENAL_DATA = date(2027, 1, 1)
IPTU_VENAL_FALLBACK_DATA = date(2026, 1, 1)
IPTU_VENAL_FALLBACK_IPCA_ATE = date(2026, 12, 31)

NOTA_DATAS_ATO_30 = (
    "Datas do redutor de ajuste lidas com o Ato Conjunto RFB/CGIBS "
    "nº 30/2026: data-base em 28/02/2027, primeira alienação a partir "
    "de 01/03/2027 e janela de transações equivalentes de 01/09/2026 "
    "a 28/02/2027; o valor venal do IPTU da estimativa simplificada "
    "segue em 01/01/2027 (exceção do art. 3º). Só data e referência: "
    "valor do redutor e método de avaliação não mudam por este ato."
)
