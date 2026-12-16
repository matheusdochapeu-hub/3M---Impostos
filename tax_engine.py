"""
Motor Tributário 3M Produções — Estratégia Fiscal CBS, IBS, ISS, ICMS, PIS/COFINS, IRPJ/CSLL e Simples Nacional.
Baseado nas tabelas oficiais da Receita Federal (LC 214/2025, LC 123/2006, LC 116/2003, Lei 8.212/91, RIR/2018).
"""
from decimal import Decimal, ROUND_HALF_EVEN
from typing import List, Dict, Any

def r2(val) -> float:
    return float(Decimal(str(val or 0)).quantize(Decimal("0.01"), rounding=ROUND_HALF_EVEN))

# ---------------------------------------------------------------------------
# TABELAS OFICIAIS DO SIMPLES NACIONAL (LC 123/2006)
# ---------------------------------------------------------------------------
ANEXOS_SIMPLES = {
    "ANEXO_I": [
        (180000.0, 0.040, 0.0, 0.340),
        (360000.0, 0.073, 5940.0, 0.340),
        (720000.0, 0.095, 13860.0, 0.335),
        (1800000.0, 0.107, 22500.0, 0.335),
        (3600000.0, 0.143, 87300.0, 0.335),
        (4800000.0, 0.190, 378000.0, 0.000),  # Acima de 3,6M ICMS sai do DAS
    ],
    "ANEXO_III": [
        (180000.0, 0.060, 0.0, 0.335),
        (360000.0, 0.112, 9360.0, 0.320),
        (720000.0, 0.135, 17640.0, 0.325),
        (1800000.0, 0.160, 35640.0, 0.325),
        (3600000.0, 0.210, 125640.0, 0.335),
        (4800000.0, 0.330, 648000.0, 0.000),  # Acima de 3,6M ISS sai do DAS
    ],
    "ANEXO_IV": [
        (180000.0, 0.045, 0.0, 0.445),
        (360000.0, 0.090, 8100.0, 0.400),
        (720000.0, 0.102, 12420.0, 0.400),
        (1800000.0, 0.140, 39780.0, 0.400),
        (3600000.0, 0.220, 183780.0, 0.400),
        (4800000.0, 0.330, 828000.0, 0.000),
    ],
    "ANEXO_V": [
        (180000.0, 0.155, 0.0, 0.140),
        (360000.0, 0.180, 4500.0, 0.170),
        (720000.0, 0.195, 9900.0, 0.190),
        (1800000.0, 0.205, 17100.0, 0.210),
        (3600000.0, 0.230, 62100.0, 0.235),
        (4800000.0, 0.305, 540000.0, 0.000),
    ],
}

# Parcelas de PIS + COFINS + ICMS/ISS que saem do DAS no Simples Híbrido (estimativa média por anexo)
PARCELA_CONSUMO_NO_DAS = {
    "ANEXO_I": 0.495,    # ICMS (~34%) + PIS/COFINS (~15.5%)
    "ANEXO_III": 0.490,  # ISS (~32.5%) + PIS/COFINS (~16.5%)
    "ANEXO_IV": 0.560,   # ISS (~40%) + PIS/COFINS (~16%) — CPP já é fora do DAS
    "ANEXO_V": 0.370,    # ISS (~20%) + PIS/COFINS (~17%)
}

EMPRESAS_3M = {
    "11711501000100": {
        "cnpj": "11.711.501/0001-00",
        "cnpj_limpo": "11711501000100",
        "razao_social": "3M PRODUCOES EVENTOS E STANDS LTDA",
        "nome_fantasia": "Aline Eventos",
        "municipio": "São Paulo",
        "uf": "SP",
        "ibge": "3550308",
        "abertura": "21/03/2010",
        "porte": "Microempresa (ME)",
        "regime_atual": "Simples Nacional (Optante)",
        "socio_admin": "Aline Aparecida Antequera Ferreira",
        "iss_padrao_pct": 5.0,
        "iss_eventos_pct": 2.0,
        "icms_padrao_pct": 18.0,
        "cnae_principal": {
            "codigo": "8230-0/01",
            "descricao": "Serviços de organização de feiras, congressos, exposições e festas",
            "anexo_sn": "ANEXO_III",
            "fator_r": False,
            "base_sn": "LC 123/2006, Art. 18, § 5º-B",
            "reforma": "Elegível ao Anexo X (Art. 139 LC 214/2025) — Redução de 60% na CBS/IBS (cClassTrib 200039) quando ligado a feiras de negócios/exposições."
        },
        "cnaes_secundarios": [
            {"codigo": "7739-0/03", "descricao": "Aluguel de palcos, coberturas e estruturas temporárias", "anexo_sn": "ANEXO_III (sem ISS hoje)", "tipo": "LOCACAO"},
            {"codigo": "7729-2/02", "descricao": "Aluguel de móveis, utensílios e aparelhos", "anexo_sn": "ANEXO_III (sem ISS hoje)", "tipo": "LOCACAO"},
            {"codigo": "4330-4/04", "descricao": "Serviços de pintura de edifícios em geral", "anexo_sn": "ANEXO_III (ou IV se empreitada)", "tipo": "SERVICO_GERAL"},
            {"codigo": "4754-7/01", "descricao": "Comércio varejista de móveis", "anexo_sn": "ANEXO_I", "tipo": "VENDA"},
            {"codigo": "4789-0/07", "descricao": "Comércio varejista de equipamentos para escritório", "anexo_sn": "ANEXO_I", "tipo": "VENDA"},
        ],
    },
    "29929063000109": {
        "cnpj": "29.929.063/0001-09",
        "cnpj_limpo": "29929063000109",
        "razao_social": "3M PRODUCOES E CENOGRAFIA LTDA",
        "nome_fantasia": "3M Produções (Cenografia)",
        "municipio": "Jarinu",
        "uf": "SP",
        "ibge": "3525201",
        "abertura": "14/03/2018",
        "porte": "Microempresa (ME)",
        "regime_atual": "Simples Nacional (Optante)",
        "socio_admin": "Daniel de Oliveira Mendes",
        "iss_padrao_pct": 2.0,
        "iss_eventos_pct": 2.0,
        "icms_padrao_pct": 18.0,
        "cnae_principal": {
            "codigo": "8230-0/01",
            "descricao": "Serviços de organização de feiras, congressos, exposições e festas",
            "anexo_sn": "ANEXO_III",
            "fator_r": False,
            "base_sn": "LC 123/2006, Art. 18, § 5º-B",
            "reforma": "Elegível ao Anexo X (Art. 139 LC 214/2025) — Redução de 60% na CBS/IBS (cClassTrib 200039) quando ligado a feiras/exposições."
        },
        "cnaes_secundarios": [
            {"codigo": "7739-0/03", "descricao": "Aluguel de palcos, coberturas e estruturas temporárias", "anexo_sn": "ANEXO_III (sem ISS hoje)", "tipo": "LOCACAO"},
            {"codigo": "7319-0/03", "descricao": "Marketing direto", "anexo_sn": "ANEXO_V (Fator R)", "tipo": "SERVICO_FATOR_R"},
            {"codigo": "4789-0/99", "descricao": "Comércio varejista de outros produtos não especificados", "anexo_sn": "ANEXO_I", "tipo": "VENDA"},
            {"codigo": "8211-3/00", "descricao": "Serviços combinados de escritório e apoio administrativo", "anexo_sn": "ANEXO_III", "tipo": "SERVICO_GERAL"},
            {"codigo": "4330-4/99", "descricao": "Outras obras de acabamento da construção", "anexo_sn": "ANEXO_III ou IV", "tipo": "SERVICO_GERAL"},
            {"codigo": "7420-0/04", "descricao": "Filmagem de festas e eventos", "anexo_sn": "ANEXO_III", "tipo": "SERVICO_EVENTO"},
        ],
    }
}

