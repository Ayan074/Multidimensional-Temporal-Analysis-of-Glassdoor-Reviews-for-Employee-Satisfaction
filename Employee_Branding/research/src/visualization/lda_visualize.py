"""
pyLDAvis Interactive Visualisation
------------------------------------
Generates an interactive HTML visualisation of the 20 LDA topics.

PERFORMANCE NOTE:
  Instead of re-inferring doc-topic distributions from the raw corpus
  (which would take 30+ mins on 1M docs), we reuse the already-computed
  proportions from doc_topic_proportions.parquet. This reduces runtime
  to ~2 minutes.

Output:
  research/figures/fig9_lda_visualization.html   (interactive, open in browser)

Run from project root:
  venv\\Scripts\\python.exe research\\src\\visualization\\lda_visualize.py
"""

from pathlib import Path
import numpy as np
import pandas as pd
from gensim.models import LdaModel
from gensim.corpora import MmCorpus, Dictionary
import pyLDAvis
import pyLDAvis.gensim_models as gensimvis

# ── Paths ──────────────────────────────────────────────────────────────────────
BASE        = Path(r"D:\Employee_Branding\research")
MODEL_PATH  = BASE / "results" / "lda" / "best_model" / "lda_model"
CORPUS_PATH = BASE / "data" / "processed" / "lda_corpus.mm"
DICT_PATH   = BASE / "data" / "processed" / "lda_dictionary.dict"
PROPS_PATH  = BASE / "results" / "lda" / "doc_topic_proportions.parquet"
OUT_HTML    = BASE / "figures" / "fig9_lda_visualization.html"

print("=" * 70)
print("pyLDAvis — LDA TOPIC VISUALISATION")
print("=" * 70)

# ── 1. Load model, corpus, dictionary ─────────────────────────────────────────
print("\nLoading LDA model...")
lda_model = LdaModel.load(str(MODEL_PATH))
print(f"  Topics: {lda_model.num_topics}")

print("Loading corpus...")
corpus = MmCorpus(str(CORPUS_PATH))
print(f"  Documents: {corpus.num_docs:,}")

print("Loading dictionary...")
dictionary = Dictionary.load(str(DICT_PATH))
print(f"  Vocabulary: {len(dictionary):,} terms")

# ── 2. Load pre-computed doc-topic proportions ────────────────────────────────
# This avoids re-inference on 1M docs (saves ~30 mins).
print("\nLoading pre-computed doc-topic proportions...")
props = pd.read_parquet(PROPS_PATH)
topic_cols = [f"topic_{i}" for i in range(lda_model.num_topics)]
doc_topic_dists = props[topic_cols].values.astype(np.float64)

# Ensure rows sum to 1 (they should, but normalise just in case)
row_sums = doc_topic_dists.sum(axis=1, keepdims=True)
doc_topic_dists = doc_topic_dists / np.where(row_sums == 0, 1, row_sums)
print(f"  Shape: {doc_topic_dists.shape}  (docs x topics)")
print(f"  Row sum check — mean: {doc_topic_dists.sum(axis=1).mean():.6f} (should be ~1.0)")

# ── 3. Prepare pyLDAvis data ──────────────────────────────────────────────────
print("\nPreparing pyLDAvis (this takes ~2 minutes)...")
print("  Using mds='mmds' (faster than t-SNE, fine for a thesis visualisation)")
print("  sort_topics=False keeps T0=T0, T4=T4 consistent with analysis...")

vis_data = gensimvis.prepare(
    topic_model     = lda_model,
    corpus          = corpus,
    dictionary      = dictionary,
    doc_topic_dists = doc_topic_dists,
    mds             = "mmds",         # fast multidimensional scaling
    sort_topics     = False,          # keep topic IDs matching our analysis
)

# ── 4. Save HTML ──────────────────────────────────────────────────────────────
print(f"\nSaving interactive HTML...")
OUT_HTML.parent.mkdir(parents=True, exist_ok=True)
pyLDAvis.save_html(vis_data, str(OUT_HTML))
size_kb = OUT_HTML.stat().st_size // 1024
print(f"  Saved: {OUT_HTML}  ({size_kb:,} KB)")

# ── 5. Print topic guide ──────────────────────────────────────────────────────
print("\n" + "=" * 70)
print("TOPIC GUIDE — open the HTML file in a browser")
print("=" * 70)
print("""
How to read the visualisation:
  - Left panel : bubble chart — each bubble = one topic
                 Bubble SIZE = overall topic prevalence (larger = more common)
                 Bubble POSITION = topic similarity (closer = more similar)
  - Right panel: top-30 terms for the selected topic
                 Red bars = term frequency within topic
                 Blue bars = overall term frequency in corpus

Culture topics (blue bubbles in our classification):
  Topic  1 (pyLDAvis numbering = T0+1) : Team Leadership & Comms
  Topic  5                             : Work-Life Balance
  Topic  7                             : Negative Management & Toxicity
  Topic 11                             : High Pressure & Stress
  Topic 14                             : Employee Care & Respect
  Topic 16                             : Friendly Work Environment
  Topic 17                             : Org. Culture & Change
  Topic 19                             : Culture & Belonging
  Topic 20                             : Work Hours & Flexibility

NOTE: pyLDAvis displays topics as 1-indexed (Topic 1 = our topic_0,
      Topic 20 = our topic_19). This is just a display convention —
      the underlying model and all results are unchanged.
""")

print("DONE — open this file in a browser:")
print(f"  {OUT_HTML}")
