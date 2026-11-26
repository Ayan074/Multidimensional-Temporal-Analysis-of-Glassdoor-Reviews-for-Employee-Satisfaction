"""
FLAME_Research_Report_Final_Draft.docx
References replaced: ONLY the 5 TA papers are used [1]-[5].
All in-text citations updated throughout to match new numbering.
DOI hyperlinks added to reference list.
"""
import json
import pandas as pd
from pathlib import Path
from docx import Document
from docx.shared import Pt, Inches, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_LINE_SPACING, WD_BREAK
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

# -- Paths -------------------------------------------------------------------
BASE = Path(r"D:\Employee_Branding")
RES  = BASE / "research" / "results"
FIGS = BASE / "research" / "figures"
TMPL = BASE / "FLAME_Research_Report_Template.docx"
OUT  = BASE / "FLAME_Research_Report_Final_Draft.docx"

# -- Load data ---------------------------------------------------------------
with open(RES/"statistics"/"hypothesis_test_results.json") as f: h6=json.load(f)
with open(RES/"statistics"/"rating_trend_results.json") as f: h7=json.load(f)
with open(RES/"robustness"/"robustness_results.json") as f: h8=json.load(f)
pm     = pd.read_csv(RES/"temporal"/"culture_topic_yearly_means.csv")
pa     = h6["primary_analysis"]
topics = h6["secondary_analysis"]["topic_results"]
cp     = h6["categorical_period_robustness"]
cv     = next(r for r in h7["results"] if r["rating"]=="culture_values")

BASELINE_PREV = round(pm.loc[pm["period"]=="2008-2011","culture_total"].values[0]*100,1)
Y2026_PREV    = round(pm.loc[pm["period"].astype(str)=="2026","culture_total"].values[0]*100,1)
REL_CHANGE    = round((Y2026_PREV - BASELINE_PREV)/BASELINE_PREV*100,1)

# ============================================================
# The 5 references (TA1-TA5) — verified from PDFs
# ============================================================
# [1] TA1 — Hutchison, Daigle & George (2018)
#     Application of latent semantic analysis in AIS academic research
#     Int. J. Account. Inf. Syst. 31 (2018) 83-96
#     https://doi.org/10.1016/j.accinf.2018.09.003
#
# [2] TA2 — Goyal, Ahuja & Guan (2018)
#     Information Systems Research Themes: A Seventeen-year Data-driven Temporal Analysis
#     Commun. AIS 43 (2018) 404-431
#     https://doi.org/10.17705/1CAIS.04323
#
# [3] TA3 — Guo, Yu, Fu & Jiang (2026)
#     Extracting policy attention from Chinese texts: LLM-enhanced dynamic topic modeling
#     Inf. Process. Manag. 63 (2026) 104760
#     https://doi.org/10.1016/j.ipm.2026.104760
#
# [4] TA4 — Levy, Mayer & Raviv (2022)
#     Economists in the 2008 financial crisis: Slow to see, fast to act
#     J. Financ. Stab. 60 (2022) 100986
#     https://doi.org/10.1016/j.jfs.2022.100986
#
# [5] TA5 — Altuntas Vural, Bastug & Gulmez (2021)
#     Sustainable brand positioning by container shipping firms: Evidence from social media
#     Transp. Res. Part D 97 (2021) 102938
#     https://doi.org/10.1016/j.trd.2021.102938

# -- Trim template -----------------------------------------------------------
doc = Document(str(TMPL))
body = doc.element.body
start_removing = False
to_remove = []
for child in list(body):
    tag = child.tag.split("}")[-1]
    if tag == "p":
        txt = "".join(r.text or "" for r in child.findall(".//" + qn("w:t")))
        if txt.strip() == "Abstract":
            start_removing = True
    if start_removing and tag != "sectPr":
        to_remove.append(child)
for el in to_remove:
    body.remove(el)

# -- Helpers -----------------------------------------------------------------
def body_para(doc, text, bold=False, italic=False, align=None, size=11):
    p = doc.add_paragraph(style="Normal")
    r = p.add_run(text)
    r.bold = bold; r.italic = italic
    r.font.name = "Cambria"; r.font.size = Pt(size)
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)
    if align: p.alignment = align
    return p

def h1(doc, text):
    p = doc.add_heading(text, level=1)
    p.paragraph_format.space_before = Pt(12)
    p.paragraph_format.space_after  = Pt(4)
    return p

def h2(doc, text):
    p = doc.add_heading(text, level=2)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(2)
    return p

def page_break(doc):
    p = doc.add_paragraph()
    p.add_run().add_break(WD_BREAK.PAGE)
    return p

def fig_caption(doc, num, text):
    p = doc.add_paragraph(style="Normal")
    r = p.add_run(f"Fig. {num}. {text}")
    r.italic = True; r.font.name = "Cambria"; r.font.size = Pt(10)
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    p.paragraph_format.space_before = Pt(2)
    p.paragraph_format.space_after  = Pt(6)
    return p

def tbl_caption(doc, num, text):
    p = doc.add_paragraph(style="Normal")
    r = p.add_run(f"Table {num}. {text}")
    r.bold = True; r.font.name = "Cambria"; r.font.size = Pt(11)
    p.paragraph_format.space_before = Pt(8)
    p.paragraph_format.space_after  = Pt(2)
    return p

def add_figure(doc, fname, width_in=5.2):
    path = FIGS / fname
    if path.exists():
        p = doc.add_paragraph()
        p.alignment = WD_ALIGN_PARAGRAPH.CENTER
        p.add_run().add_picture(str(path), width=Inches(width_in))
    return p

def simple_table(doc, headers, rows, col_widths=None, fs=10):
    t = doc.add_table(rows=1+len(rows), cols=len(headers))
    t.style = "Table Grid"
    for i, h in enumerate(headers):
        cell = t.rows[0].cells[i]
        cell.text = h
        for para in cell.paragraphs:
            para.alignment = WD_ALIGN_PARAGRAPH.CENTER
            for run in para.runs:
                run.bold = True; run.font.name = "Cambria"; run.font.size = Pt(fs)
    for ri, row in enumerate(rows):
        for ci, val in enumerate(row):
            cell = t.rows[ri+1].cells[ci]
            cell.text = str(val)
            for para in cell.paragraphs:
                for run in para.runs:
                    run.font.name = "Cambria"; run.font.size = Pt(fs)
    if col_widths:
        for row in t.rows:
            for ci, cell in enumerate(row.cells):
                if ci < len(col_widths):
                    cell.width = Inches(col_widths[ci])
    return t