LEIS_REFERENCIA = [
    {
        "codigo": "LC 214/2025 — Art. 139 & Anexo X",
        "tema": "Eventos, Feiras e Cenografia (-60% CBS/IBS)",
        "resumo_direto": "Serviços e bens ligados a feiras de negócios, congressos e exposições (cClassTrib 200039) pagam 60% menos CBS e IBS: a alíquota cai de ~26,5% para ~10,6%.",
        "impacto_3m": "É a maior economia da Reforma para a 3M. Exige que o serviço/NBS esteja listado no Anexo X e vinculado ao evento/feira na NFS-e."
    },
    {
        "codigo": "LC 214/2025 — Arts. 4º e 5º vs. Súmula Vinculante 31 STF",
        "tema": "Locação de Bens Móveis (Palcos, Stands e Móveis)",
        "resumo_direto": "HOJE (até 2032): Locação pura sem mão de obra NÃO paga ISS (Súmula 31 STF). NA REFORMA (2027-2033): Passa a pagar CBS e IBS normalmente (~26,5% ou -60% se dentro do pacote Anexo X).",
        "impacto_3m": "Até 2032, sempre separe a fatura de locação da nota de serviço para não pagar ISS à toa. Em 2033, locação fora de eventos pagará IVA cheio."
    },
    {
        "codigo": "LC 214/2025 — Art. 47 (Caput, § 2º e § 9º) & Art. 57",
        "tema": "Imposto a Abater (Créditos de Fornecedores)",
        "resumo_direto": "No Regime Regular/Híbrido, você abate 100% do CBS/IBS destacado e pago nas notas de compra (madeira, ferro, tinta, frete, locação, energia). Fornecedor Simples Puro só gera crédito do valor efetivo do DAS (§ 9º). Uso e consumo pessoal não gera crédito (Art. 57).",
        "impacto_3m": "Fornecedor informal sem NF gera R$ 0 de crédito. Comprar de quem destaca CBS/IBS reduz diretamente o guia a pagar."
    },
    {
        "codigo": "LC 214/2025 — Art. 41, § 3º",
        "tema": "Simples Híbrido (CBS/IBS por fora do DAS)",
        "resumo_direto": "A partir de 2027, a empresa do Simples pode pagar IRPJ/CSLL/CPP no DAS reduzido e apurar CBS/IBS no regime normal para aproveitar créditos de compras e transferir 100% de crédito aos clientes PJ.",
        "impacto_3m": "Vence quando a 3M tem muitos gastos com materiais/fornecedores com NF ou quando clientes grandes (B2B) exigem crédito cheio."
    },
    {
        "codigo": "LC 214/2025 — Art. 26 & Art. 169 + LC 123/2006 Art. 18-B",
        "tema": "Contratação de Terceirizado MEI",
        "resumo_direto": "MEI não destaca CBS/IBS, logo NÃO gera crédito de imposto a abater (exceto frete autônomo, Art. 169). ALERTA: Se contratar MEI para pintura, elétrica, alvenaria ou carpintaria, a lei exige pagar 20% de INSS patronal por fora (LC 123/06, Art. 18-B, § 1º).",
        "impacto_3m": "Bom para formalizar montador/promotor de eventos (sem vínculo CLT), mas cuidado com pintura/elétrica e saiba que não abate CBS/IBS."
    },
    {
        "codigo": "Lei 8.212/91 Art. 22 + RIR/2018 Art. 311 + CLT Art. 3º",
        "tema": "Terceirizados Informais (Sem Nota Fiscal)",
        "resumo_direto": "Pagamento informal gera ZERO crédito de CBS/IBS, ZERO dedução de IRPJ/CSLL no Lucro Real (Art. 311), NÃO conta para Fator R e cria risco de cobrança retroativa de ~27,8% de INSS patronal + FGTS + multa de 75% a 150%.",
        "impacto_3m": "Na prática, o barato sai caro: além do risco trabalhista, a empresa perde 10,6% a 26,5% de crédito de IVA que teria com um PJ formal."
    },
    {
        "codigo": "LC 123/2006 — Art. 3º, § 4º & Art. 18 (§§ 4º, 5º-A, 5º-B, 5º-C)",
        "tema": "Regras do Simples Nacional e Limite dos 2 CNPJs",
        "resumo_direto": "8230-0/01 (Eventos) e Locação (7739-0/03) ficam no Anexo III sem Fator R. Venda de móveis (4754-7/01) fica no Anexo I. Sócios em comum ou >10% em empresas do mesmo ramo somam o faturamento para o teto de R$ 4,8M.",
        "impacto_3m": "Os dois CNPJs da 3M têm sócios administradores diferentes (Aline e Daniel), mas devem manter operação, caixa e contratos realmente independentes."
    },
    {
        "codigo": "Leis 9.718/98, 10.637/02, 10.833/03 & LC 116/03",
        "tema": "Lucro Presumido e Lucro Real (Transição 2026)",
        "resumo_direto": "Em 2026, Presumido paga PIS/COFINS 3,65% cumulativo (sem crédito) + IRPJ/CSLL presumido (7,68% serviço / 2,28% venda) + ISS/ICMS. Lucro Real paga PIS/COFINS 9,25% (com crédito de insumos) + 34% IRPJ/CSLL sobre lucro contábil real.",
        "impacto_3m": "A partir de 01/01/2027, PIS e COFINS acabam e entra a CBS (8,8%); até 2032 o ISS e o ICMS vão caindo gradualmente."
    }
]


def calc_aliquota_efetiva_sn(anexo: str, rbt12: float) -> Dict[str, float]:
    """Calcula a alíquota efetiva oficial do Simples Nacional (LC 123/2006, Art. 18)."""
    rbt = max(float(rbt12 or 180000.0), 1.0)
    faixas = ANEXOS_SIMPLES.get(anexo, ANEXOS_SIMPLES["ANEXO_III"])
    escolhida = faixas[-1]
    for f in faixas:
        if rbt <= f[0]:
            escolhida = f
            break
    limite, aliq_nom, deducao, pct_iss_icms = escolhida
    aliq_efetiva = max(0.0, ((rbt * aliq_nom) - deducao) / rbt)
    return {
        "aliq_nominal_pct": r2(aliq_nom * 100),
        "deducao_brl": r2(deducao),
        "aliq_efetiva_pct": r2(aliq_efetiva * 100),
        "pct_iss_ou_icms_no_das": pct_iss_icms,
    }


