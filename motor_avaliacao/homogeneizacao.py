"""Homogeneização de um dado de mercado por fatores nomeados e explícitos.

Valor unitário homogeneizado = (valor / área) x produto dos fatores.
Sem fator informado, nenhum ajuste é presumido: a ausência fica declarada
na memória e nas premissas do resultado.
"""

from __future__ import annotations

from dataclasses import dataclass, field

from .comum import (
    AVISO,
    PREMISSA_IMPOSTO,
    formatar_moeda,
    formatar_numero,
    positivo,
    texto_opcional,
)

FUNDAMENTO_HOMOGENEIZACAO = (
    "ABNT NBR 14653-1, item 7.2.1 (método comparativo direto de dados de "
    "mercado), com tratamento por fatores de homogeneização."
)


def validar_fatores(fatores, nome: str = "fatores") -> tuple:
    """Valida um mapeamento nome -> fator e devolve tupla de pares (nome, valor)."""
    if fatores is None:
        return ()
    if not hasattr(fatores, "items"):
        raise ValueError(
            f"'{nome}' deve ser um mapeamento de nome para fator, por exemplo "
            "{'oferta': 0.90}; recebido: " + repr(fatores) + "."
        )
    pares = []
    for chave, valor in fatores.items():
        if not isinstance(chave, str) or not chave.strip():
            raise ValueError(f"Nome de fator inválido em '{nome}': {chave!r}.")
        pares.append((chave.strip(), positivo(f"fator '{chave.strip()}'", valor)))
    return tuple(pares)


@dataclass(frozen=True)
class DadoMercado:
    """Um dado de mercado informado por quem chama.

    fonte, data e localizacao são textos livres de identificação do dado;
    foto indica, como booleano, se há registro fotográfico do dado. A
    biblioteca não busca, não guarda e não confere nenhum desses campos:
    eles servem ao grau de fundamentação e à memória de cálculo.
    """

    valor: float
    area: float
    fatores: dict = field(default_factory=dict)
    identificacao: str = ""
    fonte: str = ""
    data: str = ""
    localizacao: str = ""
    foto: bool = False

    def __post_init__(self):
        object.__setattr__(self, "valor", positivo("valor do dado de mercado", self.valor))
        object.__setattr__(self, "area", positivo("área do dado de mercado", self.area))
        object.__setattr__(self, "fatores", dict(validar_fatores(self.fatores)))
        for campo in ("identificacao", "fonte", "data", "localizacao"):
            object.__setattr__(self, campo, texto_opcional(campo, getattr(self, campo)))
        if not isinstance(self.foto, bool):
            raise ValueError(f"'foto' deve ser True ou False; recebido: {self.foto!r}.")


@dataclass(frozen=True)
class ResultadoHomogeneizacao:
    valor: float
    area: float
    valor_unitario_original: float
    fatores: tuple
    fator_conjunto: float
    valor_unitario_homogeneizado: float
    memoria: tuple
    premissas: tuple
    fundamento: str
    aviso: str = AVISO


def homogeneizar(valor, area, fatores=None) -> ResultadoHomogeneizacao:
    """Homogeneiza um valor unitário pelos fatores nomeados informados.

    fatores é um mapeamento nome -> fator, por exemplo
    {"oferta": 0.90, "localizacao": 1.10}. Sem fatores, o valor unitário é
    mantido sem ajuste e a ausência é declarada, nunca presumida.
    """
    valor = positivo("valor", valor)
    area = positivo("área", area)
    pares = validar_fatores(fatores)
    unitario = valor / area
    conjunto = 1.0
    for _, fator in pares:
        conjunto *= fator
    homogeneizado = unitario * conjunto

    memoria = [
        f"Valor unitário original: {formatar_moeda(valor)} / "
        f"{formatar_numero(area)} m² = {formatar_moeda(unitario, '/m²')}."
    ]
    premissas = []
    if pares:
        descricao = " x ".join(
            f"{nome} {formatar_numero(fator, 4)}" for nome, fator in pares
        )
        memoria.append(
            f"Fatores informados: {descricao} = fator conjunto "
            f"{formatar_numero(conjunto, 4)}."
        )
        memoria.append(
            f"Valor unitário homogeneizado: {formatar_moeda(unitario, '/m²')} x "
            f"{formatar_numero(conjunto, 4)} = "
            f"{formatar_moeda(homogeneizado, '/m²')}."
        )
        premissas.append(
            "Fatores de homogeneização informados por quem chama; a biblioteca "
            "não presume nem confere a origem de cada fator."
        )
    else:
        memoria.append(
            "Nenhum fator informado: nenhum ajuste presumido; valor unitário "
            "mantido sem homogeneização (fator conjunto 1,0000)."
        )
        premissas.append(
            "Ausência de fatores declarada: o dado entra sem homogeneização."
        )
    premissas.append(PREMISSA_IMPOSTO)
    return ResultadoHomogeneizacao(
        valor=valor,
        area=area,
        valor_unitario_original=unitario,
        fatores=pares,
        fator_conjunto=conjunto,
        valor_unitario_homogeneizado=homogeneizado,
        memoria=tuple(memoria),
        premissas=tuple(premissas),
        fundamento=FUNDAMENTO_HOMOGENEIZACAO,
    )


def homogeneizar_dado(dado: DadoMercado) -> ResultadoHomogeneizacao:
    if not isinstance(dado, DadoMercado):
        raise ValueError(
            "Cada item da amostra deve ser um DadoMercado; recebido: "
            + repr(dado)
            + "."
        )
    return homogeneizar(dado.valor, dado.area, dado.fatores)
