"""Estilo dos gráficos, desenho da rede, fluxograma, diagrama causal e DAG.

Os textos das figuras ficam em inglês para uso direto no artigo.
"""
import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch
import networkx as nx
import numpy as np
from matplotlib.lines import Line2D

from .rede import ESTRUTURA

plt.rcParams.update({"figure.dpi": 110, "axes.grid": True, "grid.alpha": 0.3,
                     "savefig.bbox": "tight", "savefig.facecolor": "white"})

COR_CORE = "#5bc0de"
COR_OUTROS = "#b0bec5"


def desenhar_rede(model, title=None, dep_arcs=()):
    """Desenha a BN em camadas (FAULT no topo, eventos básicos embaixo). Retorna a figura."""
    G = nx.DiGraph(model.edges())

    x_order = ([f"X{i}" for i in range(1, 13)]
               + [f"X{i}" for i in range(13, 26)]
               + [f"X{i}" for i in range(26, 36)])
    pos = {x: (i, -4) for i, x in enumerate(x_order)}

    def center(n):
        return np.mean([pos[p][0] for p in ESTRUTURA[n]])

    for n in ["E10", "E11"]: pos[n] = (center(n), -3)
    for n in ["E5", "E7", "E8", "E9"]: pos[n] = (center(n), -2)
    pos["E6"] = (center("E6"), -2)
    for n in ["E1", "E2", "E3"]: pos[n] = (center(n), -1)
    pos["E4"] = (pos["E9"][0], -1)
    pos["FAULT"] = (np.mean([pos[n][0] for n in ["E1", "E2", "E3", "E4"]]), 0)

    C_TOP, C_INT, C_BAS = "#F4CCCC", "#FCE5CD", "#DCE6F2"
    colors = [C_TOP if n == "FAULT" else C_INT if n.startswith("E") else C_BAS
              for n in G.nodes()]

    fig, ax = plt.subplots(figsize=(18, 8.5 if dep_arcs else 6))
    tree_edges = [e for e in G.edges() if e not in dep_arcs]
    nx.draw_networkx_edges(G, pos, edgelist=tree_edges, arrows=True, arrowsize=8,
                           edge_color="#8A8A8A", width=0.8, node_size=560, ax=ax)
    if dep_arcs:
        nx.draw_networkx_edges(G, pos, edgelist=list(dep_arcs), arrows=True, arrowsize=12,
                               edge_color="#4A4A4A", width=1.4, style="dashed",
                               connectionstyle="arc3,rad=0.35", node_size=560, ax=ax)
    nx.draw_networkx_nodes(G, pos, node_color=colors, node_size=560,
                           edgecolors="#4A4A4A", linewidths=0.8, ax=ax)
    nx.draw_networkx_labels(G, pos, font_size=7, font_color="#333333", ax=ax)

    legend = [Line2D([0], [0], marker="o", color="w", markerfacecolor=C_TOP,
                     markeredgecolor="#4A4A4A", markersize=10, label="Top event"),
              Line2D([0], [0], marker="o", color="w", markerfacecolor=C_INT,
                     markeredgecolor="#4A4A4A", markersize=10, label="Intermediate event"),
              Line2D([0], [0], marker="o", color="w", markerfacecolor=C_BAS,
                     markeredgecolor="#4A4A4A", markersize=10, label="Basic event")]
    if dep_arcs:
        legend.append(Line2D([0], [0], color="#4A4A4A", lw=1.4, ls="--",
                             label="Causal dependency (DEMATEL)"))
    ax.legend(handles=legend, loc="upper right", frameon=False, fontsize=9)
    if title:
        ax.set_title(title)
    ax.axis("off")
    if dep_arcs:   # arcos curvos não entram no cálculo automático dos limites
        ax.set_xlim(-1, len(x_order))
        ax.set_ylim(-7.0, 0.4)
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Fluxograma da metodologia (7 etapas)
# ---------------------------------------------------------------------------
ETAPAS_EN = [
    ("1", "Input data", "35 basic events (CFP, FP)\nScenario A (published) / B (Onisawa)"),
    ("2", "Fault tree → BN", "Binary nodes, deterministic OR gates\nVerification: BN = analytical P(FAULT)"),
    ("3", "Mission time", "T = 40 years, exponential law\nλᵢ, R(t), MTTF, B10"),
    ("4", "Inference", "4.1 Qualitative: minimal cut sets, structure\n4.2 Quantitative: prediction, R(t), diagnosis, importance"),
    ("5", "Causal dependency structure", "DEMATEL reassessment (s = 3.42)\nDAG of core factors (basis for future work)"),
    ("6", "Mitigation", "Rate reduction of core factors\nIndividual, chain and comprehensive scenarios"),
    ("7", "Robustness", "Scenario A × B, mission time, FAULT gate,\nuncertainty in mitigation factors"),
]