def fator_transicao_ano(ano: int) -> Dict[str, float]:
    """
    Retorna as alíquotas de transição oficiais da EC 132/2023 e LC 214/2025:
    - 2026: Sistema Atual pleno (CBS 0,9% e IBS 0,1% são meramente teste/compensáveis).
    - 2027-2028: Extinção PIS/COFINS; entrada CBS cheia (8,8%); ISS/ICMS ainda em 100%.
    - 2029-2032: Redução progressiva ISS/ICMS (90%, 80%, 70%, 60%) e entrada progressiva IBS.
    - 2033: IVA Dual pleno (CBS 8,8% + IBS 17,7% = 26,5%; ISS/ICMS/PIS/COFINS extintos).
    """
    if ano <= 2026:
        return {"cbs_pct": 0.0, "ibs_pct": 0.0, "peso_pis_cofins": 1.0, "peso_iss_icms": 1.0, "hibrido_disponivel": False}
    if ano in (2027, 2028):
        return {"cbs_pct": 8.8, "ibs_pct": 0.1, "peso_pis_cofins": 0.0, "peso_iss_icms": 1.0, "hibrido_disponivel": True}
    if ano == 2029:
        return {"cbs_pct": 8.8, "ibs_pct": 1.77, "peso_pis_cofins": 0.0, "peso_iss_icms": 0.9, "hibrido_disponivel": True}
    if ano == 2030:
        return {"cbs_pct": 8.8, "ibs_pct": 3.54, "peso_pis_cofins": 0.0, "peso_iss_icms": 0.8, "hibrido_disponivel": True}
    if ano == 2031:
        return {"cbs_pct": 8.8, "ibs_pct": 5.31, "peso_pis_cofins": 0.0, "peso_iss_icms": 0.7, "hibrido_disponivel": True}
    if ano == 2032:
        return {"cbs_pct": 8.8, "ibs_pct": 7.08, "peso_pis_cofins": 0.0, "peso_iss_icms": 0.6, "hibrido_disponivel": True}
    return {"cbs_pct": 8.8, "ibs_pct": 17.7, "peso_pis_cofins": 0.0, "peso_iss_icms": 0.0, "hibrido_disponivel": True}


def calcular_nota_saida(nota: Dict[str, Any], empresa: Dict[str, Any], ano: int, rbt12: float, fator_r_pct: float = 10.0) -> Dict[str, Any]:
    """
    Calcula o imposto bruto devido de UMA nota de saída (Serviço Evento Anexo X, Serviço Geral, Locação ou Venda)
    em todos os regimes: Simples Puro, Simples Híbrido, Lucro Presumido e Lucro Real (tributos s/ faturamento).
    """
    valor = float(nota.get("valor", 0))
    tipo = nota.get("tipo_operacao", "SERVICO_EVENTO")
    # Tipos: SERVICO_EVENTO, SERVICO_GERAL, SERVICO_FATOR_R, LOCACAO, VENDA
    trans = fator_transicao_ano(ano)

    iss_pct = float(nota.get("iss_pct") if nota.get("iss_pct") is not None else (
        empresa["iss_eventos_pct"] if tipo == "SERVICO_EVENTO" else empresa["iss_padrao_pct"]
    ))
    icms_pct = float(nota.get("icms_pct") if nota.get("icms_pct") is not None else empresa["icms_padrao_pct"])

    # 1. Definir Anexo do Simples Nacional (LC 123/2006)
    if tipo == "VENDA":
        anexo = "ANEXO_I"
        deduz_iss_sn = False
    elif tipo == "LOCACAO":
        anexo = "ANEXO_III"
        deduz_iss_sn = True  # Súmula Vinculante 31 STF + LC 123/2006 Art. 18 § 5º-A
    elif tipo == "SERVICO_FATOR_R":
        anexo = "ANEXO_III" if fator_r_pct >= 28.0 else "ANEXO_V"
        deduz_iss_sn = False
    else:
        anexo = "ANEXO_III"
        deduz_iss_sn = False

    sn_info = calc_aliquota_efetiva_sn(anexo, rbt12)
    aliq_sn_puro = sn_info["aliq_efetiva_pct"] / 100.0
    if deduz_iss_sn and trans["peso_iss_icms"] > 0:
        # Remove a parcela do ISS do DAS na locação pura de bens móveis (enquanto ISS existir)
        parcela_iss = sn_info["pct_iss_ou_icms_no_das"] * trans["peso_iss_icms"]
        aliq_sn_puro = aliq_sn_puro * (1.0 - parcela_iss)

    imposto_sn_puro = r2(valor * aliq_sn_puro)

    # 2. Alíquota IVA Dual (CBS + IBS) aplicável no Simples Híbrido / Presumido / Real
    # Anexo X (Art. 139 LC 214/2025): Redução de 60% para eventos/feiras/exposições (cClassTrib 200039)
    elegivel_anexo_x = bool(nota.get("elegivel_anexo_x", tipo == "SERVICO_EVENTO"))
    reducao_iva = 0.60 if elegivel_anexo_x else 0.0

    cbs_efetiva_pct = trans["cbs_pct"] * (1.0 - reducao_iva)
    ibs_efetiva_pct = trans["ibs_pct"] * (1.0 - reducao_iva)
    iva_total_pct = cbs_efetiva_pct + ibs_efetiva_pct

    debito_cbs = r2(valor * (cbs_efetiva_pct / 100.0))
    debito_ibs = r2(valor * (ibs_efetiva_pct / 100.0))
    debito_iva = r2(debito_cbs + debito_ibs)

    # 3. Simples Híbrido (disponível >= 2027): DAS Residual + Débito IVA (créditos descontados depois no consolidado)
    if trans["hibrido_disponivel"]:
        fator_residual = 1.0 - PARCELA_CONSUMO_NO_DAS.get(anexo, 0.49)
        das_residual = r2(valor * (sn_info["aliq_efetiva_pct"] / 100.0) * fator_residual)
    else:
        das_residual = imposto_sn_puro

    # 4. Lucro Presumido (IRPJ 15% sobre presunção + CSLL 9% sobre presunção + PIS/COFINS 3.65% + ISS/ICMS)
    if tipo == "VENDA":
        # Presunção IRPJ 8% -> 1.2%; CSLL 12% -> 1.08%
        irpj_csll_pres = r2(valor * 0.0228)
        iss_ou_icms = r2(valor * (icms_pct / 100.0) * trans["peso_iss_icms"])
    elif tipo == "LOCACAO":
        # Presunção 32% -> IRPJ 4.8% + CSLL 2.88% = 7.68%; ISS = ZERO (Súmula Vinculante 31 STF)
        irpj_csll_pres = r2(valor * 0.0768)
        iss_ou_icms = 0.0
    else:
        # Serviço: Presunção 32% -> IRPJ 4.8% + CSLL 2.88% = 7.68% + ISS
        irpj_csll_pres = r2(valor * 0.0768)
        iss_ou_icms = r2(valor * (iss_pct / 100.0) * trans["peso_iss_icms"])

    # Sublimite do Simples Nacional (LC 123/2006, Art. 13-A): acima de R$ 3,6M/ano, ISS e ICMS são pagos por fora do DAS!
    if rbt12 > 3600000.0 and trans["peso_iss_icms"] > 0:
        imposto_sn_puro = r2(imposto_sn_puro + iss_ou_icms)
        if trans["hibrido_disponivel"]:
            das_residual = r2(das_residual + iss_ou_icms)

    pis_cofins_pres = r2(valor * 0.0365 * trans["peso_pis_cofins"])
    total_presumido_bruto = r2(irpj_csll_pres + pis_cofins_pres + iss_ou_icms + debito_iva)

    # 5. Lucro Real (Débitos de consumo sobre receita: PIS/COFINS 9.25% em 2026 + ISS/ICMS + IVA)
    # IRPJ/CSLL (34%) são calculados no consolidado sobre (Receitas - Despesas Dedutíveis)!
    pis_cofins_real_deb = r2(valor * 0.0925 * trans["peso_pis_cofins"])
    consumo_real_bruto = r2(pis_cofins_real_deb + iss_ou_icms + debito_iva)

    return {
        "valor": r2(valor),
        "anexo_sn": anexo,
        "aliq_sn_efetiva_pct": r2(aliq_sn_puro * 100),
        "deduz_iss_sn": deduz_iss_sn,
        "elegivel_anexo_x": elegivel_anexo_x,
        "reducao_iva_pct": r2(reducao_iva * 100),
        "iva_efetivo_pct": r2(iva_total_pct),
        "simples_puro": imposto_sn_puro,
        "simples_hibrido_das_residual": das_residual,
        "debito_cbs": debito_cbs,
        "debito_ibs": debito_ibs,
        "debito_iva": debito_iva,
        "presumido_irpj_csll": irpj_csll_pres,
        "presumido_pis_cofins": pis_cofins_pres,
        "iss_ou_icms_bruto": iss_ou_icms,
        "presumido_total_bruto": total_presumido_bruto,
        "real_pis_cofins_debito": pis_cofins_real_deb,
        "real_consumo_bruto": consumo_real_bruto,
    }


