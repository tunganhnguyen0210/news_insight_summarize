import argparse, os, pandas as pd
from transformers import pipeline
from utils import load_config

def build_summarizer(cfg):
    model_name = cfg["summarization"]["model"]
    max_len = cfg["summarization"]["max_length"]
    min_len = cfg["summarization"]["min_length"]
    do_sample = cfg["summarization"]["do_sample"]
    pipe = pipeline("summarization", model=model_name)
    return lambda text: pipe(text, max_length=max_len, min_length=min_len, do_sample=do_sample)[0]["summary_text"]

def main(cfg_path):
    cfg = load_config(cfg_path)
    proc_dir = cfg["data"]["processed_dir"]
    in_path = os.path.join(proc_dir, "news_clean.csv")
    out_path = os.path.join(proc_dir, "news_with_summaries.csv")
    df = pd.read_csv(in_path)
    summarize = build_summarizer(cfg)
    summaries = []
    for txt in df["content_clean"].tolist():
        try:
            summaries.append(summarize(txt[:4000]))  # truncate long articles for speed
        except Exception as e:
            summaries.append("")
    df["summary"] = summaries
    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"[DONE] Summaries saved → {out_path}")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="D:\\mini_project\\news_insights_project\\config.yaml")
    args = ap.parse_args()
    main(args.config)
