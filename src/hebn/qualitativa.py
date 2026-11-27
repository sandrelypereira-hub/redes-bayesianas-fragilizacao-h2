"""Etapa 4.1 — Análise qualitativa da árvore: cortes mínimos, caminhos mínimos e estrutura.

Implementação genérica (MOCUS) para portas OR e AND, para que continue válida se a
árvore for alterada no futuro.
"""
import networkx as nx

from .rede import ESTRUTURA

# Tipo de cada porta da árvore (Fig. 4 do artigo base: todas OR)
TIPO_PORTA = {no: "OR" for no in ESTRUTURA}


def _minimizar(conjuntos):
    """Remove conjuntos que contêm outro conjunto (absorção booleana)."""
    conjuntos = sorted({frozenset(c) for c in conjuntos}, key=len)
    minimos = []
    for c in conjuntos:
        if not any(m <= c for m in minimos):
            minimos.append(c)
    return minimos


def mocus(topo="FAULT", estrutura=ESTRUTURA, tipos=TIPO_PORTA, dual=False):
    """Cortes mínimos (dual=False) ou caminhos mínimos (dual=True, OR ↔ AND).

    MOCUS: cada linha é um conjunto de eventos; uma porta OR substitui o evento por
    uma linha por entrada; uma porta AND substitui o evento por todas as entradas na
    mesma linha.
    """
    linhas = [[topo]]
    while True:
        alterou = False
        novas = []
        for linha in linhas:
            porta = next((e for e in linha if e in estrutura), None)
            if porta is None:
                novas.append(linha)
                continue
            alterou = True
            resto = [e for e in linha if e != porta]
            tipo = tipos[porta]
            if dual:
                tipo = "AND" if tipo == "OR" else "OR"
            if tipo == "OR":
                novas += [resto + [ent] for ent in estrutura[porta]]
            else:
                novas.append(resto + list(estrutura[porta]))
        linhas = novas
        if not alterou:
            break
    return _minimizar(linhas)


def caminho_ate_topo(evento, estrutura=ESTRUTURA, topo="FAULT"):
    """Sequência de nós do evento básico até o topo (a árvore tem um único caminho)."""
    G = nx.DiGraph([(p, f) for f, pais in estrutura.items() for p in pais])
    return nx.shortest_path(G, evento, topo)
