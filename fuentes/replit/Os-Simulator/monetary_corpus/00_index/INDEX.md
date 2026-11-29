# Monetary Corpus — Índice

> Biblioteca de contraste técnico para AETH3R-OS. Ver `docs/STELE_MEMORY.md §2` para vinculación conceptual con el sistema interno.

**Frase rectora del corpus:**
> *"Todo sistema monetario real es una máquina de transición autorizada: define quién puede mover valor, cuándo, con qué identidad, bajo qué score, con qué finalidad y con qué reversibilidad."*

---

## Estado

- ✅ Estructura de carpetas creada.
- ⏳ PDFs **no descargados**. La descarga es trabajo manual del usuario o tarea posterior.
- ⏳ Esta es **biblioteca de referencia**, no contenido auto-generado. El sistema NO inventa documentación bancaria.

---

## Estructura

```
monetary_corpus/
  00_index/                  ← este archivo
  01_fiat/                   ← bancos centrales por jurisdicción
    fed/  ecb/  bis/  imf/  boe/  pboc/
  02_settlement/             ← infraestructura de pagos
    fedwire/  fednow/  target_t2/  t2s/  tips/  rtgs_chaps/
    correspondent_banking/  swap_lines/
  03_cbdc_tokenized_money/   ← dinero programable
    digital_euro/  mbridge/  agora/  pine/  tokenized_reserves/  offline_cbdc/
  04_defi_tradfi_policy/     ← regulación y stablecoins
    stablecoins/  mica/  fatf_travel_rule/  self_custody/
    permissioned_defi/  tokenized_deposits/
  05_scoring_risk/           ← capital, riesgo, scoring
    basel_iii/  capital_ratios/  risk_weighting/  stress_testing/
    aml_kyc/  sovereign_risk/  credit_scoring/
  06_crypto_infra/           ← infraestructura cripto
    bitcoin/  ethereum/  lightning/  rollups/  mev/  validators/
    stablecoin_reserves/  rwa_tokenization/
  07_history/                ← contexto histórico
    bretton_woods/  nixon_shock/  eurodollar/  shadow_banking/
    gold_standard/  petrodollar/  sdr/  crises/
  08_graph/                  ← modelo conceptual
    entities/  concepts/  flows/  policies/  anomalies/  conflicts/
```

---

## Núcleo de arranque — 23 fuentes semilla

### 1. Fiat oficial, reservas, settlement y liquidez

**Federal Reserve / NY Fed**
1. **Fedwire + ISO 20022 + marco legal-operativo** — Fed migró Fedwire Funds Service a ISO 20022 (jul 2025). Ampliación de horarios estudio 2028/2029. → `01_fiat/fed/`
2. **Repo / reverse repo / implementación monetaria** — definiciones operacionales NY Fed. → `01_fiat/fed/`
3. **Open Market Operations 2025** — informe anual: SOMA, repos, reverse repos, facilities. → `01_fiat/fed/`

**ECB / Eurosystem**
4. **T2 / TARGET Services documentation hub** — settlement euros, liquidity management. → `01_fiat/ecb/` + `02_settlement/target_t2/`
5. **T2S User Requirements Document R2026.JUN** — DvP en dinero de banco central. → `02_settlement/t2s/`
6. **T2-T2S Consolidation Business Description** — consolidación TARGET2 ↔ T2S. → `02_settlement/target_t2/`

**Bank of England**
7. **RTGS + CHAPS brief intro** — pagos individuales irrevocables RTGS. → `02_settlement/rtgs_chaps/`
8. **RTGS/CHAPS annual report 2024/25** — renovación cerrada, nueva estrategia. → `02_settlement/rtgs_chaps/`

### 2. CBDC, tokenización y dinero programable

9. **BIS — Tokenisation in the context of money and other assets** — central bank money + tokenized assets + settlement. → `03_cbdc_tokenized_money/`
10. **BIS Annual Economic Report 2025 — Next-generation monetary system** — Project Pine. → `03_cbdc_tokenized_money/pine/`
11. **BIS — Finternet** (Carstens & Nilekani) — unified ledgers, tokenized money/assets. → `03_cbdc_tokenized_money/`
12. **BIS — Project mBridge** — multi-CBDC PvP cross-border. >$22M FX PvP. → `03_cbdc_tokenized_money/mbridge/`
13. **IMF — Central Bank Exploration of Tokenized Reserves** (Fintech Note 2025). → `03_cbdc_tokenized_money/tokenized_reserves/`
14. **IMF — CBDC with limited connectivity / offline settlement**. → `03_cbdc_tokenized_money/offline_cbdc/`
15. **ECB — Digital euro preparation phase closing report (Oct 2025)** — rulebook + consulta. → `03_cbdc_tokenized_money/digital_euro/`
16. **ECB — Digital euro Rulebook Development Group progress reports**. → `03_cbdc_tokenized_money/digital_euro/`

### 3. DeFi, stablecoins y banca tradicional

