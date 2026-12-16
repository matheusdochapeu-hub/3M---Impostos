"""
3M Tax Strategy — Backend FastAPI & SQLite
Calculadora de Impostos (CBS, IBS, Simples Nacional, Presumido, Real), Créditos de Fornecedores
e Estratégia Tributária para 3M Produções Eventos e Stands LTDA & 3M Produções e Cenografia LTDA.
"""
import os
import sqlite3
from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, Query
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from tax_engine import (
    EMPRESAS_3M,
    LEIS_REFERENCIA,
    calcular_nota_saida,
    calcular_credito_entrada,
    consolidar_estrategia,
    simular_enquadramento_regime,
)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE_DIR, "3m_tax_hub.db")
STATIC_DIR = os.path.join(BASE_DIR, "static")
RFB_DB_PATH = os.path.join(
    os.path.dirname(BASE_DIR),
    "Loja Mercado Livre",
    "repos_receita",
    "db_rtc",
    "calculadora-rtc-oficial.db",
)
os.makedirs(STATIC_DIR, exist_ok=True)

app = FastAPI(
    title="3M Produções — Calculadora Fiscal & Estratégia CBS/IBS",
    description="Planejamento tributário prático para Eventos, Cenografia, Locação de Estruturas e Venda de Produtos.",
    version="1.0.0",
)
app.mount("/static", StaticFiles(directory=STATIC_DIR), name="static")


def get_conn():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()
    cur = conn.cursor()
    cur.executescript(
        """
        CREATE TABLE IF NOT EXISTS config_simulacao (
            id INTEGER PRIMARY KEY CHECK (id = 1),
            empresa_cnpj TEXT NOT NULL DEFAULT '11711501000100',
            ano INTEGER NOT NULL DEFAULT 2026,
            rbt12 REAL NOT NULL DEFAULT 900000.0,
            folha_clt_mensal REAL NOT NULL DEFAULT 8500.0,
            outras_despesas_dedutiveis REAL NOT NULL DEFAULT 6500.0,
            atualizado_em TEXT
        );

        CREATE TABLE IF NOT EXISTS notas_saida (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            empresa_cnpj TEXT NOT NULL,
            data_emissao TEXT NOT NULL,
            numero_nota TEXT,
            cliente_nome TEXT,
            perfil_cliente TEXT NOT NULL DEFAULT 'B2B_REGULAR',
            tipo_operacao TEXT NOT NULL,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            elegivel_anexo_x INTEGER NOT NULL DEFAULT 0,
            iss_pct REAL,
            icms_pct REAL,
            criado_em TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS notas_entrada (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            empresa_cnpj TEXT NOT NULL,
            data_emissao TEXT NOT NULL,
            numero_nota TEXT,
            fornecedor_nome TEXT NOT NULL,
            tipo_fornecedor TEXT NOT NULL,
            categoria TEXT NOT NULL,
            descricao TEXT NOT NULL,
            valor REAL NOT NULL,
            aliquota_iva_nota REAL NOT NULL DEFAULT 26.5,
            aliquota_das_fornecedor REAL NOT NULL DEFAULT 3.0,
            icms_nota_pct REAL NOT NULL DEFAULT 18.0,
            criado_em TEXT NOT NULL
        );
        """
    )
    row = cur.execute("SELECT id FROM config_simulacao WHERE id = 1").fetchone()
    if not row:
        cur.execute(
            """
            INSERT INTO config_simulacao (id, empresa_cnpj, ano, rbt12, folha_clt_mensal, outras_despesas_dedutiveis, atualizado_em)
            VALUES (1, '11711501000100', 2026, 900000.0, 8500.0, 6500.0, ?)
            """,
            (datetime.now().isoformat(),),
        )
    if cur.execute("SELECT COUNT(*) FROM notas_saida").fetchone()[0] == 0 and cur.execute("SELECT COUNT(*) FROM notas_entrada").fetchone()[0] == 0:
        _seed_demo_data(cur)
    conn.commit()
    conn.close()


