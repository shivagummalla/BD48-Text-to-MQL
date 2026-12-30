# BD-48: Schema-Sampling and Execution-Repair Text-to-MQL Generator

BD-48 converts natural-language questions into MongoDB queries. It combines live MongoDB schema sampling, Ollama language models, query validation, execution and automatic repair.

## Team

- Siva Ganesh Gummalla — CH.SC.U4AIE24086
- SK Javeed — CH.SC.U4AIE24069

## Project structure

```text
BD48_Text_to_MQL/
├── backend/
│   ├── api.py                 # FastAPI application
│   ├── config.py              # Environment configuration
│   ├── database/              # MongoDB connections and execution
│   ├── dataset/               # Spider and DocSpider loaders
│   ├── generator/             # Ollama and MQL generation
│   ├── repair/                # Execution and validation repair
│   ├── retrieval/             # Schema retrieval
│   ├── schema/                # MongoDB schema sampling
│   └── validator/             # MQL validation
├── frontend/
│   └── app.py                 # Streamlit dashboard
├── evaluation/
│   ├── evaluator.py           # Internal evaluation
│   ├── generate_docspider_*   # DocSpider prediction scripts
│   └── results/               # Benchmark and prediction outputs
├── data/
│   └── schema.json            # Generated schema sample
├── dataset/
│   └── README.md              # External dataset locations
├── tests/
│   └── ...                    # Connection and utility tests
├── requirements.txt
├── .env.example
└── README.md
```

## Main features

- MongoDB connection and collection discovery
- Live collection schema sampling
- Schema-aware MQL generation
- Qwen 2.5 3B and Llama 3.2 3B support
- JSON MQL validation
- MongoDB execution
- Validation-error and execution-error repair
- JSON-to-MongoDB-shell conversion
- DocSpider 620-question evaluation support
- FastAPI REST API
- Streamlit dashboard

## Requirements

- Python 3.11 or later
- MongoDB
- Ollama
- MongoDB Shell (`mongosh`)
- Qwen 2.5 3B
- Optional: Llama 3.2 3B

## Installation

Open a PowerShell terminal in the project folder:

```powershell
cd C:\Users\shiva\Downloads\bigdataproject\BD48_Text_to_MQL
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
```

Copy `.env.example` to `.env` and configure it:

```text
OLLAMA_HOST=http://localhost:11434
OLLAMA_MODEL=qwen2.5:3b
MONGODB_URI=mongodb://localhost:27017
DATABASE_NAME=bd48
```

Download an Ollama model:

```powershell
ollama pull qwen2.5:3b
ollama pull llama3.2:3b
```

## Run the application

Start MongoDB and Ollama first.

Start the API:

```powershell
python -m uvicorn backend.api:app --reload
```

Start the dashboard in another terminal:

```powershell
python -m streamlit run frontend/app.py
```

Open:

- Dashboard: `http://127.0.0.1:8501`
- API: `http://127.0.0.1:8000`
- API documentation: `http://127.0.0.1:8000/docs`

## Basic tests

```powershell
python tests/check_connections.py
python tests/test_schema.py
python tests/setup_database.py
```

## DocSpider evaluation

The Spider and DocSpider datasets are external resources and are not stored in this repository.

Official repository:

https://github.com/arifgorkemozer/docspider

Recommended external locations:

```text
C:\Users\shiva\Downloads\bigdataproject\spider_data
C:\Users\shiva\Downloads\bigdataproject\docspider
```

DocSpider provides:

- 4,043 training questions
- 620 development questions
- 620 gold MongoDB queries
- Official execution-comparison scripts

Generate Qwen predictions:

```powershell
python evaluation/generate_docspider_predictions.py
```

Generate Llama predictions:

```powershell
python evaluation/generate_llama_predictions.py
```

Run the local evaluator:

```powershell
python evaluation/docspider_evaluator.py --limit 620 --model qwen2.5:3b --mode repair
```

The official benchmark supports these result-comparison modes:

- `same`
- `extra_fields`
- `unordered`
- `unordered_extra_fields`

## Evaluation metrics

- Initial execution success
- Final execution success
- Execution accuracy
- Repair success rate
- Validation failures
- Execution failures
- Repair attempts
- Average latency
- Prompt and completion tokens

## GitHub setup

Initialize and push the project:

```powershell
git init
git add .
git commit -m "Initial BD-48 project"
git branch -M main
git remote add origin <repository-url>
git push -u origin main
```

Do not commit:

- `.env`
- `.venv/` or `venv/`
- `spider_data/`
- `docspider/`
- MongoDB database files
- Python caches
- Temporary benchmark folders

## Base paper

DocSpider: A Dataset of Cross-Domain Natural Language Querying for MongoDB.
Natural Language Processing, Cambridge University Press, 2025.