def calcular_credito_entrada(entrada: Dict[str, Any], ano: int) -> Dict[str, Any]:
    """
    Calcula o imposto a abater (créditos) e o risco previdenciário/trabalhista de uma nota de fornecedor ou terceirizado.
    """
    valor = float(entrada.get("valor", 0))
    tipo_forn = entrada.get("tipo_fornecedor", "REGIME_REGULAR")
    # Tipos: REGIME_REGULAR, SIMPLES_PURO, MEI, INFORMAL
    categoria = entrada.get("categoria", "INSUMOS")
    # Categorias: INSUMOS, MERCADORIA_REVENDA, SERVICO_PJ, LOCACAO_EQUIP, TERCEIRIZADO_OBRA_MEI, TERCEIRIZADO_EVENTO
    trans = fator_transicao_ano(ano)
    aliq_iva_forn = float(entrada.get("aliquota_iva_nota", 26.5)) / 100.0
    aliq_das_forn = float(entrada.get("aliquota_das_fornecedor", 3.0)) / 100.0
    icms_nota_pct = float(entrada.get("icms_nota_pct", 18.0)) / 100.0

    # Créditos de IVA (CBS + IBS) na Reforma (2027+)
    credito_cbs = 0.0
    credito_ibs = 0.0
    credito_pis_cofins_real = 0.0
    credito_icms = 0.0
    despesa_dedutivel_real = False
    inss_patronal_mei_obra = 0.0
    risco_informal_passivo = 0.0
    alerta_legal = ""

    if tipo_forn == "REGIME_REGULAR":
        despesa_dedutivel_real = True
        if ano <= 2026:
            # 2026: PIS/COFINS 9.25% no Lucro Real (Leis 10.637/02 e 10.833/03)
            credito_pis_cofins_real = r2(valor * 0.0925)
            if categoria == "MERCADORIA_REVENDA":
                credito_icms = r2(valor * icms_nota_pct)
            alerta_legal = "Crédito pleno de PIS/COFINS (9,25%) no Lucro Real + dedução de 34% IRPJ/CSLL (Leis 10.637/02, 10.833/03 e RIR/2018)."
        else:
            # 2027+: Proporcional ao ano de transição (CBS 8.8% + IBS gradual)
            credito_cbs = r2(valor * aliq_iva_forn * (trans["cbs_pct"] / 26.5))
            credito_ibs = r2(valor * aliq_iva_forn * (trans["ibs_pct"] / 26.5))
            if categoria == "MERCADORIA_REVENDA":
                credito_icms = r2(valor * icms_nota_pct * trans["peso_iss_icms"])
            alerta_legal = "Abate 100% do CBS/IBS destacado e pago pelo fornecedor (LC 214/2025, Art. 47) no Simples Híbrido, Presumido ou Real."

    elif tipo_forn == "SIMPLES_PURO":
        despesa_dedutivel_real = True
        if ano <= 2026:
            # No Lucro Real, crédito limitado ou discutível em serviços; em mercadoria ICMS DAS (~2% a 3.5%)
            if categoria == "MERCADORIA_REVENDA":
                credito_icms = r2(valor * 0.025)
            alerta_legal = "Fornecedor do Simples Puro não destaca PIS/COFINS integral; em mercadorias transfere apenas o ICMS do DAS (LC 123/06, Art. 23)."
        else:
            # LC 214/2025, Art. 47, § 9º: crédito limitado ao efetivamente recolhido no DAS
            credito_total_sn = r2(valor * aliq_das_forn)
            peso_cbs = trans["cbs_pct"] / max(trans["cbs_pct"] + trans["ibs_pct"], 0.01)
            credito_cbs = r2(credito_total_sn * peso_cbs)
            credito_ibs = r2(credito_total_sn * (1.0 - peso_cbs))
            alerta_legal = "LC 214/2025, Art. 47, § 9º: Fornecedor do Simples Puro só gera crédito equivalente ao valor efetivo de CBS/IBS pago dentro do DAS."

    elif tipo_forn == "MEI":
        despesa_dedutivel_real = True  # NFS-e de MEI é despesa dedutível no Lucro Real!
        if categoria == "TERCEIRIZADO_OBRA_MEI":
            # LC 123/2006 Art. 18-B § 1º: pintura, elétrica, hidráulica, alvenaria, carpintaria = 20% INSS patronal obrigatório!
            inss_patronal_mei_obra = r2(valor * 0.20)
            alerta_legal = "ALERTA LC 123/2006, Art. 18-B, § 1º: MEI em pintura/elétrica/carpintaria/alvenaria exige recolhimento de 20% de INSS patronal pela contratante! Zero crédito de CBS/IBS (Art. 26 LC 214/2025)."
        else:
            alerta_legal = "LC 214/2025, Art. 26 e 47: MEI não destaca CBS/IBS (zero crédito de IVA), mas a NFS-e é 100% dedutível no Lucro Real (economia ~34% IRPJ/CSLL)."

    elif tipo_forn == "INFORMAL":
        despesa_dedutivel_real = False  # RIR/2018 Art. 311: Sem NF não deduz!
        # Passivo oculto: 20% INSS patronal + 2% RAT + 5.8% Terceiros + 8% FGTS = 35.8% base (estimativa conservadora 27.8% previdenciário)
        risco_informal_passivo = r2(valor * 0.278)
        alerta_legal = "CRÍTICO: Terceirizado informal gera ZERO crédito de CBS/IBS (Art. 47 LC 214/2025), ZERO dedução no Lucro Real (Art. 311 RIR/2018) e risco de ~27,8% INSS patronal + multa 75%–150% (Lei 8.212/91 Art. 22)."

    credito_iva_total = r2(credito_cbs + credito_ibs)
    economia_irpj_csll_real = r2(valor * 0.34) if despesa_dedutivel_real else 0.0

    return {
        "valor": r2(valor),
        "tipo_fornecedor": tipo_forn,
        "categoria": categoria,
        "credito_cbs": credito_cbs,
        "credito_ibs": credito_ibs,
        "credito_iva_total": credito_iva_total,
        "credito_pis_cofins_real": credito_pis_cofins_real,
        "credito_icms": credito_icms,
        "despesa_dedutivel_real": despesa_dedutivel_real,
        "economia_irpj_csll_real": economia_irpj_csll_real,
        "inss_patronal_mei_obra": inss_patronal_mei_obra,
        "risco_informal_passivo": risco_informal_passivo,
        "alerta_legal": alerta_legal,
    }


