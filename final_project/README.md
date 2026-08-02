# Final Project Report and Demo

This folder contains the final paper and the local browser demonstration for the PII masking benchmark.

## Run the Demo

From the repository root:

```bash
.venv/bin/python final_project/demo_app.py
```

Open:

```text
http://127.0.0.1:8765
```

The demo supports:

- pasted text input
- loading a local `.txt` file into the text box
- Presidio detections and masked output
- optional Gemini Flash API detections and masked output
- pilot benchmark summary tables
- runtime and estimated Gemini token cost for demo requests when metadata is available

Gemini requires `GEMINI_API_KEY` in `interim_project/.env` or the shell environment.

## Build the PDF

```bash
/Users/ahmadov.kamal/Library/TinyTeX/bin/universal-darwin/xelatex -output-directory="final_project" "final_project/Final Project Report.tex"
/Users/ahmadov.kamal/Library/TinyTeX/bin/universal-darwin/xelatex -output-directory="final_project" "final_project/Final Project Report.tex"
```
