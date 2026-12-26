# motor-avaliacao-imobiliaria

Biblioteca Python pura para os dois cálculos centrais da avaliação de um
imóvel pelo tratamento por fatores: o método comparativo direto de dados de
mercado e o método evolutivo (terreno mais edificação depreciada), com
homogeneização, memória de cálculo passo a passo e grau de precisão e de
fundamentação.

O problema que ela resolve é estreito: quem avalia imóvel refaz essas contas
em planilha solta, com fator escondido em célula e parâmetro sem origem
declarada. Aqui cada fator, custo e coeficiente entra nomeado por quem chama,
a conta volta escrita linha a linha, e o que não foi informado aparece como
ausência declarada, nunca como padrão silencioso.

## O que faz e o que não faz

Faz:

- Homogeneização de um dado de mercado por fatores nomeados e explícitos.
- Método comparativo direto: média dos valores unitários homogeneizados
  vezes a área do avaliando, com fração ideal, ajuste sobre a média só se
  informado e saneamento opcional declarado.
- Método evolutivo: terreno por valor-base por m² informado e fatores,
  parcela não aproveitável com valor próprio obrigatório, fator redutor
  explícito, edificação por custo por m² informado com depreciação
  Ross-Heidecke, e fator de comercialização obrigatório e explícito.
- Arredondamento do valor final dentro do limite de 1%.
- Grau de precisão e de fundamentação no tratamento por fatores.
- Validação de entrada com erro claro: área, valor e fator precisam ser
  maiores que zero; percentual entre 0 e 100; fração ideal entre 0
  (exclusive) e 100; idade não negativa; vida útil maior que zero;
  coeficiente de Heidecke entre 0 e 100; amostra não pode ser vazia.

Não faz, e os limites importam:

- **Não é laudo oficial, não é valor venal e não substitui avaliador
  habilitado nem o procedimento municipal.** É apoio à avaliação. Cada
  resultado carrega esse aviso.
- Não traz nenhum parâmetro de mercado: sem valor-base de região, sem tabela
  de custo de construção, sem vida útil padrão, sem coeficiente pronto.
  Quem chama informa tudo e responde pela origem de cada número.
- Não busca dado de mercado, não acessa rede, não tem conta, banco de dados
  nem variável de ambiente. Só biblioteca padrão do Python 3.10 ou mais novo.
- Não calcula imposto sobre a transmissão e não presume alíquota alguma.
  Imposto está fora do escopo, declarado em cada resultado.
- Não reproduz o texto da norma técnica; cita a parte e o item usados.

## Método e fundamento

- Método comparativo direto de dados de mercado: ABNT NBR 14653-1, item
  7.2.1. Valor unitário homogeneizado de cada dado, média da amostra
  considerada, ajuste sobre a média apenas quando informado, aplicação sobre
  a área do avaliando e a fração ideal.
- Método evolutivo: ABNT NBR 14653-1, item 7.2.3, com a edificação pela
  quantificação de custo do item 7.3.2 e depreciação por Ross-Heidecke a
  partir de idade, vida útil e coeficiente informados.
- Precisão e fundamentação: ABNT NBR 14653-2, Tabelas 3 a 5. Precisão pela
  amplitude do intervalo de confiança de 80% em torno da média;
  fundamentação pelos itens de caracterização, quantidade de dados,
  identificação dos dados (fonte, data, localização e foto como booleano) e
  intervalo admissível de ajuste do conjunto de fatores.
- Arredondamento dentro do limite de 1% sobre o valor central estimado:
  ABNT NBR 14653-2, item 10.1.2.

Cada resultado devolve os valores calculados, a memória de cálculo com os
números de cada passo, as premissas declaradas, o fundamento citado e o aviso
de limite.

## Como rodar

Requer Python 3.10 ou mais novo. Sem dependência externa: da raiz do
repositório, o pacote `motor_avaliacao` já é importável.

Testes, em um comando, da raiz do repositório:

```sh
python3 -m unittest discover -s tests -v
```

Exemplo executável com dados sintéticos declarados fictícios:

```sh
python3 exemplos/exemplo.py
```

## Exemplo mínimo

Dados inventados para o exemplo; a conta é a mesma conferida nos testes
(unitários de 3.000, 3.000 e 2.800 por m²; média de 8.800/3 por m²;
8.800/3 x 120 m² = 352.000):

```python
from motor_avaliacao import DadoMercado, avaliar_comparativo

amostra = [
    DadoMercado(valor=300_000, area=100),
    DadoMercado(valor=330_000, area=110),
    DadoMercado(valor=280_000, area=100),
]
resultado = avaliar_comparativo(amostra, area_avaliando=120)
print(resultado.valor_adotado)  # 352000.0
for linha in resultado.memoria:
    print(linha)
print(resultado.aviso)
```

## API em resumo

- `homogeneizar(valor, area, fatores=None)` — valor unitário homogeneizado
  pelos fatores nomeados; sem fator, ausência declarada.
- `DadoMercado(valor, area, fatores, identificacao, fonte, data,
  localizacao, foto)` — um dado de mercado informado por quem chama.
- `avaliar_comparativo(amostra, area_avaliando, fracao_ideal_pct=100,
  ajuste_media_pct=None, saneamento=False, caracterizacao=None,
  arredondar=False)` — método comparativo direto. Com `caracterizacao`
  (`"vistoria"`, `"informada"` ou `"paradigma"`), o resultado traz também o
  grau de fundamentação.
- `avaliar_evolutivo(...)` — método evolutivo. `fator_redutor` e
  `fator_comercializacao` são obrigatórios e explícitos (1,00 quando não há
  redução nem ajuste); área não aproveitável acima de 0% exige valor próprio;
  havendo edificação, custo por m², idade, vida útil e coeficiente de
  Heidecke são todos obrigatórios.
- `depreciacao_ross_heidecke(idade_anos, vida_util_anos,
  coeficiente_heidecke_pct)` — percentual de depreciação, de 0 a 100.
- `avaliar_precisao(valores_unitarios)` e
  `avaliar_precisao_fundamentacao(amostra, caracterizacao=...)` — graus de
  precisão e de fundamentação.
- `arredondar_valor(valor)` — arredondamento por faixa de grandeza, aplicado
  só dentro do limite de 1%.

## Manutenção

Projeto mantido por hobby, sem suporte, sem prazo de resposta e sem
compromisso de evolução. Correções de conta com caso conferido à mão são
bem-vindas; pedido de parâmetro pronto de mercado, não, porque a biblioteca
não carrega parâmetro de nenhum lugar.

## Licença

MIT. Veja [LICENSE](LICENSE) e [NOTICE](NOTICE).


## Governança — Congelado como referência (2026-12-26)

Este repositório está **congelado como referência**. A fonte única ativa para avaliação imobiliária e ITBI é **`veritax-web`**.
