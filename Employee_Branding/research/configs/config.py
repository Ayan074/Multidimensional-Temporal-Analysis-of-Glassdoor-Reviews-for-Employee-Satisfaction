"""
Configuration module for MSc Research Project:
'Multidimensional Temporal Analysis of Glassdoor Reviews for Employee Satisfaction'
"""
from pathlib import Path

# Paths
BASE_DIR = Path(r"D:\Employee_Branding\research")
RAW_DATA_DIR = BASE_DIR / "data" / "raw"
INTERMEDIATE_DATA_DIR = BASE_DIR / "data" / "intermediate"
PROCESSED_DATA_DIR = BASE_DIR / "data" / "processed"

RESULTS_DIR = BASE_DIR / "results"
FIGURES_DIR = BASE_DIR / "figures"
REPORTS_DIR = BASE_DIR / "reports"

# Dataset Filtering Parameters
MIN_COMPANY_REVIEWS = 500       # Exclude companies with fewer than 500 reviews
PRIMARY_START_YEAR = 2012       # Main temporal window start (complete data & sub-ratings available)
PRIMARY_END_YEAR = 2025         # Main temporal window end (last complete year)
SENSITIVITY_YEAR = 2026         # Kept separate for sensitivity analysis
EARLY_PERIOD_YEARS = (2008, 2011) # Grouped sparse period

# Text Preprocessing Settings
MIN_DOC_LENGTH_TOKENS = 5       # Drop documents shorter than 5 tokens
PHRASE_MIN_COUNT = 10           # Minimum occurrence for bigram collocation
PHRASE_THRESHOLD = 15.0         # Threshold for bigram score in gensim
NO_BELOW_DF = 10                # Remove terms appearing in fewer than 10 documents
NO_ABOVE_DF_RATIO = 0.50        # Remove terms appearing in more than 50% of documents

# Protected Negation / Meaning words to NEVER remove from stopwords
PROTECTED_WORDS = {
    "not", "no", "never", "without", "lack", "neither", "nor", 
    "hard", "difficult", "poor", "bad", "toxic", "fair", "unfair"
}

# Domain-specific generic noise words to filter
DOMAIN_STOPWORDS = {
    "glassdoor", "review", "company", "employee", "work", "worker", "job",
    "get", "make", "go", "give", "take", "say", "tell", "see", "come", "year",
    "day", "time", "hour", "lot", "much", "many", "good", "great", "best"
}

# LDA Candidate Grid
CANDIDATE_K = [5, 7, 10, 12, 15, 20]
RANDOM_SEEDS = [42, 100, 2026]
