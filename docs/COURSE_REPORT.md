# OPTIROUTE AI
## An Intelligent Prompt Optimization and Energy-Aware LLM Inference Framework

**Project Report**

**Domain:** Artificial Intelligence, Prompt Engineering and Sustainable Computing

**Course:** Prompt Engineering (CSAEC510)

**Submitted by:**

1. Name: Krish Kumar Sharma  
   USN: 1MS25CS408

2. Name: Ritisha  
   USN: 1MS24CS230

**Department:** Computer Science and Engineering
**Institution:** Ramaiah Institute of Technology

---

## Abstract

Large Language Models (LLMs) use computing resources for every question, even when prompts contain
unnecessary words or similar questions have already been answered. OptiRoute AI is a working system
that combines prompt optimization, semantic caching, adaptive model routing, prompt strategies,
answer validation and performance monitoring. It uses two LLMs that run locally: `llama3.2:latest`
(small) and `qwen3:8b` (large).

We tested nine versions of the system on the same 80 questions, giving 720 runs. To meet the goal,
the full system had to save energy and keep accuracy within a 10-point margin. **It did not save
energy.** Compared with using only the large model, it used an estimated
18.9% more energy. Its accuracy was 83.8%, compared with
85.0%, which met the accuracy rule. The semantic cache matched
12 of 16 reworded questions and made
0 wrong matches. The largest extra cost we found was the prompt strategy,
which led to longer answers. The results come from AI-written questions and one laptop, and the
energy values are estimates.

## 1. Introduction

Large Language Models (LLMs) are widely used for content generation, question answering,
summarization, coding assistance and information retrieval. Every interaction with an LLM uses
computational resources. Long or repeated prompts can increase token use, response time and
computation.

OptiRoute AI is a working framework that tests ways to make LLM interactions more efficient. It
combines prompt optimization, semantic caching, adaptive model routing, prompt strategies and answer
validation. It also records performance and estimates energy use. In this project, "energy-aware"
means that the system estimates and displays energy use. It does not use those estimates to make
decisions.

We compared the full system with simpler options on 80 test questions. **It did not save energy.**
It used an estimated 18.9% more energy than using only the large model.
Accuracy was 1.2 points lower, within the 10-point margin set before
the test. This report explains the system, the results and the likely reasons.

## 2. Problem Statement

The growing use of LLMs raises concerns about computation, token use, response time and energy use.

Many LLM applications process prompts exactly as they receive them, even when the prompts contain
unnecessary conversational wording or repeated instructions. Similar questions may also be answered
from scratch each time. Some applications use one model for every request, even though tasks can
differ in difficulty.

These inefficiencies can increase cost, resource use and response time. However, each optimization
step also uses resources, so a combined system must be tested to find out whether it saves anything
overall.

**This project investigates whether prompt optimization, semantic caching and model routing can
together reduce computation and energy use while keeping answer quality within a set margin.**

## 3. Objectives

These were the project's main objectives. Section 3.1 explains where the final system differs from
the proposal.

1. **Intelligent Prompt Optimization:** Remove unnecessary conversational wording and repeated
   instructions without changing the intended meaning.
2. **Semantic Redundancy Detection:** Find sentences in a prompt that have similar meanings.
   **The final system does not do this.** It removes only repeated sentences with the same wording.
3. **Semantic Cache Engine:** Find matching earlier questions, including reworded ones, and reuse
   their answers.
4. **Adaptive Model Routing:** Choose a suitable model for each question.
5. **Response Quality Validation:** Look for problems in new answers, and measure how the system
   affects accuracy.
6. **Energy and Performance Monitoring:** Record token use, response time and cache performance, and
   estimate energy use.
7. **Computational Efficiency:** Test whether the combined system reduces computation and energy use
   while keeping acceptable answer quality.

### 3.1 Changes from the proposal

| Proposal | Final system |
|---|---|
| Find sentences with similar meanings in a prompt | **Not built.** It removes a repeated sentence only if the words and their order match, ignoring capital letters and most punctuation. The sentence must have at least four words. |
| Choose a model using task complexity, response requirements, computational cost and resource needs | The router uses eight features of the prompt text to predict whether the small model will fail. It does not calculate cost or resource use. |
| Ensure that optimization and reuse do not significantly affect relevance and accuracy | The validator flags some problems in new answers. It cannot tell whether an answer is correct. Accuracy was tested separately. Relevance was not measured separately. |
| Include energy in the optimization process | Energy is estimated and displayed, but it does not affect decisions. |
| Not included | We added a prompt strategy module. It asks the small model for a direct answer and the large model to work step by step. |

