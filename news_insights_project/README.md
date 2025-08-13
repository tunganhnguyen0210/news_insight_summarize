# AI Tự động Tóm tắt & Tạo Insights từ Tin Tức Hàng Ngày

Một dự án end-to-end: crawl tin tức → tiền xử lý → tóm tắt → trích xuất từ khóa → phân loại chủ đề (zero-shot) → dashboard Streamlit.

## 1) Cài đặt
```bash
python -m venv .venv && source .venv/bin/activate  # (Windows: .venv\Scripts\activate)
pip install -r requirements.txt
```

> **Gợi ý model tiếng Việt:** thay `summarization.model` trong `config.yaml` bằng một model phù hợp (VD: `VietAI/vit5-base`) nếu bạn có checkpoint tóm tắt tiếng Việt. Mặc định `facebook/bart-large-cnn` hoạt động rất tốt với tiếng Anh; với tiếng Việt bạn có thể dùng extractive (KeyBERT + scoring) hoặc fine-tune thêm.

## 2) Chạy pipeline (E2E)
```bash
python src/crawl.py --config config.yaml
python src/preprocess.py --config config.yaml
python src/summarize.py --config config.yaml
python src/insights.py --config config.yaml
```

## 3) Chạy ứng dụng
```bash
streamlit run app/app.py
```

Ứng dụng sẽ đọc `data/processed/news_enriched.csv`. Đã kèm sẵn một file mẫu để bạn chạy thử ngay.

## 4) Cấu trúc thư mục
```
.
├── app/
│   └── app.py
├── config.yaml
├── data/
│   ├── raw/
│   └── processed/
├── logs/
├── models/
├── notebooks/
├── src/
│   ├── crawl.py
│   ├── preprocess.py
│   ├── summarize.py
│   └── insights.py
└── requirements.txt
```

## 5) Ghi chú pháp lý & đạo đức
- Tôn trọng robots.txt và điều khoản sử dụng của từng trang báo.
- Giới hạn tần suất crawl, thêm `sleep` để tránh gây tải.
- Chỉ dùng dữ liệu cho mục đích học tập và demo.

## 6) Roadmap nâng cấp
- Scheduler (cron) hằng ngày.
- Bộ lọc trùng bài báo (MinHash/SimHash).
- Tóm tắt tiếng Việt tốt hơn (fine-tune T5/PhoBERT).
- Lưu trữ ElasticSearch + API tìm kiếm.
