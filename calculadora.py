"""Lógica de cálculo dos investimentos brasileiros."""

from dataclasses import dataclass
import math


@dataclass
class ResultadoInvestimento:
    nome: str
    cor: str
    evolucao_bruta: list[float]
    evolucao_liquida: list[float]
    valor_final_bruto: float
    valor_final_liquido: float
    rentabilidade_bruta_pct: float
    rentabilidade_liquida_pct: float
    rentabilidade_real_pct: float
    total_investido: float
    isento_ir: bool


def aliquota_ir(meses: int) -> float:
    """IR regressivo conforme prazo em meses."""
    if meses <= 6:
        return 0.225
    elif meses <= 12:
        return 0.20
    elif meses <= 24:
        return 0.175
    else:
        return 0.15


def calcular_ir_sobre_ganho(ganho: float, meses: int) -> float:
    return ganho * aliquota_ir(meses)


def taxa_mensal(taxa_anual: float) -> float:
    return (1 + taxa_anual) ** (1 / 12) - 1


def evolucao_mensal(
    valor_inicial: float,
    aporte_mensal: float,
    prazo_meses: int,
    taxa_mensal_bruta: float,
) -> list[float]:
    """Retorna lista com saldo bruto a cada mês (índice 0 = mês 1)."""
    saldo = valor_inicial
    historico = []
    for _ in range(prazo_meses):
        saldo = saldo * (1 + taxa_mensal_bruta) + aporte_mensal
        historico.append(saldo)
    return historico


def aplicar_ir_progressivo(
    historico_bruto: list[float],
    valor_inicial: float,
    aporte_mensal: float,
    isento: bool,
) -> list[float]:
    """Calcula o valor líquido mês a mês, aplicando IR sobre o ganho acumulado."""
    if isento:
        return historico_bruto[:]

    historico_liquido = []
    for mes, saldo_bruto in enumerate(historico_bruto, start=1):
        total_aportado = valor_inicial + aporte_mensal * mes
        ganho = max(0, saldo_bruto - total_aportado)
        ir = calcular_ir_sobre_ganho(ganho, mes)
        historico_liquido.append(saldo_bruto - ir)
    return historico_liquido


def calcular_rentabilidade_real(valor_liquido: float, total_investido: float, ipca_anual: float, prazo_meses: int) -> float:
    """Rentabilidade real descontando inflação acumulada."""
    inflacao_acumulada = (1 + ipca_anual) ** (prazo_meses / 12) - 1
    poder_compra_necessario = total_investido * (1 + inflacao_acumulada)
    return (valor_liquido / poder_compra_necessario - 1) * 100


# ─── Calculadoras por produto ───────────────────────────────────────────────

def simular_cdb(
    valor_inicial: float,
    aporte_mensal: float,
    prazo_meses: int,
    cdi_anual: float,
    ipca_anual: float,
    percentual_cdi: float,
) -> ResultadoInvestimento:
    taxa = taxa_mensal(cdi_anual * percentual_cdi)
    bruto = evolucao_mensal(valor_inicial, aporte_mensal, prazo_meses, taxa)
    liquido = aplicar_ir_progressivo(bruto, valor_inicial, aporte_mensal, isento=False)
    total = valor_inicial + aporte_mensal * prazo_meses
    vfb, vfl = bruto[-1], liquido[-1]
    return ResultadoInvestimento(
        nome=f"CDB ({percentual_cdi*100:.0f}% CDI)",
        cor="#4FC3F7",
        evolucao_bruta=bruto,
        evolucao_liquida=liquido,
        valor_final_bruto=vfb,
        valor_final_liquido=vfl,
        rentabilidade_bruta_pct=(vfb / total - 1) * 100,
        rentabilidade_liquida_pct=(vfl / total - 1) * 100,
        rentabilidade_real_pct=calcular_rentabilidade_real(vfl, total, ipca_anual, prazo_meses),
        total_investido=total,
        isento_ir=False,
    )


def simular_lci_lca(
    valor_inicial: float,
    aporte_mensal: float,
    prazo_meses: int,
    cdi_anual: float,
    ipca_anual: float,
    percentual_cdi: float,
    sigla: str = "LCI",
) -> ResultadoInvestimento:
    taxa = taxa_mensal(cdi_anual * percentual_cdi)
    bruto = evolucao_mensal(valor_inicial, aporte_mensal, prazo_meses, taxa)
    total = valor_inicial + aporte_mensal * prazo_meses
    vfb = bruto[-1]
    return ResultadoInvestimento(
        nome=f"{sigla} ({percentual_cdi*100:.0f}% CDI)",
        cor="#81C784" if sigla == "LCI" else "#A5D6A7",
        evolucao_bruta=bruto,
        evolucao_liquida=bruto[:],
        valor_final_bruto=vfb,
        valor_final_liquido=vfb,
        rentabilidade_bruta_pct=(vfb / total - 1) * 100,
        rentabilidade_liquida_pct=(vfb / total - 1) * 100,
        rentabilidade_real_pct=calcular_rentabilidade_real(vfb, total, ipca_anual, prazo_meses),
        total_investido=total,
        isento_ir=True,
    )