## 4. Key Features and Contribution

Combining methods to make LLMs more efficient is not a new idea. FrugalGPT [1] describes prompt
adaptation, LLM approximation and LLM cascades for reducing cost. RouteLLM [2] learns to choose
between a stronger and a weaker model, and LLMLingua [3] compresses prompts. We did not reimplement
these methods or compare our system with them.

Our contribution is a working system that runs two models locally, with a test of the full system
and of each module's effect. Its main features are:

**1. Safe prompt shortening.** The optimizer uses rules to remove filler, greetings and repeated
sentences with the same wording. It rejects a shorter prompt if it loses key details (numbers,
negations, comparisons or directions) or is no longer similar enough to the original.

**2. Model-checked semantic caching.** The cache uses sentence embeddings, an approach described in
Sentence-BERT [4], to find similar earlier questions. The large model then checks whether a stored
question and the new one are the same. An identical prompt does not need this check.

**3. Adaptive model selection.** A small machine-learning model predicts whether the small LLM will
fail and chooses which LLM to use.

**4. Prompt strategies.** The system asks for a direct answer or a step-by-step answer, based on the
router's prediction. The step-by-step instruction is related to chain-of-thought prompting [5], but
it gives no worked examples.

**5. Performance and energy monitoring.** The system records time, tokens and model calls, and
estimates energy use. These totals include the model calls used to check cache matches.

**6. Testing each module.** We turned off each of five modules in turn to see how the results
changed. We report negative results as well as positive ones.

## 5. System Design

**User question → Prompt optimizer → Semantic cache → Router → Prompt strategy → Model → Answer
validator → Results and monitoring**

If the cache finds a match, the system returns the stored answer and skips the steps from the router
to the validator. Otherwise, a model writes a new answer. The answer is stored only if the checks
find no problem.

| Module | How it works |
|---|---|
| Prompt optimizer | Uses rules to shorten the prompt. The new version must have a similarity of at least 0.85 to the original. |
| Semantic cache | Uses MiniLM sentence embeddings and exact cosine search. The large model checks up to two possible matches. |
| Router | Uses logistic regression on eight features: word count; numbers; conditional, quantity and comparison words; negations; sentence count; and whether the prompt appears to list answer choices. |
| Prompt strategy | Uses a direct prompt for the small model and a step-by-step prompt for the large model. |
| Answer validator | Flags answers that are empty, cut off, unsure or repetitive. If a small-model answer is flagged while routing is on, the large model tries again. |
| Monitoring | Records time, tokens and model calls, and estimates energy use. |

| Part | Technology |
|---|---|
| Local models | Ollama with `llama3.2:latest` (small) and `qwen3:8b` (large) |
| Backend | Python and FastAPI |
| Machine learning | Sentence Transformers, NumPy and scikit-learn |
| Token counting | Hugging Face Tokenizers |
| Interface | React, TypeScript and Tailwind CSS |
| Testing | pytest and Vitest |

## 6. Evaluation Method

**Questions.** An AI agent wrote 100 development questions and 80 test questions. It did not see
the system's code, but it knew that the system shortened prompts, reused answers and chose between
models. The test set has 48 original questions, 16 reworded questions that should match the cache,
and 16 similar questions with different answers that should not. Code checked the answers to 104 of
the 180 questions. The other 76, including 36 test questions, were checked only by AI. No human
reviewed the answers.

**Tuning.** Only the development questions were used for tuning. The rules chose a cache similarity
threshold of 0.55 and a router threshold of 0.30.
On these questions, a cache that used only similarity made 15 to 23 wrong matches
at every threshold tested. The final cache therefore uses the large model to check matches.

**Test.** Nine versions of the system answered the same 80 questions, giving 720 runs: the full
system, three simpler options, and five versions with one module turned off. The versions took turns
in blocks of 10 questions, and their order rotated, to reduce the effect of the laptop heating up.
Each version had its own cache, which started empty. The test was run once.

**Success rules.** These were set before the test. To meet the goal against a simpler option, the
system had to pass both rules:

