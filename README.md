# 3M Produções — Calculadora Fiscal & Estratégia CBS/IBS

Aplicação web de planejamento tributário desenvolvida para os dois CNPJs do grupo **3M Produções**:
- **3M Produções Eventos e Stands LTDA (`11.711.501/0001-00`)** — São Paulo/SP (Nome Fantasia: *Aline Eventos*)
- **3M Produções e Cenografia LTDA (`29.929.063/0001-09`)** — Jarinu/SP

## Como Iniciar
Execute no terminal ou dê duplo clique em `Iniciar_3M_Tax_Strategy.bat`:
```powershell
python run_app.py
```
Acesse no navegador: `http://127.0.0.1:8056/`

## Funcionalidades Principais
1. **Estratégia & Menor Imposto**: Compara automaticamente **Simples Nacional Puro (DAS)**, **Simples Nacional Híbrido (2027+)**, **Lucro Presumido** e **Lucro Real** nos cenários `2026`, `2027` e `2033`.
2. **Notas de Saída (Vendas, Locações e Serviços)**: Calcula o imposto por nota, aplicando automaticamente a dedução de ISS na locação de bens móveis (Súmula Vinculante 31 STF até 2032) e a redução de **60% do Anexo X (`cClassTrib 200039`, Art. 139 da LC 214/2025)** para feiras/eventos.
3. **Fornecedores, Terceirizados & Créditos (Imposto a Abater)**: Mostra quanto cada nota de entrada abate em CBS/IBS (Art. 47 LC 214/2025), PIS/COFINS, ICMS e IRPJ/CSLL, além do alerta de passivo previdenciário e perda de crédito para **terceirizados informais** e o alerta de **20% de INSS patronal para MEI em obras/pintura (LC 123/2006 Art. 18-B)**.
4. **Simulador Rápido de Orçamento & Guia Direto das Leis + Banco Oficial RFB V0059** (integrado ao banco SQLite de `Loja Mercado Livre`).

## Nota no Obsidian Vault
Registrado em `0. Obsidian Vault - Memoria Central/02 - Negocios e Empreendimentos/3M Tax Strategy.md`.
