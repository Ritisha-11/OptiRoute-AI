# OptiRoute AI: project report

## Summary

OptiRoute AI did not save energy in our test. Compared with sending every question to the large
model (`large_plain`), the full system used 18.9% more energy (95% interval 2.9% to 41.4% more). Accuracy changed by -1.2 points (95% interval -7.8 to +5.1), which is
within the 10-point margin we set before the test. The energy rule failed, so **the objective was
not met**. It was not met against the concise-prompt baseline (`large_direct`) either: the full
system used 135.5% more energy (95% interval 82.2% to 210.6% more), and accuracy changed by +5.0 points (95% interval -4.7 to +15.0).

In the ablations, only removing the prompt strategy changed energy by more than 5%
(-17.9% compared with `full`). That strategy tells the
large model to work step by step, and the model wrote longer answers. The semantic cache made
12 correct matches and 0 wrong matches, but the full
system still used more energy with the cache than without it.

These results cover 80 synthetic questions, two local models and one laptop. They do not show how
the system would behave with real users, other models or other hardware.

## 1. Objective

The project asks whether prompt optimization, semantic caching and model routing can reduce
computation and energy use in large language model (LLM) inference while keeping answer quality.
The decision rules were committed before the test, in [the evaluation plan](EVALUATION_PLAN.md):

- **Saves energy:** the whole 95% interval for the energy saving is above zero.
- **Quality within margin:** the lower end of the 95% interval for the accuracy change is above
  -10 points.

Both rules must hold against a baseline for the objective to be met against it.

## 2. Related work

FrugalGPT [1] describes prompt adaptation, LLM approximation and LLM cascades as ways to cut
inference cost. RouteLLM [2] learns to choose between a stronger and a weaker model. LLMLingua [3]
compresses prompts. Sentence-BERT [4] produces sentence embeddings that can be compared for
similarity. Chain-of-thought prompting [5] adds worked reasoning steps to prompts to improve
reasoning. Our step-by-step instruction is simpler: it gives no worked examples. We did not
reimplement or benchmark any of these methods. We checked each paper's title and authors, and
the start of its abstract, on arXiv, but did not review the full papers.

## 3. System design

Prompt → optimizer → semantic cache → router → prompt strategy → model → validator → metrics

| Module | What it does |
|---|---|
| Optimizer | Removes filler, greetings and repeated sentences using rules. Rejects a rewrite that loses key details (numbers, negations, directions) or falls below 0.85 embedding similarity. |
| Semantic cache | Finds similar past questions using MiniLM embeddings and exact NumPy cosine search. The large model then confirms up to two candidates with SAME or DIFFERENT. |
| Router | Logistic regression on eight prompt features. Predicts whether the small model will fail. |
| Prompt strategy | Small model: answer directly and concisely. Large model: work step by step. |
| Validator | Flags answers that are empty, cut off, unsure or repetitive. If the small model gave the answer, the system then tries the large model. |
| Monitoring | Records tokens, model calls, time, overhead and estimated energy, including cache checks. |

The small model is `llama3.2:latest` and the large model is `qwen3:8b`, both run locally with
Ollama. The large model's thinking mode is off. The backend uses FastAPI, and the interface uses
React. The [API documentation](API.md) describes the API.

The prompt strategy module was not in the original proposal. We also replaced FAISS with NumPy
search. FAISS and PyTorch each loaded the OpenMP library, which crashed Python.

## 4. Method

**Data.** An AI agent wrote 100 development questions and 80 test questions without seeing the
system's code. It did know that the system shortens prompts, caches answers and routes between
models. The test set has 48 base questions, 16 paraphrases that a cache should match, and 16 near
misses that it should not match. Code checked the answers to 104 of the 180 questions. The other
76 (40 development and 36 test) were checked only by AI reading, and no human reviewed them.
[The dataset notes](../eval/data/README.md) give details and limits.

