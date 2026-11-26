"""
H4 - LDA Topic Model with Coherence Grid Search

Run: venv\\Scripts\\python.exe research\\src\\topic_modeling\\lda_grid_search.py
"""
import json
import time
from pathlib import Path

import numpy as np
import pandas as pd
from gensim import corpora, models
from gensim.models import CoherenceModel


def main():
    # -- Paths --
    BASE = Path(r"D:\Employee_Branding\research")
    PROC = BASE / "data" / "processed"
    OUT = BASE / "results" / "lda"
    OUT.mkdir(parents=True, exist_ok=True)

    # -- Config --
    CANDIDATE_K = [5, 7, 10, 12, 15, 20]
    RANDOM_SEEDS = [42, 100, 2026]
    PASSES = 10
    ITERATIONS = 50
    CHUNKSIZE = 5000

    # -- Load --
    print("Loading corpus and dictionary...")
    dictionary = corpora.Dictionary.load(str(PROC / "lda_dictionary.dict"))
    corpus = corpora.MmCorpus(str(PROC / "lda_corpus.mm"))
    print(f"  Docs: {len(corpus):,}  Vocab: {len(dictionary):,}")

    tokens_df = pd.read_parquet(PROC / "doc_tokens.parquet")
    texts = tokens_df["tokens"].tolist()
    del tokens_df
    print(f"  Token lists loaded: {len(texts):,}")

    # -- Grid Search --
    print(f"\nGrid search: K={CANDIDATE_K}, Seeds={RANDOM_SEEDS}")
    print(f"Total models to train: {len(CANDIDATE_K) * len(RANDOM_SEEDS)}")
    print("=" * 70)

    results = []
    best_coherence = -1
    best_model = None
    best_k = None
    best_seed = None
    total = len(CANDIDATE_K) * len(RANDOM_SEEDS)
    count = 0

    for k in CANDIDATE_K:
        for seed in RANDOM_SEEDS:
            count += 1
            t0 = time.time()
            print(f"\n[{count}/{total}] K={k}, seed={seed} ...", flush=True)

            model = models.LdaMulticore(
                corpus=corpus,
                id2word=dictionary,
                num_topics=k,
                random_state=seed,
                passes=PASSES,
                iterations=ITERATIONS,
                chunksize=CHUNKSIZE,
                eval_every=None,
                per_word_topics=True,
                workers=3
            )

            cm = CoherenceModel(model=model, texts=texts,
                                dictionary=dictionary, coherence="c_v")
            cv = cm.get_coherence()
            elapsed = time.time() - t0
            print(f"  c_v = {cv:.4f}  ({elapsed:.0f}s)")

            results.append({
                "k": k, "seed": seed,
                "coherence_cv": round(cv, 4),
                "time_seconds": round(elapsed, 1)
            })

            if cv > best_coherence:
                best_coherence = cv
                best_model = model
                best_k = k
                best_seed = seed

    # -- Summary --
    print(f"\n{'=' * 70}")
    print(f"GRID SEARCH COMPLETE")
    print(f"{'=' * 70}")

    print(f"\n{'K':>4} {'Seed':>6} {'c_v':>8} {'Time':>8}")
    print("-" * 30)
    for r in results:
        print(f"{r['k']:>4} {r['seed']:>6} {r['coherence_cv']:>8.4f} {r['time_seconds']:>7.0f}s")

    print(f"\nAverage coherence per K:")
    for k in CANDIDATE_K:
        scores = [r["coherence_cv"] for r in results if r["k"] == k]
        mean_cv = np.mean(scores)
        std_cv = np.std(scores)
        marker = " <-- BEST" if k == best_k else ""
        print(f"  K={k:>2}: c_v = {mean_cv:.4f} +/- {std_cv:.4f}{marker}")

    print(f"\nBest model: K={best_k}, seed={best_seed}, c_v={best_coherence:.4f}")

    # Save
    model_dir = OUT / "best_model"
    model_dir.mkdir(exist_ok=True)
    best_model.save(str(model_dir / "lda_model"))

    with open(OUT / "coherence_scores.json", "w") as f:
        json.dump({
            "candidate_k": CANDIDATE_K, "seeds": RANDOM_SEEDS,
            "results": results, "best_k": best_k,
            "best_seed": best_seed, "best_coherence": best_coherence
        }, f, indent=2)

    print(f"\nTOP 10 WORDS PER TOPIC (K={best_k}):")
    print("-" * 70)
    for idx in range(best_k):
        words = best_model.show_topic(idx, topn=10)
        word_str = ", ".join([f"{w} ({p:.3f})" for w, p in words])
        print(f"  Topic {idx:>2}: {word_str}")

    print(f"\n  H4 COMPLETE.")


if __name__ == "__main__":
    main()