def toc_field(doc):
    p = doc.add_paragraph()
    r = p.add_run()
    fldB = OxmlElement("w:fldChar"); fldB.set(qn("w:fldCharType"), "begin")
    ins  = OxmlElement("w:instrText"); ins.set(qn("xml:space"), "preserve")
    ins.text = 'TOC \\o "1-2" \\h \\z \\u'
    fldS = OxmlElement("w:fldChar"); fldS.set(qn("w:fldCharType"), "separate")
    fldE = OxmlElement("w:fldChar"); fldE.set(qn("w:fldCharType"), "end")
    r._r.append(fldB); r._r.append(ins); r._r.append(fldS); r._r.append(fldE)
    return p

def ref_para(doc, num, text, url):
    """Reference paragraph with hyperlink for the URL."""
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    p.paragraph_format.space_before = Pt(0)
    p.paragraph_format.space_after  = Pt(2)

    # Number + main text
    r1 = p.add_run(f"[{num}] {text} ")
    r1.font.name = "Cambria"; r1.font.size = Pt(11)

    # Hyperlink for URL
    rel_id = doc.part.relate_to(url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True)
    hyperlink = OxmlElement("w:hyperlink")
    hyperlink.set(qn("r:id"), rel_id)
    rEl = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")
    rStyle = OxmlElement("w:rStyle"); rStyle.set(qn("w:val"), "Hyperlink")
    rPr.append(rStyle)
    # blue underline
    color = OxmlElement("w:color"); color.set(qn("w:val"), "0563C1")
    rPr.append(color)
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single")
    rPr.append(u)
    rEl.append(rPr)
    tEl = OxmlElement("w:t"); tEl.text = url
    rEl.append(tEl)
    hyperlink.append(rEl)
    p._p.append(hyperlink)
    return p

# ============================================================
# ABSTRACT
# ============================================================
h1(doc, "Abstract")
body_para(doc,
    "This study examines whether the prevalence of workplace-culture-related discourse in "
    "employee online reviews changes significantly over time. Drawing on 1,073,616 Glassdoor "
    "reviews from 87 US Fortune-listed companies spanning 2008\u20132026, Latent Dirichlet "
    "Allocation (LDA) topic modelling is applied to identify 20 latent topics, of which 9 are "
    "classified as culture-related. Consistent with temporal thematic analysis approaches "
    "documented in prior computational text research [1,2,4], an OLS panel regression with "
    "company fixed effects and company-clustered standard errors is used to test for systematic "
    "temporal change. The primary result is a statistically significant positive coefficient "
    "(\u03b2\u202f=\u202f+0.00394 per coded period, 95% CI [0.0024, 0.0054], "
    "p\u202f=\u202f3.30\u00d710\u207b\u2077), corresponding to an increase in aggregate "
    "culture-related discourse prevalence from 41.7% in the 2008\u20132011 baseline to 47.6% "
    "by 2026\u2014a relative increase of 14.3%. Eight of nine individual culture topics show "
    "statistically significant temporal trends after Benjamini\u2013Hochberg false discovery "
    "rate (FDR) correction. The aggregate trajectory is non-monotonic, with the most pronounced "
    "increases observed between 2017 and 2022. These findings are consistent across five "
    "robustness specifications. The study demonstrates that large-scale longitudinal text "
    "analysis of employee-generated content [3,5] reveals temporal dynamics in culture discourse "
    "that conventional star ratings do not fully capture."
)
body_para(doc,
    "Keywords: employer branding; Glassdoor; latent Dirichlet allocation; culture discourse; "
    "temporal thematic analysis; employee-generated content; fixed effects; false discovery rate",
    italic=True
)

page_break(doc)

# ============================================================
# TABLE OF CONTENTS
# ============================================================
h1(doc, "Table of Contents")
body_para(doc,
    "Open in Microsoft Word, then press Ctrl\u202f+\u202fA followed by F9 to update page numbers.",
    italic=True, size=10
)
toc_field(doc)
page_break(doc)

# ============================================================
# LIST OF FIGURES & TABLES
# ============================================================
h1(doc, "List of Figures")
for num, cap in [
    ("Fig. 1", "LDA topic coherence (C\u1d65) scores by number of topics K."),
    ("Fig. 2", "Culture topic frequency distribution: dominant-topic and weighted assignment counts."),
    ("Fig. 3", "Aggregate culture discourse prevalence over time (2008\u20132026)."),
    ("Fig. 4", "Individual culture topic prevalence over time (2008\u20132026)."),
    ("Fig. 5", "Forest plot: OLS coefficients (\u03b2) and 95% CIs for nine culture topics."),
]:
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    r = p.add_run(f"{num}.\u2003{cap}")
    r.font.name = "Cambria"; r.font.size = Pt(11)

h1(doc, "List of Tables")
for num, cap in [
    ("Table 1", "Variable definitions and operationalisations."),
    ("Table 2", "Sample characteristics."),
    ("Table 3", "Primary OLS regression results."),
    ("Table 4", "Individual culture topic OLS results with BH FDR correction."),
    ("Table 5", "Robustness checks: alternative specifications."),
]:
    p = doc.add_paragraph(style="Normal")
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    r = p.add_run(f"{num}.\u2003{cap}")
    r.font.name = "Cambria"; r.font.size = Pt(11)

page_break(doc)

