# Job brief pilot decision

## Which problem to test

A job seeker choosing between shift roles needs to decide if the commute, fixed monthly earnings and schedule work for them before applying. A clearly structured listing is already the best source. A small clarification card could help when the same terms are buried in prose or conflict across lines. Begin with warehouse and store roles in one city. Keep the application action and original listing accessible in every state.

Apna's employer guide already provides structured job information, compensation and contact workflow. The working paper on Apna found that applicants valued schedule and transport information in a hypothetical choice exercise. It also studied Hindi descriptions separately on real listings. These findings motivate checking comprehension with users. [Apna employer guide](https://employer-help-centre.apna.co/support/solutions/articles/1060000120707-how-do-i-post-a-job-with-credits-) · [Russell and Shah working paper](https://grp.cepr.org/publications/pedl-working-paper/information-frictions-job-descriptions)

## Product decision

Keep the structured listing display as control. For informal text, compare a source-backed card with the normal view. Display an exact quote for every shown term. When a salary is a ceiling, the work site is unknown, or the shift rotates without hours, show the relevant question. When two statements conflict, keep both legible. Keep the applicant in control of whether to apply or ask a recruiter.

A form-validation-only change has low operating cost but helps mainly with new posts and structured fields. A free-form AI summary covers prose but can turn an interview address or training time into a job term. A checked card can preserve more context with bounded output. It adds latency, model QA and potentially unnecessary questions. Test those costs before expanding coverage.

## Offline evaluation

This single run used Qwen3 4B in local Ollama. The 16 synthetic listings, three field definitions and labels were fixed before inference. Formats include labelled fields, informal prose, Roman-script Hinglish, incompatible pay or shift lines and non-work logistics. A correct field requires both status and evidence line IDs to match. A missing-field decision has no citations. An incorrect stated field includes a wrong citation even when the status matches. There was one author labelling pass and no blind holdout.

- The structured-field baseline scored 22/48 exact. The model scored 42/48. Checks raised it to 45/48 and blocked three incorrect stated outputs in this run.
- Case 07 still surfaced the interview line under an unclear workplace. Case 14 missed the real work site and asked about hours based on training. These errors make the interview/training distinction the first review priority. Hold any full rollout.
- Median elapsed local inference was 2.79 seconds in the recorded run. That includes loopback request overhead on one machine. The pilot would cap added p95 detail-view latency at 150 ms as a starting budget. Serve a cached card or the unmodified listing immediately. Measure latency against the control before enabling more traffic.

[Fixtures](fixtures/listings.json) · [Individual decisions](outputs/evaluation.json) · [Model observations and timings](outputs/model_observations.json) · [Ollama output schema](https://docs.ollama.com/capabilities/structured-outputs)

## Validation before release

1. **Discovery.** Ask 6–8 consenting seekers across shift and language needs to interpret two de-identified cases. Observe which facts they can retrieve and which they would ask about. Check the resulting questions with 4–6 consenting recruiters. The sample sizes are research plans. Interviews have not been conducted.
2. **Readiness.** Double-label a fresh set across language, occupation and city. Check agreement, supported stated precision, contradictory-field recall, missing-field coverage and refusal-to-answer rates. Review every unsupported pay or shift display. Keep uncertain fields as questions. Advance if the card helps comprehension in the observed task.
3. **Experiment.** Randomise eligible unique seekers at first qualifying detail view, with sticky assignment. Control sees the current structured listing. Treatment sees the same listing plus the card. Count the percentage of all assigned seekers whose recruiter-confirmed interview is scheduled within 72 hours of a qualifying application that starts within 24 hours of assignment. Include people who never apply in the denominator and wait for the window to mature. A planning assumption of 12% baseline and +1.5 points MDE needs about 7,761 per arm at two-sided 5% alpha and 80% power, before any clustering or attrition adjustment. Estimate real volumes before scheduling.
4. **Guardrails.** Track apply completion, recruiter complaint rate, time to decision and the share of shown cards with a critical unsupported pay or shift statement. Break out locality and language with minimum reporting sizes. Check allocation balance before interpreting outcomes. Hold if the card delays the listing view or reduces completed applications without a clear gain in scheduled interviews. A human-reviewed critical pay or shift error pauses that segment.

Event sketch uses assignment, detail view, card shown, clarify action, apply submit, recruiter response and interview confirmation. Instrument coarse fields and listing versions. Keep raw listing text, transcripts and contact details out of analytics events.

This AI-assisted work sample uses synthetic inputs and a local benchmark. Interviews, deployment and commercial results remain unmeasured. It is independent of Apna.
