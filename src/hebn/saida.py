"""Saída padronizada: figuras (PNG), tabelas (CSV + Excel consolidado) e log de texto."""
import io
import sys

import matplotlib
import matplotlib.pyplot as plt
import pandas as pd

from .config import FIGURAS, LOGS, RESULTADOS, TABELAS

for _d in (FIGURAS, TABELAS, LOGS):
    _d.mkdir(parents=True, exist_ok=True)


def _em_notebook():
    return "inline" in matplotlib.get_backend().lower()


def salvar_fig(fig, nome, dpi=300):
    """Salva em resultados/figuras/<nome>.png; mostra no notebook, fecha em script."""
    caminho = FIGURAS / f"{nome}.png"
    fig.savefig(caminho, dpi=dpi)
    if _em_notebook():
        plt.show()
    else:
        plt.close(fig)
    return caminho


def salvar_tabela(df, nome, casas=6):
    """Salva em resultados/tabelas/<nome>.csv (UTF-8 com BOM, abre direto no Excel)."""
    caminho = TABELAS / f"{nome}.csv"
    df.round(casas).to_csv(caminho, encoding="utf-8-sig")
    return caminho


def consolidar_excel(nome="resultados.xlsx"):
    """Junta todos os CSV de resultados/tabelas em uma planilha (uma aba por tabela)."""
    caminho = RESULTADOS / nome
    with pd.ExcelWriter(caminho, engine="openpyxl") as xw:
        for csv in sorted(TABELAS.glob("*.csv")):
            df = pd.read_csv(csv, index_col=0, encoding="utf-8-sig")
            df.to_excel(xw, sheet_name=csv.stem[:31])
    return caminho


INDICADORES = RESULTADOS / "indicadores.json"


def registrar(**valores):
    """Acrescenta indicadores-chave em resultados/indicadores.json (usado na síntese)."""
    import json
    dados = json.loads(INDICADORES.read_text(encoding="utf-8")) if INDICADORES.exists() else {}
    dados.update({k: (float(v) if isinstance(v, (int, float)) and not isinstance(v, bool) else v)
                  for k, v in valores.items()})
    INDICADORES.write_text(json.dumps(dados, indent=2, ensure_ascii=False), encoding="utf-8")


def ler_indicadores():
    import json
    return json.loads(INDICADORES.read_text(encoding="utf-8")) if INDICADORES.exists() else {}


class Log:
    """Imprime na tela e grava o mesmo texto em resultados/logs/<etapa>.txt."""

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
        with pd.option_context("display.width", 200, "display.max_columns", 30):
            self(df.round(casas).to_string() if hasattr(df, "round") else df.to_string())

    def fechar(self):
        (LOGS / f"{self.etapa}.txt").write_text(self.buf.getvalue(), encoding="utf-8")


if hasattr(sys.stdout, "reconfigure"):
    try:
        sys.stdout.reconfigure(encoding="utf-8")
    except Exception:
        pass