def _seed_demo_data(cur):
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    hoje = datetime.now().strftime("%Y-%m-%d")
    saidas_demo = [
        ("11711501000100", hoje, "NFS-1041", "Feira Industrial SP S.A.", "B2B_REGULAR", "SERVICO_EVENTO", "Organização, projeto e montagem de stand corporativo (Anexo X)", 48000.00, 1, 2.0, None, now),
        ("11711501000100", hoje, "LOC-308", "Feira Industrial SP S.A.", "B2B_REGULAR", "LOCACAO", "Locação de palco modular, treliças e mobiliário (sem mão de obra)", 26000.00, 0, 0.0, None, now),
        ("11711501000100", hoje, "NF-219", "Comercial Alpha LTDA", "B2B_REGULAR", "VENDA", "Venda de balcões e mobiliário expositor personalizado", 14000.00, 0, None, 18.0, now),
        ("11711501000100", hoje, "NFS-1042", "Escritório Beta", "B2C", "SERVICO_GERAL", "Pintura e acabamento predial de showroom", 9500.00, 0, 5.0, None, now),
        ("29929063000109", hoje, "NFS-512", "Expo Tech Jarinu LTDA", "B2B_REGULAR", "SERVICO_EVENTO", "Cenografia completa e produção de feira de negócios", 55000.00, 1, 2.0, None, now),
        ("29929063000109", hoje, "LOC-119", "Expo Tech Jarinu LTDA", "B2B_REGULAR", "LOCACAO", "Locação de estruturas temporárias e estandes modulados", 22000.00, 0, 0.0, None, now),
    ]
    cur.executemany(
        """
        INSERT INTO notas_saida (empresa_cnpj, data_emissao, numero_nota, cliente_nome, perfil_cliente, tipo_operacao, descricao, valor, elegivel_anexo_x, iss_pct, icms_pct, criado_em)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        saidas_demo,
    )

    entradas_demo = [
        ("11711501000100", hoje, "NFe-88412", "Madeireira Central S/A", "REGIME_REGULAR", "INSUMOS", "Chapas MDF, compensados e sarrafos para cenografia", 18500.00, 26.5, 0.0, 18.0, now),
        ("11711501000100", hoje, "NFe-4410", "Tintas & Ferragens Brasil", "REGIME_REGULAR", "INSUMOS", "Tintas, solventes, parafusos e iluminação LED", 6800.00, 26.5, 0.0, 18.0, now),
        ("11711501000100", hoje, "NFe-9012", "Moveis Design Fabril", "SIMPLES_PURO", "MERCADORIA_REVENDA", "Compra de cadeiras e balcões para revenda", 7200.00, 0.0, 3.2, 18.0, now),
        ("11711501000100", hoje, "NFSe-77", "TransEventos Logística", "REGIME_REGULAR", "LOCACAO_EQUIP", "Frete e locação de caminhão baú para feira", 4200.00, 26.5, 0.0, 0.0, now),
        ("11711501000100", hoje, "REC-01", "Equipe Montagem Diaristas (Informal)", "INFORMAL", "TERCEIRIZADO_EVENTO", "Diárias de montadores e ajudantes sem NF", 14500.00, 0.0, 0.0, 0.0, now),
        ("29929063000109", hoje, "NFe-7712", "Estruturas Metálicas Jundiaí", "REGIME_REGULAR", "INSUMOS", "Perfis metálicos e lonas tensionadas", 16000.00, 26.5, 0.0, 18.0, now),
        ("29929063000109", hoje, "REC-02", "Montadores & Pintores Autônomos (Informal)", "INFORMAL", "TERCEIRIZADO_EVENTO", "Terceirizados de montagem e acabamento sem NF", 12000.00, 0.0, 0.0, 0.0, now),
    ]
    cur.executemany(
        """
        INSERT INTO notas_entrada (empresa_cnpj, data_emissao, numero_nota, fornecedor_nome, tipo_fornecedor, categoria, descricao, valor, aliquota_iva_nota, aliquota_das_fornecedor, icms_nota_pct, criado_em)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        entradas_demo,
    )


init_db()


# ---------------------------------------------------------------------------
# MODELOS PYDANTIC
# ---------------------------------------------------------------------------
class ConfigInput(BaseModel):
    empresa_cnpj: str = "11711501000100"
    ano: int = 2026
    rbt12: float = 900000.0
    folha_clt_mensal: float = 8500.0
    outras_despesas_dedutiveis: float = 6500.0


