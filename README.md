# 📊 Análise de Cotações: Moeda x Criptomoeda

Projeto de análise de dados sobre o comportamento de preços de moedas tradicionais (Dólar, Euro, Libra) e criptomoedas (Bitcoin, Ethereum), respondendo três perguntas concretas:

1. **Cripto realmente oscila mais que moeda tradicional?** (volatilidade)
2. **Qual ativo teve o melhor/pior desempenho no período?** (retorno)
3. **Os ativos se movem juntos ou de forma independente?** (correlação)

> Este é um projeto de análise, sem serviço hospedado — os dados, o código de análise e o relatório de Power BI rodam localmente.

## Dataset

`data/dim_ativos.csv` e `data/fact_cotacoes.csv`: 30 dias de cotações simuladas (passeio aleatório com volatilidade calibrada por tipo de ativo), a cada 15 minutos, para USD, EUR, GBP, BTC e ETH — todos contra o Real (BRL).

> **Nota sobre os dados**: são dados sintéticos, gerados para praticar a análise sem depender de uma fonte externa. A metodologia (estatística descritiva, DAX, modelagem) é exatamente a mesma que seria aplicada a dados reais — inclusive há um script (`app/export_powerbi.py`, no projeto [`monitor-cotacoes`](../monitor-cotacoes)) pra exportar dados reais coletados de uma API pública no mesmo formato, caso queira substituir depois.

## Como reproduzir a análise

```bash
pip install -r requirements.txt
python analise.py
```

Isso imprime o resumo estatístico no terminal e gera os gráficos em `graficos/`.

## Achados

### 1. Volatilidade — cripto oscila mais, e bastante

Medida pelo **coeficiente de variação** (desvio padrão ÷ preço médio), que normaliza a comparação entre ativos de escalas muito diferentes:

| Ativo | Tipo | Preço médio | Coeficiente de variação |
|---|---|---:|---:|
| Ethereum | cripto | R$ 19.160 | **11,92%** |
| Bitcoin | cripto | R$ 316.135 | **4,86%** |
| Libra Esterlina | moeda | R$ 6,80 | 2,38% |
| Dólar Americano | moeda | R$ 5,32 | 2,19% |
| Euro | moeda | R$ 5,88 | 1,73% |

O Ethereum foi, de longe, o ativo mais volátil do período — quase **7x mais volátil** que o Euro, o mais estável. As duas criptomoedas ficaram acima de todas as moedas tradicionais, confirmando a hipótese inicial com dado calculado, não só intuição.

![Volatilidade por ativo](graficos/02_volatilidade.png)

### 2. Desempenho no período — nem toda cripto se comporta igual

| Ativo | Variação no período |
|---|---:|
| Ethereum | **+37,06%** |
| Bitcoin | +1,08% |
| Dólar Americano | -1,76% |
| Euro | -2,97% |
| Libra Esterlina | -4,07% |

Apesar de as duas criptomoedas serem as mais voláteis, tiveram desempenhos bem diferentes no período — o Ethereum subiu forte, o Bitcoin ficou praticamente estável. Isso ilustra um ponto importante: **volatilidade não é a mesma coisa que direção** — um ativo pode oscilar muito e terminar no zero a zero.

![Preços normalizados](graficos/01_precos_normalizados.png)

### 3. Correlação — os ativos se moveram de forma independente

```
                 Bitcoin  Dólar  Ethereum  Euro  Libra
Bitcoin             1.00  -0.02      0.01 -0.01  -0.01
Dólar Americano    -0.02   1.00      0.01  0.00  -0.01
Ethereum            0.01   0.01      1.00 -0.01  -0.03
Euro                -0.01   0.00     -0.01  1.00   0.01
Libra Esterlina     -0.01  -0.01     -0.03  0.01   1.00
```

Praticamente zero correlação entre todos os pares. **Isso é esperado com os dados sintéticos** (cada ativo foi simulado como um passeio aleatório independente) — com dados reais, a expectativa seria diferente: moedas tendem a ter alguma correlação entre si (todas competem/reagem à força do Dólar globalmente), e Bitcoin/Ethereum costumam ser bem correlacionados entre si (movem-se juntos na maior parte do tempo). Vale como um ponto de atenção ao reproduzir esta análise com dados reais: espera-se ver essa estrutura de correlação aparecer, e a ausência dela seria um sinal de que algo está errado na coleta.

![Correlação entre retornos](graficos/03_correlacao.png)

## Estrutura do projeto

```
analise-cotacoes-powerbi/
├── data/
│   ├── dim_ativos.csv
│   └── fact_cotacoes.csv
├── graficos/                  # gerados por analise.py
├── analise.py                 # análise exploratória em pandas
├── requirements.txt
├── GUIA_POWERBI.md             # passo a passo do relatório no Power BI
└── README.md
```

## O relatório de Power BI

O arquivo [`GUIA_POWERBI.md`](GUIA_POWERBI.md) tem o passo a passo completo: modelagem em esquema estrela, tabela calendário, e todas as medidas DAX que replicam esta mesma análise (preço atual, variação %, coeficiente de variação, média móvel) — prontas pra colar.

## Habilidades demonstradas

- Modelagem dimensional (esquema estrela: fato + dimensões)
- Estatística descritiva aplicada (desvio padrão, coeficiente de variação, correlação de Pearson)
- Análise exploratória com pandas + matplotlib
- DAX (medidas de agregação, variáveis, inteligência de tempo)
- Comunicação de achados com storytelling visual, não só gráficos soltos

## Licença

MIT.
