<div align="center">

# Multidimensional Temporal Analysis of Glassdoor Reviews for Employee Satisfaction

**Longitudinal NLP & Panel Econometrics on 1.07M+ Employee Reviews Across 87 US Fortune-Listed Companies (2008–2026)**

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![Gensim](https://img.shields.io/badge/Gensim-4.4.0-FF6F00?style=for-the-badge)](https://radimrehurek.com/gensim/)
[![Statsmodels](https://img.shields.io/badge/Statsmodels-0.15.0-150458?style=for-the-badge)](https://www.statsmodels.org/)
[![Corpus](https://img.shields.io/badge/Reviews-1%2C073%2C616-2E75B6?style=for-the-badge)](#dataset--corpus-pipeline)
[![Companies](https://img.shields.io/badge/Companies-87-548235?style=for-the-badge)](#dataset--corpus-pipeline)
[![LaTeX Report](https://img.shields.io/badge/Report-LaTeX%20%2F%20PDF-008080?style=for-the-badge)](research/reports/FLAME_Research_Report.tex)

*MSc Term Project — Department of Computer Science, Ramakrishna Mission Vivekananda Educational and Research Institute (RKMVERI)*  
*Author: **Ayan Kumar Batabyal** (`B2530074`) · Supervised by: **Prof. Debraj Bhattacharjee** (FLAME University)*

</div>

---

## Overview

Does the prevalence of workplace-culture-related discourse in employee reviews change systematically over time—and which underlying cultural dimensions drive those shifts?

This repository contains the end-to-end data collection, natural language processing, Latent Dirichlet Allocation (LDA) topic modelling, panel econometric testing, and publication-grade visualisation pipeline behind **"Multidimensional Temporal Analysis of Glassdoor Reviews for Employee Satisfaction."**

Using **1,073,616 Glassdoor reviews** spanning **2008 to July 2026** across **87 US companies** (drawn from Fortune's *Best Companies to Work For* lists), the project combines unsupervised topic discovery (`K = 20` topics, `9` classified as workplace culture) with **company fixed-effects OLS panel regressions** and **company-clustered standard errors** across both **year-level (16 periods)** and **era-level (5 historical eras)** specifications.

### Key Findings

| Finding | Year-Level Specification (16 Periods) | Era-Level Specification (5 Eras) |
| :--- | :---: | :---: |
| **Regression Model** | `culture_total ~ time_num + Company FE` | `culture_total ~ era_num + Company FE` |
| **Sample Size ($N$)** | `1,012,194` reviews (`87` companies) | `1,012,194` reviews (`87` companies) |
| **Time Coefficient ($\beta$)** | **`+0.003937`** (`SE = 0.000771`, `t = 5.105`) | **`+0.014238`** (`SE = 0.002780`, `t = 5.122`) |
| **Statistical Significance** | **`p = 3.30 × 10⁻⁷`** (`95% CI [0.0024, 0.0054]`) | **`p = 3.03 × 10⁻⁷`** (`95% CI [0.0088, 0.0197]`) |
| **Model-Implied Total Shift** | **`+0.0591`** (`41.7% → 47.6%`, **`+14.1%` relative**) | **`+0.0570`** (`41.8% → 46.4%` across eras) |
| **BH-Significant Topics** | **8 / 9** (`α = 0.05`, Benjamini–Hochberg FDR) | **7 / 9** (`α = 0.05`, Benjamini–Hochberg FDR) |
| **Categorical $F$-Test** | `F = 30.60` (`p = 4.23 × 10⁻²⁸`) | `F = 67.79` (`p = 8.65 × 10⁻²⁶`) |
| **Robustness Checks Passing** | **5 / 5** (`p < 0.001` across all specs) | **5 / 5** (`p < 0.001` across all specs) |

- **Non-Monotonic Structural Acceleration:** Culture discourse remained modest through 2016 (`~41.7%–42.2%`), surged sharply between **2017 and 2020** (`+2.9 pp` inter-era jump from `42.0%` to `44.9%`), and stabilised at a plateau across **2021–2024 (`46.5%`)** and **2025–2026 (`46.4%`)**.
- **Divergent Topic Dynamics:** Aggregate growth masks major compositional shifts—**Work-Life Balance & Culture (T4)** surged (`+5.4 pp` across eras) alongside **Friendly Work Environment (T15)** (`+4.7 pp`), whereas **Culture & Belonging (T18)** (`-4.4 pp`) and **Negative Management & Toxicity (T6)** (`-4.3 pp`) declined substantially. **Team Leadership & Communication (T0)** showed no significant linear trend (`p = 0.319`).
- **Text Discourse vs. Star Ratings:** Text-derived culture prevalence detects a substantially stronger temporal signal (`p < 4 × 10⁻⁷`) than Glassdoor's numerical *Culture & Values* star rating (`β = +0.0218`, `p = 0.036`), while decomposing opposing dimensional trends that a single 1–5 star score collapses.

---

## Visual Highlights

### 1. Year-Level vs. Era-Level Trajectory
<p align="center">
  <img src="research/figures/era_vs_yearly_comparison.png" alt="Year-level vs Era-level Culture Discourse Comparison" width="95%">
</p>

### 2. Multidimensional Topic Shifts Across Five Eras
<p align="center">
  <img src="research/figures/era_topic_heatmap.png" alt="Culture Topic Prevalence Heatmap Across Eras" width="95%">
</p>

### 3. Topic-Level Regression Coefficients (Dual Specification Forest Plot)
<p align="center">
  <img src="research/figures/era_forest_plot.png" alt="Era vs Yearly Specification Forest Plot" width="88%">
</p>

<details>
<summary><b>View All Generated Figures & Interactive Visualization</b></summary>

| File | Description |
| :--- | :--- |
| [`fig1_coherence_vs_k.png`](research/figures/fig1_coherence_vs_k.png) | LDA topic coherence ($C_v$) grid search across $K \in \{5, 7, 10, 12, 15, 20\}$ (best $K=20$, seed $42$: $C_v = 0.5522$) |
| [`fig2_culture_total_trend.png`](research/figures/fig2_culture_total_trend.png) | Aggregate culture discourse prevalence trajectory (`2008–2011` baseline through `2026`) |
| [`fig3_culture_topics_lines.png`](research/figures/fig3_culture_topics_lines.png) | Multi-line temporal trajectories for all 9 individual culture topics |
| [`fig4_forest_plot.png`](research/figures/fig4_forest_plot.png) | Year-level forest plot of model-implied total change ($15 \times \beta$) and 95% CIs |
| [`fig5_rating_trends.png`](research/figures/fig5_rating_trends.png) | Glassdoor numerical star rating trends across 7 rating dimensions |
| [`fig6_robustness.png`](research/figures/fig6_robustness.png) | Sensitivity analysis across alternative sample specifications |
| [`fig7_heatmap.png`](research/figures/fig7_heatmap.png) | Topic prevalence heatmap across periods |
| [`fig8_topic_frequency.png`](research/figures/fig8_topic_frequency.png) | Dominant-topic vs. weighted assignment counts across all 20 LDA topics |
| [`fig9_lda_visualization.html`](research/figures/fig9_lda_visualization.html) | Interactive `pyLDAvis` topic distance & term-saliency explorer (open locally in browser) |
| [`era_culture_total_bars.png`](research/figures/era_culture_total_bars.png) | Five-era culture prevalence bar chart with inter-era percentage-point deltas |
| [`era_vs_yearly_comparison.png`](research/figures/era_vs_yearly_comparison.png) | Dual-panel overlay of annual trajectory and five-era averages |
| [`era_topic_heatmap.png`](research/figures/era_topic_heatmap.png) | Dual heatmap showing absolute era prevalence (%) and $\Delta$ pp vs. 2008–2012 baseline |
| [`era_forest_plot.png`](research/figures/era_forest_plot.png) | Side-by-side comparison of era-level and year-level topic coefficients |

</details>

---

## Methodology & Pipeline Architecture

```mermaid
flowchart LR
    A["1. Scraping<br/>glassdoor_scraper/<br/>100 Companies"] --> B["2. Merge & Audit<br/>merge_dataset.py<br/>87 Companies (≥500)<br/>1,073,616 Reviews"]
    B --> C["3. NLP Preprocessing<br/>preprocess_text.py<br/>Lemmatization + Bigrams<br/>1,028,110 Docs · 27,443 Terms"]
    C --> D["4. LDA Topic Model<br/>lda_grid_search.py<br/>K=20, Seed=42<br/>Cv = 0.5522"]
    D --> E["5. Classification<br/>classify_topics.py<br/>9 Culture / 11 Non-Culture"]
    E --> F["6. Panel Econometrics<br/>temporal_test.py & era_analysis.py<br/>OLS + Company FE + Clustered SEs<br/>N = 1,012,194"]
    F --> G["7. Robustness & Ratings<br/>robustness_checks.py<br/>rating_trends.py"]
    G --> H["8. Figures & Report<br/>generate_plots.py · era_figures.py<br/>FLAME_Research_Report.tex"]
```

### Dataset & Corpus Pipeline

1. **Collection (`glassdoor_scraper/`):** Scraped Glassdoor reviews (overall & sub-ratings, pros, cons, advice to management, metadata) across 100 US companies from Fortune's *Best Companies to Work For* lists spanning technology, financial services, healthcare, hospitality, retail, and professional services.
2. **Merging & Quality Audit (`merge_dataset.py`, `patch_missing_dates.py`):** Excluded 13 companies with fewer than 500 reviews and removed 7 duplicate review IDs, yielding **87 companies** and **1,073,616 reviews** (`master_dataset.parquet`). Resolved day-first vs. ISO date-format parsing discrepancies across raw exports.
3. **Text Preprocessing (`preprocess_text.py`):** Lowercased text, removed URLs/non-alphabetic tokens, filtered English stopwords while preserving negation/sentiment words (`not`, `no`, `never`, `toxic`, `poor`, `fair`, etc.), applied WordNet lemmatization, detected frequent bigrams via Gensim `Phrases` (`min_count=10`, `threshold=15.0`, e.g., `life_balance`, `team_member`, `fast_paced`), and filtered short documents (`45,506` reviews excluded) to produce **1,028,110 documents** and a **27,443-term** dictionary (`no_below=10`, `no_above=0.50`).
4. **LDA Grid Search (`lda_grid_search.py`):** Evaluated candidate topic counts $K \in \{5, 7, 10, 12, 15, 20\}$ across three random seeds (`42`, `100`, `2026`) using `LdaMulticore` (`passes=10`, `iterations=50`). Selected **`K = 20` (seed `42`)**, achieving the highest $C_v$ coherence (**`0.5522`**; 3-seed mean **`0.5515`**).
5. **Topic Classification (`classify_topics.py`):** Classified the 20 topics into **9 culture-related topics** and **11 non-culture topics** (benefits, pay, career advancement, client work, training, operations). Removing `15,916` documents with missing/unparseable dates yields the temporal regression sample of **$N = 1{,}012{,}194$**.

### Nine Classified Culture Topics (Year & Era Results)

| ID | Topic Label | Year $\beta$ (BH $p$) | Era $\beta$ (BH $p$) | Era 0 → Era 4 ($\Delta$ pp) | Direction |
| :---: | :--- | :---: | :---: | :---: | :---: |
| **T0** | Team Leadership & Communication | `+0.00043` (`0.319` ns) | `+0.00164` (`0.318` ns) | `5.1% → 5.9%` (`+0.8 pp`) | Stable (ns) |
| **T4** | Work-Life Balance & Culture | `+0.00393` (`<0.001` \*\*\*) | `+0.01371` (`<0.001` \*\*\*) | `2.7% → 8.0%` (`+5.4 pp`) | Increasing |
| **T6** | Negative Management & Toxicity | `-0.00264` (`<0.001` \*\*\*) | `-0.00938` (`<0.001` \*\*\*) | `8.8% → 4.6%` (`-4.3 pp`) | Decreasing |
| **T10** | High Pressure & Stress | `+0.00151` (`<0.001` \*\*\*) | `+0.00532` (`<0.001` \*\*\*) | `2.6% → 4.6%` (`+2.0 pp`) | Increasing |
| **T13** | Employee Care & Respect | `-0.00062` (`0.013` \*) | `-0.00193` (`0.072` ns) | `3.6% → 2.8%` (`-0.8 pp`) | Decreasing (Year-only) |
| **T15** | Friendly Work Environment | `+0.00309` (`<0.001` \*\*\*) | `+0.01072` (`<0.001` \*\*\*) | `2.9% → 7.6%` (`+4.7 pp`) | Increasing |
| **T16** | Organizational Culture & Change | `+0.00037` (`0.027` \*) | `+0.00139` (`0.022` \*) | `4.8% → 4.2%` (`-0.6 pp` raw)* | Increasing (within-FE) |
| **T18** | Culture & Belonging | `-0.00313` (`<0.001` \*\*\*) | `-0.01104` (`<0.001` \*\*\*) | `8.4% → 4.0%` (`-4.4 pp`) | Decreasing |
| **T19** | Work Hours & Flexibility | `+0.00100` (`<0.001` \*\*\*) | `+0.00380` (`<0.001` \*\*\*) | `3.0% → 4.7%` (`+1.8 pp`) | Increasing |

<sub>*\* Note: T16 exhibits a positive within-company FE slope despite slightly lower unadjusted era averages due to company-composition shifts over time. Significance markers (`*** p < 0.001`, `* p < 0.05`, `ns = not significant`) follow BH FDR correction across 9 tests at `α = 0.05`.*</sub>

---

## Repository Structure

```text
Employee_Branding/
├── glassdoor_scraper/                    # Automated Selenium + undetected-chromedriver Glassdoor scraper
│   ├── config.py                         # Company slugs, employer IDs, and scraper settings
│   ├── exporter.py                       # Deduplication and CSV/XLSX export utilities
│   ├── main.py                           # CLI entry point with checkpointing & resume support
│   ├── parser.py                         # HTML review card parser (text, star ratings, metadata)
│   └── scraper.py                        # Anti-bot resilient pagination & extraction engine
│
├── research/                             # Core NLP, LDA & econometric analysis pipeline
│   ├── configs/
│   │   └── config.py                     # Paths, filtering thresholds, stopwords & LDA grid config
│   ├── src/
│   │   ├── data_audit/                   # Audit, merging & date-recovery scripts
│   │   │   ├── audit_data.py             # Raw dataset profiling & schema audit
│   │   │   ├── merge_dataset.py          # Merge company files, filter ≥500 reviews, deduplicate
│   │   │   └── patch_missing_dates.py    # Recover day-first review dates from raw exports
│   │   ├── preprocessing/
│   │   │   └── preprocess_text.py        # Cleaning, lemmatization, bigrams, BoW & dictionary
│   │   ├── topic_modeling/
│   │   │   ├── lda_grid_search.py        # Coherence grid search across K and random seeds
│   │   │   └── classify_topics.py        # Culture/non-culture mapping & doc-topic proportions
│   │   ├── temporal_analysis/
│   │   │   └── temporal_test.py          # Year-level OLS + company FE + BH FDR & period F-test
│   │   ├── era_analysis.py               # 5-era OLS, individual topics, ratings & era robustness
│   │   ├── era_figures.py                # Era comparison bars, heatmap & dual forest plot
│   │   ├── statistics/
│   │   │   ├── rating_trends.py          # Temporal trend regressions on 7 Glassdoor star ratings
│   │   │   └── robustness_checks.py      # Endpoint exclusions & 517/company balanced sampling
│   │   ├── analysis/
│   │   │   └── topic_frequency.py        # Dominant-topic & weighted counts (fig8)
│   │   └── visualization/
│   │       ├── generate_plots.py         # Publication figures (fig1–fig7)
│   │       └── lda_visualize.py          # Interactive pyLDAvis HTML generator (fig9)
│   ├── figures/                          # All 12 static PNGs + interactive pyLDAvis HTML
│   ├── results/                          # JSON/CSV/Parquet outputs & saved best LDA model
│   │   ├── data_quality/                 # Data audit & merge logs
│   │   ├── lda/                          # Coherence scores, topic classification & best K=20 model
│   │   ├── robustness/                   # Year-level & era-level robustness JSONs
│   │   ├── statistics/                   # Hypothesis test, BH-FDR, rating & topic frequency outputs
│   │   └── temporal/                     # Yearly topic means & company date audit CSVs
│   ├── reports/
│   │   └── FLAME_Research_Report.tex     # Complete Overleaf-ready LaTeX research report
│   └── requirements.txt                  # Pinned research pipeline dependencies
│
├── FLAME_Research_Report_Final_Draft.pdf # Compiled MSc project report (PDF)
├── Employee_Branding_Project_report.pdf  # Project report version
├── Methodology Architecture_ LDA Workplace Culture Framework.png
├── project_overview.md                   # Stage-by-stage technical summary
├── requirements.txt                      # Scraper dependencies
└── .env.example                          # Environment variable template for scraper credentials
```

---

## Quick Start

### 1. Environment Setup

```bash
# Clone the repository
git clone https://github.com/Ayan074/Multidimensional-Temporal-Analysis-of-Glassdoor-Reviews-for-Employee-Satisfaction.git
cd Multidimensional-Temporal-Analysis-of-Glassdoor-Reviews-for-Employee-Satisfaction

# Create and activate a Python virtual environment
python -m venv venv
# Windows:
.\venv\Scripts\activate
# Linux / macOS:
source venv/bin/activate

# Install research pipeline dependencies
pip install -r research/requirements.txt
```

### 2. Running the Research Pipeline

Run scripts sequentially from the repository root (note: raw review files reside under `research/data/raw/` and are not redistributed due to Glassdoor's Terms of Service):

```bash
# 1. Data audit, merging (≥500 reviews/company) & date validation
python research/src/data_audit/merge_dataset.py

# 2. NLP preprocessing, bigram phrasing & BoW corpus generation
python research/src/preprocessing/preprocess_text.py

# 3. LDA grid search (K ∈ {5,7,10,12,15,20} × 3 seeds)
python research/src/topic_modeling/lda_grid_search.py

# 4. Culture vs. non-culture classification & doc-topic proportions
python research/src/topic_modeling/classify_topics.py

# 5. Primary year-level hypothesis testing (OLS + FE + BH FDR + F-test)
python research/src/temporal_analysis/temporal_test.py

# 6. Rating trends & year-level robustness checks
python research/src/statistics/rating_trends.py
python research/src/statistics/robustness_checks.py

# 7. Supplementary 5-era analysis & robustness
python research/src/era_analysis.py

# 8. Topic frequencies & publication figures
python research/src/analysis/topic_frequency.py
python research/src/visualization/generate_plots.py
python research/src/era_figures.py
python research/src/visualization/lda_visualize.py
```

---

## Glassdoor Scraper Module (`glassdoor_scraper/`)

The repository also includes the custom Selenium/Chrome scraper built for longitudinal collection of review text, sub-ratings, CEO approval, business outlook, and employment status.

<details>
<summary><b>Scraper Setup, Credentials & CLI Usage</b></summary>

#### Install Scraper Dependencies
```bash
pip install -r requirements.txt
```
Prerequisites: **Python 3.10+**, **Google Chrome**, and a **Glassdoor account**.

#### Configure Credentials
```bash
copy .env.example .env
```
Edit `.env`:
```env
GLASSDOOR_EMAIL=your_email@example.com
GLASSDOOR_PASSWORD=your_password
```

#### CLI Commands
```bash
# Scrape all reviews for default configured company
python -m glassdoor_scraper.main

# Scrape a specific company configured in glassdoor_scraper/config.py
python -m glassdoor_scraper.main --company cisco

# Scrape first 10 pages in visible Chrome (useful for CAPTCHA handling)
python -m glassdoor_scraper.main --pages 10 --no-headless

# Start from a specific page
python -m glassdoor_scraper.main --start-page 50

# Export already-scraped raw CSV to cleaned CSV/XLSX
python -m glassdoor_scraper.main --export-only

# Reset checkpoint and start fresh
python -m glassdoor_scraper.main --clear-checkpoint
```

To add new companies, append entries to `COMPANIES` in `glassdoor_scraper/config.py` using the company's Glassdoor URL slug and `E{ID}` employer code (`.../CompanyName-Reviews-E{ID}.htm`). Outputs and checkpoints are saved in `glassdoor_scraper/data/`.

</details>

---

## Report & Reproducibility

- **LaTeX Source:** [`research/reports/FLAME_Research_Report.tex`](research/reports/FLAME_Research_Report.tex) (Overleaf-ready, complete tables, equations, BH-corrected outputs, and figure references).
- **Compiled Reports:** [`FLAME_Research_Report_Final_Draft.pdf`](FLAME_Research_Report_Final_Draft.pdf) and [`Employee_Branding_Project_report.pdf`](Employee_Branding_Project_report.pdf).
- **Machine-Readable Results:** All summary statistics, topic classifications, regression coefficients, and robustness metrics are stored in [`research/results/`](research/results/).

---

## Ethics & Data Availability

- This project analyses publicly available employer reviews for **academic research purposes only**.
- No personally identifying reviewer information is collected or processed.
- In compliance with Glassdoor's Terms of Service, raw review text datasets (`master_dataset.*`, raw `.xlsx` exports) are excluded from public redistribution; derived aggregate results, topic definitions, code, and figures are provided for methodological transparency and reproducibility.

---

<div align="center">

**Ayan Kumar Batabyal** · MSc in Data Science and Artificial Intelligence · RKMVERI, Belur Math, India  
Supervised by **Prof. Debraj Bhattacharjee** · FLAME University

</div>