- **Energy:** the whole 95% interval for the energy saving must be above zero.
- **Accuracy:** the lower end of the 95% interval for the change in accuracy must be above -10
  points.

The intervals use 10,000 paired bootstrap resamples. Each original question is kept together with
its related questions. The intervals do not include errors in the power measurements.

**Energy estimate.** Energy is estimated as each model's running time multiplied by the laptop's
average power while that model runs. Average power came from the laptop's battery sensor:
8.2 W when idle, 19.6 W for the small model and 20.3 W for the
large model. Time outside model calls uses idle power. These are estimates for the whole laptop, not
direct measurements for each question.

## 7. Results

### 7.1 All nine versions

| Version | Correct (of 80) | Input tokens | Output tokens | Mean time (s) | Estimated energy (Wh) |
|---|---:|---:|---:|---:|---:|
| Large model only | 68 (85.0%) | 13,997 | 11,650 | 9.82 | 4.43 |
| Large model, told to be concise | 63 (78.8%) | 15,357 | 5,230 | 4.96 | 2.24 |
| Small model, told to be concise | 35 (43.8%) | 15,486 | 499 | 0.62 | 0.27 |
| **Full OptiRoute AI** | 67 (83.8%) | 22,409 | 13,336 | 11.70 | 5.26 |
| Without the prompt optimizer | 68 (85.0%) | 22,420 | 13,080 | 11.64 | 5.24 |
| Without the semantic cache | 67 (83.8%) | 15,981 | 13,963 | 11.22 | 5.06 |
| Without the model router | 69 (86.2%) | 22,363 | 13,470 | 11.92 | 5.36 |
| Without the prompt strategy | 66 (82.5%) | 21,216 | 10,420 | 9.61 | 4.32 |
| Without the answer validator | 67 (83.8%) | 22,409 | 13,336 | 11.54 | 5.19 |

### 7.2 Was the goal met?

| Full system compared with | Change in accuracy (95% interval) | Energy used (95% interval) | Goal met? |
|---|---|---|---|
| Large model only | -1.2 points (-7.8 to +5.1) | 18.9% more (2.9% to 41.4% more) | **No** |
| Large model, told to be concise | +5.0 points (-4.7 to +15.0) | 135.5% more (82.2% to 210.6% more) | **No** |

The full system passed the accuracy rule in both comparisons but failed the energy rule in both.
**The goal was not met.** It also did not reduce overall computation compared with the large model
alone. It used 22,409 input tokens, compared with 13,997, and
13,336 output tokens, compared with 11,650. It made
94 model calls, compared with 80. Of these, 26
were cache checks and 68 produced answers.

### 7.3 Effect of each module

| Module turned off | Energy compared with the full system | Change in correct answers |
|---|---:|---:|
| Prompt optimizer | -0.6% | +1 |
| Semantic cache | -3.9% | 0 |
| Model router | +1.9% | +2 |
| Prompt strategy | -17.9% | -1 |
| Answer validator | -1.4% | 0 |

A negative energy value means that the system used less energy without the module. These results
describe this test only. They do not prove that a module caused a difference. The full system and
the version without the validator gave the same 80 answers, but their energy estimates differed by
1.4%. Small differences may therefore be due to timing variation.

### 7.4 Why did it use more energy?

We studied these possible reasons after seeing the results, so they are not proven causes.

- **Prompt strategy:** This was the largest extra cost we found. On the 56
  questions that the full system answered with the large model, it wrote
  13,238 output tokens. The large model alone wrote
  10,712 on the same questions.
- **Semantic cache:** It matched 12 of 16 reworded
  questions, with **0 wrong matches**. One reused answer was wrong because the
  stored answer was already wrong. The full system used
  4.1% more energy than the version without the
  cache, so we found no overall saving.
- **Router:** It sent 12 of the
  68 questions that missed the cache to the
  small model. The small model answered 8 correctly. The large model alone
  answered 10 of the same questions correctly. On all 80
  questions, the small model was 43.8% accurate and the large model was
  85.0% accurate.
- **Prompt optimizer:** It shortened 6 of 80 prompts and removed only
  0.10% of prompt tokens.
- **Answer validator:** It flagged 10 of the 68 new answers, but only
  3 were wrong. It missed 9 other wrong
  answers. All the flagged answers came from the large model, so no answer was retried.

