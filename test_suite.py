import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi.testclient import TestClient
from app import app

def run_tests():
    client = TestClient(app)
    r = client.get("/")
    assert r.status_code == 200 and "3M Produções" in r.text, "Home failed"

    for ano in [2026, 2027, 2033]:
        rc = client.post("/api/config?consolidado=false", json={
            "empresa_cnpj": "11711501000100",
            "ano": ano,
            "rbt12": 900000,
            "folha_clt_mensal": 8500,
            "outras_despesas_dedutiveis": 6500,
        })
        assert rc.status_code == 200
        sim = rc.json()["simulacao"]
        m = sim["melhor_regime"]
        cred = sim["resumo_entradas"]["credito_iva_a_abater"]
        print(f"=== ANO {ano} | Melhor: {m['regime']} = R$ {m['imposto_total']:,.2f} | Cred IVA: R$ {cred:,.2f} ===")

    # Test Enquadramento de Regime & Transição
    for fat in [80000, 180000, 350000]:
        re = client.post("/api/enquadramento", json={
            "empresa_cnpj": "11711501000100",
            "faturamento_mensal": fat,
            "rbt12": fat * 12,
            "pct_eventos": 60,
            "pct_locacao": 25,
            "pct_venda": 10,
            "pct_servicos_gerais": 5,
            "pct_clientes_b2b": 70,
            "compras_regime_regular": fat * 0.30,
            "compras_simples_puro": fat * 0.06,
            "terceirizados_informais": fat * 0.12,
            "folha_clt_mensal": fat * 0.10,
            "outras_despesas_dedutiveis": fat * 0.08,
        })
        assert re.status_code == 200
        enq = re.json()
        print(f"=== ENQUADRAMENTO Fat R$ {fat:,.0f}/mes (RBT12 R$ {fat*12:,.0f}): {enq['veredito_2026']} ===")
        for lt in enq["linha_tempo"]:
            print(f"  {lt['ano']}: Vencedor={lt['vencedor']} ({lt['vencedor_aliquota_pct']}%) | SN={lt['simples_puro']} | HIB={lt['simples_hibrido']} | PRES={lt['lucro_presumido']} | REAL={lt['lucro_real']}")

    # Restore default config
    client.post("/api/seed-demo")
    client.post("/api/config?consolidado=false", json={
        "empresa_cnpj": "11711501000100", "ano": 2026, "rbt12": 900000, "folha_clt_mensal": 8500, "outras_despesas_dedutiveis": 6500
    })

    print("ALL BACKEND TESTS PASSED!")

if __name__ == "__main__":
    run_tests()