17. **IMF — Understanding Stablecoins (2025)** — separación stablecoin vs CBDC vs depósito. → `04_defi_tradfi_policy/stablecoins/`
18. **BIS FSI — Stablecoin-related yields: regulatory approaches** — cap >$280B sep 2025. → `04_defi_tradfi_policy/stablecoins/`
19. **FATF — Targeted Report on Stablecoins and Unhosted Wallets** — AML/KYC pure. → `04_defi_tradfi_policy/fatf_travel_rule/`
20. **ESRB — Crypto-assets and decentralised finance (2025)** — riesgos europeos. → `04_defi_tradfi_policy/`
21. **Liberty Street Economics** — stablecoins / permissionless payment infrastructure (NY Fed blog). → `04_defi_tradfi_policy/stablecoins/`
22. **Coin Center — self-custody policy priorities** — contraste ideológico. → `04_defi_tradfi_policy/self_custody/`
23. **Atlantic Council — CBDC Tracker / Crypto Regulation Tracker** — mapa vivo global. → `00_index/` (referencia transversal)

---

## Orden de lectura prioritaria

1. BIS — Tokenisation in the context of money and other assets
2. BIS — Annual Economic Report 2025 (cap. next-generation monetary system)
3. ECB — Digital euro preparation phase closing report 2025
4. Fed/NY Fed — Fedwire ISO 20022 + repo/reverse repo + OMO 2025
5. BoE — RTGS/CHAPS intro + annual report
6. IMF — Understanding Stablecoins
7. FATF — Stablecoins and Unhosted Wallets
8. ESRB — Crypto-assets and DeFi
9. Liberty Street Economics — stablecoins + permissionless infrastructure
10. Coin Center — self-custody policy priorities

---

## Queries dirigidas para descarga

```
site:bis.org tokenisation central bank money settlement tokenized deposits pdf
site:bis.org Project Agorá tokenised deposits cross-border payments pdf
site:bis.org Project mBridge CBDC PvP FX settlement pdf
site:bis.org Basel III consolidated framework capital ratios risk weights
site:ecb.europa.eu digital euro rulebook progress report pdf
site:ecb.europa.eu T2 TARGET Services RTGS liquidity management pdf
site:ecb.europa.eu T2S delivery versus payment central bank money pdf
site:federalreserve.gov Fedwire ISO 20022 operating circular Regulation J
site:newyorkfed.org repo reverse repo SOMA open market operations annual report
site:bankofengland.co.uk RTGS CHAPS annual report renewal settlement
site:imf.org stablecoins fintech note CBDC tokenized reserves pdf
site:fatf-gafi.org stablecoins unhosted wallets travel rule pdf
site:esrb.europa.eu crypto-assets decentralised finance stablecoins pdf
```

---

## Extensión BRICS pendiente (decisión del usuario)

Ver `docs/STELE_MEMORY.md §2.3` y `§2.4`. Recomendación abierta a confirmar:

- **PBoC** (China) — e-CNY producción real, CIPS settlement → carpeta `01_fiat/pboc/` ya existe.
- **CBR** (Russia) — digital ruble piloto, SPFS → crear `01_fiat/cbr/`.
- **RBI** (India) — digital rupee piloto, UPI → crear `01_fiat/rbi/`.
- **BCB** (Brazil) — PIX → ya en `01_fiat/` general.
- **SARB** (South Africa) — Project Khokha → crear `01_fiat/sarb/`.

Oficinas de patentes a extender en L4 QuantumMarket: Rospatent, INPI Brasil, IP India (CGPDTM), KIPO. Ver STELE §2.4.

---

## Primer grafo conceptual

(Material para `08_graph/concepts/`)

```
CENTRAL BANK MONEY
  → reserves → RTGS → settlement finality → liquidity windows
  → collateral eligibility → monetary policy implementation

COMMERCIAL BANK MONEY
  → deposits → credit creation → capital ratios → risk weighting
  → liquidity coverage → stress testing

TOKENIZED MONEY
  → CBDC → tokenized reserves → tokenized deposits → stablecoins
  → programmable constraints → identity/payment linkage

CRYPTO MONEY
  → UTXO/accounts → validators/miners → fee markets
  → MEV/sequencers → bridges → liquidity pools

POLICY LAYER
  → AML/KYC → Travel Rule → MiCA → Basel III → sanctions → sovereign risk

SCORING LAYER
  → credit scoring → collateral valuation → liquidity scoring
  → volatility scoring → sovereign scoring → on-chain reputation

TRANSITION SEMANTICS
  → who can move value → under what condition → with what finality
  → reversible or irreversible → permissioned or permissionless
  → audited or opaque
```

---

**Última revisión**: 2026-05-08  
**Mantenedor**: usuario + agente, anotación en `STELE_MEMORY.md §9`

---

## Anexo C2.2.X — Forex simbólico interno

`aeth3r_core/tick/forex.py` (cerrado 2026-05-08) provee tabla simbólica interna de 9 divisas (USD/EUR + BRICS CNY/RUB/INR/ZAR/BRL + JPY/GBP) con `SIMULATION_MODE=True` hard-coded y disclaimer obligatorio `"NO REAL — SIMULATION ONLY"`. **NO sustituye este corpus** — es complemento programático para tests/integración del kernel. Las decisiones de diseño (BRICS+, CBDCs separadas como `digital_currency_reference`, vocab cerrado `MONETARY_POLES`) reflejan el marco monetario externo documentado en `STELE_MEMORY.md §2`. Cualquier ampliación del corpus debe revisar coherencia con el módulo (y viceversa).