class NotaSaidaInput(BaseModel):
    empresa_cnpj: str
    data_emissao: Optional[str] = None
    numero_nota: Optional[str] = ""
    cliente_nome: Optional[str] = "Cliente Padrão"
    perfil_cliente: str = "B2B_REGULAR"
    tipo_operacao: str
    descricao: str
    valor: float
    elegivel_anexo_x: bool = False
    iss_pct: Optional[float] = None
    icms_pct: Optional[float] = None


class NotaEntradaInput(BaseModel):
    empresa_cnpj: str
    data_emissao: Optional[str] = None
    numero_nota: Optional[str] = ""
    fornecedor_nome: str
    tipo_fornecedor: str
    categoria: str
    descricao: str
    valor: float
    aliquota_iva_nota: float = 26.5
    aliquota_das_fornecedor: float = 3.0
    icms_nota_pct: float = 18.0


class NotaRapidaInput(BaseModel):
    empresa_cnpj: str = "11711501000100"
    ano: int = 2026
    rbt12: float = 900000.0
    tipo_operacao: str = "SERVICO_EVENTO"
    valor: float = 10000.0
    elegivel_anexo_x: bool = True
    custo_fornecedor_regular: float = 3000.0
    custo_informal: float = 2000.0


class EnquadramentoInput(BaseModel):
    empresa_cnpj: str = "11711501000100"
    faturamento_mensal: float = 100000.0
    rbt12: float = 1200000.0
    pct_eventos: float = 55.0
    pct_locacao: float = 25.0
    pct_venda: float = 10.0
    pct_servicos_gerais: float = 10.0
    pct_clientes_b2b: float = 70.0
    compras_regime_regular: float = 28000.0
    compras_simples_puro: float = 7000.0
    terceirizados_informais: float = 14000.0
    folha_clt_mensal: float = 12000.0
    outras_despesas_dedutiveis: float = 8000.0


# ---------------------------------------------------------------------------
# ENDPOINTS
# ---------------------------------------------------------------------------
def _build_dashboard_payload(conn, empresa_cnpj: str, ano: int, rbt12: float, folha_clt: float, outras_desp: float, consolidar_ambas: bool = False):
    cur = conn.cursor()
    if consolidar_ambas:
        saidas = [dict(r) for r in cur.execute("SELECT * FROM notas_saida ORDER BY id DESC").fetchall()]
        entradas = [dict(r) for r in cur.execute("SELECT * FROM notas_entrada ORDER BY id DESC").fetchall()]
    else:
        saidas = [dict(r) for r in cur.execute("SELECT * FROM notas_saida WHERE empresa_cnpj = ? ORDER BY id DESC", (empresa_cnpj,)).fetchall()]
        entradas = [dict(r) for r in cur.execute("SELECT * FROM notas_entrada WHERE empresa_cnpj = ? ORDER BY id DESC", (empresa_cnpj,)).fetchall()]

    resultado = consolidar_estrategia(
        saidas=saidas,
        entradas=entradas,
        empresa_cnpj=empresa_cnpj,
        ano=ano,
        rbt12=rbt12,
        folha_clt_mensal=folha_clt,
        outras_despesas_dedutiveis=outras_desp,
    )
    resultado["consolidado_grupo"] = consolidar_ambas
    return resultado


@app.get("/api/bootstrap")
def api_bootstrap(consolidado: bool = False):
    conn = get_conn()
    cfg = dict(conn.execute("SELECT * FROM config_simulacao WHERE id = 1").fetchone())
    simulacao = _build_dashboard_payload(
        conn,
        cfg["empresa_cnpj"],
        cfg["ano"],
        cfg["rbt12"],
        cfg["folha_clt_mensal"],
        cfg["outras_despesas_dedutiveis"],
        consolidar_ambas=consolidado,
    )
    conn.close()
    return {
        "empresas": EMPRESAS_3M,
        "leis": LEIS_REFERENCIA,
        "config": cfg,
        "simulacao": simulacao,
        "rfb_db_disponivel": os.path.exists(RFB_DB_PATH),
    }


@app.post("/api/config")
def api_save_config(inp: ConfigInput, consolidado: bool = False):
    conn = get_conn()
    conn.execute(
        """
        UPDATE config_simulacao
           SET empresa_cnpj = ?, ano = ?, rbt12 = ?, folha_clt_mensal = ?, outras_despesas_dedutiveis = ?, atualizado_em = ?
         WHERE id = 1
        """,
        (inp.empresa_cnpj, inp.ano, inp.rbt12, inp.folha_clt_mensal, inp.outras_despesas_dedutiveis, datetime.now().isoformat()),
    )
    conn.commit()
    simulacao = _build_dashboard_payload(
        conn, inp.empresa_cnpj, inp.ano, inp.rbt12, inp.folha_clt_mensal, inp.outras_despesas_dedutiveis, consolidar_ambas=consolidado
    )
    conn.close()
    return {"ok": True, "simulacao": simulacao}


