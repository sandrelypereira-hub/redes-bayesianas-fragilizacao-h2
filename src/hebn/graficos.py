"""Estilo dos gráficos e desenho da rede."""
import matplotlib.pyplot as plt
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