**Concise prompts.** We had not planned to compare the two large-model baselines. Telling the large
model to be concise used 49.5% less energy than using it without that
instruction. It answered 5 fewer questions correctly. The accuracy change
was -6.2 points (-15.2 to +2.4), so we cannot show that accuracy stayed within the 10-point margin.

## 8. Limitations

- The test has only 80 English questions written by AI. They do not represent real users, and some
  answers may be wrong. Automatic marking checks correctness, not writing quality, and can make
  mistakes.
- We used one laptop, two models and one test run. We did not measure how results vary between runs.
- Energy values are estimates. Rotating the versions reduces the effects of heat and order but does
  not remove them.
- The system does not detect different sentences with the same meaning within a prompt.
- The validator can mistake formatting lines, such as `$$`, for repeated text. This alone caused
  8 of its 10 flags, and
  7 of those answers were correct. The flagged
  answers were also not stored in the cache. We found this bug after the test and left it unfixed
  so that the code matches the tested system.
- The interface was redesigned after the test. The test ran the system directly, without the
  interface, so this does not affect the results.

## 9. Future Work

Any change to the system based on these results must be tested on **new questions**. Possible next
steps are:

1. Add semantic redundancy detection and check that it does not remove important details.
2. Use step-by-step prompts only when they are likely to improve the answer, and limit answer length.
3. Fix the validator's formatting bug.
4. Find out how often questions must repeat before the cache saves energy, and test cheaper ways to
   check matches.
5. Try a more accurate small model, train the router on more questions, and include cost or energy
   in its decisions.
6. Use human-reviewed questions, repeat the test in different orders, and measure energy with a
   power meter.

## 10. Conclusion

OptiRoute AI combines prompt optimization, caching, routing, prompt strategies, validation and
monitoring in a working system. In our test, the cache matched most reworded questions without
making a wrong match. However, the full system used more energy than the large model alone, so it
did not meet its goal. Optimization steps have their own costs, and longer answers can outweigh
their savings. A combined system should therefore be tested against simple options, such as asking
the model to be concise.

## 11. AI-Use Statement

We chose the project and its topic. Krish Kumar Sharma provided an earlier version of this
report. Claude (Anthropic), used through Claude
Code, compared that version with the project. It then corrected the report and added the system
design, evaluation, results, limitations, future work, conclusion, references and this statement.

We asked Claude to complete the project and allowed it to change the idea. Claude made the detailed
design decisions, wrote the code and tests, and planned and ran the evaluation. A separate AI agent
created the questions and answers. Claude also analysed the results and wrote the project's
technical report and updated README. The commits for this work use a student's Git identity, but
Claude wrote their contents. No human had checked the answers to the questions when this report was
written.

The students must complete this part by hand.

| Item | Students' response |
|---|---|
| Did AI help with the earlier version of this report? If so, how? | |
| What did Krish Kumar Sharma do and review? | |
| What did Ritisha do and review? | |
| Signatures and date | |

## References

Claude checked the titles, authors and first-version years on arXiv. It read only the start of each
abstract, not the full papers.

1. L. Chen, M. Zaharia and J. Zou. *FrugalGPT: How to Use Large Language Models While Reducing Cost
   and Improving Performance.* arXiv:2305.05176, 2023.
2. I. Ong, A. Almahairi, V. Wu, W.-L. Chiang, T. Wu, J. E. Gonzalez, M. W. Kadous and I. Stoica.
   *RouteLLM: Learning to Route LLMs with Preference Data.* arXiv:2406.18665, 2024.
3. H. Jiang, Q. Wu, C.-Y. Lin, Y. Yang and L. Qiu. *LLMLingua: Compressing Prompts for Accelerated
   Inference of Large Language Models.* arXiv:2310.05736, 2023.
4. N. Reimers and I. Gurevych. *Sentence-BERT: Sentence Embeddings using Siamese BERT-Networks.*
   arXiv:1908.10084, 2019.
5. J. Wei, X. Wang, D. Schuurmans, M. Bosma, B. Ichter, F. Xia, E. Chi, Q. Le and D. Zhou.
   *Chain-of-Thought Prompting Elicits Reasoning in Large Language Models.* arXiv:2201.11903, 2022.

---

**End of Report**