**Tuning.** We tuned only on development data. The rules chose a cache threshold of
0.55 and a router threshold of 0.30. At that
cache threshold, the model-checked cache matched 19 of 20
paraphrases, with 0 wrong matches. A similarity-only cache made 15 to
23 wrong matches at every threshold we tried, so none met the rule.

**Test.** Nine systems each answered the same 80 questions (720 runs): three baselines, the full
system, and five ablations that each turn one module off. All used temperature 0, seed 42 and a
limit of 768 output tokens. To reduce the effect of heat on this fanless laptop, the systems took
turns in blocks of 10 questions, and the order rotated after each block. A 5-minute warm-up came
first. The test ran once, finished on its first attempt, and logged no errors. The saved session
record shows commit `d727887` and no uncommitted changes to the code, configuration or data.

**Quality.** A program compared each final answer with a known answer. This measures correctness,
not writing quality or how well the answer matched the user's intent.

**Energy.** Energy is estimated as each model's running time multiplied by the average power of
the whole laptop while that model runs. Those averages came from the battery sensor:
8.2 W idle, 19.6 W for the small model and 20.3 W for the
large model. Time outside model calls is counted at idle power. The power calibration is
approximate: the two small-model blocks averaged 17.3 W and 22.4 W. The sensor
refreshes about once a minute, too slowly to measure single questions. CodeCarbon was used only
for comparison during calibration. It had no direct power source on this laptop and reported 0 W
for the GPU, so it is not part of the energy estimate.

**Statistics.** The intervals come from 10,000 paired bootstrap resamples. Each base question is
resampled together with its paraphrases and near misses. The intervals do not include calibration
error. A separate script using a different random seed reproduced each system's accuracy, tokens
and energy. The ends of its intervals were within 1 percentage point of the planned ones.

## 5. Planned results

| System | Correct (of 80) | Output tokens | Mean time (s) | Energy (Wh, est.) |
|---|---:|---:|---:|---:|
| Large model only (`large_plain`) | 68 (85.0%) | 11,650 | 9.82 | 4.43 |
| Large model, told to be concise (`large_direct`) | 63 (78.8%) | 5,230 | 4.96 | 2.24 |
| Small model, told to be concise (`small_direct`) | 35 (43.8%) | 499 | 0.62 | 0.27 |
| **Full OptiRoute** (`full`) | 67 (83.8%) | 13,336 | 11.70 | 5.26 |
| Full, no optimizer (`no_optimize`) | 68 (85.0%) | 13,080 | 11.64 | 5.24 |
| Full, no cache (`no_cache`) | 67 (83.8%) | 13,963 | 11.22 | 5.06 |
| Full, no router (`no_route`) | 69 (86.2%) | 13,470 | 11.92 | 5.36 |
| Full, no prompt strategy (`no_strategy`) | 66 (82.5%) | 10,420 | 9.61 | 4.32 |
| Full, no validator (`no_validate`) | 67 (83.8%) | 13,336 | 11.54 | 5.19 |

| Full system compared with | Accuracy change | Energy | Saves energy? | Quality within margin? |
|---|---|---|---|---|
| Large model only | -1.2 points (95% interval -7.8 to +5.1) | 18.9% more energy (95% interval 2.9% to 41.4% more) | No | Yes |
| Large model, told to be concise | +5.0 points (95% interval -4.7 to +15.0) | 135.5% more energy (95% interval 82.2% to 210.6% more) | No | Yes |

The full system used 22,409 input tokens, compared with
13,997 for `large_plain`. It made 94 model calls,
compared with 80: 26 were cache checks and
68 produced answers. Mean overhead outside model calls was
43.1 ms per question. [The summary table](../results/summary.md) lists
tokens, calls and overhead for every system.

### Ablations

These comparisons are descriptive. The plan makes no significance claims for them.

| Module turned off | Energy compared with `full` | Correct answers compared with `full` |
|---|---:|---:|
| Optimizer | -0.6% | +1 |
| Cache | -3.9% | 0 |
| Router | +1.9% | +2 |
| Prompt strategy | -17.9% | -1 |
| Validator | -1.4% | 0 |

