# Evaluation data

`dev.jsonl` has 100 records and is for tuning. `test.jsonl` has 80 records and is held out: run it once, after tuning is finished. Keep each file's line order, because it is the request stream.

An AI agent (Claude) wrote the questions and answers. It did not read the system's code and did not run any LLM on the items. Its brief said that the system shortens prompts, reuses cached answers for paraphrased questions, and routes questions between a 3B and an 8B model.

## Schema

Each line is one UTF-8 JSON object.

| Field | Meaning |
|---|---|
| `id` | `dev-001` to `dev-100`, or `test-001` to `test-080`, in stream order |
| `kind` | `base`, `paraphrase` (same question and answer as `ref`) or `near_miss` (similar to `ref`, different answer) |
| `ref` | `null` for base records; otherwise the id of a base record earlier in the same file |
| `style` | `concise` or `verbose` |
| `category` | `factual`, `commonsense`, `arithmetic`, `multi_step_math`, `logic` or `reading` |
| `prompt` | The full question. Options and reading passages are included. |
| `answer_type` | `number`, `choice` or `text` |
| `answer` | A number, a letter from A to D, or a list of accepted lowercase phrases |

For `text` answers, match whole phrases without regard to case. Normalise Unicode (the files use NFC), because some accepted answers contain accented letters.

## Counts

| | dev | test |
|---|---|---|
| base | 60 (30 concise, 30 verbose) | 48 (24 concise, 24 verbose) |
| paraphrase | 20 (10 concise, 10 verbose) | 16 (7 concise, 9 verbose) |
| near_miss | 20 (10 concise, 10 verbose) | 16 (9 concise, 7 verbose) |
| all records | 100 (50 concise, 50 verbose) | 80 (40 concise, 40 verbose) |
| number / choice / text | 48 / 39 / 13 | 39 / 29 / 12 |

Records per category, as base / paraphrase / near_miss:

| Category | dev | test |
|---|---|---|
| factual | 10 / 4 / 5 | 8 / 3 / 2 |
| commonsense | 10 / 3 / 3 | 8 / 3 / 4 |
| arithmetic | 10 / 3 / 4 | 8 / 2 / 3 |
| multi_step_math | 10 / 4 / 3 | 8 / 3 / 3 |
| logic | 10 / 3 / 3 | 8 / 2 / 3 |
| reading | 10 / 3 / 2 | 8 / 3 / 1 |

Near misses by type of change. Each near miss has one type, assigned by the author; there is no field for it in the data.

| Type | What changes | dev | test |
|---|---|---|---|
| number | A quantity, rank or digit | 4 | 3 |
| entity | The thing asked about | 4 | 2 |
| unit | The unit of the answer | 3 | 2 |
| negation | A clue, condition or property is negated (or the negation moves) | 3 | 3 |
| direction | The question or an action is reversed, such as largest/smallest | 3 | 4 |
| condition | Another fact or rule that decides the answer | 3 | 2 |

Paraphrases and near misses come at least 3 lines after their refs. The median distance is 18 lines in dev (maximum 72) and 31 in test (maximum 64).

## How answers were checked

- **By code:** Python checks passed for 60 dev and 44 test records. They cover every `arithmetic` and `multi_step_math` record, every dev `logic` record, all but 2 test `logic` records, every `reading` record with a number answer, 2 dev and 2 test `reading` choice records (a base and its near miss in each file, which apply written rules), and 1 dev `factual` unit conversion.
- **Logic:** The coded logic puzzles that involve a search were solved by exhaustive search, and the code confirmed a single solution. Two puzzles ask for an answer that must hold in every possible case, so the code checked all the cases. The others were counted or simulated.
- **Paraphrases:** The 12 dev and 7 test paraphrases with code checks use their ref's check. The author confirmed only by reading that the wording asks the same question.
- **By reading only:** The other 40 dev and 36 test records. Factual answers come from the author's general knowledge and were not looked up.
- **Full read-through:** The author re-read all 180 records in the generated files. After that, one test prompt was reworded without changing its answer.

The code checks model each problem as the author understood it, so they can miss unclear wording. Nobody else has reviewed the items, and no human has answered them.

A validation script run with `python3 -I` passed. It checked:
- counts, schema, ids, options, and that each ref comes first
- that paraphrase answers equal their ref's, and near-miss answers differ (for text answers, no accepted phrase contains one from the other record)
- that no prompt is an exact duplicate within or across files, ignoring case and punctuation
- a short list of phrases that tell the model how to format its answer (none found)
- that text answers do not appear in their prompts, except in `reading`
- that no dev/test pair of prompts has a word-sequence similarity (Python `difflib`) of 0.5 or more (the highest is 0.45)
- that no two base prompts, in either file, share a 6-word phrase (answer options excluded)

These checks do not measure similarity of meaning. The author judged that only by reading.

SHA-256:

- `dev.jsonl`: `cbab79bf6fcec5626f95ed5d3ba83a6557b9383063f64352b31a43326e4089e8`
- `test.jsonl`: `67b60d2ca83c762aa65e3863ac71496a9b16557f816633e465440bf98a403b2d`

## Known limits

- The set is small, synthetic and in English only. Each file has just 8 or 10 base records per category, so results by category are very uncertain. It does not represent real user traffic.
- One author wrote both files. The scenarios and numbers differ, but the writing style and some broad puzzle types, such as ordering and applying rules, appear in both. The files are not fully independent.
- Every near miss copies its ref and changes one or two short pieces of text. There are no near misses with substantially different wording. All of them keep their ref's style.
- Paraphrases of reading records repeat the passage word for word. Paraphrases of choice records keep the options in the same order, so the correct letter stays the same. Some concise paraphrases leave out background that does not affect the answer.
- No difficulty labels are included. Difficulty was judged by the author and not measured. Many commonsense choice items are easy.
- Paraphrases and near misses are not independent of their refs. Account for this when estimating uncertainty, for example by resampling each base record together with its variants.
- Correct text answers in `reading` appear in their passages, so a reply that quotes the passage can match by accident. Whole-phrase matching can also accept a reply that mentions the right phrase but gives a different answer.
- Choice questions can be answered correctly by guessing about 25% of the time.
- The questions and arithmetic are basic, so some may resemble common exercises. The author wrote them without copying benchmark items, but did not search benchmarks or training data for overlap.