@app.post("/api/saidas")
def api_add_saida(inp: NotaSaidaInput):
    if inp.valor <= 0:
        raise HTTPException(status_code=400, detail="O valor da nota deve ser maior que zero.")
    conn = get_conn()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data_emissao = inp.data_emissao or datetime.now().strftime("%Y-%m-%d")
    conn.execute(
        """
        INSERT INTO notas_saida (empresa_cnpj, data_emissao, numero_nota, cliente_nome, perfil_cliente, tipo_operacao, descricao, valor, elegivel_anexo_x, iss_pct, icms_pct, criado_em)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            inp.empresa_cnpj,
            data_emissao,
            inp.numero_nota or "S/N",
            inp.cliente_nome or "Cliente",
            inp.perfil_cliente,
            inp.tipo_operacao,
            inp.descricao,
            inp.valor,
            1 if inp.elegivel_anexo_x else 0,
            inp.iss_pct,
            inp.icms_pct,
            now,
        ),
    )
    conn.commit()
    conn.close()
    return {"ok": True}


@app.delete("/api/saidas/{nota_id}")
def api_delete_saida(nota_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM notas_saida WHERE id = ?", (nota_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/entradas")
def api_add_entrada(inp: NotaEntradaInput):
    if inp.valor <= 0:
        raise HTTPException(status_code=400, detail="O valor do lançamento deve ser maior que zero.")
    conn = get_conn()
    now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data_emissao = inp.data_emissao or datetime.now().strftime("%Y-%m-%d")
    conn.execute(
        """
        INSERT INTO notas_entrada (empresa_cnpj, data_emissao, numero_nota, fornecedor_nome, tipo_fornecedor, categoria, descricao, valor, aliquota_iva_nota, aliquota_das_fornecedor, icms_nota_pct, criado_em)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        """,
        (
            inp.empresa_cnpj,
            data_emissao,
            inp.numero_nota or "S/N",
            inp.fornecedor_nome,
            inp.tipo_fornecedor,
            inp.categoria,
            inp.descricao,
            inp.valor,
            inp.aliquota_iva_nota,
            inp.aliquota_das_fornecedor,
            inp.icms_nota_pct,
            now,
        ),
    )
    conn.commit()
    conn.close()
    return {"ok": True}


@app.delete("/api/entradas/{entrada_id}")
def api_delete_entrada(entrada_id: int):
    conn = get_conn()
    conn.execute("DELETE FROM notas_entrada WHERE id = ?", (entrada_id,))
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/seed-demo")
def api_seed_demo():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("DELETE FROM notas_saida")
    cur.execute("DELETE FROM notas_entrada")
    _seed_demo_data(cur)
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/limpar-notas")
def api_limpar_notas():
    conn = get_conn()
    conn.execute("DELETE FROM notas_saida")
    conn.execute("DELETE FROM notas_entrada")
    conn.commit()
    conn.close()
    return {"ok": True}


@app.post("/api/nota-rapida")
def api_nota_rapida(inp: NotaRapidaInput):
    empresa = EMPRESAS_3M.get(inp.empresa_cnpj, EMPRESAS_3M["11711501000100"])
    saida = calcular_nota_saida(
        {"tipo_operacao": inp.tipo_operacao, "valor": inp.valor, "elegivel_anexo_x": inp.elegivel_anexo_x},
        empresa=empresa,
        ano=inp.ano,
        rbt12=inp.rbt12,
        fator_r_pct=15.0,
    )
    cred_reg = calcular_credito_entrada(
        {"tipo_fornecedor": "REGIME_REGULAR", "categoria": "INSUMOS", "valor": inp.custo_fornecedor_regular, "aliquota_iva_nota": 26.5},
        ano=inp.ano,
    )
    cred_inf = calcular_credito_entrada(
        {"tipo_fornecedor": "INFORMAL", "categoria": "TERCEIRIZADO_EVENTO", "valor": inp.custo_informal},
        ano=inp.ano,
    )
    return {"saida": saida, "credito_regular": cred_reg, "alerta_informal": cred_inf}


@app.get("/api/auditor-rfb")
def api_auditor_rfb(q: str = Query(..., min_length=2)):
    """Consulta o banco oficial SQLite da Receita Federal (V0059) compilado no TaxHub 360."""
    if not os.path.exists(RFB_DB_PATH):
        return {"disponivel": False, "servicos": [], "ncms": []}
    conn = sqlite3.connect(RFB_DB_PATH)
    conn.row_factory = sqlite3.Row
    cur = conn.cursor()
    q_like = f"%{q.strip()}%"
    servicos = [
        dict(r)
        for r in cur.execute(
            """
            SELECT DISTINCT LC.LSLC_CD AS item_lc116, LC.LSLC_DESCRICAO AS descricao_lc116,
                   N.NBS_CD AS nbs, N.NBS_DESCRICAO AS descricao_nbs,
                   ST.SITR_CD AS cst, CT.CLTR_CD AS cClassTrib,
                   CT.CLTR_DESCRICAO AS descricao_cClassTrib,
                   PR.PERE_VALOR AS reducao_pct
              FROM LISTA_SERVICOS_LC_116 LC
              LEFT JOIN CLASSIF_NBS_INDOP_LC CNIL ON CNIL.CNIL_LSLC_CD = LC.LSLC_CD
              LEFT JOIN NBS N ON CNIL.CNIL_NBS_CD = N.NBS_CD
              LEFT JOIN CLASSIFICACAO_TRIBUTARIA CT ON CNIL.CNIL_CLTR_ID = CT.CLTR_ID
              LEFT JOIN SITUACAO_TRIBUTARIA ST ON CT.CLTR_SITR_ID = ST.SITR_ID
              LEFT JOIN PERCENTUAL_REDUCAO PR ON PR.PERE_CLTR_ID = CT.CLTR_ID AND PR.PERE_TBTO_ID = 2
             WHERE LC.LSLC_CD LIKE ? OR UPPER(LC.LSLC_DESCRICAO) LIKE UPPER(?) OR UPPER(N.NBS_DESCRICAO) LIKE UPPER(?)
             LIMIT 15
            """,
            (q_like, q_like, q_like),
        ).fetchall()
    ]
    ncms = [
        dict(r)
        for r in cur.execute(
            """
            SELECT NCM_CD AS ncm, NCM_DESCRICAO AS descricao
              FROM NCM
             WHERE (NCM_CD LIKE ? OR UPPER(NCM_DESCRICAO) LIKE UPPER(?))
               AND LENGTH(NCM_CD) = 8
               AND (NCM_FIM_VIGENCIA IS NULL OR NCM_FIM_VIGENCIA >= '2026-01-01')
             LIMIT 15
            """,
            (f"{q.strip().replace('.', '')}%", q_like),
        ).fetchall()
    ]
    conn.close()
    return {"disponivel": True, "servicos": servicos, "ncms": ncms}


@app.post("/api/enquadramento")
def api_enquadramento(inp: EnquadramentoInput):
    return simular_enquadramento_regime(
        empresa_cnpj=inp.empresa_cnpj,
        faturamento_mensal=inp.faturamento_mensal,
        rbt12=inp.rbt12,
        pct_eventos=inp.pct_eventos,
        pct_locacao=inp.pct_locacao,
        pct_venda=inp.pct_venda,
        pct_servicos_gerais=inp.pct_servicos_gerais,
        pct_clientes_b2b=inp.pct_clientes_b2b,
        compras_regime_regular=inp.compras_regime_regular,
        compras_simples_puro=inp.compras_simples_puro,
        terceirizados_informais=inp.terceirizados_informais,
        folha_clt_mensal=inp.folha_clt_mensal,
        outras_despesas_dedutiveis=inp.outras_despesas_dedutiveis,
    )


@app.get("/", response_class=HTMLResponse)
def home():
    root_index = os.path.join(BASE_DIR, "index.html")
    if os.path.exists(root_index):
        with open(root_index, "r", encoding="utf-8") as f:
            return f.read()
    index_path = os.path.join(STATIC_DIR, "index.html")
    with open(index_path, "r", encoding="utf-8") as f:
        return f.read()