# ============================================================
# 1. INTRODUCTION
# ============================================================
h1(doc, "1. Introduction")
body_para(doc,
    "Workplace culture has become a central construct in employer branding theory and strategic "
    "human resource management. As labour markets grow more transparent, employees and prospective "
    "candidates increasingly consult online employer-review platforms such as Glassdoor to inform "
    "decisions about organizations. Unlike periodic employee surveys, employer reviews accumulate "
    "continuously in natural language, capturing the themes that employees choose to articulate at "
    "scale and over extended periods. Longitudinal text-based methods have been used to track how "
    "discourse themes evolve across different domains\u2014from academic research literature [1,2] "
    "to policy texts [3] and financial discourse [4]\u2014demonstrating the value of temporal "
    "thematic analysis for understanding how topics shift over time. Despite this potential, "
    "comparatively little attention has been given to systematically examining how the prevalence "
    "of culture-related themes in employee-generated employer reviews evolves over time."
)
body_para(doc,
    "This study addresses that gap. Analysing over one million Glassdoor reviews from 87 US "
    "Fortune-listed companies spanning 2008 to 2026, probabilistic topic modelling (LDA) is "
    "applied to identify latent cultural themes. An OLS panel regression with company fixed "
    "effects then tests whether the prevalence of those themes changes systematically over time. "
    "The 18-year window encompasses macro-environmental events\u2014the global financial crisis, "
    "the COVID-19 pandemic, the \u2018Great Resignation\u2019, and rising societal discourse "
    "on well-being and diversity\u2014each of which may have influenced what employees choose "
    "to write about in public reviews. Prior work demonstrates that such macro-events can "
    "produce measurable shifts in textual discourse across large corpora [4,3]."
)

h2(doc, "1.1. Research Problem and Motivation")
body_para(doc,
    "Extant employer branding research relies predominantly on cross-sectional survey data or "
    "aggregated star ratings. Star ratings reduce multidimensional cultural perceptions to a "
    "single number, while cross-sectional designs yield snapshots rather than trajectories. "
    "Text-based Glassdoor studies have analysed thematic content cross-sectionally but rarely "
    "employ both unsupervised topic modelling and panel regression controls in the same design. "
    "Without within-company controls, estimated temporal trends confound genuine change with "
    "time-invariant differences across companies. Prior studies on longitudinal brand "
    "communication analysis [5] confirm that tracking how content themes shift over time "
    "reveals strategic insights that point-in-time studies cannot provide."
)
body_para(doc,
    "Three specific gaps motivate this study: (i) the temporal dimension of culture-related "
    "discourse in employee reviews has not been rigorously examined with large-scale longitudinal "
    "data; (ii) LDA topic modelling has rarely been combined with company fixed-effects panel "
    "regression in employer branding research; and (iii) it remains unclear which individual "
    "cultural dimensions drive any aggregate temporal trend, given that organizational culture "
    "is inherently multidimensional."
)

h2(doc, "1.2. Research Objectives and Hypothesis")
body_para(doc,
    "The study pursues three objectives: (1) to identify latent culture-related topics in a large "
    "Glassdoor review corpus using unsupervised LDA; (2) to test whether aggregate culture discourse "
    "prevalence changes significantly over 2008\u20132026, controlling for company heterogeneity; "
    "and (3) to identify which individual cultural dimensions drive any aggregate temporal trend. "
    "The primary research hypothesis is:"
)
body_para(doc,
    "H\u2081: The prevalence of culture-related topic discourse in employee online reviews changes "
    "significantly over time (2008\u20132026), after controlling for company-level fixed effects.",
    bold=True
)
body_para(doc,
    "H\u2081 is stated non-directionally, as theory admits both increases and decreases in "
    "individual discourse dimensions. The study contributes: (i) a large-scale longitudinal "
    "text analysis of culture discourse in employer reviews; (ii) a framework combining LDA "
    "with company-fixed-effects panel regression; and (iii) actionable evidence on which cultural "
    "dimensions have shifted, with implications for employer brand strategy and research design."
)

page_break(doc)

# ============================================================
# 2. LITERATURE REVIEW
# ============================================================
h1(doc, "2. Literature Review and Theoretical Background")

h2(doc, "2.1. Temporal Thematic Analysis of Text Corpora")
body_para(doc,
    "A growing stream of computational research has demonstrated that textual corpora can be "
    "analysed longitudinally to track how discourse themes evolve over time. Hutchison et al. [1] "
    "applied latent semantic analysis (LSA) to academic publications spanning 1986\u20132015, "
    "identifying 14 research themes and showing how their prevalence shifted across journals and "
    "time periods. Their findings establish that text-based thematic analysis can reliably "
    "uncover temporal dynamics in large document collections. Similarly, Goyal, Ahuja and Guan [2] "
    "conducted a seventeen-year data-driven temporal analysis of research themes across four "
    "top information systems journals, demonstrating how computational topic analysis can reveal "
    "the emergence, maturation, and decline of academic discourse themes\u2014a methodological "
    "approach directly paralleled in this study's examination of culture-related employer "
    "review discourse."
)
body_para(doc,
    "In the domain of policy analysis, Guo et al. [3] combined large language model (LLM) "
    "prompting with dynamic topic modelling to extract temporal shifts in policy attention from "
    "large-scale Chinese policy texts. Their study demonstrates that topic models, when applied "
    "longitudinally to domain-specific text corpora, can identify meaningful thematic trends "
    "that reflect changes in underlying institutional priorities\u2014a logic applicable to the "
    "analysis of employee review discourse as a reflection of shifting workplace culture priorities. "
    "Levy, Mayer and Raviv [4] applied LDA and dynamic topic modelling to 14,270 NBER working "
    "papers (1999\u20132016), showing that academic discourse shifted measurably in response to the "
    "2008 financial crisis. Their use of LDA to track temporal changes in large text corpora "
    "provides direct methodological precedent for the approach adopted in this study."
)
body_para(doc,
    "In the brand communication domain, Altuntas Vural, Bastug and Gulmez [5] combined "
    "longitudinal content analysis with multiple correspondence analysis to examine how "
    "sustainability-related brand positioning themes in container shipping firms\u2019 social "
    "media communications evolved over time. Their study demonstrates that tracking how "
    "brand-relevant content themes shift across time periods in organization-level text "
    "data can reveal strategic positioning dynamics\u2014providing direct conceptual grounding "
    "for this study\u2019s examination of employer brand culture discourse trajectories."
)

