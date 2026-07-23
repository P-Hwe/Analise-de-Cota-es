"""
Análise exploratória do dataset de cotações: estatísticas descritivas,
variação no período, volatilidade (coeficiente de variação) e correlação
entre ativos.

Uso:
    python analise.py

Gera os gráficos em graficos/ e imprime o resumo estatístico no terminal.
"""
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

plt.rcParams["figure.facecolor"] = "white"
plt.rcParams["axes.facecolor"] = "white"


def carregar_dados() -> pd.DataFrame:
    dim = pd.read_csv("data/dim_ativos.csv")
    fact = pd.read_csv("data/fact_cotacoes.csv", parse_dates=["coletado_em"])
    return fact.merge(dim, on="ativo_id")


def resumo_estatistico(df: pd.DataFrame) -> pd.DataFrame:
    resumo = (
        df.groupby(["nome", "tipo"])["bid"]
        .agg(preco_medio="mean", desvio_padrao="std", preco_min="min", preco_max="max")
        .reset_index()
    )
    resumo["coef_variacao_pct"] = (resumo["desvio_padrao"] / resumo["preco_medio"] * 100).round(3)
    return resumo.sort_values("coef_variacao_pct", ascending=False)


def variacao_periodo(df: pd.DataFrame) -> pd.DataFrame:
    linhas = []
    for nome, grupo in df.groupby("nome"):
        grupo = grupo.sort_values("coletado_em")
        primeiro, ultimo = grupo.iloc[0]["bid"], grupo.iloc[-1]["bid"]
        linhas.append(
            {
                "nome": nome,
                "preco_inicial": primeiro,
                "preco_final": ultimo,
                "variacao_pct": round((ultimo - primeiro) / primeiro * 100, 2),
            }
        )
    return pd.DataFrame(linhas).sort_values("variacao_pct", ascending=False)


def matriz_correlacao(df: pd.DataFrame) -> pd.DataFrame:
    pivot = df.pivot_table(index="coletado_em", columns="nome", values="bid")
    retornos = pivot.pct_change().dropna()
    return retornos.corr().round(2)


def gerar_graficos(df: pd.DataFrame) -> None:
    # Preço normalizado (base 100)
    fig, ax = plt.subplots(figsize=(10, 5))
    for nome, grupo in df.groupby("nome"):
        grupo = grupo.sort_values("coletado_em")
        base = grupo.iloc[0]["bid"]
        ax.plot(grupo["coletado_em"], grupo["bid"] / base * 100, label=nome, linewidth=1.2)
    ax.set_title("Preço normalizado (base 100 no início do período)")
    ax.set_ylabel("Índice (base 100)")
    ax.legend(fontsize=8)
    ax.grid(alpha=0.3)
    fig.tight_layout()
    fig.savefig("graficos/01_precos_normalizados.png", dpi=130)
    plt.close(fig)

    # Volatilidade
    resumo = resumo_estatistico(df).sort_values("coef_variacao_pct")
    cores = resumo["tipo"].map({"moeda": "#4C72B0", "cripto": "#DD8452"})
    fig, ax = plt.subplots(figsize=(8, 4))
    ax.barh(resumo["nome"], resumo["coef_variacao_pct"], color=cores)
    ax.set_xlabel("Coeficiente de variação (%)")
    ax.set_title("Volatilidade por ativo — moeda x cripto")
    for i, v in enumerate(resumo["coef_variacao_pct"]):
        ax.text(v + 0.1, i, f"{v:.2f}%", va="center", fontsize=9)
    fig.tight_layout()
    fig.savefig("graficos/02_volatilidade.png", dpi=130)
    plt.close(fig)

    # Correlação
    corr = matriz_correlacao(df)
    fig, ax = plt.subplots(figsize=(6, 5))
    im = ax.imshow(corr, cmap="RdBu_r", vmin=-1, vmax=1)
    ax.set_xticks(range(len(corr.columns)))
    ax.set_xticklabels(corr.columns, rotation=45, ha="right", fontsize=8)
    ax.set_yticks(range(len(corr.columns)))
    ax.set_yticklabels(corr.columns, fontsize=8)
    for i in range(len(corr)):
        for j in range(len(corr)):
            ax.text(j, i, f"{corr.iloc[i, j]:.2f}", ha="center", va="center", fontsize=8)
    ax.set_title("Correlação entre retornos")
    fig.colorbar(im, ax=ax, shrink=0.8)
    fig.tight_layout()
    fig.savefig("graficos/03_correlacao.png", dpi=130)
    plt.close(fig)


if __name__ == "__main__":
    df = carregar_dados()

    print("=== Resumo estatístico e volatilidade ===")
    print(resumo_estatistico(df).to_string(index=False))

    print("\n=== Variação no período completo ===")
    print(variacao_periodo(df).to_string(index=False))

    print("\n=== Correlação entre retornos ===")
    print(matriz_correlacao(df).to_string())

    gerar_graficos(df)
    print("\nGráficos salvos em graficos/")