def fluxograma():
    fig, ax = plt.subplots(figsize=(8.2, 10.5))
    ax.set_xlim(0, 10); ax.set_ylim(0, len(ETAPAS_EN) * 1.5 + 0.2); ax.axis("off")
    for i, (num, tit, desc) in enumerate(ETAPAS_EN):
        y = (len(ETAPAS_EN) - 1 - i) * 1.5 + 0.35
        cor = "#EAF1F8" if num != "5" else "#F3F3F3"
        ax.add_patch(FancyBboxPatch((0.4, y), 9.2, 1.05, boxstyle="round,pad=0.02,rounding_size=0.12",
                                    fc=cor, ec="#4A4A4A", lw=0.9))
        ax.text(0.9, y + 0.52, num, ha="center", va="center", color="white", fontsize=11, weight="bold",
                bbox=dict(boxstyle="circle,pad=0.45", fc="#2F5D8A", ec="none"))
        ax.text(1.55, y + 0.78, tit, ha="left", va="center", fontsize=11.5, weight="bold", color="#222")
        ax.text(1.55, y + 0.36, desc, ha="left", va="center", fontsize=8.8, color="#333", linespacing=1.3)
        if i < len(ETAPAS_EN) - 1:
            ax.add_patch(FancyArrowPatch((5, y), (5, y - 0.43), arrowstyle="-|>", mutation_scale=14,
                                         color="#4A4A4A", lw=1.1))
    ax.text(5, 0.05, "Stage 5 characterizes causal relationships; it is not incorporated into the BN probabilities.",
            ha="center", va="bottom", fontsize=8, style="italic", color="#555")
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# Diagrama causal do DEMATEL (prominência × relação)
# ---------------------------------------------------------------------------
def diagrama_causal(tab_recalc, tab_artigo=None):
    """tab_recalc: DataFrame com colunas 'R+C' e 'R−C'; tab_artigo (opcional) com
    'R+C (artigo)' e 'R−C (artigo)'. Gera um painel por fonte."""
    ncol = 2 if tab_artigo is not None else 1
    fig, axs = plt.subplots(1, ncol, figsize=(6.2 * ncol, 4.8), squeeze=False)
    paineis = [(axs[0, 0], tab_recalc["R+C"], tab_recalc["R−C"], "(a) Recalculated (s = 3.42)")]
    if tab_artigo is not None:
        paineis.append((axs[0, 1], tab_artigo["R+C (artigo)"], tab_artigo["R−C (artigo)"],
                        "(b) Reported by Zhang et al. (2026)"))
    for ax, x, y, titulo in paineis:
        cores = ["#B03A2E" if v > 0 else "#2F5D8A" for v in y]
        ax.scatter(x, y, s=60, c=cores, edgecolors="#333", zorder=3)
        for n in x.index:
            ax.annotate(n, (x[n], y[n]), xytext=(6, 4), textcoords="offset points", fontsize=9)
        ax.axhline(0, color="#555", lw=0.8)
        ax.axvline(x.mean(), color="#999", lw=0.8, ls="--")
        pad_y = max(0.15, (y.max() - y.min()) * 0.15)
        ax.set_ylim(y.min() - pad_y, y.max() + pad_y)
        pad_x = (x.max() - x.min()) * 0.12
        ax.set_xlim(x.min() - pad_x, x.max() + pad_x)
        ax.set_xlabel("Prominence (R + C)"); ax.set_ylabel("Relation (R − C)")
        ax.set_title(titulo, fontsize=10.5)
        ax.text(0.02, 0.97, "Cause group", transform=ax.transAxes, va="top", fontsize=8, color="#B03A2E")
        ax.text(0.02, 0.03, "Effect group", transform=ax.transAxes, va="bottom", fontsize=8, color="#2F5D8A")
    fig.tight_layout()
    return fig