h2(doc, "2.2. LDA Topic Modelling for Longitudinal Discourse Analysis")
body_para(doc,
    "Latent Dirichlet Allocation is a generative Bayesian model that represents each document as "
    "a probabilistic mixture of latent topics and each topic as a probability distribution over "
    "vocabulary terms. Applied to large text corpora, LDA recovers semantically coherent themes "
    "without requiring pre-defined coding schemes. Its application to longitudinal analysis "
    "is well established: Levy et al. [4] demonstrate that LDA produces temporally interpretable "
    "topic distributions across periods, with topic prevalence coefficients reflecting genuine "
    "shifts in discourse emphasis. Hutchison et al. [1] similarly show that text-based thematic "
    "extraction methods yield stable, interpretable themes across multi-decade document sets. "
    "The C\u1d65 coherence metric provides an auxiliary model-selection criterion by evaluating "
    "whether a topic\u2019s highest-probability terms tend to co-occur in context windows; it "
    "assists in comparing candidate topic models but does not replace qualitative inspection."
)
body_para(doc,
    "Organizational culture is inherently multidimensional. Examining individual culture-related "
    "discourse dimensions alongside an aggregate index is analytically valuable, as aggregate "
    "trends may mask divergent trajectories across specific cultural themes. Goyal et al. [2] "
    "make a similar observation in the IS research context, noting that aggregate theme counts "
    "conceal the heterogeneous growth trajectories of individual research sub-themes. The "
    "individual-topic decomposition in this study directly addresses this concern."
)
body_para(doc,
    "Longitudinal brand content studies [5] further support the value of tracking not just "
    "whether themes are present but how their prevalence evolves over time, and whether certain "
    "dimensions gain or lose salience relative to others. Macro-environmental events over the "
    "2008\u20132026 period\u2014the COVID-19 pandemic, the \u2018Great Resignation\u2019, "
    "and rising attention to diversity and inclusion\u2014provide a plausible backdrop for "
    "temporal change in culture discourse, consistent with prior findings that large macro-events "
    "shift the focus of text-based discourse in measurable ways [4]."
)

page_break(doc)

# ============================================================
# 3. METHODOLOGY
# ============================================================
h1(doc, "3. Research Methodology")

h2(doc, "3.1. Data and Sample")
body_para(doc,
    "This study adopts a longitudinal observational research design consistent with prior "
    "temporal thematic analysis studies [1,2,4]. The unit of analysis is the individual "
    "employee review. Data were collected from Glassdoor for US companies drawn from Fortune "
    "magazine\u2019s \u2018Best Companies to Work For\u2019 lists, spanning technology, "
    "financial services, healthcare, hospitality, retail, and professional services. Companies "
    "with fewer than 500 reviews were excluded to ensure adequate temporal coverage and "
    "estimation stability, yielding a sample of 87 companies. The master dataset comprises "
    "1,073,616 reviews spanning 2008 to July 2026."
)
body_para(doc,
    "Of the 1,073,616 reviews, 15,916 (1.5%) had missing or unparseable dates and were excluded "
    "from temporal analyses. Additionally, 45,506 reviews (4.2%) with fewer than 10 tokens after "
    "NLP preprocessing were excluded from the LDA corpus, yielding a final LDA corpus of "
    "1,028,110 documents. The temporal regression analytical sample is N\u202f=\u202f1,012,194. "
    "Reviews from 2008 to 2011 are pooled into a single baseline period (time index 0) owing to "
    "sparse early coverage (16,297 reviews in the temporal regression sample). Subsequent annual "
    "periods are coded 1 (2012) through 15 (2026), where 2026 represents a partial observation "
    "year (through July)."
)
body_para(doc,
    "Data limitations include: self-selection of Glassdoor reviewers; variable review density "
    "across companies and periods; restriction to US Fortune-listed companies, limiting "
    "generalizability; and the partial observation of 2026."
)

h2(doc, "3.2. NLP Preprocessing and Topic Modelling")
body_para(doc,
    "Review text preprocessing followed standard NLP practice: conversion to lowercase, "
    "tokenization, removal of English stopwords (NLTK corpus), WordNet lemmatization, and "
    "exclusion of tokens shorter than three characters. Reviews with fewer than ten post-"
    "preprocessing tokens were excluded, yielding a final vocabulary of 27,443 unique terms. "
    "Table 1 defines the primary analytical variables."
)

tbl_caption(doc, 1, "Variable definitions and operationalisations.")
simple_table(doc,
    ["Variable", "Type", "Definition", "Range"],
    [
        ["culture_total",  "Continuous", "Sum of LDA proportions for 9 classified culture topics per document", "[0, 1]"],
        ["topic_k",        "Continuous", "LDA proportion for culture topic k (k\u2208{0,4,6,10,13,15,16,18,19})", "[0, 1]"],
        ["time_num",       "Ordinal",    "Coded period index: 0=2008\u20132011 (pooled), 1=2012, \u2026, 15=2026", "0\u201315"],
        ["company_name",   "Categorical","Company fixed effect (87 dummy variables)", "87 levels"],
        ["overall_rating", "Ordinal",    "Overall employee satisfaction star rating", "1\u20135 stars"],
        ["culture_values", "Ordinal",    "Culture and values star rating (from 2012)", "1\u20135 stars"],
    ],
    col_widths=[1.4, 0.9, 3.0, 1.0]
)
body_para(doc, "Note: culture_total and topic_k are derived from the LDA model. The baseline period 2008\u20132011 is pooled as period 0 owing to sparse early review density.", italic=True)

