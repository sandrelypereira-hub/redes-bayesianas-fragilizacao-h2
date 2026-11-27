"""Roda as 7 etapas em ordem, gera a síntese e consolida as tabelas em resultados/resultados.xlsx.

Uso:  python etapas/executar_tudo.py
(A análise exploratória do modelo dependente fica em etapas/exploratorio/ e não é rodada aqui.)
"""
import runpy
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))

from hebn.config import CENARIO_PRINCIPAL, T_MISSAO, TITULO
from hebn.saida import INDICADORES, Log, consolidar_excel, ler_indicadores

ETAPAS = ["etapa1_dados", "etapa2_rede", "etapa3_tempo", "etapa4_inferencia",
          "etapa5_dematel", "etapa6_mitigacao", "etapa7_robustez"]

if __name__ == "__main__":
    if INDICADORES.exists():
        INDICADORES.unlink()
    for e in ETAPAS:
        t0 = time.time()
        print("\n" + "=" * 70 + f"\n{e}\n" + "=" * 70)
        runpy.run_path(str(AQUI / f"{e}.py"), run_name="__main__")
        print(f"[{e} concluída em {time.time() - t0:.1f} s]")

    I = ler_indicadores()
    log = Log("sintese")
    log("=" * 70)
    log(TITULO)
    log(f"SÍNTESE — cenário {CENARIO_PRINCIPAL}, T = {T_MISSAO:.0f} anos, exponencial, BN independente")
    log("=" * 70)
    log(f"1 Dados      FP publicados não seguem Onisawa (Spearman = {I['spearman_cfp_fpA']:.3f}); "
        f"top 7 do cenário B = 7 core factors ({I['top7_B_core']:.0f}/7)")
    log(f"2 FT → BN    {I['n_nos']:.0f} nós, {I['n_arestas']:.0f} arcos; verificação: {I['verificacao_conversao']}")
    log(f"3 Tempo      R(40) = {I['R40_B']:.4f} | MTTF = {I['MTTF_B']:.2f} anos | B10 = {I['B10_B']:.2f} anos")
    log(f"4.1 Qualit.  {I['n_mcs']:.0f} cortes mínimos de ordem 1; {I['n50']:.0f} cobrem 50% de Λ e "
        f"{I['n80']:.0f} cobrem 80%; core factors = {I['core_share']:.1f}% de Λ")
    log(f"4.2 Quant.   causa mais provável dada a falha: {I['diag_top']} ({I['diag_top_valor']:.3f})")
    log(f"5 DEMATEL    s = {I['s_corr']:.2f}; DAG com arcos {', '.join(I['arcos'])}; "
        f"raízes {I['raizes']}, efeito terminal {I['terminais']}")
    log(f"6 Mitigação  melhor individual: {I['mit_melhor_indiv']} (+{I['mit_melhor_indiv_pct']:.1f}% MTTF); "
        f"abrangente: +{I['mit_abr_pct']:.1f}%")
    log(f"7 Robustez   Spearman FV A×B = {I['spearman_FV_AB']:.3f}; abrangente MC P5–P95 = "
        f"{I['mc_abr'][0]:.1f}–{I['mc_abr'][2]:.1f}%")
    log.fechar()
    print("\nPlanilha consolidada:", consolidar_excel())
