# 📊 Guia: Relatório de Power BI

Passo a passo pra construir o relatório no Power BI Desktop a partir dos CSVs em `data/`. Tudo roda local — sem servidor, sem hospedagem, sem conexão externa.

---

## Parte 1 — Importar os dados

1. Abra o Power BI Desktop → **Obter Dados → Texto/CSV**
2. Importe `data/dim_ativos.csv` e `data/fact_cotacoes.csv`
3. Na Power Query, confira os tipos de coluna:
   - `fact_cotacoes[coletado_em]` deve estar como **Data/Hora**
   - `bid`, `ask`, `high`, `low`, `variacao`, `variacao_pct` como **Decimal**
    - crie também uma coluna `Data` com apenas a data, a partir de `coletado_em`
4. **Fechar e Aplicar**

> ⚠️ **Atenção ao separador decimal**: o CSV usa ponto como decimal (`5.27`), padrão
> americano. Se o seu Power BI estiver em português, ele pode interpretar isso como
> separador de milhar e ler `5.27` como `527`. Ao definir os tipos das colunas
> numéricas (`bid`, `ask`, `high`, `low`), use a opção **"Usando Localidade..."**
> (botão direito no cabeçalho da coluna → Alterar Tipo → Usando Localidade) e
> escolha **Inglês (Estados Unidos)** como localidade de origem. Sem isso, os
> preços vêm todos errados de um jeito sutil — às vezes o dólar aparece acima de
> R$500, às vezes um ativo mostra picos ou quedas bruscas que não existem de verdade.


## Parte 2 — Modelagem

### 2.1. Estrutura das tabelas

**dim_ativos** (dimensão)
| Coluna | Descrição |
|---|---|
| ativo_id | Chave primária |
| par | Ex: "USD-BRL" |
| codigo | Ex: "USD" |
| nome | Ex: "Dólar Americano" |
| tipo | "moeda" ou "cripto" |

**fact_cotacoes** (fato)
| Coluna | Descrição |
|---|---|
| id | Chave primária |
| ativo_id | Chave estrangeira → dim_ativos |
| bid / ask | Preço de compra/venda |
| high / low | Máxima/mínima do dia |
| variacao / variacao_pct | Variação absoluta/percentual |
| coletado_em | Timestamp da coleta |

### 2.2. Criar a tabela calendário

`fact_cotacoes[coletado_em]` é uma data completa com hora — para ter inteligência de tempo funcionando direito (comparar semana a semana, mês a mês), crie uma tabela calendário separada usando a coluna `Data` sem hora.

**Modelagem → Nova Tabela**, cole:
```dax
Calendário =
ADDCOLUMNS(
    CALENDAR(MIN(fact_cotacoes[Data]), MAX(fact_cotacoes[Data])),
    "Ano", YEAR([Date]),
    "Mês", FORMAT([Date], "MMMM"),
    "MêsNum", MONTH([Date]),
    "Dia", DAY([Date]),
    "DiaSemana", FORMAT([Date], "dddd")
)
```
Depois: clique com botão direito em `Calendário[Date]` → **Marcar como Tabela de Datas**.

### 2.3. Relacionamentos

Na visão de Modelo:
- `dim_ativos[ativo_id]` **1 → \*** `fact_cotacoes[ativo_id]`
- `Calendário[Date]` **1 → \*** `fact_cotacoes[Data]`

Isso forma um **esquema estrela** clássico: uma tabela fato cercada de dimensões — o padrão de modelagem mais importante pra você conseguir explicar numa entrevista.

---

## Parte 3 — Medidas DAX

Crie uma tabela só pra organizar as medidas (boa prática): **Modelagem → Nova Tabela** → `Medidas = {BLANK()}`, e crie todas as medidas abaixo dentro dela.

### Preço mais recente por ativo
```dax
Preço Atual =
VAR UltimaData = MAX(fact_cotacoes[coletado_em])
RETURN
CALCULATE(
    AVERAGE(fact_cotacoes[bid]),
    fact_cotacoes[coletado_em] = UltimaData
)
```