def consolidar_estrategia(
    saidas: List[Dict[str, Any]],
    entradas: List[Dict[str, Any]],
    empresa_cnpj: str,
    ano: int,
    rbt12: float,
    folha_clt_mensal: float = 0.0,
    outras_despesas_dedutiveis: float = 0.0,
) -> Dict[str, Any]:
    """
    Consolida todas as notas de saída e entrada, apura o imposto líquido a pagar nos 4 regimes,
    gera o ranking do menor imposto e recomenda a estratégia para a empresa e para os terceirizados informais.
    """
    empresa = EMPRESAS_3M.get(empresa_cnpj, EMPRESAS_3M["11711501000100"])
    trans = fator_transicao_ano(ano)

    faturamento_total = sum(float(n.get("valor", 0)) for n in saidas)
    fator_r_pct = (folha_clt_mensal / faturamento_total * 100.0) if faturamento_total > 0 else 0.0

    saidas_calc = []
    tot_sn_puro = 0.0
    tot_sn_hib_das = 0.0
    tot_deb_iva = 0.0
    tot_pres_bruto = 0.0
    tot_real_pis_cof_deb = 0.0
    tot_iss_icms_bruto = 0.0

    fat_eventos = 0.0
    fat_locacao = 0.0
    fat_venda = 0.0
    fat_outros = 0.0

    for n in saidas:
        c = calcular_nota_saida(n, empresa, ano, rbt12, fator_r_pct)
        saidas_calc.append({**n, **c})
        tot_sn_puro += c["simples_puro"]
        tot_sn_hib_das += c["simples_hibrido_das_residual"]
        tot_deb_iva += c["debito_iva"]
        tot_pres_bruto += c["presumido_total_bruto"]
        tot_real_pis_cof_deb += c["real_pis_cofins_debito"]
        tot_iss_icms_bruto += c["iss_ou_icms_bruto"]

        t = n.get("tipo_operacao", "SERVICO_EVENTO")
        if t == "SERVICO_EVENTO":
            fat_eventos += c["valor"]
        elif t == "LOCACAO":
            fat_locacao += c["valor"]
        elif t == "VENDA":
            fat_venda += c["valor"]
        else:
            fat_outros += c["valor"]

    entradas_calc = []
    tot_compras = 0.0
    tot_cred_iva = 0.0
    tot_cred_pis_cof = 0.0
    tot_cred_icms = 0.0
    tot_desp_dedutivel = 0.0
    tot_inss_mei_obra = 0.0
    tot_informal = 0.0
    tot_risco_informal = 0.0

    for e in entradas:
        c = calcular_credito_entrada(e, ano)
        entradas_calc.append({**e, **c})
        tot_compras += c["valor"]
        tot_cred_iva += c["credito_iva_total"]
        tot_cred_pis_cof += c["credito_pis_cofins_real"]
        tot_cred_icms += c["credito_icms"]
        if c["despesa_dedutivel_real"]:
            tot_desp_dedutivel += c["valor"]
        tot_inss_mei_obra += c["inss_patronal_mei_obra"]
        if e.get("tipo_fornecedor") == "INFORMAL":
            tot_informal += c["valor"]
            tot_risco_informal += c["risco_informal_passivo"]

    # INSS Patronal sobre folha CLT (Presumido e Real pagam ~27.8% sobre folha; Anexo III Simples já inclui CPP no DAS!)
    inss_folha_pres_real = r2(folha_clt_mensal * 0.278)

    # 1) SIMPLES NACIONAL PURO (DAS)
    imposto_simples_puro = r2(tot_sn_puro + tot_inss_mei_obra)

    # 2) SIMPLES NACIONAL HÍBRIDO (DAS Residual + IVA líquido) — só a partir de 2027
    iva_liquido_hib = max(0.0, r2(tot_deb_iva - tot_cred_iva))
    credito_iva_saldo_credor = max(0.0, r2(tot_cred_iva - tot_deb_iva))
    imposto_simples_hibrido = r2(tot_sn_hib_das + iva_liquido_hib + tot_inss_mei_obra) if trans["hibrido_disponivel"] else None

    # 3) LUCRO PRESUMIDO (Abate ICMS de revenda + créditos de IVA na reforma + soma INSS patronal da folha)
    # Obs: no Presumido em 2026 PIS/COFINS é cumulativo (não abate entradas!). Na Reforma (2027+), abate créditos de IVA!
    pres_liquido_consumo = max(0.0, r2(tot_pres_bruto - tot_cred_iva - tot_cred_icms))
    imposto_lucro_presumido = r2(pres_liquido_consumo + inss_folha_pres_real + tot_inss_mei_obra)

    # 4) LUCRO REAL (PIS/COFINS líquido + ICMS/ISS líquido + IVA líquido + 34% IRPJ/CSLL sobre LAIR real + INSS folha)
    pis_cof_real_liq = max(0.0, r2(tot_real_pis_cof_deb - tot_cred_pis_cof))
    iss_icms_real_liq = max(0.0, r2(tot_iss_icms_bruto - tot_cred_icms))
    iva_real_liq = max(0.0, r2(tot_deb_iva - tot_cred_iva))
    tributos_consumo_real = r2(pis_cof_real_liq + iss_icms_real_liq + iva_real_liq)
    # LAIR aproximado = Faturamento líquido de impostos sobre faturamento - despesas dedutíveis - folha - INSS folha - outras despesas
    # Para efeito comparativo direto, despesas dedutíveis + folha + outras despesas reduzem o lucro tributável:
    lucro_antes_ir = max(
        0.0,
        faturamento_total - tributos_consumo_real - tot_desp_dedutivel - folha_clt_mensal - inss_folha_pres_real - tot_inss_mei_obra - outras_despesas_dedutiveis
    )
    # IRPJ 15% + Adicional 10% sobre o que exceder R$ 20.000/mês + CSLL 9%
    irpj_real = r2(lucro_antes_ir * 0.15 + max(0.0, lucro_antes_ir - 20000.0) * 0.10)
    csll_real = r2(lucro_antes_ir * 0.09)
    imposto_lucro_real = r2(tributos_consumo_real + irpj_real + csll_real + inss_folha_pres_real + tot_inss_mei_obra)

    # Ranking dos regimes
    opcoes = [
        {
            "regime": "Simples Nacional Puro (DAS)",
            "codigo": "SIMPLES_PURO",
            "imposto_total": imposto_simples_puro,
            "carga_efetiva_pct": r2((imposto_simples_puro / faturamento_total * 100.0) if faturamento_total else 0.0),
            "detalhe": "Recolhe tudo na guia única DAS (Anexo III sem ISS na locação até 2032). Não aproveita créditos de compras e transfere crédito limitado no B2B.",
            "base_legal": "LC 123/2006, Art. 18 + Súmula Vinculante 31 STF"
        },
        {
            "regime": "Lucro Presumido",
            "codigo": "LUCRO_PRESUMIDO",
            "imposto_total": imposto_lucro_presumido,
            "carga_efetiva_pct": r2((imposto_lucro_presumido / faturamento_total * 100.0) if faturamento_total else 0.0),
            "detalhe": "Presunção 32% serviço / 8% venda. Em 2026 locação pura paga só 11,33% (sem ISS). Na Reforma abate créditos de CBS/IBS.",
            "base_legal": "Leis 9.249/95, 9.718/98, Súmula 31 STF, LC 214/2025 Art. 47"
        },
        {
            "regime": "Lucro Real",
            "codigo": "LUCRO_REAL",
            "imposto_total": imposto_lucro_real,
            "carga_efetiva_pct": r2((imposto_lucro_real / faturamento_total * 100.0) if faturamento_total else 0.0),
            "detalhe": f"IRPJ/CSLL (34%) só sobre o lucro contábil real (Lucro apurado: R$ {r2(lucro_antes_ir):,.2f}). Abate PIS/COFINS 9,25% (2026) e CBS/IBS cheio (2027+), mas exige notas fiscais de tudo!",
            "base_legal": "Leis 10.637/02, 10.833/03, RIR/2018 Art. 311, LC 214/2025 Art. 47"
        },
    ]
    if imposto_simples_hibrido is not None:
        opcoes.append({
            "regime": "Simples Nacional Híbrido (CBS/IBS por fora)",
            "codigo": "SIMPLES_HIBRIDO",
            "imposto_total": imposto_simples_hibrido,
            "carga_efetiva_pct": r2((imposto_simples_hibrido / faturamento_total * 100.0) if faturamento_total else 0.0),
            "detalhe": "Mantém IRPJ/CSLL/CPP no DAS reduzido e apura CBS/IBS no Regime Regular (Anexo X -60% em eventos + crédito pleno de compras + transfere crédito total B2B).",
            "base_legal": "LC 214/2025, Art. 41, § 3º, Art. 47 e Art. 139 (Anexo X)"
        })

    opcoes_ordenadas = sorted(opcoes, key=lambda x: x["imposto_total"])
    melhor = opcoes_ordenadas[0]
    pior = opcoes_ordenadas[-1]
    economia_potencial = r2(pior["imposto_total"] - melhor["imposto_total"])

    # Simulador de Formalização dos Terceirizados Informais
    # Se formalizar os informais como PJ Regime Regular / Simples Híbrido (ou MEI promotor de eventos)
    # 1. Como PJ Simples/Regular com NF: gera crédito de CBS/IBS (2027+) e dedução 34% no Lucro Real (2026+)
    taxa_credito_pj_regular = (trans["cbs_pct"] + trans["ibs_pct"]) / 100.0 if ano >= 2027 else 0.0925
    credito_perdido_iva_ou_piscof = r2(tot_informal * taxa_credito_pj_regular)
    deducao_perdida_irpj_csll = r2(tot_informal * 0.34)
    economia_fiscal_formalizando_real = r2(credito_perdido_iva_ou_piscof + deducao_perdida_irpj_csll)

    # Recomendações estratégicas personalizadas
    estrategias = []
    if ano <= 2026 and fat_locacao > 0:
        economia_iss_loc = r2(fat_locacao * (empresa["iss_padrao_pct"] / 100.0))
        estrategias.append({
            "titulo": "Segregar Fatura de Locação Pura vs. Serviço de Montagem",
            "economia_estimada": economia_iss_loc,
            "urgencia": "ALTA — AÇÃO IMEDIATA",
            "o_que_fazer": f"Emita Fatura de Locação separada da NFS-e de montagem para os R$ {fat_locacao:,.2f} de locação de palcos/stands/móveis. Sem essa separação, o município cobra ISS de {empresa['iss_padrao_pct']}% sem necessidade.",
            "base_legal": "Súmula Vinculante 31 do STF e LC 123/2006, Art. 18, § 5º-A"
        })
    if ano >= 2027 and fat_eventos > 0:
        economia_anexo_x = r2(fat_eventos * ((trans["cbs_pct"] + trans["ibs_pct"]) / 100.0) * 0.60)
        estrategias.append({
            "titulo": "Aplicar Redução de 60% do Anexo X em Feiras e Eventos (cClassTrib 200039)",
            "economia_estimada": economia_anexo_x,
            "urgencia": "OBRIGATÓRIO NA REFORMA",
            "o_que_fazer": f"Nos R$ {fat_eventos:,.2f} de organização/cenografia de feiras e exposições, classifique na NFS-e com cClassTrib 200039 (Anexo X). A alíquota de CBS+IBS cai em 60%!",
            "base_legal": "LC 214/2025, Art. 139, incisos V e VI (Anexo X)"
        })
    if tot_informal > 0:
        estrategias.append({
            "titulo": "Plano de Formalização dos Terceirizados Informais (MEI Eventos / PJ)",
            "economia_estimada": credito_perdido_iva_ou_piscof if ano >= 2027 else deducao_perdida_irpj_csll,
            "urgencia": "RISCO TRABALHISTA & PERDA DE CRÉDITO",
            "o_que_fazer": f"Você lançou R$ {tot_informal:,.2f} em terceirizados informais. Isso gera R$ 0,00 de crédito fiscal e R$ {tot_risco_informal:,.2f}/mês em passivo previdenciário oculto. Formalizar montadores como MEI (CNAE 8230-0/01 Promotor de Eventos, sem INSS patronal do Art. 18-B) ou cooperativa/PJ com NF elimina o risco; no Regime Regular/Híbrido, contratar PJ com destaque de CBS/IBS recupera R$ {credito_perdido_iva_ou_piscof:,.2f} direto no imposto!",
            "base_legal": "LC 214/2025 Art. 47, Lei 8.212/91 Art. 22, RIR/2018 Art. 311 e LC 123/06 Art. 18-B"
        })
    estrategias.append({
        "titulo": "Estratégia Inteligente entre os 2 CNPJs (São Paulo/SP vs. Jarinu/SP)",
        "economia_estimada": r2(fat_outros * 0.03),
        "urgencia": "PLANEJAMENTO SOCIETÁRIO",
        "o_que_fazer": "Aline Eventos (SP) tem ISS padrão de até 5%, enquanto 3M Cenografia (Jarinu) opera com ISS de 2% em serviços locais e tem CNAEs de acabamento/marketing. Além disso, a partir de 2027 um CNPJ pode ficar no Simples Puro (para clientes finais/sem exigência de crédito e locação) e o outro no Simples Híbrido ou Lucro Presumido/Real (para clientes PJ corporativos que exigem crédito cheio e projetos com alto custo de materiais!). Atenção: manter administração, contas e contratos independentes.",
        "base_legal": "LC 123/2006 Art. 3º, § 4º; LC 116/2003 Art. 3º; LC 214/2025 Art. 41, § 3º"
    })

    return {
        "empresa": empresa,
        "ano": ano,
        "rbt12": r2(rbt12),
        "faturamento_total": r2(faturamento_total),
        "fator_r_pct": r2(fator_r_pct),
        "resumo_faturamento": {
            "eventos_anexo_x": r2(fat_eventos),
            "locacao_bens_moveis": r2(fat_locacao),
            "venda_produtos": r2(fat_venda),
            "outros_servicos": r2(fat_outros),
        },
        "resumo_entradas": {
            "total_compras_fornecedores": r2(tot_compras),
            "total_terceirizados_informais": r2(tot_informal),
            "credito_iva_a_abater": r2(tot_cred_iva),
            "saldo_credor_iva": credito_iva_saldo_credor,
            "credito_pis_cofins_real_2026": r2(tot_cred_pis_cof),
            "credito_icms_mercadorias": r2(tot_cred_icms),
            "inss_patronal_mei_obra": r2(tot_inss_mei_obra),
            "risco_passivo_informal": r2(tot_risco_informal),
            "credito_perdido_por_informalidade": credito_perdido_iva_ou_piscof,
            "deducao_perdida_irpj_csll_real": deducao_perdida_irpj_csll,
            "economia_fiscal_formalizando_real": economia_fiscal_formalizando_real,
        },
        "detalhes_regimes": {
            "simples_puro": imposto_simples_puro,
            "simples_hibrido": imposto_simples_hibrido,
            "simples_hibrido_das_residual": r2(tot_sn_hib_das),
            "simples_hibrido_iva_liquido": iva_liquido_hib,
            "lucro_presumido": imposto_lucro_presumido,
            "lucro_real": imposto_lucro_real,
            "lucro_real_lair": r2(lucro_antes_ir),
            "lucro_real_irpj_csll": r2(irpj_real + csll_real),
            "lucro_real_consumo_liquido": tributos_consumo_real,
            "inss_folha_pres_real": inss_folha_pres_real,
        },
        "ranking_regimes": opcoes_ordenadas,
        "melhor_regime": melhor,
        "economia_entre_melhor_e_pior": economia_potencial,
        "estrategias": estraterias_sorted(estrategias),
        "saidas_calculadas": saidas_calc,
        "entradas_calculadas": entradas_calc,
    }


