# LLM Evaluation Framework

A provider-neutral, offline Python prototype for comparing recorded language-model responses using reproducible acceptance criteria. Built with AI assistance in December 2026.

## Quick start

Requires Python 3.10+; no third-party dependencies or API keys.

```bash
python -m unittest discover -s tests -v
python evaluate.py examples/dataset.json examples/reference.json examples/flawed.json --output report.json
```

## Evaluation design

The included 12 synthetic prompts cover exact answers (including abstention when information is absent), strict JSON output, and binary claim support against supplied context. JSON comparison rejects duplicate keys, nonstandard constants, and type mismatches. Missing responses reduce overall accuracy; binary metrics describe submitted classification responses only, so review coverage alongside them. Undefined metrics are null.

Each dataset row contains `id`, `kind`, `prompt`, and `expected`. Each submission row contains `id`, `response`, and optionally `latency_ms`, `input_tokens`, `output_tokens`, and `cost_usd`. Use distinct filenames for different model runs. Supply actual measured telemetry; missing telemetry is not treated as zero. Reports contain response text: avoid confidential data.

## Demonstration results

| Submission | Accuracy | Binary precision | Binary recall | Binary F1 |
| --- | ---: | ---: | ---: | ---: |
| Handwritten reference | 12/12 | 100% | 100% | 100% |
| Deliberately flawed | 7/12 | 50% | 50% | 50% |

Eight automated unit tests passed locally. These fixtures are not outputs from GPT, Claude, Gemini, or any other commercial model.

## Run a real comparison

Use identical prompts and record model version, configuration, timestamp, and measured telemetry. Save each run in a separate submission JSON file. Do not expose expected answers to the model. Compare coverage, per-case failures and aggregate metrics. Repeat runs and expand the dataset before making model-selection decisions.

For open-ended outputs, conduct a separate human review using factual support, instruction following, completeness and relevance as criteria. Record evidence and disagreements; do not merge human scores into automated accuracy without defining an aggregation policy.

## Limitations

This prototype does not call model APIs, perform general hallucination detection, or score open-ended semantic similarity. Binary claim support is a narrow context-grounding proxy. Exact-match scoring can reject valid paraphrases. The tiny synthetic dataset is not a representative benchmark. Token counts and costs must be supplied by the caller. GitHub Actions configuration is included but hosted execution is not yet verified.