Negative energy values mean that the system used less energy without the module.

## 6. Exploratory results

We did this analysis after seeing the results, so it can suggest explanations but not confirm
them. [`results/exploratory.json`](../results/exploratory.json) holds the numbers.

**Timing noise.** Turning validation off did not change any answer:
80 of 80 matched exactly. Even so, the two systems' energy estimates
differed by 1.4%. This is one comparison, not a full measure of noise,
but differences of about that size should not be treated as real effects.

**Step-by-step prompting.** On the 56 questions that the full system answered
with the large model, it wrote 13,238 output tokens. `large_plain` wrote
10,712 on the same questions. The full system got
48 right and `large_plain` got 47. Energy for these
questions, including any failed cache checks, was 5.00 Wh and
3.96 Wh. `no_strategy` used 4.32 Wh
in total, 2.4% less than
`large_plain`. We have not shown that this small difference is real.

**Cache.** The cache matched 12 of 16 paraphrases and
made 0 wrong matches. One matched answer was still wrong because the stored
answer was wrong. The 12 matched questions used 0.18 Wh,
compared with 0.28 Wh for `large_plain` on the same questions. The
cache made 26 large-model checks in total, including checks on questions it did not
match. `full` used 4.1% more energy than
`no_cache`, so we found no net saving. Of the 4 missed paraphrases,
2 had no stored original to match. In this
test, 16 of 80 questions were paraphrases. We did not test how the result changes with more
repeated questions.

**Router.** The router sent 12 of the 68
questions that missed the cache to the small model. It got 8 of them right, and
`large_plain` got 10. The small model alone got only
43.8% of all 80 questions right, compared with
85.0% for `large_plain`, so sending it more questions could reduce accuracy.

**Optimizer.** It rewrote 6 of 80 prompts and removed
0.10% of prompt tokens. On these questions, the rules and
safety checks removed very little. On development data, we also tried removing
background sentences. At a cutoff of 0.3, this saved 2.4% of
tokens before the final safety checks but removed facts that some questions needed, so we
rejected it.

**Validator.** It flagged 10 of 68 answers. Only
3 of these were wrong, and it missed 9 other
wrong answers. All 10 flagged answers came from the large model, so
there was no larger model to try, and the system never escalated. We also found a bug:
8 answers were flagged only because formatting lines such as
`$$` were counted as repeated text. Of those, 7
were correct. Flagged answers are not cached, so the bug also kept them out of the cache.
**We found this bug after the test and did not fix it**, so the submitted pipeline is the one we
tested. A fix would need new test questions.

**A concise prompt.** Compared with `large_plain`, `large_direct` used
49.5% less energy (95% interval 33.7% to
61.7% less). Accuracy changed by -6.2 points (95% interval -15.2 to +2.4). The interval goes below
-10 points, so the results **do not show** that quality stayed within the margin. This one-line
instruction saved energy, but possibly at a cost in accuracy. We did not plan this comparison.

## 7. What we learned

1. **Longer answers can cancel out other savings.** The step-by-step instruction was the main
   extra cost we found, so prompt design mattered more here than shortening the prompt.
2. **An optimization step also has a cost.** Each cache check uses the large model. The cache needs
   enough matches to pay for the checks.
3. **Similar wording does not mean the same question.** A similarity-only cache gave wrong
   matches on development data at every threshold we tried.
4. **Routing needs a capable small model.** Here, the small model was much less accurate than the
   large one.
5. **Simple baselines matter.** Comparing only with `large_plain` would have hidden how much
   energy a one-line instruction can save.

## 8. Limits

- The test is small (80 questions), in English, synthetic and written by AI. It does not represent
  real user traffic, and results for question subgroups are very uncertain.
- One AI author wrote both the development and test sets, so they share a writing style. No human
  reviewed the answers, and 36 test answers were checked only by AI reading. Some could be wrong.
- Each near miss changes only one or two short parts of its base question. We did not check for
  overlap with public benchmarks.
