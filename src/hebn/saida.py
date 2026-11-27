"""Saída padronizada: figuras (PNG), tabelas (CSV + Excel consolidado) e log de texto.

Por padrão grava em resultados/{figuras,tabelas,logs}. A análise exploratória chama
usar_pasta(...) para gravar numa pasta separada e não misturar com os resultados principais.
"""
import io
import json
import sys

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

from .config import RESULTADOS

_PASTAS = {}


def usar_pasta(base=RESULTADOS):
    """Define a pasta-base de saída (cria figuras/, tabelas/ e logs/ dentro dela)."""
    _PASTAS.update(base=base, figuras=base / "figuras", tabelas=base / "tabelas", logs=base / "logs")
    for k in ("figuras", "tabelas", "logs"):
        _PASTAS[k].mkdir(parents=True, exist_ok=True)


usar_pasta()


def _em_notebook():
    return "inline" in matplotlib.get_backend().lower()


def salvar_fig(fig, nome, dpi=300):
    """Salva em <base>/figuras/<nome>.png; mostra no notebook, fecha em script."""
    caminho = _PASTAS["figuras"] / f"{nome}.png"
    fig.savefig(caminho, dpi=dpi)
    if _em_notebook():
        plt.show()
    else:
        plt.close(fig)
    return caminho


def salvar_tabela(df, nome, casas=6, index=True):
    """Salva em <base>/tabelas/<nome>.csv (UTF-8 com BOM, abre direto no Excel)."""
    caminho = _PASTAS["tabelas"] / f"{nome}.csv"
    (df.round(casas) if hasattr(df, "round") else df).to_csv(caminho, encoding="utf-8-sig", index=index)
    return caminho


def consolidar_excel(nome="resultados.xlsx"):
    """Junta todos os CSV de <base>/tabelas em uma planilha (uma aba por tabela)."""
    caminho = _PASTAS["base"] / nome
    with pd.ExcelWriter(caminho, engine="openpyxl") as xw:
        for csv in sorted(_PASTAS["tabelas"].glob("*.csv")):
            df = pd.read_csv(csv, encoding="utf-8-sig")
            df.to_excel(xw, sheet_name=csv.stem[:31], index=False)
    return caminho


INDICADORES = RESULTADOS / "indicadores.json"


def _json(v):
    if isinstance(v, bool) or v is None or isinstance(v, str):
        return v
    if isinstance(v, dict):
        return {str(k): _json(x) for k, x in v.items()}
    if isinstance(v, (list, tuple)):
        return [_json(x) for x in v]
    try:
        return float(v)
    except (TypeError, ValueError):
        return str(v)


def registrar(**valores):
    """Acrescenta indicadores-chave em resultados/indicadores.json (usado na síntese)."""
    dados = json.loads(INDICADORES.read_text(encoding="utf-8")) if INDICADORES.exists() else {}
    dados.update({k: _json(v) for k, v in valores.items()})
    INDICADORES.write_text(json.dumps(dados, indent=2, ensure_ascii=False), encoding="utf-8")


def ler_indicadores():
    return json.loads(INDICADORES.read_text(encoding="utf-8")) if INDICADORES.exists() else {}


class Log:
    """Imprime na tela e grava o mesmo texto em <base>/logs/<etapa>.txt."""

    def __init__(self, etapa):
        self.etapa = etapa
        self.buf = io.StringIO()

    def __call__(self, *args):
        txt = " ".join(str(a) for a in args)
        print(txt)
        self.buf.write(txt + "\n")

    def tabela(self, df, titulo=None, casas=4):
        if titulo:
            self(f"\n{titulo}")
        with pd.option_context("display.width", 220, "display.max_columns", 30,
                               "display.max_colwidth", 60):
            self(df.round(casas).to_string() if hasattr(df, "round") else df.to_string())

    def fechar(self):
        (_PASTAS["logs"] / f"{self.etapa}.txt").write_text(self.buf.getvalue(), encoding="utf-8")


if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