# ---------------------------------------------------------------------------
# DAG dos core factors
# ---------------------------------------------------------------------------
def desenhar_dag(arcos, pesos=None, removidos=(), rotulos=None):
    """Desenha o DAG em camadas (ordem topológica). pesos: {(a, b): t̂}; removidos: arcos
    da Tabela 10 eliminados para evitar ciclos (desenhados em cinza tracejado)."""
    G = nx.DiGraph(arcos)
    camadas = {}
    for n in nx.topological_sort(G):
        preds = list(G.predecessors(n))
        camadas[n] = 0 if not preds else 1 + max(camadas[p] for p in preds)
    por_camada = {}
    for n, c in camadas.items():
        por_camada.setdefault(c, []).append(n)
    pos = {}
    for c, nos in por_camada.items():
        for i, n in enumerate(sorted(nos)):
            pos[n] = (c * 2.4, (len(nos) - 1) / 2 - i * 1.6)
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    nx.draw_networkx_edges(G, pos, ax=ax, arrows=True, arrowsize=16, width=1.6, edge_color="#333",
                           node_size=2300, connectionstyle="arc3,rad=0.05")
    for (a, b) in removidos:
        if a in pos and b in pos:
            ax.add_patch(FancyArrowPatch(pos[a], pos[b], arrowstyle="-|>", mutation_scale=12,
                                         color="#AAAAAA", lw=1.0, ls="--", shrinkA=26, shrinkB=26,
                                         connectionstyle="arc3,rad=0.35"))
    raizes = [n for n in G if G.in_degree(n) == 0]
    sumid = [n for n in G if G.out_degree(n) == 0]
    cores = ["#F6D7D2" if n in raizes else "#D6E4F0" if n in sumid else "#FCE5CD" for n in G]
    nx.draw_networkx_nodes(G, pos, ax=ax, node_size=2300, node_color=cores, edgecolors="#333")
    lab = {n: (rotulos.get(n, n) if rotulos else n) for n in G}
    nx.draw_networkx_labels(G, pos, labels=lab, ax=ax, font_size=8.5)
    if pesos:
        nx.draw_networkx_edge_labels(G, pos, ax=ax, font_size=8,
                                     edge_labels={e: f"{pesos[e]:.2f}" for e in G.edges() if e in pesos},
                                     bbox=dict(fc="white", ec="none", alpha=0.85))
    legend = [Line2D([0], [0], marker="o", color="w", markerfacecolor="#F6D7D2", markeredgecolor="#333",
                     markersize=11, label="Root cause (no parents)"),
              Line2D([0], [0], marker="o", color="w", markerfacecolor="#FCE5CD", markeredgecolor="#333",
                     markersize=11, label="Intermediate factor"),
              Line2D([0], [0], marker="o", color="w", markerfacecolor="#D6E4F0", markeredgecolor="#333",
                     markersize=11, label="Terminal effect (no children)"),
              Line2D([0], [0], color="#333", lw=1.6, label="Retained arc (normalized influence t̂)")]
    if removidos:
        legend.append(Line2D([0], [0], color="#AAAAAA", lw=1.0, ls="--", label="Removed arc (cycle)"))
    ax.legend(handles=legend, loc="upper center", bbox_to_anchor=(0.5, -0.02), ncol=3,
              frameon=False, fontsize=8)
    ax.axis("off")
    ax.margins(0.12)
    fig.tight_layout()
    return fig
