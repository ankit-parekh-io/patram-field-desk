# Patram Field Desk

Three experiments in reading public and synthetic pages. Use only public or synthetic data. Each input is one page. No uploaded image is saved by the application. The configured model server receives page pixels.

## Running the interface

Use Python 3.11 or 3.12, install the dependencies with `pip install -r requirements.txt`, and install DejaVu Sans fonts. Run `python test_logic.py` for offline tests. Launch `streamlit run app.py` and choose an experiment from the sidebar.

For inference, follow the official [BharatGen deployment instructions](https://huggingface.co/bharatgenai/Patram1.5-7B) to run Patram 1.5 with the provided vLLM patch. Set PATRAM_URL to the full chat completions endpoint if different from http://localhost:8000/v1/chat/completions. Keep model credentials on the inference host.

## Reproducing the synthetic tests

- PageTrail. Run `python evaluate.py 2 patram` and `python evaluate.py 2 tesseract` with the Tesseract executable installed. Both readers feed identical keyword coverage and BM25 ranking. The gold test requires the correct circular and the literal date in its top excerpt. The twelve local examples are development data. Queries without matching terms produce no results. Generic terms alone may retrieve irrelevant pages.
- PaiseProof. Run `python evaluate.py 3 patram`. Fifteen receipts cycle through clean, blurred, rotated, injected and torn conditions. Direct extraction and two-read agreement are evaluated against integer paise. Missing fields count against coverage. Two correlated readings may agree on a false value.
- JalNotice. Run `python evaluate.py 4 patram` on each model configuration, retaining separate JSON reports. Thirty English notices cover six fields and five layout or scan variants. Report wall time including transport. Set USD_PER_HOUR only for a known hourly price. The generated text is a draft for human review. These are fictional notices.

The offline tests use authored text to isolate logic. Tesseract results are a baseline only. Neither represents a Patram run. Do not use the synthetic sample results as a public benchmark.

## Public benchmark protocol

Install datasets and Tesseract, then run `python public_eval.py` with the model server active. Source: [CORD-v2](https://huggingface.co/datasets/naver-clova-ix/cord-v2) by NAVER CLOVA under CC BY 4.0. No redistribution of the original images. Take the first 20 test rows and report rows with a single labelled total string and a named menu item. The retrieval probe queries the first labelled item and scores source-page rank one, then checks whether the total digit string appears as a token on that page. Repeated dishes can be ambiguous. The receipt probe compares single and paired reads on printed digit sequence only because the currency format differs from INR. This is a secondary transfer probe, not monetary equivalence. Receipt images do not cover municipal water service notices.

## T4 live evaluation

The evaluation runner uses the Hugging Face Transformers interface directly. Download the official checkpoint into a local directory named patram after accepting the model conditions. Never commit weights or a token. Install torch, torchvision, transformers==4.57.6, accelerate, bitsandbytes, einops, datasets, Pillow and the system packages fonts-dejavu-core and tesseract-ocr. Use an isolated environment. Review the model repository code before enabling remote code.

    python live.py patram 4 3 2 cord 4
    python live.py patram 8 4

The first number selects quantization. Each remaining argument selects an evaluation. The quick CORD run takes the first six test rows before filtering, unlike the separate 20-row public_eval.py command. Set USD_PER_HOUR=0 only for the out-of-pocket cost of a free runtime. The metric excludes model loading and is not a commercial price estimate.
