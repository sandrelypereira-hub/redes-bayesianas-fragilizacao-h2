"""Roda todas as etapas em ordem, gera a síntese e consolida as tabelas em resultados/resultados.xlsx.

Uso:  python etapas/executar_tudo.py
"""
import runpy
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
sys.path.insert(0, str(AQUI.parent / "src"))

from hebn.config import CENARIO_PRINCIPAL, T_MISSAO
from hebn.saida import INDICADORES, Log, consolidar_excel, ler_indicadores

ETAPAS = ["etapa0_dados", "etapa1_rede", "etapa2_temporal", "etapa3_inferencia",
          "etapa4_dependente", "etapa5_mitigacao", "etapa6_robustez"]

if INDICADORES.exists():
    INDICADORES.unlink()

for e in ETAPAS:
    t0 = time.time()
    print("\n" + "=" * 70 + f"\n{e}\n" + "=" * 70)
    runpy.run_path(str(AQUI / f"{e}.py"), run_name="__main__")
    print(f"[{e} concluída em {time.time() - t0:.1f} s]")

I = ler_indicadores()
log = Log("sintese")
log("=" * 64)
log(f"SÍNTESE — cenário {CENARIO_PRINCIPAL}, T = {T_MISSAO:.0f} anos, exponencial")
log("=" * 64)
log(f"Etapa 0  Tabela 4 inconsistente com a Eq. 2; Spearman(CFP, FP_A) = {I['spearman_cfp_fpA']:.3f}")
log(f"         Top 7 FP (cenário B) coincide com os core factors: {I['top7_B_core']:.0f}/7")
log(f"Etapa 1  BN com {I['n_nos']:.0f} nós; P(FAULT) BN = analítico: {I['validacao_etapa1']}")
log(f"Etapa 2  R(40) = {I['R40_ind']:.4f} | MTTF = {I['MTTF_ind']:.2f} anos | B10 = {I['B10_ind']:.2f} anos")
log(f"Etapa 3  Evento mais provável dado FAULT: {I['diag_top']} ({I['diag_top_valor']:.3f})")
log(f"Etapa 4  DEMATEL recalculado (s = {I['s_corr']:.2f}); arcos removidos: {', '.join(I['arcos_removidos'])}")
log(f"         MTTF dependente = {I['MTTF_dep']:.2f} anos (κ = {I['kappa']:.3f})")
log(f"Etapa 5  Melhor cenário (dependente, exceto abrangente): {I['melhor_dep_sem_abrangente']}")
log(f"         ΔMTTF abrangente: ind = {I['dMTTF_abr_ind']:.2f} | dep = {I['dMTTF_abr_dep']:.2f} anos")
log.fechar()

print("\nPlanilha consolidada:", consolidar_excel())