body_para(doc,
    "LDA was implemented using Gensim 4.4.0. Following the grid-search model-selection approach "
    "used in prior temporal text analysis work [1,4], candidate topic counts "
    "K\u202f\u2208\u202f{5,\u202f7,\u202f10,\u202f12,\u202f15,\u202f20} were evaluated with "
    "three random seeds each. Model quality was assessed using the C\u1d65 coherence metric as "
    "an auxiliary model-selection criterion. The model with K\u202f=\u202f20 and seed\u202f=\u202f42 "
    "achieved the highest mean coherence (C\u1d65\u202f=\u202f0.5522) and was selected. Fig. 1 "
    "shows coherence trajectories across candidate K values."
)
add_figure(doc, "fig1_coherence_vs_k.png", width_in=4.5)
fig_caption(doc, 1, "LDA topic coherence (C\u1d65) scores by number of topics K. Each point is the mean across three random seeds; K\u202f=\u202f20 achieves the highest coherence (0.5522).")

body_para(doc,
    "All 20 topics were manually inspected by the researcher. Nine were classified as "
    "culture-related based on semantic alignment with recognized employer branding culture "
    "dimensions (work-life balance, organizational culture, management climate, belonging, "
    "work environment). This classification is interpretive and reflects the researcher\u2019s "
    "judgement of semantic coherence between topic terms and recognized culture constructs; "
    "it was not independently validated. The aggregate culture-related discourse measure "
    "(culture_total) is the sum of LDA document-topic proportions across the nine culture "
    "topics\u2014a weighted measure, distinct from dominant-topic assignment (which assigns "
    "each review to its single highest-proportion topic). Appendix A lists all nine culture "
    "topics with their top representative terms."
)

h2(doc, "3.3. Regression Specification")
body_para(doc,
    "Following temporal discourse analysis conventions in which period-level aggregate measures "
    "are regressed on time indices to test for systematic trends [2,4], the primary hypothesis "
    "is tested using an OLS panel regression:"
)
body_para(doc,
    "culture_total\u1d62\u209c = \u03b1 + \u03b2 \u00b7 time_num\u209c + \u03b3 \u00b7 company\u1d62 + \u03b5\u1d62\u209c",
    bold=True, align=WD_ALIGN_PARAGRAPH.CENTER
)
body_para(doc,
    "where culture_total\u1d62\u209c is the aggregate culture discourse proportion for review i "
    "in period t; time_num\u209c is the coded period index (0\u201315), where period 0 is the "
    "pooled 2008\u20132011 baseline; company\u1d62 are company fixed effects (87 binary dummies); "
    "and \u03b5\u1d62\u209c is the error term. The coefficient \u03b2 estimates the average "
    "within-company change in aggregate culture discourse prevalence per one-unit increment of "
    "the coded period index. Company fixed effects absorb time-invariant company-level confounds "
    "but do not eliminate all sources of omitted-variable bias. Standard errors are clustered at "
    "the company level (87 clusters) to account for within-company serial correlation."
)
body_para(doc,
    "Secondary analyses. Nine separate regressions of the same form are estimated with individual "
    "culture topic proportions as outcomes. Raw p-values are adjusted using the Benjamini\u2013"
    "Hochberg (BH) FDR procedure at \u03b1\u202f=\u202f0.05 across nine simultaneous tests. "
    "The BH procedure controls the expected proportion of false positives among rejected "
    "hypotheses (the false discovery rate); it does not control the familywise error rate. "
    "A categorical period specification is estimated as an additional robustness check."
)

page_break(doc)

# ============================================================
# 4. RESULTS
# ============================================================
h1(doc, "4. Results")

h2(doc, "4.1. Descriptive Findings")
body_para(doc,
    "Table 2 summarises sample characteristics. The 87 companies range from 527 to 97,040 reviews, "
    "with a mean overall star rating of 3.84/5.00. Culture discourse prevalence averaged 41.7% of "
    "review text in the 2008\u20132011 baseline, rising to 47.6% by 2026. Fig. 2 shows the "
    "frequency distribution of culture discourse across topics using both dominant-topic assignment "
    "and weighted proportions."
)

tbl_caption(doc, 2, "Sample characteristics.")
simple_table(doc,
    ["Characteristic", "Value"],
    [
        ["Master dataset (reviews)",               "1,073,616"],
        ["LDA corpus (after preprocessing)",       "1,028,110"],
        ["Temporal regression sample",             "1,012,194"],
        ["Reviews excluded (date missing)",        "15,916 (1.5%)"],
        ["Reviews excluded (< 10 tokens)",         "45,506 (4.2%)"],
        ["Companies",                              "87"],
        ["Study period",                           "2008\u20132026 (2026 partial)"],
        ["Reviews in baseline (2008\u20132011)",   "16,297 (temporal sample)"],
        ["Peak annual reviews (2022)",             "123,212"],
        ["Min. / Max. reviews per company",        "527 / 97,040"],
        ["Mean overall rating",                    "3.84 / 5.00"],
        ["LDA topics (total / culture / non-culture)", "20 / 9 / 11"],
        ["Baseline culture discourse prevalence",  f"{BASELINE_PREV}%"],
        ["Culture discourse prevalence in 2026",   f"{Y2026_PREV}%"],
    ],
    col_widths=[3.5, 2.8]
)

add_figure(doc, "fig8_topic_frequency.png", width_in=5.5)
fig_caption(doc, 2, "Culture topic frequency distribution. Blue bars: dominant-topic assignment counts. Orange bars: weighted counts (sum of LDA proportions). Culture topics highlighted in the legend.")

h2(doc, "4.2. Primary Regression Results")
body_para(doc,
    "The OLS regression with company fixed effects and company-clustered standard errors yields "
    "a statistically significant positive coefficient (\u03b2\u202f=\u202f+0.003937, "
    "SE\u202f=\u202f0.000771, t\u202f=\u202f5.11, p\u202f=\u202f3.30\u00d710\u207b\u2077, "
    "95% CI [0.0024, 0.0054], R\u00b2\u202f=\u202f0.027, N\u202f=\u202f1,012,194). "
    "H\u2081 is therefore supported at p\u202f<\u202f0.001. Culture discourse prevalence "
    "increased from 41.7% in the 2008\u20132011 baseline to 47.6% by 2026\u2014an absolute "
    "change of +5.9 percentage points and a relative increase of approximately 14.3%. This "
    "magnitude of temporal shift is comparable to those observed in prior longitudinal "
    "discourse analyses [2,4]. Table 3 presents full primary results; Fig. 3 displays "
    "the temporal trajectory."
)

