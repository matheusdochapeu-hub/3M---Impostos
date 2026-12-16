/**
 * Motor Tributário Client-Side 3M Produções (espelho exato de tax_engine.py).
 * Permite rodar 100% no navegador (GitHub Pages / estático) com persistência em localStorage,
 * mantendo exatamente os mesmos cálculos e leis do backend FastAPI.
 */
(function (global) {
  const r2 = (v) => Math.round((Number(v || 0) + Number.EPSILON) * 100) / 100;

  const ANEXOS_SIMPLES = {
    ANEXO_I: [
      [180000, 0.04, 0, 0.34],
      [360000, 0.073, 5940, 0.34],
      [720000, 0.095, 13860, 0.335],
      [1800000, 0.107, 22500, 0.335],
      [3600000, 0.143, 87300, 0.335],
      [4800000, 0.19, 378000, 0],
    ],
    ANEXO_III: [
      [180000, 0.06, 0, 0.335],
      [360000, 0.112, 9360, 0.32],
      [720000, 0.135, 17640, 0.325],
      [1800000, 0.16, 35640, 0.325],
      [3600000, 0.21, 125640, 0.335],
      [4800000, 0.33, 648000, 0],
    ],
    ANEXO_IV: [
      [180000, 0.045, 0, 0.445],
      [360000, 0.09, 8100, 0.4],
      [720000, 0.102, 12420, 0.4],
      [1800000, 0.14, 39780, 0.4],
      [3600000, 0.22, 183780, 0.4],
      [4800000, 0.33, 828000, 0],
    ],
    ANEXO_V: [
      [180000, 0.155, 0, 0.14],
      [360000, 0.18, 4500, 0.17],
      [720000, 0.195, 9900, 0.19],
      [1800000, 0.205, 17100, 0.21],
      [3600000, 0.23, 62100, 0.235],
      [4800000, 0.305, 540000, 0],
    ],
  };

  const PARCELA_CONSUMO_NO_DAS = {
    ANEXO_I: 0.495,
    ANEXO_III: 0.49,
    ANEXO_IV: 0.56,
    ANEXO_V: 0.37,
  };

  const EMPRESAS_3M = {
    "11711501000100": {
      cnpj: "11.711.501/0001-00",
      cnpj_limpo: "11711501000100",
      razao_social: "3M PRODUCOES EVENTOS E STANDS LTDA",
      nome_fantasia: "Aline Eventos",
      municipio: "São Paulo",
      uf: "SP",
      ibge: "3550308",
      abertura: "21/03/2010",
      porte: "Microempresa (ME)",
      regime_atual: "Simples Nacional (Optante)",
      socio_admin: "Aline Aparecida Antequera Ferreira",
      iss_padrao_pct: 5.0,
      iss_eventos_pct: 2.0,
      icms_padrao_pct: 18.0,
      cnae_principal: {
        codigo: "8230-0/01",
        descricao: "Serviços de organização de feiras, congressos, exposições e festas",
        anexo_sn: "ANEXO_III",
        fator_r: false,
      },
      cnaes_secundarios: [
        { codigo: "7739-0/03", descricao: "Aluguel de palcos, coberturas e estruturas temporárias" },
        { codigo: "7729-2/02", descricao: "Aluguel de móveis, utensílios e aparelhos" },
        { codigo: "4330-4/04", descricao: "Serviços de pintura de edifícios em geral" },
        { codigo: "4754-7/01", descricao: "Comércio varejista de móveis" },
        { codigo: "4789-0/07", descricao: "Comércio varejista de equipamentos para escritório" },
      ],
    },
    "29929063000109": {
      cnpj: "29.929.063/0001-09",
      cnpj_limpo: "29929063000109",
      razao_social: "3M PRODUCOES E CENOGRAFIA LTDA",
      nome_fantasia: "3M Produções (Cenografia)",
      municipio: "Jarinu",
      uf: "SP",
      ibge: "3525201",
      abertura: "14/03/2018",
      porte: "Microempresa (ME)",
      regime_atual: "Simples Nacional (Optante)",
      socio_admin: "Daniel de Oliveira Mendes",
      iss_padrao_pct: 2.0,
      iss_eventos_pct: 2.0,
      icms_padrao_pct: 18.0,
      cnae_principal: {
        codigo: "8230-0/01",
        descricao: "Serviços de organização de feiras, congressos, exposições e festas",
        anexo_sn: "ANEXO_III",
        fator_r: false,
      },
      cnaes_secundarios: [
        { codigo: "7739-0/03", descricao: "Aluguel de palcos, coberturas e estruturas temporárias" },
        { codigo: "7319-0/03", descricao: "Marketing direto" },
        { codigo: "4789-0/99", descricao: "Comércio varejista de outros produtos não especificados" },
        { codigo: "8211-3/00", descricao: "Serviços combinados de escritório e apoio administrativo" },
        { codigo: "4330-4/99", descricao: "Outras obras de acabamento da construção" },
        { codigo: "7420-0/04", descricao: "Filmagem de festas e eventos" },
      ],
    },
  };

  const LEIS_REFERENCIA = [
    {
      codigo: "LC 214/2025 — Art. 139 & Anexo X",
      tema: "Eventos, Feiras e Cenografia (-60% CBS/IBS)",
      resumo_direto: "Serviços e bens ligados a feiras de negócios, congressos e exposições (cClassTrib 200039) pagam 60% menos CBS e IBS: a alíquota cai de ~26,5% para ~10,6%.",
      impacto_3m: "É a maior economia da Reforma para a 3M. Exige que o serviço/NBS esteja listado no Anexo X e vinculado ao evento/feira na NFS-e."
    },
    {
      codigo: "LC 214/2025 — Arts. 4º e 5º vs. Súmula Vinculante 31 STF",
      tema: "Locação de Bens Móveis (Palcos, Stands e Móveis)",
      resumo_direto: "HOJE (até 2032): Locação pura sem mão de obra NÃO paga ISS (Súmula 31 STF). NA REFORMA (2027-2033): Passa a pagar CBS e IBS normalmente (~26,5% ou -60% se dentro do pacote Anexo X).",
      impacto_3m: "Até 2032, sempre separe a fatura de locação da nota de serviço para não pagar ISS à toa. Em 2033, locação fora de eventos pagará IVA cheio."
    },
    {
      codigo: "LC 214/2025 — Art. 47 (Caput, § 2º e § 9º) & Art. 57",
      tema: "Imposto a Abater (Créditos de Fornecedores)",
      resumo_direto: "No Regime Regular/Híbrido, você abate 100% do CBS/IBS destacado e pago nas notas de compra (madeira, ferro, tinta, frete, locação, energia). Fornecedor Simples Puro só gera crédito do valor efetivo do DAS (§ 9º). Uso e consumo pessoal não gera crédito (Art. 57).",
      impacto_3m: "Fornecedor informal sem NF gera R$ 0 de crédito. Comprar de quem destaca CBS/IBS reduz diretamente a guia a pagar."
    },
    {
      codigo: "LC 214/2025 — Art. 41, § 3º",
      tema: "Simples Híbrido (CBS/IBS por fora do DAS)",
      resumo_direto: "A partir de 2027, a empresa do Simples pode pagar IRPJ/CSLL/CPP no DAS reduzido e apurar CBS/IBS no regime normal para aproveitar créditos de compras e transferir 100% de crédito aos clientes PJ.",
      impacto_3m: "Vence quando a 3M tem muitos gastos com materiais/fornecedores com NF ou quando clientes grandes (B2B) exigem crédito cheio."
    },
    {
      codigo: "LC 214/2025 — Art. 26 & Art. 169 + LC 123/2006 Art. 18-B",
      tema: "Contratação de Terceirizado MEI",
      resumo_direto: "MEI não destaca CBS/IBS, logo NÃO gera crédito de imposto a abater (exceto frete autônomo, Art. 169). ALERTA: Se contratar MEI para pintura, elétrica, alvenaria ou carpintaria, a lei exige pagar 20% de INSS patronal por fora (LC 123/06, Art. 18-B, § 1º).",
      impacto_3m: "Bom para formalizar montador/promotor de eventos (sem vínculo CLT), mas cuidado com pintura/elétrica e saiba que não abate CBS/IBS."
    },
    {
      codigo: "Lei 8.212/91 Art. 22 + RIR/2018 Art. 311 + CLT Art. 3º",
      tema: "Terceirizados Informais (Sem Nota Fiscal)",
      resumo_direto: "Pagamento informal gera ZERO crédito de CBS/IBS, ZERO dedução de IRPJ/CSLL no Lucro Real (Art. 311), NÃO conta para Fator R e cria risco de cobrança retroativa de ~27,8% de INSS patronal + FGTS + multa de 75% a 150%.",
      impacto_3m: "Na prática, o barato sai caro: além do risco trabalhista, a empresa perde 10,6% a 26,5% de crédito de IVA que teria com um PJ formal."
    },
    {
      codigo: "LC 123/2006 — Arts. 3º, 13-A & Art. 18",
      tema: "Enquadramento Simples (Teto R$ 4,8M e Sublimite R$ 3,6M)",
      resumo_direto: "8230-0/01 (Eventos) e Locação (7739-0/03) ficam no Anexo III sem Fator R. Venda de móveis (4754-7/01) fica no Anexo I. Acima de R$ 3,6M/ano (Art. 13-A) ISS e ICMS saem do DAS; acima de R$ 4,8M (Art. 3º, II) sai do Simples. Sócios em comum somam faturamento (§ 4º).",
      impacto_3m: "Os dois CNPJs da 3M têm sócios administradores diferentes (Aline e Daniel), mas devem manter operação, caixa e contratos realmente independentes."
    },
    {
      codigo: "Leis 9.718/98, 10.637/02, 10.833/03 & EC 132/2023",
      tema: "Lucro Presumido, Lucro Real e Transição (2026–2033)",
      resumo_direto: "Em 2026, Presumido paga PIS/COFINS 3,65% cumulativo + IRPJ/CSLL presumido + ISS/ICMS. Em 2027, PIS/COFINS acabam e entra a CBS (8,8%). Entre 2029 e 2032, ISS e ICMS caem 10% ao ano enquanto o IBS sobe até 17,7% em 2033.",
      impacto_3m: "Permite planejar o momento exato de migrar do Simples para Híbrido, Presumido ou Real sem surpresas no caixa."
    }
  ];

  const RFB_CATALOGO_ESTATICO = [
    { item_lc116: "12.08", descricao_lc116: "Feiras, exposições, congressos e congêneres.", nbs: "118066200", descricao_nbs: "Serviços de assistência e organização de feiras de negócios", cClassTrib: "200039", reducao_pct: 60 },
    { item_lc116: "12.08", descricao_lc116: "Feiras, exposições, congressos e congêneres.", nbs: "118066300", descricao_nbs: "Serviços de assistência e organização de exposições e outros eventos", cClassTrib: "200039", reducao_pct: 60 },
    { item_lc116: "17.10", descricao_lc116: "Planejamento, organização e administração de feiras, exposições, congressos e congêneres.", nbs: "118066200", descricao_nbs: "Organização de feiras de negócios e eventos corporativos", cClassTrib: "200039", reducao_pct: 60 },
    { item_lc116: "3.03", descricao_lc116: "Exploração de salões de festas, centros de convenções, stands e congêneres.", nbs: "118053100", descricao_nbs: "Serviços de reservas para centros de convenções e exposições", cClassTrib: "200027", reducao_pct: 70 },
    { item_lc116: "7.02", descricao_lc116: "Execução de obras, acabamento e montagem vinculada à construção civil.", nbs: "101023400", descricao_nbs: "Serviços de construção e acabamento", cClassTrib: "200046", reducao_pct: 50 },
    { item_lc116: "7.05", descricao_lc116: "Reparação, conservação e reforma de edifícios e pintura predial.", nbs: "101059000", descricao_nbs: "Serviços de pintura e manutenção predial", cClassTrib: "000001", reducao_pct: null },
    { item_lc116: "17.06", descricao_lc116: "Propaganda e publicidade, marketing direto e promoções.", nbs: "114011000", descricao_nbs: "Serviços de publicidade e marketing direto", cClassTrib: "000001", reducao_pct: null },
  ];

  function calcAliquotaEfetivaSN(anexo, rbt12) {
    const rbt = Math.max(Number(rbt12 || 180000), 1);
    const faixas = ANEXOS_SIMPLES[anexo] || ANEXOS_SIMPLES.ANEXO_III;
    let escolhida = faixas[faixas.length - 1];
    for (const f of faixas) {
      if (rbt <= f[0]) {
        escolhida = f;
        break;
      }
    }
    const [, aliqNom, deducao, pctIssIcms] = escolhida;
    const aliqEfetiva = Math.max(0, (rbt * aliqNom - deducao) / rbt);
    return {
      aliq_nominal_pct: r2(aliqNom * 100),
      deducao_brl: r2(deducao),
      aliq_efetiva_pct: r2(aliqEfetiva * 100),
      pct_iss_ou_icms_no_das: pctIssIcms,
    };
  }

  function fatorTransicaoAno(ano) {
    if (ano <= 2026) return { cbs_pct: 0, ibs_pct: 0, peso_pis_cofins: 1, peso_iss_icms: 1, hibrido_disponivel: false };
    if (ano === 2027 || ano === 2028) return { cbs_pct: 8.8, ibs_pct: 0.1, peso_pis_cofins: 0, peso_iss_icms: 1, hibrido_disponivel: true };
    if (ano === 2029) return { cbs_pct: 8.8, ibs_pct: 1.77, peso_pis_cofins: 0, peso_iss_icms: 0.9, hibrido_disponivel: true };
    if (ano === 2030) return { cbs_pct: 8.8, ibs_pct: 3.54, peso_pis_cofins: 0, peso_iss_icms: 0.8, hibrido_disponivel: true };
    if (ano === 2031) return { cbs_pct: 8.8, ibs_pct: 5.31, peso_pis_cofins: 0, peso_iss_icms: 0.7, hibrido_disponivel: true };
    if (ano === 2032) return { cbs_pct: 8.8, ibs_pct: 7.08, peso_pis_cofins: 0, peso_iss_icms: 0.6, hibrido_disponivel: true };
    return { cbs_pct: 8.8, ibs_pct: 17.7, peso_pis_cofins: 0, peso_iss_icms: 0, hibrido_disponivel: true };
  }

  function calcularNotaSaida(nota, empresa, ano, rbt12, fatorRPct = 10) {
    const valor = Number(nota.valor || 0);
    const tipo = nota.tipo_operacao || "SERVICO_EVENTO";
    const trans = fatorTransicaoAno(ano);
    const issPct = nota.iss_pct != null ? Number(nota.iss_pct) : (tipo === "SERVICO_EVENTO" ? empresa.iss_eventos_pct : empresa.iss_padrao_pct);
    const icmsPct = nota.icms_pct != null ? Number(nota.icms_pct) : empresa.icms_padrao_pct;

    let anexo = "ANEXO_III";
    let deduzIssSn = false;
    if (tipo === "VENDA") {
      anexo = "ANEXO_I";
    } else if (tipo === "LOCACAO") {
      anexo = "ANEXO_III";
      deduzIssSn = true;
    } else if (tipo === "SERVICO_FATOR_R") {
      anexo = fatorRPct >= 28 ? "ANEXO_III" : "ANEXO_V";
    }

    const snInfo = calcAliquotaEfetivaSN(anexo, rbt12);
    let aliqSnPuro = snInfo.aliq_efetiva_pct / 100;
    if (deduzIssSn && trans.peso_iss_icms > 0) {
      aliqSnPuro = aliqSnPuro * (1 - snInfo.pct_iss_ou_icms_no_das * trans.peso_iss_icms);
    }
    const impostoSnPuro = r2(valor * aliqSnPuro);

    const elegivelAnexoX = nota.elegivel_anexo_x !== undefined ? Boolean(nota.elegivel_anexo_x) : tipo === "SERVICO_EVENTO";
    const reducaoIva = elegivelAnexoX ? 0.6 : 0;
    const cbsEfetivaPct = trans.cbs_pct * (1 - reducaoIva);
    const ibsEfetivaPct = trans.ibs_pct * (1 - reducaoIva);
    const ivaTotalPct = cbsEfetivaPct + ibsEfetivaPct;

    const debitoCbs = r2(valor * (cbsEfetivaPct / 100));
    const debitoIbs = r2(valor * (ibsEfetivaPct / 100));
    const debitoIva = r2(debitoCbs + debitoIbs);

    let dasResidual = impostoSnPuro;
    if (trans.hibrido_disponivel) {
      const fatorResidual = 1 - (PARCELA_CONSUMO_NO_DAS[anexo] || 0.49);
      dasResidual = r2(valor * (snInfo.aliq_efetiva_pct / 100) * fatorResidual);
    }

    let irpjCsllPres = 0;
    let issOuIcms = 0;
    if (tipo === "VENDA") {
      irpjCsllPres = r2(valor * 0.0228);
      issOuIcms = r2(valor * (icmsPct / 100) * trans.peso_iss_icms);
    } else if (tipo === "LOCACAO") {
      irpjCsllPres = r2(valor * 0.0768);
      issOuIcms = 0;
    } else {
      irpjCsllPres = r2(valor * 0.0768);
      issOuIcms = r2(valor * (issPct / 100) * trans.peso_iss_icms);
    }
    let impostoSnFinal = impostoSnPuro;
    let dasResidualFinal = dasResidual;
    if (rbt12 > 3600000 && trans.peso_iss_icms > 0) {
      impostoSnFinal = r2(impostoSnFinal + issOuIcms);
      if (trans.hibrido_disponivel) {
        dasResidualFinal = r2(dasResidualFinal + issOuIcms);
      }
    }
    const pisCofinsPres = r2(valor * 0.0365 * trans.peso_pis_cofins);
    const totalPresBruto = r2(irpjCsllPres + pisCofinsPres + issOuIcms + debitoIva);
    const pisCofinsRealDeb = r2(valor * 0.0925 * trans.peso_pis_cofins);
    const consumoRealBruto = r2(pisCofinsRealDeb + issOuIcms + debitoIva);

    return {
      valor: r2(valor),
      anexo_sn: anexo,
      aliq_sn_efetiva_pct: r2(aliqSnPuro * 100),
      deduz_iss_sn: deduzIssSn,
      elegivel_anexo_x: elegivelAnexoX,
      reducao_iva_pct: r2(reducaoIva * 100),
      iva_efetivo_pct: r2(ivaTotalPct),
      simples_puro: impostoSnFinal,
      simples_hibrido_das_residual: dasResidualFinal,
      debito_cbs: debitoCbs,
      debito_ibs: debitoIbs,
      debito_iva: debitoIva,
      presumido_irpj_csll: irpjCsllPres,
      presumido_pis_cofins: pisCofinsPres,
      iss_ou_icms_bruto: issOuIcms,
      presumido_total_bruto: totalPresBruto,
      real_pis_cofins_debito: pisCofinsRealDeb,
      real_consumo_bruto: consumoRealBruto,
    };
  }

  function calcularCreditoEntrada(entrada, ano) {
    const valor = Number(entrada.valor || 0);
    const tipoForn = entrada.tipo_fornecedor || "REGIME_REGULAR";
    const categoria = entrada.categoria || "INSUMOS";
    const trans = fatorTransicaoAno(ano);
    const aliqIvaForn = Number(entrada.aliquota_iva_nota ?? 26.5) / 100;
    const aliqDasForn = Number(entrada.aliquota_das_fornecedor ?? 3.0) / 100;
    const icmsNotaPct = Number(entrada.icms_nota_pct ?? 18.0) / 100;

    let creditoCbs = 0;
    let creditoIbs = 0;
    let creditoPisCof = 0;
    let creditoIcms = 0;
    let despesaDedutivel = false;
    let inssMeiObra = 0;
    let riscoInformal = 0;
    let alertaLegal = "";

    if (tipoForn === "REGIME_REGULAR") {
      despesaDedutivel = true;
      if (ano <= 2026) {
        creditoPisCof = r2(valor * 0.0925);
        if (categoria === "MERCADORIA_REVENDA") creditoIcms = r2(valor * icmsNotaPct);
        alertaLegal = "Crédito pleno de PIS/COFINS (9,25%) no Lucro Real + dedução de 34% IRPJ/CSLL (Leis 10.637/02, 10.833/03 e RIR/2018).";
      } else {
        creditoCbs = r2(valor * aliqIvaForn * (trans.cbs_pct / 26.5));
        creditoIbs = r2(valor * aliqIvaForn * (trans.ibs_pct / 26.5));
        if (categoria === "MERCADORIA_REVENDA") creditoIcms = r2(valor * icmsNotaPct * trans.peso_iss_icms);
        alertaLegal = "Abate 100% do CBS/IBS destacado e pago pelo fornecedor (LC 214/2025, Art. 47) no Simples Híbrido, Presumido ou Real.";
      }
    } else if (tipoForn === "SIMPLES_PURO") {
      despesaDedutivel = true;
      if (ano <= 2026) {
        if (categoria === "MERCADORIA_REVENDA") creditoIcms = r2(valor * 0.025);
        alertaLegal = "Fornecedor do Simples Puro não destaca PIS/COFINS integral; em mercadorias transfere apenas o ICMS do DAS (LC 123/06, Art. 23).";
      } else {
        const credTotalSn = r2(valor * aliqDasForn);
        const pesoCbs = trans.cbs_pct / Math.max(trans.cbs_pct + trans.ibs_pct, 0.01);
        creditoCbs = r2(credTotalSn * pesoCbs);
        creditoIbs = r2(credTotalSn * (1 - pesoCbs));
        alertaLegal = "LC 214/2025, Art. 47, § 9º: Fornecedor do Simples Puro só gera crédito equivalente ao valor efetivo de CBS/IBS pago dentro do DAS.";
      }
    } else if (tipoForn === "MEI") {
      despesaDedutivel = true;
      if (categoria === "TERCEIRIZADO_OBRA_MEI") {
        inssMeiObra = r2(valor * 0.2);
        alertaLegal = "ALERTA LC 123/2006, Art. 18-B, § 1º: MEI em pintura/elétrica/carpintaria/alvenaria exige recolhimento de 20% de INSS patronal pela contratante! Zero crédito de CBS/IBS (Art. 26 LC 214/2025).";
      } else {
        alertaLegal = "LC 214/2025, Art. 26 e 47: MEI não destaca CBS/IBS (zero crédito de IVA), mas a NFS-e é 100% dedutível no Lucro Real (economia ~34% IRPJ/CSLL).";
      }
    } else if (tipoForn === "INFORMAL") {
      despesaDedutivel = false;
      riscoInformal = r2(valor * 0.278);
      alertaLegal = "CRÍTICO: Terceirizado informal gera ZERO crédito de CBS/IBS (Art. 47 LC 214/2025), ZERO dedução no Lucro Real (Art. 311 RIR/2018) e risco de ~27,8% INSS patronal + multa 75%–150% (Lei 8.212/91 Art. 22).";
    }

    return {
      valor: r2(valor),
      tipo_fornecedor: tipoForn,
      categoria,
      credito_cbs: creditoCbs,
      credito_ibs: creditoIbs,
      credito_iva_total: r2(creditoCbs + creditoIbs),
      credito_pis_cofins_real: creditoPisCof,
      credito_icms: creditoIcms,
      despesa_dedutivel_real: despesaDedutivel,
      economia_irpj_csll_real: despesaDedutivel ? r2(valor * 0.34) : 0,
      inss_patronal_mei_obra: inssMeiObra,
      risco_informal_passivo: riscoInformal,
      alerta_legal: alertaLegal,
    };
  }

  function consolidarEstrategia({ saidas, entradas, empresa_cnpj, ano, rbt12, folha_clt_mensal = 0, outras_despesas_dedutiveis = 0 }) {
    const empresa = EMPRESAS_3M[empresa_cnpj] || EMPRESAS_3M["11711501000100"];
    const trans = fatorTransicaoAno(ano);
    const faturamentoTotal = saidas.reduce((acc, n) => acc + Number(n.valor || 0), 0);
    const fatorRPct = faturamentoTotal > 0 ? (folha_clt_mensal / faturamentoTotal) * 100 : 0;

    let totSnPuro = 0, totSnHibDas = 0, totDebIva = 0, totPresBruto = 0, totRealPisCofDeb = 0, totIssIcmsBruto = 0;
    let fatEventos = 0, fatLocacao = 0, fatVenda = 0, fatOutros = 0;

    const saidasCalculadas = saidas.map((n) => {
      const c = calcularNotaSaida(n, empresa, ano, rbt12, fatorRPct);
      totSnPuro += c.simples_puro;
      totSnHibDas += c.simples_hibrido_das_residual;
      totDebIva += c.debito_iva;
      totPresBruto += c.presumido_total_bruto;
      totRealPisCofDeb += c.real_pis_cofins_debito;
      totIssIcmsBruto += c.iss_ou_icms_bruto;

      const t = n.tipo_operacao || "SERVICO_EVENTO";
      if (t === "SERVICO_EVENTO") fatEventos += c.valor;
      else if (t === "LOCACAO") fatLocacao += c.valor;
      else if (t === "VENDA") fatVenda += c.valor;
      else fatOutros += c.valor;

      return { ...n, ...c };
    });

    let totCompras = 0, totCredIva = 0, totCredPisCof = 0, totCredIcms = 0, totDespDed = 0, totInssMeiObra = 0, totInformal = 0, totRiscoInformal = 0;
    const entradasCalculadas = entradas.map((e) => {
      const c = calcularCreditoEntrada(e, ano);
      totCompras += c.valor;
      totCredIva += c.credito_iva_total;
      totCredPisCof += c.credito_pis_cofins_real;
      totCredIcms += c.credito_icms;
      if (c.despesa_dedutivel_real) totDespDed += c.valor;
      totInssMeiObra += c.inss_patronal_mei_obra;
      if (e.tipo_fornecedor === "INFORMAL") {
        totInformal += c.valor;
        totRiscoInformal += c.risco_informal_passivo;
      }
      return { ...e, ...c };
    });

    const inssFolhaPresReal = r2(folha_clt_mensal * 0.278);
    const impostoSimplesPuro = r2(totSnPuro + totInssMeiObra);
    const ivaLiquidoHib = Math.max(0, r2(totDebIva - totCredIva));
    const creditoIvaSaldoCredor = Math.max(0, r2(totCredIva - totDebIva));
    const impostoSimplesHibrido = trans.hibrido_disponivel ? r2(totSnHibDas + ivaLiquidoHib + totInssMeiObra) : null;

    const presLiqConsumo = Math.max(0, r2(totPresBruto - totCredIva - totCredIcms));
    const impostoLucroPresumido = r2(presLiqConsumo + inssFolhaPresReal + totInssMeiObra);

    const pisCofRealLiq = Math.max(0, r2(totRealPisCofDeb - totCredPisCof));
    const issIcmsRealLiq = Math.max(0, r2(totIssIcmsBruto - totCredIcms));
    const ivaRealLiq = Math.max(0, r2(totDebIva - totCredIva));
    const tributosConsumoReal = r2(pisCofRealLiq + issIcmsRealLiq + ivaRealLiq);

    const lucroAntesIr = Math.max(
      0,
      faturamentoTotal - tributosConsumoReal - totDespDed - folha_clt_mensal - inssFolhaPresReal - totInssMeiObra - outras_despesas_dedutiveis
    );
    const irpjReal = r2(lucroAntesIr * 0.15 + Math.max(0, lucroAntesIr - 20000) * 0.1);
    const csllReal = r2(lucroAntesIr * 0.09);
    const impostoLucroReal = r2(tributosConsumoReal + irpjReal + csllReal + inssFolhaPresReal + totInssMeiObra);

    const opcoes = [
      {
        regime: "Simples Nacional Puro (DAS)",
        codigo: "SIMPLES_PURO",
        imposto_total: impostoSimplesPuro,
        carga_efetiva_pct: r2(faturamentoTotal ? (impostoSimplesPuro / faturamentoTotal) * 100 : 0),
        detalhe: "Recolhe tudo na guia única DAS (Anexo III sem ISS na locação até 2032). Não aproveita créditos de compras e transfere crédito limitado no B2B.",
        base_legal: "LC 123/2006, Art. 18 + Súmula Vinculante 31 STF"
      },
      {
        regime: "Lucro Presumido",
        codigo: "LUCRO_PRESUMIDO",
        imposto_total: impostoLucroPresumido,
        carga_efetiva_pct: r2(faturamentoTotal ? (impostoLucroPresumido / faturamentoTotal) * 100 : 0),
        detalhe: "Presunção 32% serviço / 8% venda. Em 2026 locação pura paga só 11,33% (sem ISS). Na Reforma abate créditos de CBS/IBS.",
        base_legal: "Leis 9.249/95, 9.718/98, Súmula 31 STF, LC 214/2025 Art. 47"
      },
      {
        regime: "Lucro Real",
        codigo: "LUCRO_REAL",
        imposto_total: impostoLucroReal,
        carga_efetiva_pct: r2(faturamentoTotal ? (impostoLucroReal / faturamentoTotal) * 100 : 0),
        detalhe: `IRPJ/CSLL (34%) só sobre o lucro contábil real (Lucro apurado: R$ ${r2(lucroAntesIr).toLocaleString("pt-BR", { minimumFractionDigits: 2 })}). Abate PIS/COFINS 9,25% (2026) e CBS/IBS cheio (2027+), mas exige notas fiscais de tudo!`,
        base_legal: "Leis 10.637/02, 10.833/03, RIR/2018 Art. 311, LC 214/2025 Art. 47"
      }
    ];

    if (impostoSimplesHibrido !== null) {
      opcoes.push({
        regime: "Simples Nacional Híbrido (CBS/IBS por fora)",
        codigo: "SIMPLES_HIBRIDO",
        imposto_total: impostoSimplesHibrido,
        carga_efetiva_pct: r2(faturamentoTotal ? (impostoSimplesHibrido / faturamentoTotal) * 100 : 0),
        detalhe: "Mantém IRPJ/CSLL/CPP no DAS reduzido e apura CBS/IBS no Regime Regular (Anexo X -60% em eventos + crédito pleno de compras + transfere crédito total B2B).",
        base_legal: "LC 214/2025, Art. 41, § 3º, Art. 47 e Art. 139 (Anexo X)"
      });
    }

    const opcoesOrdenadas = [...opcoes].sort((a, b) => a.imposto_total - b.imposto_total);
    const melhor = opcoesOrdenadas[0];
    const pior = opcoesOrdenadas[opcoesOrdenadas.length - 1];
    const taxaCred = ano >= 2027 ? (trans.cbs_pct + trans.ibs_pct) / 100 : 0.0925;
    const creditoPerdido = r2(totInformal * taxaCred);
    const deducaoPerdida = r2(totInformal * 0.34);

    const estrategias = [];
    if (ano <= 2026 && fatLocacao > 0) {
      estrategias.push({
        titulo: "Segregar Fatura de Locação Pura vs. Serviço de Montagem",
        economia_estimada: r2(fatLocacao * (empresa.iss_padrao_pct / 100)),
        urgencia: "ALTA — AÇÃO IMEDIATA",
        o_que_fazer: `Emita Fatura de Locação separada da NFS-e de montagem para os R$ ${fatLocacao.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} de locação de palcos/stands/móveis. Sem essa separação, o município cobra ISS de ${empresa.iss_padrao_pct}% sem necessidade.`,
        base_legal: "Súmula Vinculante 31 do STF e LC 123/2006, Art. 18, § 5º-A"
      });
    }
    if (ano >= 2027 && fatEventos > 0) {
      estrategias.push({
        titulo: "Aplicar Redução de 60% do Anexo X em Feiras e Eventos (cClassTrib 200039)",
        economia_estimada: r2(fatEventos * ((trans.cbs_pct + trans.ibs_pct) / 100) * 0.6),
        urgencia: "OBRIGATÓRIO NA REFORMA",
        o_que_fazer: `Nos R$ ${fatEventos.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} de organização/cenografia de feiras e exposições, classifique na NFS-e com cClassTrib 200039 (Anexo X). A alíquota de CBS+IBS cai em 60%!`,
        base_legal: "LC 214/2025, Art. 139, incisos V e VI (Anexo X)"
      });
    }
    if (totInformal > 0) {
      estrategias.push({
        titulo: "Plano de Formalização dos Terceirizados Informais (MEI Eventos / PJ)",
        economia_estimada: ano >= 2027 ? creditoPerdido : deducaoPerdida,
        urgencia: "RISCO TRABALHISTA & PERDA DE CRÉDITO",
        o_que_fazer: `Você lançou R$ ${totInformal.toLocaleString("pt-BR", { minimumFractionDigits: 2 })} em terceirizados informais. Isso gera R$ 0,00 de crédito fiscal e R$ ${totRiscoInformal.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês em passivo previdenciário oculto. Formalizar montadores como MEI (CNAE 8230-0/01 Promotor de Eventos, sem INSS patronal do Art. 18-B) ou cooperativa/PJ com NF elimina o risco.`,
        base_legal: "LC 214/2025 Art. 47, Lei 8.212/91 Art. 22, RIR/2018 Art. 311 e LC 123/06 Art. 18-B"
      });
    }
    estrategias.push({
      titulo: "Estratégia Inteligente entre os 2 CNPJs (São Paulo/SP vs. Jarinu/SP)",
      economia_estimada: r2(fatOutros * 0.03),
      urgencia: "PLANEJAMENTO SOCIETÁRIO",
      o_que_fazer: "Aline Eventos (SP) tem ISS padrão de até 5%, enquanto 3M Cenografia (Jarinu) opera com ISS de 2% em serviços locais. A partir de 2027 um CNPJ pode ficar no Simples Puro (B2C/locação) e o outro no Simples Híbrido/Real (B2B com crédito cheio), mantendo operação e contas independentes.",
      base_legal: "LC 123/2006 Art. 3º, § 4º; LC 116/2003 Art. 3º; LC 214/2025 Art. 41, § 3º"
    });
    estrategias.sort((a, b) => b.economia_estimada - a.economia_estimada);

    return {
      empresa,
      ano,
      rbt12: r2(rbt12),
      faturamento_total: r2(faturamentoTotal),
      fator_r_pct: r2(fatorRPct),
      resumo_faturamento: {
        eventos_anexo_x: r2(fatEventos),
        locacao_bens_moveis: r2(fatLocacao),
        venda_produtos: r2(fatVenda),
        outros_servicos: r2(fatOutros),
      },
      resumo_entradas: {
        total_compras_fornecedores: r2(totCompras),
        total_terceirizados_informais: r2(totInformal),
        credito_iva_a_abater: r2(totCredIva),
        saldo_credor_iva: creditoIvaSaldoCredor,
        credito_pis_cofins_real_2026: r2(totCredPisCof),
        credito_icms_mercadorias: r2(totCredIcms),
        inss_patronal_mei_obra: r2(totInssMeiObra),
        risco_passivo_informal: r2(totRiscoInformal),
        credito_perdido_por_informalidade: creditoPerdido,
        deducao_perdida_irpj_csll_real: deducaoPerdida,
        economia_fiscal_formalizando_real: r2(creditoPerdido + deducaoPerdida),
      },
      detalhes_regimes: {
        simples_puro: impostoSimplesPuro,
        simples_hibrido: impostoSimplesHibrido,
        simples_hibrido_das_residual: r2(totSnHibDas),
        simples_hibrido_iva_liquido: ivaLiquidoHib,
        lucro_presumido: impostoLucroPresumido,
        lucro_real: impostoLucroReal,
        lucro_real_lair: r2(lucroAntesIr),
        lucro_real_irpj_csll: r2(irpjReal + csllReal),
        lucro_real_consumo_liquido: tributosConsumoReal,
        inss_folha_pres_real: inssFolhaPresReal,
      },
      ranking_regimes: opcoesOrdenadas,
      melhor_regime: melhor,
      economia_entre_melhor_e_pior: r2(pior.imposto_total - melhor.imposto_total),
      estrategias,
      saidas_calculadas: saidasCalculadas,
      entradas_calculadas: entradasCalculadas,
    };
  }

  function simularEnquadramentoRegime(params) {
    const empresa_cnpj = params.empresa_cnpj || "11711501000100";
    const empresa = EMPRESAS_3M[empresa_cnpj] || EMPRESAS_3M["11711501000100"];
    const fat = Math.max(Number(params.faturamento_mensal || 0), 1);
    const rbt = Math.max(Number(params.rbt12 || fat * 12), 1);

    const pct_eventos = Number(params.pct_eventos ?? 55);
    const pct_locacao = Number(params.pct_locacao ?? 25);
    const pct_venda = Number(params.pct_venda ?? 10);
    const pct_servicos_gerais = Number(params.pct_servicos_gerais ?? 10);
    const pct_clientes_b2b = Number(params.pct_clientes_b2b ?? 70);

    const compras_regime_regular = Number(params.compras_regime_regular ?? 28000);
    const compras_simples_puro = Number(params.compras_simples_puro ?? 7000);
    const terceirizados_informais = Number(params.terceirizados_informais ?? 14000);
    const folha_clt_mensal = Number(params.folha_clt_mensal ?? 12000);
    const outras_despesas_dedutiveis = Number(params.outras_despesas_dedutiveis ?? 8000);

    const somaPct = Math.max(pct_eventos + pct_locacao + pct_venda + pct_servicos_gerais, 1);
    const pEv = pct_eventos / somaPct;
    const pLoc = pct_locacao / somaPct;
    const pVnd = pct_venda / somaPct;
    const pGer = pct_servicos_gerais / somaPct;

    const saidasVirtuais = [];
    if (pEv > 0) saidasVirtuais.push({ tipo_operacao: "SERVICO_EVENTO", valor: r2(fat * pEv), elegivel_anexo_x: true });
    if (pLoc > 0) saidasVirtuais.push({ tipo_operacao: "LOCACAO", valor: r2(fat * pLoc), elegivel_anexo_x: false });
    if (pVnd > 0) saidasVirtuais.push({ tipo_operacao: "VENDA", valor: r2(fat * pVnd), elegivel_anexo_x: false });
    if (pGer > 0) saidasVirtuais.push({ tipo_operacao: "SERVICO_GERAL", valor: r2(fat * pGer), elegivel_anexo_x: false });

    const entradasVirtuais = [];
    if (compras_regime_regular > 0) entradasVirtuais.push({ tipo_fornecedor: "REGIME_REGULAR", categoria: "INSUMOS", valor: compras_regime_regular, aliquota_iva_nota: 26.5 });
    if (compras_simples_puro > 0) entradasVirtuais.push({ tipo_fornecedor: "SIMPLES_PURO", categoria: "INSUMOS", valor: compras_simples_puro, aliquota_das_fornecedor: 3.0 });
    if (terceirizados_informais > 0) entradasVirtuais.push({ tipo_fornecedor: "INFORMAL", categoria: "TERCEIRIZADO_EVENTO", valor: terceirizados_informais });

    const excedeTetoSn = rbt > 4800000;
    const excedeSublimiteSn = rbt > 3600000;

    const linhaTempo = [2026, 2027, 2029, 2031, 2033].map((ano) => {
      const res = consolidarEstrategia({
        saidas: saidasVirtuais,
        entradas: entradasVirtuais,
        empresa_cnpj,
        ano,
        rbt12: Math.min(rbt, 4800000),
        folha_clt_mensal,
        outras_despesas_dedutiveis,
      });
      const det = res.detalhes_regimes;
      const snPuro = excedeTetoSn ? null : det.simples_puro;
      const snHib = (det.simples_hibrido !== null && !excedeTetoSn) ? det.simples_hibrido : null;
      const pres = det.lucro_presumido;
      const real = det.lucro_real;

      const cands = [];
      if (snPuro !== null) cands.push(["Simples Nacional Puro", snPuro]);
      if (snHib !== null) cands.push(["Simples Nacional Híbrido", snHib]);
      cands.push(["Lucro Presumido", pres]);
      cands.push(["Lucro Real", real]);
      cands.sort((a, b) => a[1] - b[1]);
      const [vencedorNome, vencedorVal] = cands[0];

      const baseComp = snPuro !== null ? snPuro : pres;
      const trans = fatorTransicaoAno(ano);
      const b2bFat = fat * (pct_clientes_b2b / 100);
      const credB2bSnPuro = !excedeTetoSn ? r2(b2bFat * (ano >= 2027 ? 0.035 : 0.02)) : 0;
      const aliqMediaIva = ((pEv * 0.4 + (1 - pEv)) * (trans.cbs_pct + trans.ibs_pct)) / 100;
      const credB2bRegular = r2(b2bFat * (ano >= 2027 ? aliqMediaIva : 0.0925 * (1 - pLoc)));

      return {
        ano,
        cbs_pct: trans.cbs_pct,
        ibs_pct: trans.ibs_pct,
        simples_puro: snPuro,
        simples_hibrido: snHib,
        lucro_presumido: pres,
        lucro_real: real,
        vencedor: vencedorNome,
        vencedor_valor: vencedorVal,
        vencedor_aliquota_pct: r2((vencedorVal / fat) * 100),
        economia_mensal_vs_simples: r2(baseComp - vencedorVal),
        economia_anual_vs_simples: r2((baseComp - vencedorVal) * 12),
        dif_presumido_vs_simples: r2(pres - baseComp),
        dif_real_vs_simples: r2(real - baseComp),
        dif_hibrido_vs_simples: snHib !== null ? r2(snHib - baseComp) : null,
        credito_iva_apropriado: res.resumo_entradas.credito_iva_a_abater,
        lair_lucro_real: det.lucro_real_lair,
        inss_folha_fora_simples: det.inss_folha_pres_real,
        credito_b2b_simples_puro: credB2bSnPuro,
        credito_b2b_regime_regular: credB2bRegular,
      };
    });

    const a26 = linhaTempo[0];
    const a27 = linhaTempo[1];
    const a33 = linhaTempo[linhaTempo.length - 1];

    let veredito2026, acao2026;
    if (excedeTetoSn) {
      veredito2026 = "DESENQUADRAMENTO OBRIGATÓRIO DO SIMPLES (FATURAMENTO > R$ 4,8M)";
      acao2026 = `Com RBT12 de R$ ${rbt.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}, a empresa ultrapassa o teto legal da LC 123/2006, Art. 3º, II. Deve migrar para ${a26.vencedor}.`;
    } else if (a26.vencedor === "Simples Nacional Puro") {
      veredito2026 = "MANTER NO SIMPLES NACIONAL EM 2026";
      const sPres = a26.dif_presumido_vs_simples >= 0 ? "+" : "";
      const sReal = a26.dif_real_vs_simples >= 0 ? "+" : "";
      acao2026 = `Em 2026, permanecer no Simples Nacional Puro gera o menor imposto (${a26.vencedor_aliquota_pct}% = R$ ${a26.simples_puro.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês). Migrar hoje para o Lucro Presumido custaria ${sPres}R$ ${a26.dif_presumido_vs_simples.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês e para o Lucro Real ${sReal}R$ ${a26.dif_real_vs_simples.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês.`;
    } else {
      veredito2026 = `MIGRAR PARA ${a26.vencedor.toUpperCase()} JÁ EM 2026`;
      acao2026 = `Sair do Simples Nacional para o ${a26.vencedor} economiza R$ ${a26.economia_mensal_vs_simples.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês (R$ ${a26.economia_anual_vs_simples.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/ano) considerando sua margem, folha e créditos.`;
    }

    const alertas = [];
    if (excedeTetoSn) {
      alertas.push({ nivel: "CRÍTICO", titulo: "Ultrapassou o teto do Simples Nacional (R$ 4.800.000/ano)", texto: "Pela LC 123/2006, Art. 3º, II e § 4º, a empresa não pode permanecer no Simples." });
    } else if (excedeSublimiteSn) {
      alertas.push({ nivel: "ATENÇÃO", titulo: "Ultrapassou o sublimite estadual/municipal (R$ 3.600.000/ano)", texto: "Pela LC 123/2006, Art. 13-A, ISS e ICMS são cobrados por fora do DAS." });
    }
    if (terceirizados_informais > 0) {
      alertas.push({ nivel: "RISCO", titulo: "Informais encarecem o Lucro Real e o Simples Híbrido", texto: `Os R$ ${terceirizados_informais.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês sem NF não abatem IRPJ/CSLL (34%) no Lucro Real (RIR/2018 Art. 311) e não geram crédito de CBS/IBS (LC 214/25 Art. 47).` });
    }
    if (folha_clt_mensal > 0) {
      alertas.push({ nivel: "ATENÇÃO", titulo: "Impacto do INSS Patronal ao sair do Simples Anexo III", texto: `Ao migrar para Presumido ou Real, incide ~27,8% de INSS patronal sobre a folha (R$ ${r2(folha_clt_mensal * 0.278).toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês — Lei 8.212/91, Art. 22).` });
    }

    return {
      empresa,
      faturamento_mensal: r2(fat),
      rbt12: r2(rbt),
      excede_teto_sn: excedeTetoSn,
      excede_sublimite_sn: excedeSublimiteSn,
      mix_pct: {
        eventos_anexo_x: r2(pEv * 100),
        locacao: r2(pLoc * 100),
        venda: r2(pVnd * 100),
        servicos_gerais: r2(pGer * 100),
      },
      veredito_2026: veredito2026,
      acao_2026: acao2026,
      resumo_2027_vencedor: `${a27.vencedor} (${a27.vencedor_aliquota_pct}% | Econ. vs Simples Puro: R$ ${a27.economia_mensal_vs_simples.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês)`,
      resumo_2033_vencedor: `${a33.vencedor} (${a33.vencedor_aliquota_pct}% | Econ. vs Simples Puro: R$ ${a33.economia_mensal_vs_simples.toLocaleString("pt-BR", { minimumFractionDigits: 2 })}/mês)`,
      linha_tempo: linhaTempo,
      alertas,
      base_legal: [
        "LC 123/2006 (Arts. 3º, 13-A e 18): Teto R$ 4,8M, sublimite R$ 3,6M e faixas dos Anexos I, III, IV e V.",
        "LC 214/2025 (Arts. 4º, 5º, 41 § 3º, 47 e 139 Anexo X): Simples Híbrido, créditos de compras, tributação da locação e -60% em eventos.",
        "EC 132/2023 (Arts. 125–130): Cronograma oficial de transição 2026–2033 (PIS/COFINS -> CBS; ISS/ICMS -> IBS).",
        "Lei 9.249/95, Lei 9.718/98, Leis 10.637/02 e 10.833/03, RIR/2018 Art. 311 e Lei 8.212/91 Art. 22."
      ]
    };
  }

  // Persistência localStorage para modo estático (GitHub Pages)
  const LS_KEY = "3m_tax_strategy_store_v1";

  function defaultSeedStore() {
    const hoje = new Date().toISOString().slice(0, 10);
    return {
      config: { empresa_cnpj: "11711501000100", ano: 2026, rbt12: 900000, folha_clt_mensal: 8500, outras_despesas_dedutiveis: 6500 },
      nextId: 100,
      saidas: [
        { id: 1, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "NFS-1041", cliente_nome: "Feira Industrial SP S.A.", perfil_cliente: "B2B_REGULAR", tipo_operacao: "SERVICO_EVENTO", descricao: "Organização, projeto e montagem de stand corporativo (Anexo X)", valor: 48000, elegivel_anexo_x: 1, iss_pct: 2, icms_pct: null },
        { id: 2, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "LOC-308", cliente_nome: "Feira Industrial SP S.A.", perfil_cliente: "B2B_REGULAR", tipo_operacao: "LOCACAO", descricao: "Locação de palco modular, treliças e mobiliário (sem mão de obra)", valor: 26000, elegivel_anexo_x: 0, iss_pct: 0, icms_pct: null },
        { id: 3, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "NF-219", cliente_nome: "Comercial Alpha LTDA", perfil_cliente: "B2B_REGULAR", tipo_operacao: "VENDA", descricao: "Venda de balcões e mobiliário expositor personalizado", valor: 14000, elegivel_anexo_x: 0, iss_pct: null, icms_pct: 18 },
        { id: 4, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "NFS-1042", cliente_nome: "Escritório Beta", perfil_cliente: "B2C", tipo_operacao: "SERVICO_GERAL", descricao: "Pintura e acabamento predial de showroom", valor: 9500, elegivel_anexo_x: 0, iss_pct: 5, icms_pct: null },
        { id: 5, empresa_cnpj: "29929063000109", data_emissao: hoje, numero_nota: "NFS-512", cliente_nome: "Expo Tech Jarinu LTDA", perfil_cliente: "B2B_REGULAR", tipo_operacao: "SERVICO_EVENTO", descricao: "Cenografia completa e produção de feira de negócios", valor: 55000, elegivel_anexo_x: 1, iss_pct: 2, icms_pct: null },
        { id: 6, empresa_cnpj: "29929063000109", data_emissao: hoje, numero_nota: "LOC-119", cliente_nome: "Expo Tech Jarinu LTDA", perfil_cliente: "B2B_REGULAR", tipo_operacao: "LOCACAO", descricao: "Locação de estruturas temporárias e estandes modulados", valor: 22000, elegivel_anexo_x: 0, iss_pct: 0, icms_pct: null },
      ],
      entradas: [
        { id: 1, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "NFe-88412", fornecedor_nome: "Madeireira Central S/A", tipo_fornecedor: "REGIME_REGULAR", categoria: "INSUMOS", descricao: "Chapas MDF, compensados e sarrafos para cenografia", valor: 18500, aliquota_iva_nota: 26.5, aliquota_das_fornecedor: 0, icms_nota_pct: 18 },
        { id: 2, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "NFe-4410", fornecedor_nome: "Tintas & Ferragens Brasil", tipo_fornecedor: "REGIME_REGULAR", categoria: "INSUMOS", descricao: "Tintas, solventes, parafusos e iluminação LED", valor: 6800, aliquota_iva_nota: 26.5, aliquota_das_fornecedor: 0, icms_nota_pct: 18 },
        { id: 3, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "NFe-9012", fornecedor_nome: "Moveis Design Fabril", tipo_fornecedor: "SIMPLES_PURO", categoria: "MERCADORIA_REVENDA", descricao: "Compra de cadeiras e balcões para revenda", valor: 7200, aliquota_iva_nota: 0, aliquota_das_fornecedor: 3.2, icms_nota_pct: 18 },
        { id: 4, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "NFSe-77", fornecedor_nome: "TransEventos Logística", tipo_fornecedor: "REGIME_REGULAR", categoria: "LOCACAO_EQUIP", descricao: "Frete e locação de caminhão baú para feira", valor: 4200, aliquota_iva_nota: 26.5, aliquota_das_fornecedor: 0, icms_nota_pct: 0 },
        { id: 5, empresa_cnpj: "11711501000100", data_emissao: hoje, numero_nota: "REC-01", fornecedor_nome: "Equipe Montagem Diaristas (Informal)", tipo_fornecedor: "INFORMAL", categoria: "TERCEIRIZADO_EVENTO", descricao: "Diárias de montadores e ajudantes sem NF", valor: 14500, aliquota_iva_nota: 0, aliquota_das_fornecedor: 0, icms_nota_pct: 0 },
        { id: 6, empresa_cnpj: "29929063000109", data_emissao: hoje, numero_nota: "NFe-7712", fornecedor_nome: "Estruturas Metálicas Jundiaí", tipo_fornecedor: "REGIME_REGULAR", categoria: "INSUMOS", descricao: "Perfis metálicos e lonas tensionadas", valor: 16000, aliquota_iva_nota: 26.5, aliquota_das_fornecedor: 0, icms_nota_pct: 18 },
        { id: 7, empresa_cnpj: "29929063000109", data_emissao: hoje, numero_nota: "REC-02", fornecedor_nome: "Montadores & Pintores Autônomos (Informal)", tipo_fornecedor: "INFORMAL", categoria: "TERCEIRIZADO_EVENTO", descricao: "Terceirizados de montagem e acabamento sem NF", valor: 12000, aliquota_iva_nota: 0, aliquota_das_fornecedor: 0, icms_nota_pct: 0 },
      ],
    };
  }

  function loadStore() {
    try {
      const raw = localStorage.getItem(LS_KEY);
      if (raw) return JSON.parse(raw);
    } catch (_) {}
    const seed = defaultSeedStore();
    saveStore(seed);
    return seed;
  }

  function saveStore(store) {
    try { localStorage.setItem(LS_KEY, JSON.stringify(store)); } catch (_) {}
  }

  global.TaxEngine3M = {
    EMPRESAS_3M,
    LEIS_REFERENCIA,
    RFB_CATALOGO_ESTATICO,
    calcularNotaSaida,
    calcularCreditoEntrada,
    consolidarEstrategia,
    simularEnquadramentoRegime,
    defaultSeedStore,
    loadStore,
    saveStore,
  };
})(window);