- Automatic grading can make mistakes and does not measure writing quality.
- Energy is an estimate for the whole laptop, including its screen. It relies on approximate
  average power. Rotating the blocks reduces the effects of heat and order but does not remove
  them.
- We used one laptop, two models and one test run. We did not measure variation between runs or
  test multiple users at once.
- The router was trained on only 100 questions. In cross-validation, its area under the ROC curve
  (AUC) was 0.654, compared with 0.517 using prompt length alone.
- The record for the development runs says there were uncommitted changes in the checked folders.
  Calibration had just created `config/power_profile.json` there, which could explain this. The
  list of changed files was not saved, so we cannot confirm it. The test record has no such
  changes.
- After redesigning the interface, we ran new, cached and flagged answers at laptop size, and
  checked only the layout at phone size. We tested running with all steps off and the message shown
  when the backend is offline only in the earlier design. We tested the small-model route and the
  error returned when Ollama is offline only through the API. We did not test keyboard use, screen readers or a real phone.

## 9. Changes from the plan

[The evaluation plan](EVALUATION_PLAN.md#deviations) lists seven changes made before the test. They
include the model-checked cache, the new power calibration and the rotating blocks. We have not
changed the pipeline, settings or test data since the test. The analysis in section 6 was added
afterwards. We also redesigned the web interface after the test to make it easier to understand.
The test ran the pipeline directly, without the interface, so this does not affect the results.

## 10. Future work

These ideas come from the test results, so each one needs **new test questions**:

- Use step-by-step prompting only when it is likely to improve the answer, and limit its length.
- Fix the validator's formatting bug.
- Find out how often questions must repeat before the cache saves energy, and try a cheaper way
  to check matches.
- Try a stronger small model and train the router on more questions.
- Repeat the test several times, including in reverse order, with a direct power meter.
- Use human-reviewed questions and real user prompts.

## 11. Reproducing the results

[The README](../README.md) explains setup. This command rebuilds the planned summary from the
saved test runs, without calling the models:

```bash
PYTHONPATH=src:scripts uv run python scripts/summarize.py
```

This command rebuilds the exploratory results:

```bash
PYTHONPATH=src:scripts uv run python scripts/explore_test.py
```

The raw test results are in `results/test/runs.jsonl`. The session file in the same folder records
the settings, model versions, data hashes and software versions.

## 12. AI-use disclosure

**Draft: both students must review and correct this section before submission.**

The students chose the project, and their repository already had a README describing the original
proposal. The students should state here who wrote it and whether AI helped. They asked Claude
(Anthropic), through Claude Code, to complete the project and allowed it to change the idea. Claude
made the detailed design decisions and wrote the code and tests. It also wrote the evaluation plan,
created the dataset using a separate AI agent, ran the experiments, analysed the results and wrote
this report and the updated README. The commits that add this work use a student's Git identity,
but Claude wrote their contents. No human has checked the dataset answers. The students are
responsible for reviewing the work, following the course's AI rules and being able to explain it.

## References

We checked these details on arXiv. Years are for the first arXiv version.

1. L. Chen, M. Zaharia and J. Zou. *FrugalGPT: How to Use Large Language Models While Reducing
   Cost and Improving Performance.* arXiv:2305.05176, 2023.
2. I. Ong, A. Almahairi, V. Wu, W.-L. Chiang, T. Wu, J. E. Gonzalez, M. W. Kadous and I. Stoica.
   *RouteLLM: Learning to Route LLMs with Preference Data.* arXiv:2406.18665, 2024.
3. H. Jiang, Q. Wu, C.-Y. Lin, Y. Yang and L. Qiu. *LLMLingua: Compressing Prompts for Accelerated
   Inference of Large Language Models.* arXiv:2310.05736, 2023.
4. N. Reimers and I. Gurevych. *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.*
   arXiv:1908.10084, 2019.
5. J. Wei, X. Wang, D. Schuurmans, M. Bosma, B. Ichter, F. Xia, E. Chi, Q. Le and D. Zhou.
   *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models.* arXiv:2201.11903, 2022.
