# Evaluation prompts and rubrics

These are the LLM-judge prompts behind the paper's evaluations, copied verbatim from the evaluation code. The
prompts were frozen before the final runs. Every judge task ran with two judges, **gpt-6-astra** and **grok-4.7**.
Both come from a different model family than the method model (Claude Opus 5.5), and the paper reports their
agreement. The rubrics are inside the system prompts: decision rules, anchored scales and the response taxonomy.

| Paper | Judge task | Files | What it returns |
|---|---|---|---|
| §4.1 Tracing | Entailment of each traced node and edge by a patient utterance, plus items the systems missed | [`f1_tracing/judge_system.txt`](f1_tracing/judge_system.txt), [`judge_user.txt`](f1_tracing/judge_user.txt) | Per candidate: entailed or not, error type (negated, reversed, co-mention, partial, similar, not expressed), span; missed items. These are pooled into the recall reference. |
| §4.2 Contrast recommendation | Pairwise comparison of two anonymous recommendation sets for the same query patient | [`f2_contrast_recommendation/judge_pairwise_v2.system.txt`](f2_contrast_recommendation/judge_pairwise_v2.system.txt) | Per candidate: anchored 1–5 scores (surface similarity, mechanism difference, rationale correctness and specificity, probe question). Per pair: A, B or tie on contrast value, rationale correctness and probe quality. |
| §4.3 Side-by-side comparison | Response categories: a fixed taxonomy of disclosure, stance and content | [`f3_comparison/categories_system.txt`](f3_comparison/categories_system.txt), [`categories_user.txt`](f3_comparison/categories_user.txt) | Per response: disclosure level, stance, content labels |
| §4.3 | Profile consistency of each answer with the patient's own case | [`f3_comparison/consistency_system.txt`](f3_comparison/consistency_system.txt), [`consistency_user.txt`](f3_comparison/consistency_user.txt) | Per answer: consistent, unsupported elaboration, contradiction or non-substantive |
| §4.3 | Faithfulness of each difference summary and its cited edges to the two answers | [`f3_comparison/diff_support_system.txt`](f3_comparison/diff_support_system.txt), [`diff_support_user.txt`](f3_comparison/diff_support_user.txt) | Per turn: supported, partially supported or unsupported; fit of the cited edges; any invented claim |

## How the user prompts are filled

- **Tracing:** `{patient_id}`, `{nodes}` and `{edges}` hold the patient's network, listed by id. `{context}` holds
  the preceding turns and `{utterance}` the current patient reply. `{candidates}` holds the union of the items
  all systems proposed, in id order, with no system labels or counts.
- **Contrast recommendation:** the user prompt lists the query patient's network and each candidate's network
  under anonymous handles (Patient P1, P2, ...), then Set A and Set B. Each candidate comes with its rationale,
  its cited edges (or "NOT FOUND in this network" for an id that does not exist) and its probe question. Every
  pair of sets is judged twice, once in each order (A/B swapped), to control for position bias.
- **Side-by-side comparison:** `<<TURNS>>` holds the session's question and answer turns. `<<SHORT_PROFILE>>` and
  `<<LONG_PROFILE>>` hold the patient's authored summary and detailed profile. For the difference-summary judge,
  `<<TURNS>>` also holds each turn's summary and its cited edges for both patients.

All judges return JSON. A reply that fails validation is resampled: up to three attempts for tracing, two for
the other judges.

## Prompt hashes (SHA-256, first 12 characters)

| File | Hash |
|---|---|
| `f1_tracing/judge_system.txt` | `4a153b9e43b0` |
| `f1_tracing/judge_user.txt` | `f4d976ffb784` |
| `f2_contrast_recommendation/judge_pairwise_v2.system.txt` | `36e24fb8b1ef` |
| `f3_comparison/categories_system.txt` | `0841ec682a8b` |
| `f3_comparison/categories_user.txt` | `226f3fe4caf0` |
| `f3_comparison/consistency_system.txt` | `f7530f84a5d5` |
| `f3_comparison/consistency_user.txt` | `f32266a2e7a6` |
| `f3_comparison/diff_support_system.txt` | `391d6b820f7b` |
| `f3_comparison/diff_support_user.txt` | `f8834ecdc927` |

The method prompts are in the package itself: tracing in
[`patienttrace/methods/f1_alignment/core.py`](../patienttrace/methods/f1_alignment/core.py), contrast recommendation in
[`patienttrace/methods/f2_recommend/prompts.py`](../patienttrace/methods/f2_recommend/prompts.py), and difference
summaries in [`patienttrace/methods/f3_compare/diff.py`](../patienttrace/methods/f3_compare/diff.py).
