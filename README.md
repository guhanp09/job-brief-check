# Job Brief Check

A prototype that helps a shift worker read a job post before applying. It highlights monthly pay, the work site and shift times, with the listing text that supports each field. If a detail is missing, vague or contradictory, it suggests what the applicant can ask.

[Decision memo](Decision%20memo.md) · [Synthetic examples and labels](fixtures/listings.json) · [Cached model replies](outputs/model_observations.json) · [Evaluation](outputs/evaluation.json)

## What the test showed

On 16 synthetic English and Hinglish listings, the checked Qwen3 4B workflow matched **45 of 48** expected field decisions and citations. The rules-only baseline matched **22 of 48**. The model alone gave three incorrect *stated* results in this sample. The checked workflow gave zero, with three unresolved citation or coverage errors. This is offline prototype evidence from a small author-labelled set.

| Approach | Exact field decisions and citations | Fully correct listings | Incorrect stated fields |
|---|---:|---:|---:|
| Labelled-field rules | 22 / 48 | 6 / 16 | 0 |
| Local model, unchecked | 42 / 48 | 12 / 16 | 3 |
| Local model, checked | 45 / 48 | 14 / 16 | 0 |

**Decision.** Keep the existing structured fields and test a small clarification card only after independent labelling and a fresh test set. The prototype has no applicant data, recruiter messages or automated hiring actions.

## Try it

Python 3.9+ and the standard library. The rules and cached evaluation work offline.

~~~sh
python3 -m unittest discover -s tests -v
python3 job_brief.py fixtures/quick-example.txt
python3 evaluate.py
~~~

The example displays the quoted monthly pay and work site and suggests a question about the shift. The rules use the labelled fields in this file. For an unlabelled example with saved model output, see case 05 in the [evaluation](outputs/evaluation.json).

For the local AI path, start Ollama with Qwen3 4B installed. Supply synthetic or authorised de-identified text with one clause per line.

~~~sh
ollama pull qwen3:4b
python3 job_brief.py fixtures/quick-example.txt --engine local
python3 evaluate.py --record --model qwen3:4b
~~~

The CLI bounds the input to 32 non-empty lines and 6,000 characters. It sends data only to the fixed loopback Ollama endpoint, with proxy use disabled. When inference is unavailable, it reports the fallback and shows the rules result. The live evaluation replaces the cached observation and score files. The stored fixture hash verifies that replay uses the identical corpus.

## How the decision is made

1. A structured-field baseline reads explicitly labelled pay, workplace and shift. It keeps incompatible complete entries visible as a conflict.
2. The model returns per-field statuses and line numbers through a JSON schema. The program checks data shape, unique in-range references and minimum evidence for a field to be shown as stated.
3. The brief displays the cited original lines and a fixed question for unresolved details. It cannot generate fresh pay, address or shift text.

The checks are narrow and can miss negation, complex packages, multilingual nuance and misleading context. The evaluator counts exact matches to the declared status and line IDs. It uses no applicant data and tests an independent idea. AI assistance was used to build and document the prototype.