Se aparecer erro de sintaxe, não cole `Medidas = (` junto da fórmula. Esse bloco acima é a medida; a tabela `Medidas` deve ser criada separadamente em **Modelagem → Nova Tabela** com `Medidas = {BLANK()}`.

### Variação percentual no período selecionado
```dax
Preço Inicial (período) =
VAR PrimeiraData = MIN(fact_cotacoes[coletado_em])
RETURN
CALCULATE(AVERAGE(fact_cotacoes[bid]), fact_cotacoes[coletado_em] = PrimeiraData)

Preço Final (período) =
VAR UltimaData = MAX(fact_cotacoes[coletado_em])
RETURN
CALCULATE(AVERAGE(fact_cotacoes[bid]), fact_cotacoes[coletado_em] = UltimaData)

Variação % (período) =
DIVIDE([Preço Final (período)] - [Preço Inicial (período)], [Preço Inicial (período)]) * 100
```

### Volatilidade (coeficiente de variação) — o mesmo cálculo do `analise.py`
```dax
Desvio Padrão Preço = STDEV.P(fact_cotacoes[bid])

Preço Médio = AVERAGE(fact_cotacoes[bid])

Coeficiente de Variação % =
DIVIDE([Desvio Padrão Preço], [Preço Médio]) * 100
```

### Média móvel (últimas 20 coletas, ~5h com coleta de 15 em 15 min)
```dax
Média Móvel 20 =
AVERAGEX(
    TOPN(
        20,
        FILTER(ALLEXCEPT(fact_cotacoes, fact_cotacoes[ativo_id]), fact_cotacoes[coletado_em] <= MAX(fact_cotacoes[coletado_em])),
        fact_cotacoes[coletado_em], DESC
    ),
    fact_cotacoes[bid]
)
```

### Contagem de amostras
```dax
Qtd Coletas = COUNTROWS(fact_cotacoes)
```

---

## Parte 4 — Sugestão de relatório (2 páginas)

### Página 1 — Visão Geral
- **Cartões** no topo: `Preço Atual` para cada ativo (5 cartões)
- **Segmentação de dados** (slicer): `dim_ativos[tipo]` (moeda/cripto) e `Calendário[Date]` (intervalo)
- **Gráfico de linhas**: `Calendário[Date]` (eixo X, sem hierarquia automática) × `bid` (eixo Y), legenda por `nome`
- **Gráfico de barras horizontais**: `Variação % (período)` por ativo, ordenado decrescente

### Página 2 — Volatilidade e Correlação
- **Gráfico de barras horizontais**: `Coeficiente de Variação %` por ativo, cor por `tipo`
- **Tabela**: ativo, preço médio, desvio padrão, coeficiente de variação, quantidade de coletas
- **Gráfico de dispersão** (scatter): preço médio (X) × coeficiente de variação (Y), um ponto por ativo

### Dicas de formatação
- Formate `bid`/`ask` com separador de milhar e 2-4 casas decimais (Coluna → Formatação → Personalizado: `R$ #.##0,00`)
- Use uma paleta de cores consistente: uma cor para "moeda", outra para "cripto"
- Nos cartões, defina **Unidades de exibição = Nenhum** para não aparecer `Mil` ou `Mi`
- Ative **Tooltips** com a data exata da coleta ao passar o mouse na linha do tempo

---

## Parte 5 — Entregando o resultado

Como este é um projeto de análise local (sem hospedagem), o jeito mais direto de mostrar o trabalho:

1. **Prints**: capture cada página do relatório e adicione ao README do repositório
2. **Exportar como PDF**: `Arquivo → Exportar → Exportar para PDF` — bom para anexar num currículo
3. **Salvar o `.pbix`**: suba o arquivo `.pbix` junto no repositório (dá pra qualquer um com Power BI Desktop abrir e conferir seu trabalho)

---

## Resumo do que fica pra explicar numa entrevista

- Por que usar um esquema estrela (fato + dimensões) em vez de uma tabela única
- Por que criar uma tabela calendário separada em vez de usar a data direto da tabela fato
- Como o coeficiente de variação normaliza a comparação entre ativos de escalas diferentes
- Os achados da análise (`README.md`): volatilidade, retorno no período, correlação — e por que os três contam histórias diferentes
