import argparse, glob, os, pandas as pd, re
from utils import load_config, ensure_dir

def clean_text(s: str) -> str:
    if not isinstance(s, str): return ""
    s = re.sub(r"\s+", " ", s)
    s = re.sub(r"\u200b", "", s)  # zero-width
    return s.strip()

def main(cfg_path):
    cfg = load_config(cfg_path)
    raw_dir = cfg["data"]["raw_dir"]
    proc_dir = cfg["data"]["processed_dir"]
    ensure_dir(proc_dir)
    files = sorted(glob.glob(os.path.join(raw_dir, "news_raw_*.csv")))
    if not files:
        print("No raw files found; using sample if available.")
        files = sorted(glob.glob(os.path.join(proc_dir, "news_sample.csv")))
    frames = []
    for f in files:
        df = pd.read_csv(f)
        frames.append(df)
    if not frames:
        print("No data to process.")
        return
    df = pd.concat(frames, ignore_index=True)
    df["content_clean"] = df["content"].astype(str).apply(clean_text)
    df = df[df["content_clean"].str.len() > 200].copy()
    out_path = os.path.join(proc_dir, "news_clean.csv")
    df.to_csv(out_path, index=False, encoding="utf-8")
    print(f"[DONE] Saved cleaned data: {out_path} (rows={len(df)})")

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--config", default="D:\\mini_project\\news_insights_project\\config.yaml")
    args = ap.parse_args()
    main(args.config)
