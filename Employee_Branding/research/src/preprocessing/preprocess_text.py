"""
H3 — Text Preprocessing Pipeline
Reads: data/intermediate/master_dataset.parquet
Saves: data/processed/lda_corpus.mm, lda_dictionary.dict, doc_metadata.parquet

Run: venv\Scripts\python.exe research\src\preprocessing\preprocess_text.py
"""
import re
import warnings
from pathlib import Path

import pandas as pd
import numpy as np
from tqdm import tqdm

from nltk.corpus import stopwords
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize

from gensim import corpora
from gensim.models.phrases import Phrases, ENGLISH_CONNECTOR_WORDS

warnings.filterwarnings("ignore")

# ── Paths ──
BASE = Path(r"D:\Employee_Branding\research")
INPUT = BASE / "data" / "intermediate" / "master_dataset.parquet"
OUT = BASE / "data" / "processed"
OUT.mkdir(parents=True, exist_ok=True)

# ── Config ──
MIN_DOC_TOKENS = 5
PHRASE_MIN_COUNT = 10
PHRASE_THRESHOLD = 15.0
NO_BELOW = 10
NO_ABOVE = 0.50

PROTECTED = {"not","no","never","without","lack","neither","nor",
             "hard","difficult","poor","bad","toxic","fair","unfair"}

DOMAIN_STOP = {"glassdoor","review","company","employee","work","worker","job",
               "get","make","go","give","take","say","tell","see","come","year",
               "day","time","hour","lot","much","many","good","great","best",
               "really","also","would","could","one","even","like","well",
               "thing","place","people","way","know","want","need","still"}

# ── Load ──
print("Loading master dataset...")
df = pd.read_parquet(INPUT)
print(f"  Loaded: {len(df):,} reviews")

# ── Build text: pros + cons + title (advice if present) ──
print("Building document texts...")
def combine_text(row):
    parts = []
    for col in ["review_title", "pros", "cons", "advice_to_management"]:
        val = row.get(col)
        if pd.notna(val) and str(val).strip():
            parts.append(str(val).strip())
    return " . ".join(parts)

df["text"] = df.apply(combine_text, axis=1)

# Drop empty texts
mask = df["text"].str.strip().str.len() > 0
print(f"  Empty texts dropped: {(~mask).sum():,}")
df = df[mask].reset_index(drop=True)

# ── Preprocessing function ──
en_stop = set(stopwords.words("english")) - PROTECTED
all_stop = en_stop | DOMAIN_STOP
lemmatizer = WordNetLemmatizer()

def clean_tokenize(text):
    text = text.lower()
    text = re.sub(r"http\S+|www\.\S+", "", text)       # URLs
    text = re.sub(r"[^a-z\s]", " ", text)               # non-alpha
    text = re.sub(r"\s+", " ", text).strip()             # whitespace
    tokens = text.split()
    tokens = [lemmatizer.lemmatize(t) for t in tokens
              if t not in all_stop and len(t) > 2]
    return tokens

print("Tokenizing & lemmatizing...")
tqdm.pandas(desc="  Processing")
df["tokens"] = df["text"].progress_apply(clean_tokenize)

# Drop short docs
lengths = df["tokens"].apply(len)
short_mask = lengths >= MIN_DOC_TOKENS
print(f"  Short docs dropped (< {MIN_DOC_TOKENS} tokens): {(~short_mask).sum():,}")
df = df[short_mask].reset_index(drop=True)
print(f"  Documents remaining: {len(df):,}")

# ── Bigram detection ──
print("Detecting bigrams...")
phrases = Phrases(df["tokens"].tolist(), min_count=PHRASE_MIN_COUNT,
                  threshold=PHRASE_THRESHOLD, connector_words=ENGLISH_CONNECTOR_WORDS)
bigram = phrases.freeze()
df["tokens"] = df["tokens"].apply(lambda t: bigram[t])

# ── Build dictionary ──
print("Building dictionary...")
token_lists = df["tokens"].tolist()
dictionary = corpora.Dictionary(token_lists)
print(f"  Raw vocabulary: {len(dictionary):,}")

dictionary.filter_extremes(no_below=NO_BELOW, no_above=NO_ABOVE)
print(f"  After filtering (no_below={NO_BELOW}, no_above={NO_ABOVE}): {len(dictionary):,}")

# ── Build BoW corpus ──
print("Building BoW corpus...")
corpus = [dictionary.doc2bow(doc) for doc in tqdm(token_lists, desc="  BoW")]

# ── Save ──
print("Saving...")
corpora.MmCorpus.serialize(str(OUT / "lda_corpus.mm"), corpus)
dictionary.save(str(OUT / "lda_dictionary.dict"))

# Save metadata (review_id, company, year, date — needed for temporal analysis)
meta_cols = ["review_id", "company_name", "review_date", "year",
             "overall_rating", "culture_values", "career_opportunities",
             "compensation_benefits", "senior_management", "work_life_balance",
             "diversity_inclusion"]
meta = df[[c for c in meta_cols if c in df.columns]].copy()
meta.to_parquet(OUT / "doc_metadata.parquet", index=False)

# Save token lists for potential re-use
print("Saving token lists...")
df[["review_id", "tokens"]].to_parquet(OUT / "doc_tokens.parquet", index=False)

print(f"\n{'='*60}")
print(f"H3 COMPLETE")
print(f"{'='*60}")
print(f"  Documents:  {len(df):,}")
print(f"  Vocabulary: {len(dictionary):,}")
print(f"  Corpus:     {OUT / 'lda_corpus.mm'}")
print(f"  Dictionary: {OUT / 'lda_dictionary.dict'}")
print(f"  Metadata:   {OUT / 'doc_metadata.parquet'}")
print(f"  Tokens:     {OUT / 'doc_tokens.parquet'}")
