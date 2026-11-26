"""
H5 - Topic Classification & Document-Topic Proportions
Loads the best LDA model, classifies topics as culture/non-culture,
and computes document-topic proportions for temporal analysis.

Run: venv\\Scripts\\python.exe research\\src\\topic_modeling\\classify_topics.py
"""
import json
from pathlib import Path

import numpy as np
import pandas as pd
from tqdm import tqdm
from gensim import corpora, models


def main():
    BASE = Path(r"D:\Employee_Branding\research")
    PROC = BASE / "data" / "processed"
    LDA_DIR = BASE / "results" / "lda"
    OUT = BASE / "results" / "lda"

    # -- Load model, corpus, metadata --
    print("Loading model and data...")
    model = models.LdaMulticore.load(str(LDA_DIR / "best_model" / "lda_model"))
    dictionary = corpora.Dictionary.load(str(PROC / "lda_dictionary.dict"))
    corpus = corpora.MmCorpus(str(PROC / "lda_corpus.mm"))
    meta = pd.read_parquet(PROC / "doc_metadata.parquet")

    K = model.num_topics
    print(f"  Model: K={K}")
    print(f"  Docs: {len(corpus):,}")

    # -- Print topics for reference --
    print(f"\n{'='*70}")
    print("ALL TOPICS — TOP 15 WORDS")
    print(f"{'='*70}")
    topic_words = {}
    for idx in range(K):
        words = model.show_topic(idx, topn=15)
        word_str = ", ".join([w for w, _ in words])
        topic_words[idx] = [w for w, _ in words]
        print(f"  Topic {idx:>2}: {word_str}")

    # -- Classification rubric --
    # A topic is CULTURE-RELATED if its top words primarily reflect:
    #   - Workplace values, norms, or behavioral expectations
    #   - Management/leadership style and employee treatment
    #   - Work-life balance, flexibility, or work environment atmosphere
    #   - Inclusion, respect, belonging, or interpersonal dynamics
    #   - Organizational identity, change, or communication patterns
    #
    # A topic is NOT culture-related if it primarily reflects:
    #   - Compensation/pay specifics (salary numbers, bonuses)
    #   - Career progression mechanics (promotion timelines)
    #   - Technical skills or tools
    #   - Industry/client/project specifics
    #   - Physical facilities or locations
    #
    # Borderline topics are classified based on majority content.

    CULTURE_TOPICS = {
        0: "Team Leadership & Communication",
        4: "Work-Life Balance & Culture",
        6: "Negative Management & Toxicity",
        10: "High Pressure & Stress",
        13: "Employee Care & Respect",
        15: "Friendly Work Environment",
        16: "Organizational Culture & Change",
        18: "Culture & Belonging",
        19: "Work Hours & Flexibility",
    }

    NON_CULTURE_TOPICS = {
        1: "Benefits & Perks",
        2: "Client Work & Industry Exposure",
        3: "Internship & Project Experience",
        5: "Training Programs",
        7: "Pay & Salary",
        8: "Career Growth & Advancement",
        9: "General Work Operations",
        11: "Learning & Technology",
        12: "Pay & Scheduling",
        14: "Office & Policy",
        17: "Sales & Business",
    }

    print(f"\n{'='*70}")
    print(f"CLASSIFICATION")
    print(f"{'='*70}")
    print(f"  Culture-related topics:     {len(CULTURE_TOPICS)} topics")
    for t, label in sorted(CULTURE_TOPICS.items()):
        print(f"    Topic {t:>2}: {label}")
    print(f"  Non-culture topics:         {len(NON_CULTURE_TOPICS)} topics")
    for t, label in sorted(NON_CULTURE_TOPICS.items()):
        print(f"    Topic {t:>2}: {label}")

    # -- Compute document-topic proportions --
    print(f"\nComputing document-topic proportions for {len(corpus):,} docs...")
    
    # Get theta (doc-topic distribution) for each document
    theta_matrix = np.zeros((len(corpus), K), dtype=np.float32)
    
    for i, bow in enumerate(tqdm(corpus, desc="  Theta")):
        topic_dist = model.get_document_topics(bow, minimum_probability=0.0)
        for topic_id, prob in topic_dist:
            theta_matrix[i, topic_id] = prob

    # Build DataFrame: each row = document, columns = topic proportions
    topic_cols = [f"topic_{i}" for i in range(K)]
    theta_df = pd.DataFrame(theta_matrix, columns=topic_cols)

    # Add metadata
    result = pd.concat([meta.reset_index(drop=True), theta_df], axis=1)
    
    # Add culture-topic aggregate proportion
    culture_cols = [f"topic_{t}" for t in CULTURE_TOPICS.keys()]
    result["culture_total"] = result[culture_cols].sum(axis=1)

    # Save
    out_path = OUT / "doc_topic_proportions.parquet"
    result.to_parquet(out_path, index=False)
    print(f"\n  Saved: {out_path} ({out_path.stat().st_size/1024/1024:.1f} MB)")

    # Save classification
    classification = {
        "total_topics": K,
        "culture_topics": {str(k): v for k, v in CULTURE_TOPICS.items()},
        "non_culture_topics": {str(k): v for k, v in NON_CULTURE_TOPICS.items()},
        "rubric": "Culture = workplace values, norms, management style, employee treatment, "
                  "work-life balance, inclusion, respect, belonging, org identity. "
                  "Non-culture = compensation specifics, career mechanics, technical skills, "
                  "industry/client specifics, facilities.",
        "topic_top_words": {str(k): v for k, v in topic_words.items()}
    }
    with open(OUT / "topic_classification.json", "w") as f:
        json.dump(classification, f, indent=2)
    print(f"  Saved: {OUT / 'topic_classification.json'}")

    # Quick stats
    print(f"\n{'='*70}")
    print("SUMMARY STATISTICS")
    print(f"{'='*70}")
    print(f"  Mean culture_total proportion: {result['culture_total'].mean():.4f}")
    print(f"  Std  culture_total proportion: {result['culture_total'].std():.4f}")

    print(f"\n  Mean proportion per culture topic:")
    for t, label in sorted(CULTURE_TOPICS.items()):
        col = f"topic_{t}"
        print(f"    Topic {t:>2} ({label:<35}): {result[col].mean():.4f}")

    print(f"\n  H5 COMPLETE.")


if __name__ == "__main__":
    main()
