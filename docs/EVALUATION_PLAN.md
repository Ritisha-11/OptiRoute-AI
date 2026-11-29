# Evaluation plan

This plan is committed before any system is run on the test set. Any later change is listed under
"Deviations" with its reason.

## Question

Does OptiRoute reduce energy use and computation compared with always using the large model,
while keeping answer quality?

## Data

`eval/data/dev.jsonl` is the only data used for tuning. `eval/data/test.jsonl` is run once, after
tuning. An AI agent wrote both files without seeing the system's code. See `eval/data/README.md`.

## Systems

| Name | Description |
|---|---|
| `large_plain` | Baseline: every question goes to the large model with no prompting strategy |
| `large_direct` | Stronger baseline: the large model, told to answer concisely |
| `small_direct` | The small model only, told to answer concisely |
| `full` | All five stages on |
| `no_optimize`, `no_cache`, `no_route`, `no_strategy`, `no_validate` | `full` with one stage off |

Every system gets the same answer-format instruction, temperature 0, seed 42, and a limit of 768
output tokens. Each system has its own cache, which starts empty. All systems answer the questions in file order,
in blocks of 10, and the system order rotates in each block. Five minutes of warm-up on development
questions come before timing starts. If the run stops, it resumes where it left off.
A prompt may be retried only when Ollama fails, up to three attempts in total.

## Tuning rules (development data only)

- **Cache threshold:** from 0.50 to 0.95 in steps of 0.05, choose the most correct hits with zero
  wrong hits. Break ties with the higher threshold. If no threshold qualifies, the cache is turned
  off (threshold 1.01) and reported as failed. The same rule is applied to a similarity-only cache
  for comparison.
- **Router:** logistic regression on eight prompt features, trained to predict when the small
  model answers wrongly. From 0 to 1 in steps of 0.05, choose the highest threshold whose
  cross-validated accuracy is at most 2 points below `large_plain`. If none qualifies, use 0,
  which sends every question to the large model, and report that routing failed. Related questions
  stay in the same fold. A classifier that uses only prompt length is the comparison.

## Primary comparison

`full` is compared with `large_plain` and with `large_direct`, paired by question, using 10,000
bootstrap resamples (seed 0).

- **Saves energy:** the 95% interval for the energy saving is entirely above zero.
- **Quality within margin:** the lower end of the 95% interval for the accuracy change is above
  -10 points. With 80 questions the interval is wide, so failing this rule means "not shown",
  not "quality dropped".

The objective is met against a baseline only if both rules hold. All results are reported either
way. The single-stage ablations are descriptive: no significance claims are made for them.

## Measurements

- **Quality:** automatic grading of the final answer line against a known answer. This measures
  correctness, not writing quality or intent.
- **Tokens:** counts reported by Ollama for each model's own tokenizer. Prompt reduction uses the
  Qwen3 tokenizer, before and after optimization.
- **Latency and overhead:** wall-clock time per question. Overhead is the time outside model calls.
- **Energy (main estimate):** each model's running time multiplied by the mean whole-laptop power
  measured while that model runs continuously (`config/power_profile.json`). Overhead is counted
  at idle power. The sensor refreshes about once a minute, too slowly to measure single questions.
  The bootstrap interval does not include calibration error.
- **Energy (CodeCarbon):** its mean power is compared with the sensor in each calibration block. In a check on this Mac, CodeCarbon had no
  direct power source, used its CPU-load estimate, and reported 0 W for the GPU that runs the
  models. It therefore mostly tracks elapsed time and is not used for any decision.

## Deviations

All changes were made before any system was run on the test set:

1. The bootstrap resamples each base question together with its paraphrases and near misses,
   instead of resampling single questions. These questions depend on each other, so the original
   method would have made the intervals too narrow.
2. Grading converts text to Unicode NFC, so that accented answers match.
3. The first cache compared numbers, negations, directions and names. On the development data, no
   threshold from 0.60 to 0.99 was free of wrong hits. It was replaced: the large model now
   confirms up to two possible matches for each question, and every check counts towards tokens,
   calls, latency and energy. On the 40 related development pairs, the large model accepted all 20
   paraphrases and rejected all 20 near misses. The small model rejected every pair. The search
   uses a coarser and lower range of thresholds because each new pair now needs a model call. These
   first checks were run by hand and not saved; `results/dev/cache_checks.jsonl` holds the
   verdicts used for tuning.
4. Dropping background sentences by their similarity to the question was tried and rejected. It
   removed facts that some questions depend on. Run
   `scripts/background_experiment.py` to reproduce `results/dev/background_experiment.json`. Its
   savings are measured without the optimizer's final safety checks, so they are an upper bound.

5. FAISS was replaced with exact NumPy cosine search, the same calculation as the flat FAISS index.
   FAISS and torch each loaded OpenMP, which aborted Python and stopped the first development run
   after 9 of 300 answers. Those partial answers are not used.
6. The test was going to run one system after another. On this fanless laptop, `qwen3:8b` fell from
   about 21 to 13 tokens per second in a short check under sustained use, most likely from heat, so
   system order would have affected the results. That check was run by hand and not saved. Systems
   now rotate in blocks of 10 questions after a warm-up. Block order reduces this effect but does
   not remove it.
7. The first power calibration measured the small model and then the large model as the laptop
   warmed up. It is invalid and unused, but is kept in
   `results/dev/power_invalid_first_attempt.json`. The new one warms the laptop up, then measures
   small, large, large, small. CodeCarbon is now compared with the sensor during calibration,
   because rotating systems cannot each have their own tracker.