tbl_caption(doc, 3, "Primary OLS regression results: culture_total ~ time_num + Company FE.")
simple_table(doc,
    ["Parameter", "Value"],
    [
        ["\u03b2 (time_num)",          f"+{pa['coef_per_period']:.6f} ***"],
        ["Standard error (clustered)", f"{pa['se']:.6f}"],
        ["t-statistic",                f"{pa['t_stat']:.3f}"],
        ["p-value",                    "3.30 \u00d7 10\u207b\u2077"],
        ["95% CI",                     f"[{pa['ci_95_low']:.4f}, {pa['ci_95_high']:.4f}]"],
        ["R\u00b2",                    f"{pa['r_squared']:.3f}"],
        ["Observations",               f"{pa['n_obs']:,}"],
        ["Companies (clusters)",       "87"],
        ["Estimated change (0\u219215)", f"+{pa['estimated_change_15_steps']:.4f}"],
        ["Relative change vs. baseline", f"+{REL_CHANGE}%"],
    ],
    col_widths=[3.2, 3.1]
)
body_para(doc, "Note: *** p < 0.001. Standard errors clustered by company. Company fixed effects included but suppressed. Dependent variable: aggregate culture discourse proportion (culture_total).", italic=True)

add_figure(doc, "fig2_culture_total_trend.png", width_in=5.2)
fig_caption(doc, 3, "Aggregate culture discourse prevalence over time (2008\u20132026). Points show period mean culture_total; shaded band represents \u00b11 SE. The trajectory is non-monotonic: modest growth to 2016, acceleration to a plateau around 2020\u20132022, then modest moderation in 2023\u20132025.")

h2(doc, "4.3. Individual Topic Results")
body_para(doc,
    "Eight of nine culture topics exhibit statistically significant temporal trends after BH FDR "
    "correction (Table 4). Work-Life Balance (T4; \u03b2\u202f=\u202f+0.00393) and Friendly Work "
    "Environment (T15; \u03b2\u202f=\u202f+0.00309) show the largest positive trends. Culture and "
    "Belonging (T18; \u03b2\u202f=\u202f\u22120.00313) and Negative Management (T6; "
    "\u03b2\u202f=\u202f\u22120.00264) declined most sharply. Team Leadership and Communication "
    "(T0) is the sole non-significant topic (\u03b2\u202f=\u202f+0.00043, BH-adj. "
    "p\u202f=\u202f0.319). Divergent directional trends across topics parallel findings in "
    "temporal thematic analyses that show how individual discourse themes within a broader "
    "domain can trend in opposite directions simultaneously [1,2]. Fig. 4 shows trajectories; "
    "Fig. 5 the forest plot."
)

tbl_caption(doc, 4, "Individual culture topic OLS results with Benjamini\u2013Hochberg FDR correction.")
t4_rows = []
for t in topics:
    sig = "***" if t["p_value"] < 0.001 else ("**" if t["p_value"] < 0.01 else ("*" if t["p_value"] < 0.05 else "ns"))
    adj_p = t.get("p_adjusted", float("nan"))
    adj_str = f"{adj_p:.4f}" if isinstance(adj_p, float) and adj_p > 1e-4 else ("<0.001" if isinstance(adj_p, float) and adj_p <= 1e-4 else "N/A")
    ci_str = f"[{t['ci_low']:+.4f}, {t['ci_high']:+.4f}]"
    t4_rows.append([
        f"T{t['topic_id']}: {t['label']}",
        f"{t['coef']:+.5f}",
        ci_str,
        f"{t['p_value']:.3e} {sig}",
        adj_str,
    ])
simple_table(doc,
    ["Topic", "\u03b2", "95% CI", "Raw p-value", "BH adj. p"],
    t4_rows,
    col_widths=[2.3, 0.75, 1.55, 1.1, 0.7],
    fs=9
)
body_para(doc, "Note: *** p < 0.001; ** p < 0.01; * p < 0.05; ns = not significant. BH FDR correction applied across 9 simultaneous tests at \u03b1 = 0.05; this controls the false discovery rate. All models include company fixed effects and clustered SEs.", italic=True)

add_figure(doc, "fig3_culture_topics_lines.png", width_in=5.5)
fig_caption(doc, 4, "Individual culture topic prevalence over time (2008\u20132026). Lines show period mean topic proportion. Solid lines: increasing; dashed lines: decreasing. The trajectory is not uniformly monotonic within all topics.")

add_figure(doc, "fig4_forest_plot.png", width_in=5.0)
fig_caption(doc, 5, "Forest plot: OLS coefficients (\u03b2) and 95% CIs for nine culture topics. Points right of zero indicate increasing discourse prevalence; left of zero indicate decreasing. Topic 0 (Team Leadership) crosses zero (not significant after BH correction).")

h2(doc, "4.4. Robustness and Sensitivity")
body_para(doc,
    "Table 5 presents five robustness specifications. The positive temporal association remains "
    "statistically significant across all examined specifications, suggesting that the principal "
    "result is not sensitive to the specific robustness checks considered. Excluding the sparse "
    "2008\u20132011 baseline (n\u202f=\u202f995,897) yields \u03b2\u202f=\u202f+0.00384 "
    "(p\u202f=\u202f1.06\u00d710\u207b\u2075); excluding the partial 2026 year "
    "(n\u202f=\u202f962,162) yields \u03b2\u202f=\u202f+0.00399 (p\u202f=\u202f6.00\u00d710\u207b\u2078). "
    "Company-balanced sampling (n\u202f=\u202f44,979; 517 reviews per company) yields a "
    "somewhat attenuated coefficient (\u03b2\u202f=\u202f+0.00239, p\u202f=\u202f9.13\u00d710\u207b\u2075)."
)
body_para(doc,
    "The categorical period F-test rejects the null of jointly zero period effects "
    "(F\u202f=\u202f30.60, df\u202f=\u202f15/1,012,092, p\u202f=\u202f4.23\u00d710\u207b\u00b2\u2078), "
    "providing additional evidence of temporal variation beyond the linear specification. "
    "Individual period coefficients confirm that the discourse rise was most pronounced from "
    "2017 onwards, with the largest year-on-year increase between 2018 and 2019 (coefficient "
    "vs. baseline +0.041), and slight moderation from 2022\u20132025. The Culture and Values "
    f"star rating also trends upward (\u03b2\u202f=\u202f+{cv['coef_per_period']:.4f} "
    f"stars/period, p\u202f=\u202f{cv['p_value']:.3f}), but is statistically weaker "
    "(p\u202f=\u202f0.036 versus p\u202f=\u202f3.30\u00d710\u207b\u2077) and cannot decompose "
    "opposing directional trends across individual topics."
)

