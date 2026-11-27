# Preparing a reviewed pilot

The three records in `data/demo-train.jsonl` are synthetic demonstrations authored for this project. They illustrate the format and require review before training. The six passages in `data/test.jsonl` are a held-out initial evaluation set. Keep them out of training and prompt tuning.

Each training record contains `instruction`, `input`, `output`, `tone`, `rewrite_strength`, `source_or_permission`, and `example_id`. Tone is natural, professional, friendly, or concise. Strength is light, medium, or strong. The training script uses the application's fixed instruction and the tone and strength fields. `instruction` documents the editorial task.

Prepare 100–200 pairs from your own drafts or material with recorded permission. Aim for articles, emails, and marketing drafts, including minimal-edit examples. Include numbers, dates, quotations, uncertainty, negation, technical terminology, and drafts with irrelevant embedded instructions. Record permission and a stable source-document ID in `source_or_permission`.

Assign source documents to train, validation, or test before creating variants. Keep every paragraph and variant of a document in its assigned split. For 150 pairs, an initial allocation is 110 train, 20 validation, and 20 test. This is a proposed allocation, not an existing dataset. Save reviewed files as `data/train.jsonl`, `data/validation.jsonl`, and a separate sealed evaluation file.

Review every pair for meaning, protected details, naturalness, tone, and unnecessary changes. Review uncertain cases twice. The unchanged-output demonstration is intentional. A small pilot may be insufficient for a useful fine-tune.

For blind comparison, randomize baseline and adapter outputs on the same held-out passages. Score meaning, factual consistency, grammar, readability, tone, and unnecessary editing on a defined 1–5 scale. Log errors and latency as well. A human reviewer must decide whether the adapter improves the writing. Retain the baseline if it does not.

The application retains drafts only in browser and process memory. Evaluation scripts explicitly write the provided test passages and generated outputs to the chosen output file. Use permission-cleared, nonprivate evaluation material.