def estraterias_sorted(lista: List[Dict[str, Any]]) -> List[Dict[str, Any]]:
    return sorted(lista, key=lambda x: x.get("economia_estimada", 0), reverse=True)


def simular_enquadramento_regime(
    empresa_cnpj: str = "11711501000100",
    faturamento_mensal: float = 100000.0,
    rbt12: float = 1200000.0,
    pct_eventos: float = 55.0,
    pct_locacao: float = 25.0,
    pct_venda: float = 10.0,
    pct_servicos_gerais: float = 10.0,
    pct_clientes_b2b: float = 70.0,
    compras_regime_regular: float = 28000.0,
    compras_simples_puro: float = 7000.0,
    terceirizados_informais: float = 14000.0,
    folha_clt_mensal: float = 12000.0,
    outras_despesas_dedutiveis: float = 8000.0,
) -> Dict[str, Any]:
    """
    Calcula o enquadramento ideal de regime tributário (Simples Nacional Puro vs. Simples Híbrido
    vs. Lucro Presumido vs. Lucro Real) a partir do faturamento e estrutura de custos da empresa,
    incluindo a linha do tempo completa da transição tributária (2026, 2027, 2029, 2031, 2033).
    """
    empresa = EMPRESAS_3M.get(empresa_cnpj, EMPRESAS_3M["11711501000100"])
    fat = max(float(faturamento_mensal or 0), 1.0)
    rbt = max(float(rbt12 or (fat * 12.0)), 1.0)

    # Normalizar percentuais de mix de faturamento para somar 100%
    soma_pct = max(pct_eventos + pct_locacao + pct_venda + pct_servicos_gerais, 1.0)
    p_ev = pct_eventos / soma_pct
    p_loc = pct_locacao / soma_pct
    p_vnd = pct_venda / soma_pct
    p_ger = pct_servicos_gerais / soma_pct

    saidas_virtuais = []
    if p_ev > 0:
        saidas_virtuais.append({"tipo_operacao": "SERVICO_EVENTO", "valor": r2(fat * p_ev), "elegivel_anexo_x": True})
    if p_loc > 0:
        saidas_virtuais.append({"tipo_operacao": "LOCACAO", "valor": r2(fat * p_loc), "elegivel_anexo_x": False})
    if p_vnd > 0:
        saidas_virtuais.append({"tipo_operacao": "VENDA", "valor": r2(fat * p_vnd), "elegivel_anexo_x": False})
    if p_ger > 0:
        saidas_virtuais.append({"tipo_operacao": "SERVICO_GERAL", "valor": r2(fat * p_ger), "elegivel_anexo_x": False})

    entradas_virtuais = []
    if compras_regime_regular > 0:
        entradas_virtuais.append({"tipo_fornecedor": "REGIME_REGULAR", "categoria": "INSUMOS", "valor": compras_regime_regular, "aliquota_iva_nota": 26.5})
    if compras_simples_puro > 0:
        entradas_virtuais.append({"tipo_fornecedor": "SIMPLES_PURO", "categoria": "INSUMOS", "valor": compras_simples_puro, "aliquota_das_fornecedor": 3.0})
    if terceirizados_informais > 0:
        entradas_virtuais.append({"tipo_fornecedor": "INFORMAL", "categoria": "TERCEIRIZADO_EVENTO", "valor": terceirizados_informais})

    excede_teto_sn = rbt > 4800000.0
    excede_sublimite_sn = rbt > 3600000.0

    anos_transicao = [2026, 2027, 2029, 2031, 2033]
    linha_tempo = []

    for ano in anos_transicao:
        res = consolidar_estrategia(
            saidas=saidas_virtuais,
            entradas=entradas_virtuais,
            empresa_cnpj=empresa_cnpj,
            ano=ano,
            rbt12=min(rbt, 4800000.0),
            folha_clt_mensal=folha_clt_mensal,
            outras_despesas_dedutiveis=outras_despesas_dedutiveis,
        )
        det = res["detalhes_regimes"]
        sn_puro = det["simples_puro"] if not excede_teto_sn else None
        sn_hib = det["simples_hibrido"] if (det["simples_hibrido"] is not None and not excede_teto_sn) else None
        pres = det["lucro_presumido"]
        real = det["lucro_real"]

        candidatos = []
        if sn_puro is not None:
            candidatos.append(("Simples Nacional Puro", sn_puro))
        if sn_hib is not None:
            candidatos.append(("Simples Nacional Híbrido", sn_hib))
        candidatos.append(("Lucro Presumido", pres))
        candidatos.append(("Lucro Real", real))
        candidatos.sort(key=lambda x: x[1])
        vencedor_nome, vencedor_val = candidatos[0]

        base_comp = sn_puro if sn_puro is not None else pres
        dif_vs_simples_presumido = r2(pres - base_comp)
        dif_vs_simples_real = r2(real - base_comp)
        dif_vs_simples_hibrido = r2(sn_hib - base_comp) if sn_hib is not None else None

        # Crédito transferido a clientes B2B (estimativa)
        trans = fator_transicao_ano(ano)
        b2b_fat = fat * (pct_clientes_b2b / 100.0)
        cred_b2b_sn_puro = r2(b2b_fat * (0.035 if ano >= 2027 else 0.02)) if not excede_teto_sn else 0.0
        aliq_media_iva = ((p_ev * 0.4 + (1.0 - p_ev)) * (trans["cbs_pct"] + trans["ibs_pct"])) / 100.0
        cred_b2b_regular = r2(b2b_fat * (aliq_media_iva if ano >= 2027 else 0.0925 * (1.0 - p_loc)))

        linha_tempo.append({
            "ano": ano,
            "cbs_pct": trans["cbs_pct"],
            "ibs_pct": trans["ibs_pct"],
            "simples_puro": sn_puro,
            "simples_hibrido": sn_hib,
            "lucro_presumido": pres,
            "lucro_real": real,
            "vencedor": vencedor_nome,
            "vencedor_valor": vencedor_val,
            "vencedor_aliquota_pct": r2(vencedor_val / fat * 100.0),
            "economia_mensal_vs_simples": r2(base_comp - vencedor_val),
            "economia_anual_vs_simples": r2((base_comp - vencedor_val) * 12.0),
            "dif_presumido_vs_simples": dif_vs_simples_presumido,
            "dif_real_vs_simples": dif_vs_simples_real,
            "dif_hibrido_vs_simples": dif_vs_simples_hibrido,
            "credito_iva_apropriado": res["resumo_entradas"]["credito_iva_a_abater"],
            "lair_lucro_real": det["lucro_real_lair"],
            "inss_folha_fora_simples": det["inss_folha_pres_real"],
            "credito_b2b_simples_puro": cred_b2b_sn_puro,
            "credito_b2b_regime_regular": cred_b2b_regular,
        })

    atual_2026 = linha_tempo[0]
    trans_2027 = linha_tempo[1]
    plena_2033 = linha_tempo[-1]

    if excede_teto_sn:
        veredito_2026 = "DESENQUADRAMENTO OBRIGATÓRIO DO SIMPLES (FATURAMENTO > R$ 4,8M)"
        acao_2026 = f"Com RBT12 de R$ {rbt:,.2f}, a empresa ultrapassa o teto legal da LC 123/2006, Art. 3º, II. Deve migrar para {atual_2026['vencedor']} (menor carga entre Presumido e Real)."
    elif atual_2026["vencedor"] == "Simples Nacional Puro":
        veredito_2026 = "MANTER NO SIMPLES NACIONAL EM 2026"
        acao_2026 = (
            f"Em 2026, permanecer no Simples Nacional Puro gera o menor imposto ({atual_2026['vencedor_aliquota_pct']}% = R$ {atual_2026['simples_puro']:,.2f}/mês). "
            f"Migrar hoje para o Lucro Presumido custaria {('+' if atual_2026['dif_presumido_vs_simples'] >= 0 else '')}R$ {atual_2026['dif_presumido_vs_simples']:,.2f}/mês e para o Lucro Real {('+' if atual_2026['dif_real_vs_simples'] >= 0 else '')}R$ {atual_2026['dif_real_vs_simples']:,.2f}/mês."
        )
    else:
        veredito_2026 = f"MIGRAR PARA {atual_2026['vencedor'].upper()} JÁ EM 2026"
        acao_2026 = (
            f"Sair do Simples Nacional para o {atual_2026['vencedor']} economiza R$ {atual_2026['economia_mensal_vs_simples']:,.2f}/mês "
            f"(R$ {atual_2026['economia_anual_vs_simples']:,.2f}/ano) considerando sua margem, folha e créditos de insumos."
        )

    alertas = []
    if excede_teto_sn:
        alertas.append({
            "nivel": "CRÍTICO",
            "titulo": "Ultrapassou o teto do Simples Nacional (R$ 4.800.000/ano)",
            "texto": "Pela LC 123/2006, Art. 3º, II e § 4º (soma de empresas com sócios em comum), a empresa não pode permanecer no Simples.",
        })
    elif excede_sublimite_sn:
        alertas.append({
            "nivel": "ATENÇÃO",
            "titulo": "Ultrapassou o sublimite estadual/municipal (R$ 3.600.000/ano)",
            "texto": "Pela LC 123/2006, Art. 13-A, entre R$ 3,6M e R$ 4,8M a empresa recolhe ISS e ICMS por fora do DAS (o que costuma tornar o Presumido/Real mais atrativo).",
        })
    if terceirizados_informais > 0:
        alertas.append({
            "nivel": "RISCO",
            "titulo": "Informais encarecem o Lucro Real e o Simples Híbrido",
            "texto": f"Os R$ {terceirizados_informais:,.2f}/mês sem NF não abatem IRPJ/CSLL (34%) no Lucro Real (RIR/2018 Art. 311) e não geram crédito de CBS/IBS (LC 214/25 Art. 47). Se formalizar esses terceirizados como PJ com NF, o Lucro Real/Híbrido fica bem mais barato!",
        })
    if folha_clt_mensal > 0:
        alertas.append({
            "nivel": "ATENÇÃO",
            "titulo": "Impacto do INSS Patronal ao sair do Simples Anexo III",
            "texto": f"No Simples Anexo III, a contribuição previdenciária patronal (CPP) está dentro do DAS. Ao migrar para Presumido ou Real, incide ~27,8% de INSS patronal sobre a folha (R$ {r2(folha_clt_mensal * 0.278):,.2f}/mês — Lei 8.212/91, Art. 22).",
        })

    return {
        "empresa": empresa,
        "faturamento_mensal": r2(fat),
        "rbt12": r2(rbt),
        "excede_teto_sn": excede_teto_sn,
        "excede_sublimite_sn": excede_sublimite_sn,
        "mix_pct": {
            "eventos_anexo_x": r2(p_ev * 100),
            "locacao": r2(p_loc * 100),
            "venda": r2(p_vnd * 100),
            "servicos_gerais": r2(p_ger * 100),
        },
        "veredito_2026": veredito_2026,
        "acao_2026": acao_2026,
        "resumo_2027_vencedor": f"{trans_2027['vencedor']} ({trans_2027['vencedor_aliquota_pct']}% | Econ. vs Simples Puro: R$ {trans_2027['economia_mensal_vs_simples']:,.2f}/mês)",
        "resumo_2033_vencedor": f"{plena_2033['vencedor']} ({plena_2033['vencedor_aliquota_pct']}% | Econ. vs Simples Puro: R$ {plena_2033['economia_mensal_vs_simples']:,.2f}/mês)",
        "linha_tempo": linha_tempo,
        "alertas": alertas,
        "base_legal": [
            "LC 123/2006 (Arts. 3º, 13-A e 18): Teto R$ 4,8M, sublimite R$ 3,6M e faixas dos Anexos I, III, IV e V.",
            "LC 214/2025 (Arts. 4º, 5º, 41 § 3º, 47 e 139 Anexo X): Simples Híbrido, créditos de compras, tributação da locação e -60% em eventos.",
            "EC 132/2023 (Arts. 125–130): Cronograma oficial de transição 2026–2033 (PIS/COFINS -> CBS; ISS/ICMS -> IBS).",
            "Lei 9.249/95, Lei 9.718/98, Leis 10.637/02 e 10.833/03, RIR/2018 Art. 311 e Lei 8.212/91 Art. 22."
        ]
    }