tbl_caption(doc, 5, "Robustness checks: alternative specifications for primary OLS regression.")
rob_map = {
    "baseline":         ("Full sample (baseline)",              1012194),
    "exclude_2008_2011":("Exclude 2008\u20132011 baseline",    995897),
    "exclude_2026":     ("Exclude 2026 (partial year)",        962162),
    "exclude_both":     ("Exclude both endpoints",             945865),
    "balanced_sampling":("Company-balanced (517/company)",     44979),
}
t5_rows = []
for key, (label, n) in rob_map.items():
    v = h8[key]
    sig = "***" if v["p_value"] < 0.001 else ("**" if v["p_value"] < 0.01 else ("*" if v["p_value"] < 0.05 else ""))
    t5_rows.append([label, f"{v['coef']:+.5f}",
                    f"[{v['ci_low']:.4f}, {v['ci_high']:.4f}]",
                    f"{v['p_value']:.2e} {sig}", f"{n:,}"])
simple_table(doc,
    ["Specification", "\u03b2", "95% CI", "p-value", "N"],
    t5_rows,
    col_widths=[2.2, 0.75, 1.5, 1.1, 0.8],
    fs=9
)
body_para(doc, "Note: All models include company fixed effects (87 companies) and company-clustered standard errors. *** p < 0.001; ** p < 0.01; * p < 0.05.", italic=True)

page_break(doc)

# ============================================================
# 5. DISCUSSION
# ============================================================
h1(doc, "5. Discussion")
body_para(doc,
    "The finding that culture-related discourse prevalence increased by approximately 14.3% "
    "over 18 years\u2014with eight of nine individual dimensions showing significant trends "
    "and five robustness specifications confirming the direction\u2014carries theoretical and "
    "practical implications. These results should be interpreted as evidence about how employees "
    "articulate workplace experiences in online reviews, not as direct measures of organizational "
    "culture, management quality, or employee well-being."
)

h2(doc, "5.1. Theoretical Implications")
body_para(doc,
    "The findings extend predominantly cross-sectional employer branding research by providing "
    "longitudinal evidence that the prevalence of culture-related themes in employee reviews "
    "varies systematically over time. The aggregate upward trend, combined with divergent "
    "individual topic directions, empirically supports the proposition that employer brand "
    "culture perceptions are dynamic and multidimensional. This is consistent with prior "
    "temporal thematic analyses showing that discourse within a broad domain rarely moves as "
    "a uniform aggregate: some themes rise while others decline, and the net aggregate trend "
    "can obscure heterogeneous topic-level dynamics [1,2]."
)
body_para(doc,
    "The pronounced increase in work-life balance discourse is consistent with the documented "
    "shift toward flexible and remote work following the COVID-19 pandemic. The parallel between "
    "this finding and that of Levy et al. [4]\u2014who showed that macro-events (the 2008 "
    "financial crisis) produced rapid, measurable shifts in textual discourse across a large "
    "corpus\u2014suggests a broader principle: major societal or economic disruptions leave "
    "detectable traces in domain-specific text corpora. Nevertheless, this study\u2019s "
    "observational design cannot isolate any single causal mechanism. Alternative explanations "
    "include changes in reviewer composition, changes in what employees find noteworthy to "
    "articulate, or platform-level shifts in review framing."
)
body_para(doc,
    "The non-significance of Team Leadership and Communication (T0, BH-adjusted p\u202f=\u202f0.319) "
    "is a theoretically meaningful null result consistent with prior observations that not all "
    "discourse themes evolve at the same pace [2]. The contrast between the text-based discourse "
    "measure (p\u202f=\u202f3.30\u00d710\u207b\u2077) and the star rating (p\u202f=\u202f0.036) "
    "demonstrates that longitudinal text analysis captures temporal signal that aggregate "
    "ratings do not fully reflect, echoing the core argument of Hutchison et al. [1] that "
    "text-based thematic analysis provides insights unavailable from summary statistics alone."
)

h2(doc, "5.2. Practical Implications")
body_para(doc,
    "For employer brand researchers and practitioners, the sustained increase in work-life "
    "balance discourse suggests that this dimension has become progressively more salient in "
    "how employees articulate work experiences. Organizations should monitor these discourse "
    "trends longitudinally, as the salience of specific cultural dimensions in public reviews "
    "may influence employer brand perceptions. The LDA-to-regression pipeline demonstrated here "
    "provides a replicable methodological template for longitudinal employer review monitoring [3,5], "
    "enabling more timely and thematically granular employer brand management than annual "
    "survey cycles permit."
)

page_break(doc)

