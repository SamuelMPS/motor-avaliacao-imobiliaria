"""Motor de avaliação imobiliária: biblioteca pura, só biblioteca padrão.

Método comparativo direto e método evolutivo, com homogeneização por
fatores explícitos, memória de cálculo passo a passo, premissas declaradas
e grau de precisão e de fundamentação. Nenhum parâmetro de mercado mora
na biblioteca: valor-base, custo, fatores e coeficientes são informados
por quem chama. Sem rede, sem conta, sem banco de dados.

Apoio à avaliação: não é laudo oficial, não é valor venal e não substitui
avaliador habilitado nem o procedimento municipal.
"""

from .comum import AVISO, ResultadoArredondamento, arredondar_valor
from .comparativo import ResultadoComparativo, avaliar_comparativo
from .evolutivo import (
    ResultadoEvolutivo,
    avaliar_evolutivo,
    depreciacao_ross_heidecke,
)
from .homogeneizacao import (
    DadoMercado,
    ResultadoHomogeneizacao,
    homogeneizar,
)
from .precisao import (
    RequisitoFundamentacao,
    ResultadoPrecisao,
    ResultadoPrecisaoFundamentacao,
    avaliar_precisao,
    avaliar_precisao_fundamentacao,
    grau_precisao,
)

__version__ = "0.1.0"

__all__ = [
    "AVISO",
    "DadoMercado",
    "RequisitoFundamentacao",
    "ResultadoArredondamento",
    "ResultadoComparativo",
    "ResultadoEvolutivo",
    "ResultadoHomogeneizacao",
    "ResultadoPrecisao",
    "ResultadoPrecisaoFundamentacao",
    "arredondar_valor",
    "avaliar_comparativo",
    "avaliar_evolutivo",
    "avaliar_precisao",
    "avaliar_precisao_fundamentacao",
    "depreciacao_ross_heidecke",
    "grau_precisao",
    "homogeneizar",
]
