import argparse, os, pandas as pd
from keybert import KeyBERT
from transformers import pipeline
from utils import load_config

def main(cfg_path):
    cfg = load_config(cfg_path)
    proc_dir = cfg["data"]["processed_dir"]
    in_path = os.path.join(proc_dir, "news_with_summaries.csv")
    out_path = os.path.join(proc_dir, "news_enriched.csv")
    df = pd.read_csv(in_path)

    # Keywords
    kw_model = KeyBERT()
    top_n = int(cfg["keywords"]["top_n"])
    df["keywords"] = df["content_clean"].fillna("").apply(
        lambda x: [kw for kw, score in kw_model.extract_keywords(x, top_n=top_n)]
        if isinstance(x, str) and len(x) > 50 else []
    )

    # Zero-shot topic classification
    labels = cfg["classification"]["labels"]
    model_name = cfg["classification"]["model"]
    hypothesis = cfg["classification"]["hypothesis_template"]
    clf = pipeline("zero-shot-classification", model=model_name)

    topics = []
    for text in df["summary"].fillna("").tolist():
        text = text if len(text) > 0 else ""
        try:
            res = clf(text if text else "Tin tức tổng hợp.", candidate_labels=labels, hypothesis_template=hypothesis, multi_label=False)
            topics.append(res["labels"][0])
        except Exception as e:
            topics.append("Khác")
    df["topic"] = topics

    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"[DONE] Enriched data → {out_path}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="config.yaml")
    args = ap.parse_args()
    main(args.config)
