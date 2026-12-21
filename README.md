# Risk-Oriented Driver-to-Route Allocation

Decision-support system that combines a computer-vision driver-risk
classifier, a combinatorial optimization model for driver-route allocation,
and a locally executed language model that explains the resulting allocation
in natural language to a fleet manager.

Integrating Project ("Projeto Integrador") — Data Science Specialization,
UTFPR. Entrepreneurial focus track.

## Reports

- Technical Report (English): [`report_latex_final/main_en.pdf`](report_latex_final/main_en.pdf)
- Relatório Técnico (Português): [`report_latex_final/main.pdf`](report_latex_final/main.pdf)
- Business Model Canvas (English): [`report_latex_final/canvas_en.pdf`](report_latex_final/canvas_en.pdf)
- Canvas (Português): [`report_latex_final/canvas.pdf`](report_latex_final/canvas.pdf)

## Architecture

The stack is composed of the following services (see
[`project/docker-compose.yml`](project/docker-compose.yml)):

| Service | Purpose | Port |
|---|---|---|
| `perception` | Driver risk classifier (MobileNetV2 transfer learning) | 9001 |
| `allocation` | Driver-route optimization (OR-Tools CP-SAT) | 9002 |
| `explanation` | Natural-language explanation via local LLM (Ollama) | 9003 |
| `api` | Orchestrates the three modules above | 9088 |
| `frontend` | Dashboard (React) | 9080 |
| `mlflow` | Experiment tracking for the risk classifier | 9000 |
| `ollama` | Local LLM runtime (model: `llama3.2`) | 9011 |
| `open-webui` | Chat UI for Ollama | 9012 |
| `seq` | Structured log aggregation | 9341 |
| `dozzle` | Live container log viewer | 9099 |

## Running the stack

The stack is fully containerized. A deploy script is provided that installs
Docker if it is missing, builds and starts every service, and pulls the
Ollama model used by the explanation service.

### Windows (PowerShell)

```powershell
cd project
.\setup.ps1
```

### Linux / macOS

```bash
cd project
./setup.sh
```

Once finished, the script prints the URL of every service. The most relevant
ones are:

- Frontend (dashboard): http://localhost:9080
- API: http://localhost:9088
- MLflow UI: http://localhost:9000
- Seq (logs): http://localhost:9341

To stop the stack: `docker compose down` (run from `project/`).

### Manual setup

If you prefer not to use the script, the stack can be started directly with:

```bash
cd project
docker compose up -d --build
docker exec ollama ollama pull llama3.2
```

## Repository structure

```
project/
  docker-compose.yml       # full stack definition
  setup.sh / setup.ps1      # one-command deploy scripts
  services/
    perception/             # risk classifier (FastAPI + PyTorch)
    allocation/              # optimization module (FastAPI + OR-Tools)
    explanation/              # LLM-based explanation module (FastAPI + Ollama)
    api/                       # orchestration API (FastAPI)
    frontend/                   # dashboard (React + Vite)
report_latex_final/
  main.tex / main_en.tex    # LaTeX sources (PT / EN), sbc-template
  main.pdf / main_en.pdf    # compiled technical reports
  canvas.tex / canvas_en.tex # Business Model Canvas (standalone)
```

## Links

- Presentation video: see the Links section in the technical report.
- Source code and pilot project data: this repository.
