# OptiRoute AI

**An Intelligent Prompt Optimization and Energy-Aware LLM Inference Framework**

OptiRoute AI is a course project that runs two large language models (LLMs) locally. It shortens
prompts, reuses answers to repeated questions, chooses a model and prompting strategy, checks the
answer, and estimates the energy used. We tested whether this saves energy while keeping answer
quality.

## Result

**The full system did not save energy in our test.** Compared with using only the large model, it
used 18.9% more energy (95% interval 2.9% to 41.4% more). Accuracy changed by -1.2 points (95% interval -7.8 to +5.1), within our planned 10-point margin. The objective
needed both an energy saving and quality within the margin, so it was not met.

| System | Correct (of 80) | Output tokens | Mean time (s) | Energy (Wh, est.) |
|---|---:|---:|---:|---:|
| Large model only (`large_plain`) | 68 (85.0%) | 11,650 | 9.82 | 4.43 |
| Large model, told to be concise (`large_direct`) | 63 (78.8%) | 5,230 | 4.96 | 2.24 |
| Small model, told to be concise (`small_direct`) | 35 (43.8%) | 499 | 0.62 | 0.27 |
| **Full OptiRoute** (`full`) | 67 (83.8%) | 13,336 | 11.70 | 5.26 |
| Full, no prompt strategy (`no_strategy`) | 66 (82.5%) | 10,420 | 9.61 | 4.32 |

- **Step-by-step prompting was the main extra cost we found.** Removing the prompt strategy changed
  energy by -17.9% compared with the full system.
- **The cache was accurate but did not save energy overall.** It made 12
  correct matches out of 16 paraphrases, and 0 wrong
  matches. Its checks also use energy.
- **The validator has a known bug.** It can treat formatting lines such as `$$` as repeated text.
  We found this after the test and left it unchanged so the code matches what we tested.

The test used 80 synthetic, AI-written questions on one laptop, and energy is an estimate. The
[project report](docs/REPORT.md) covers the method, all nine systems, limits and AI use.

## Screenshots

These screenshots show the app running with the real models. Their times and energy values come
from single demo runs and are **not** test results.

### Reusing an answer to a reworded question

![A saved answer reused for a reworded question, with time, model calls, tokens and estimated energy above it](docs/images/cached-answer.png)

| New answer from the large model | How the cache matched the question |
|---|---|
| ![A new answer about photosynthesis from the large model](docs/images/new-answer.png) | ![The Steps tab, showing the matched question, its similarity and one match check](docs/images/steps.png) |

### Warning about a possible problem

The validator warns that this answer was cut off. Its "repeats itself" warning can be wrong because
of the known bug described above.

![A step-by-step answer with a formula and a warning that it was cut off and repeats itself](docs/images/flagged-answer.png)

## How it works

Prompt → Optimizer → Semantic cache → Router → Prompt strategy → Model → Validator → Metrics

| Module | What it does | Code |
|---|---|---|
| Prompt optimizer | Removes filler and rejects rewrites that lose key details | `optimizer.py`, `text.py` |
| Semantic cache | Finds similar questions, then asks the large model to confirm a match | `cache.py`, `matching.py` |
| Adaptive router | Predicts whether the small model will fail | `router.py` |
| Prompt strategy | Uses a direct prompt for the small model and a step-by-step prompt for the large model | `strategy.py` |
| Quality validator | Flags unusable answers and can retry small-model answers with the large model | `validator.py` |
| Monitoring | Records tokens, calls, time, overhead and estimated energy | `pipeline.py`, `energy.py` |

The code for these modules is in `src/optiroute/`. The validator cannot detect a wrong answer that
looks normal.

## Technology

| Part | Technology |
|---|---|
| Backend | Python, FastAPI |
| Local models | Ollama with `llama3.2:latest` (small) and `qwen3:8b` (large) |
| Embeddings | Sentence Transformers (`all-MiniLM-L6-v2`) |
| Cache search | Exact cosine search with NumPy, kept in memory |
| Router | scikit-learn logistic regression |
| Token counts | Hugging Face Tokenizers |
| Interface | React, TypeScript, Vite, Tailwind CSS, react-markdown, KaTeX |
| Energy estimate | Model running time × average laptop power, measured with the battery sensor. CodeCarbon is used only for comparison during calibration. |
| Tests | pytest, Vitest |

## Setup

You need:

- [uv](https://docs.astral.sh/uv/)
- [Ollama](https://ollama.com), installed and running
- Node.js 22.22.2 or later in version 22, 24.15.0 or later in version 24, or version 26 or later

We tested only on an Apple M5 MacBook Air with 16 GB of memory. Energy estimates use that laptop's
power readings, so they will not be accurate on another computer.

Download the models:

```bash
ollama pull llama3.2:latest
```

```bash
ollama pull qwen3:8b
```

These tags can change. The session file in `results/test/` records the exact model versions we
tested.

Install the dependencies:

```bash
make install
```

## Run the app

Start the backend in one terminal. The first start downloads the embedding model and tokenizer.

```bash
make api
```

Start the interface in a second terminal:

```bash
make ui
```

Then open <http://localhost:5173>. To see the cache work:

1. Choose **1. Simple question** and press **Ask**.
2. When the answer appears, choose **2. Same question, reworded** and press **Ask**.

On a window at least 768 pixels wide, drag the dividers to resize the blocks, or select a divider
and use the arrow keys. Your browser remembers the sizes. Double-click a divider to reset it, or
select **Reset layout** to reset both.

Open the **Steps** tab to see what each module did, then select **Details** for more. Use
**Settings** to turn steps on or off. To empty the cache, select **Clear saved answers** in the
**Totals** tab or restart the backend. Avoid editing files in `frontend/`
just before or during a demo, because the development server may reload the page and clear the
answer. The [API documentation](docs/API.md) describes the API.

## Check the code

This runs the Python and interface checks, all tests and the interface build:

```bash
make check
```

## Reproduce the results

Rebuild the planned summary from the saved test runs, without calling the models:

```bash
PYTHONPATH=src:scripts uv run python scripts/summarize.py
```

Rebuild the exploratory analysis:

```bash
PYTHONPATH=src:scripts uv run python scripts/explore_test.py
```

The test set has already been used. If you change the system based on these results, test it on
**new questions**.

## Project files

| Path | Contents |
|---|---|
| `src/optiroute/` | Pipeline and API |
| `frontend/` | Web interface |
| `scripts/` | Calibration, tuning, testing and analysis |
| `tests/` | Python tests |
| `config/` | Tuned settings, trained router and power readings |
| `eval/data/` | Development and test questions, with their limits |
| `results/` | Saved raw results and summaries |
| `docs/` | [Project report](docs/REPORT.md), [evaluation plan](docs/EVALUATION_PLAN.md), [API documentation](docs/API.md), [course report](docs/COURSE_REPORT.md) and README screenshots |
| `report/` | [Course report PDF](report/OptiRoute_AI_Report.pdf) and its LaTeX source |

## License

This project is licensed under the MIT License. See the `LICENSE` file for details.