def simular_tesouro_selic(
    valor_inicial: float,
    aporte_mensal: float,
    prazo_meses: int,
    cdi_anual: float,
    ipca_anual: float,
) -> ResultadoInvestimento:
    # Tesouro Selic rende ~100% da Selic ≈ CDI
    taxa = taxa_mensal(cdi_anual * 1.0)
    bruto = evolucao_mensal(valor_inicial, aporte_mensal, prazo_meses, taxa)
    liquido = aplicar_ir_progressivo(bruto, valor_inicial, aporte_mensal, isento=False)
    total = valor_inicial + aporte_mensal * prazo_meses
    vfb, vfl = bruto[-1], liquido[-1]
    return ResultadoInvestimento(
        nome="Tesouro Selic",
        cor="#FFB74D",
        evolucao_bruta=bruto,
        evolucao_liquida=liquido,
        valor_final_bruto=vfb,
        valor_final_liquido=vfl,
        rentabilidade_bruta_pct=(vfb / total - 1) * 100,
        rentabilidade_liquida_pct=(vfl / total - 1) * 100,
        rentabilidade_real_pct=calcular_rentabilidade_real(vfl, total, ipca_anual, prazo_meses),
        total_investido=total,
        isento_ir=False,
    )


def simular_tesouro_ipca(
    valor_inicial: float,
    aporte_mensal: float,
    prazo_meses: int,
    cdi_anual: float,
    ipca_anual: float,
    spread_anual: float,
) -> ResultadoInvestimento:
    taxa_efetiva = (1 + ipca_anual) * (1 + spread_anual) - 1
    taxa = taxa_mensal(taxa_efetiva)
    bruto = evolucao_mensal(valor_inicial, aporte_mensal, prazo_meses, taxa)
    liquido = aplicar_ir_progressivo(bruto, valor_inicial, aporte_mensal, isento=False)
    total = valor_inicial + aporte_mensal * prazo_meses
    vfb, vfl = bruto[-1], liquido[-1]
    return ResultadoInvestimento(
        nome=f"Tesouro IPCA+ ({spread_anual*100:.1f}%)",
        cor="#CE93D8",
        evolucao_bruta=bruto,
        evolucao_liquida=liquido,
        valor_final_bruto=vfb,
        valor_final_liquido=vfl,
        rentabilidade_bruta_pct=(vfb / total - 1) * 100,
        rentabilidade_liquida_pct=(vfl / total - 1) * 100,
        rentabilidade_real_pct=calcular_rentabilidade_real(vfl, total, ipca_anual, prazo_meses),
        total_investido=total,
        isento_ir=False,
    )


def simular_tesouro_prefixado(
    valor_inicial: float,
    aporte_mensal: float,
    prazo_meses: int,
    cdi_anual: float,
    ipca_anual: float,
    taxa_fixa_anual: float,
) -> ResultadoInvestimento:
    taxa = taxa_mensal(taxa_fixa_anual)
    bruto = evolucao_mensal(valor_inicial, aporte_mensal, prazo_meses, taxa)
    liquido = aplicar_ir_progressivo(bruto, valor_inicial, aporte_mensal, isento=False)
    total = valor_inicial + aporte_mensal * prazo_meses
    vfb, vfl = bruto[-1], liquido[-1]
    return ResultadoInvestimento(
        nome=f"Tesouro Prefixado ({taxa_fixa_anual*100:.1f}%)",
        cor="#F48FB1",
        evolucao_bruta=bruto,
        evolucao_liquida=liquido,
        valor_final_bruto=vfb,
        valor_final_liquido=vfl,
        rentabilidade_bruta_pct=(vfb / total - 1) * 100,
        rentabilidade_liquida_pct=(vfl / total - 1) * 100,
        rentabilidade_real_pct=calcular_rentabilidade_real(vfl, total, ipca_anual, prazo_meses),
        total_investido=total,
        isento_ir=False,
    )


def simular_fundo(
    valor_inicial: float,
    aporte_mensal: float,
    prazo_meses: int,
    cdi_anual: float,
    ipca_anual: float,
    rentabilidade_bruta_anual: float,
    taxa_adm_anual: float,
) -> ResultadoInvestimento:
    taxa_liquida_anual = rentabilidade_bruta_anual - taxa_adm_anual
    taxa = taxa_mensal(taxa_liquida_anual)
    bruto = evolucao_mensal(valor_inicial, aporte_mensal, prazo_meses, taxa)
    # Fundos come-cotas semestrais (simplificado: IR sobre ganho no resgate)
    liquido = aplicar_ir_progressivo(bruto, valor_inicial, aporte_mensal, isento=False)
    total = valor_inicial + aporte_mensal * prazo_meses
    vfb, vfl = bruto[-1], liquido[-1]
    return ResultadoInvestimento(
        nome=f"Fundo ({rentabilidade_bruta_anual*100:.1f}% a.a.)",
        cor="#80DEEA",
        evolucao_bruta=bruto,
        evolucao_liquida=liquido,
        valor_final_bruto=vfb,
        valor_final_liquido=vfl,
        rentabilidade_bruta_pct=(vfb / total - 1) * 100,
        rentabilidade_liquida_pct=(vfl / total - 1) * 100,
        rentabilidade_real_pct=calcular_rentabilidade_real(vfl, total, ipca_anual, prazo_meses),
        total_investido=total,
        isento_ir=False,
    )