# ============================================================
# 6. CONCLUSIONS
# ============================================================
h1(doc, "6. Conclusions")
body_para(doc,
    "This study asked whether workplace-culture-related discourse prevalence in employee online "
    "reviews changes significantly over time. The answer, based on over one million Glassdoor "
    "reviews from 87 US companies spanning 2008 to 2026, is affirmative: aggregate culture "
    "discourse prevalence increased by approximately 14.3% relative to the 2008\u20132011 "
    "baseline (\u03b2\u202f=\u202f+0.00394, 95% CI [0.0024, 0.0054], "
    "p\u202f=\u202f3.30\u00d710\u207b\u2077), with eight of nine individual culture discourse "
    "dimensions exhibiting significant temporal trends after FDR correction. These results hold "
    "across five robustness specifications, and the categorical period test confirms that the "
    "trend extends beyond what a linear time index alone would predict."
)
body_para(doc,
    "The divergent directional trends across individual topics\u2014notably the concurrent "
    "increase in work-life balance discourse and decline in belonging and negative management "
    "discourse\u2014underscore that culture discourse is multidimensional and cannot be "
    "adequately characterized by a single aggregate measure, consistent with prior temporal "
    "thematic analyses [1,2]. The methodology adopted here\u2014combining LDA topic modelling "
    "with panel regression and temporal trend testing [4]\u2014provides a replicable template "
    "for longitudinal discourse analysis in employer branding and related organizational research."
)
body_para(doc,
    "Important limitations constrain interpretation. The observational design precludes causal "
    "attribution. Glassdoor reviewers are self-selected, and changes in reviewer composition, "
    "review volumes, or platform participation over time may partially account for observed "
    "discourse trends. The sample is restricted to US Fortune-listed companies. The 9-topic "
    "culture classification is interpretive and not independently validated. The temporal coding "
    "pools the sparse 2008\u20132011 period and treats the period index as linear; the "
    "categorical period results confirm that the aggregate trend is non-monotonic in reality. "
    "Future research should examine whether similar discourse trajectories hold in non-Fortune "
    "companies, non-US markets, and other review platforms, and should consider longitudinal "
    "content analysis designs [5] that link discourse shifts to measurable organizational outcomes."
)

# ============================================================
# ETHICS STATEMENT
# ============================================================
h1(doc, "Ethics, Data Availability and AI-Use Statements")
body_para(doc,
    "Ethics. This study analyses publicly available employer reviews posted on Glassdoor.com. "
    "No personal identifying information was collected or processed. The research did not involve "
    "human participants in an experimental or interventional sense."
)
body_para(doc,
    "Data availability. Derived analytical outputs and analysis code are available from the author "
    "on reasonable request. Redistribution of raw review text is not permitted under Glassdoor\u2019s "
    "terms of service."
)
body_para(doc,
    "AI-use statement. Generative AI tools were used to assist with data processing script "
    "development and report drafting. All analytical decisions, results, interpretations, "
    "and conclusions are the author\u2019s own."
)

page_break(doc)

# ============================================================
# REFERENCES — ONLY 5 TA PAPERS WITH DOI LINKS
# ============================================================
h1(doc, "References")

refs = [
    (
        1,
        "P.D. Hutchison, R.J. Daigle, B. George, Application of latent semantic analysis in AIS academic research, "
        "Int. J. Account. Inf. Syst. 31 (2018) 83\u201396.",
        "https://doi.org/10.1016/j.accinf.2018.09.003"
    ),
    (
        2,
        "S. Goyal, M. Ahuja, J. Guan, Information systems research themes: A seventeen-year data-driven temporal analysis, "
        "Commun. Assoc. Inf. Syst. 43 (2018) 404\u2013431.",
        "https://doi.org/10.17705/1CAIS.04323"
    ),
    (
        3,
        "Y. Guo, S. Yu, M. Fu, C. Jiang, Extracting policy attention from Chinese texts: An LLM-enhanced dynamic topic "
        "modeling approach for the \u2018Dual Carbon\u2019 agenda, Inf. Process. Manag. 63 (2026) 104760.",
        "https://doi.org/10.1016/j.ipm.2026.104760"
    ),
    (
        4,
        "D. Levy, T. Mayer, A. Raviv, Economists in the 2008 financial crisis: Slow to see, fast to act, "
        "J. Financ. Stab. 60 (2022) 100986.",
        "https://doi.org/10.1016/j.jfs.2022.100986"
    ),
    (
        5,
        "C. Altuntas\u0327 Vural, S. Bas\u0327tu\u011f, S. G\u00fclmez, Sustainable brand positioning by container "
        "shipping firms: Evidence from social media communications, "
        "Transp. Res. Part D 97 (2021) 102938.",
        "https://doi.org/10.1016/j.trd.2021.102938"
    ),
]

for num, text, url in refs:
    ref_para(doc, num, text, url)

page_break(doc)

# ============================================================
# APPENDIX A
# ============================================================
h1(doc, "Appendix A: Culture Topic Classification")
body_para(doc,
    "Table A.1 lists the nine LDA topics classified as culture-related, with their top-10 "
    "representative terms. Classification is based on semantic alignment with recognized employer "
    "branding culture dimensions and reflects the researcher\u2019s interpretive judgement. "
    "The 11 non-culture topics (covering pay, benefits, career advancement, client work, training, "
    "and operations) are omitted for brevity."
)
tbl_caption(doc, "A.1", "Culture topic classification: nine culture topics with top-10 representative terms.")
simple_table(doc,
    ["Topic", "Label", "Top-10 Representative Terms"],
    [
        ["T0",  "Team Leadership & Communication",  "team, leader, manager, support, communication, work, colleague, help, great, positive"],
        ["T4",  "Work-Life Balance & Culture",       "life, balance, work, flexible, home, remote, time, family, culture, great"],
        ["T6",  "Negative Management & Toxicity",    "management, bad, poor, toxic, culture, upper, change, treat, lack, never"],
        ["T10", "High Pressure & Stress",            "stress, pressure, work, hour, long, busy, fast, pace, demand, lot"],
        ["T13", "Employee Care & Respect",           "care, employee, feel, value, treat, respect, person, well, make, company"],
        ["T15", "Friendly Work Environment",         "great, place, work, environment, friendly, people, nice, culture, team, positive"],
        ["T16", "Organizational Culture & Change",   "culture, company, change, value, mission, organization, diverse, grow, strong, believe"],
        ["T18", "Culture & Belonging",               "culture, belong, diverse, inclusion, community, feel, support, group, company, great"],
        ["T19", "Work Hours & Flexibility",          "hour, work, flexible, schedule, shift, time, remote, day, week, work-life"],
    ],
    col_widths=[0.45, 1.85, 4.05],
    fs=9
)

# -- Save --------------------------------------------------------------------
doc.save(str(OUT))
sz = OUT.stat().st_size / 1024
print(f"Saved: {OUT}")
print(f"Size:  {sz:.1f} KB")
