# System–manuscript alignment

## Thesis identity and controlling scope

**Title:** Evaluation and Optimization of Ensemble Learning Algorithms for Mental Health Prediction  
**Researchers:** Leah May Abrenica; Raphael Rascel M. Cuya; Raymond Dozado  
**Institution:** Pamantasan ng Lungsod ng Muntinlupa, College of Information Technology and Computer Studies  
**Program/date:** Bachelor of Science in Computer Science; December 2026

This alignment uses the supplied manuscript, preserved as `thesis_manuscript_source.txt`. It does not replace or silently edit that source. The supplied document includes proposed procedures and unfilled results, not a completed experiment.

Chapter 1, Scope and Limitation explicitly states that the study will not establish clinically valid diagnoses or treatment recommendations and excludes clinical integration, patient monitoring, professional diagnosis, treatment decisions, and healthcare deployment. The application therefore serves as the **experimental computing environment** described in Chapters 1 and 3. It is not a patient-care service.

The existing Symptom Chat and Symptom Checker remain optional educational features. They are outside the evaluated thesis algorithms, have no clinical validation, and must not be described as the thesis classifier, a treating doctor, or proof of the model's medical correctness. Their phrase rules and medical-information links are not derived from the thesis dataset or an ensemble prediction.

## Requirements mapped to the implementation

**Interface separation:** `app.py` is the user-facing chat/questionnaire app. It does not import the thesis lab, open the experiment database, or expose research routes. `researcher_app.py` is a separate manually launched localhost process containing all four researcher pages. References to Overview, configuration, and exports below refer to that researcher process. There is no user-side admin link or role selector; this separation is not an authentication system.

| Manuscript requirement | Implemented support | Evidence / qualification |
| --- | --- | --- |
| Ch. 1: identify appropriate data and classification features | Upload a documented CSV; select actual target, numerical/categorical features, optional participant grouping | Source, permission, population, target definition, and feature rationale are researcher declarations. Dataset acquisition and suitability remain pending. |
| Ch. 1: optimize LR, RF, XGBoost | Baseline plus training-only randomized search for all three | `hyperparameters.json`, `search_spaces.json`, phase columns in evaluation CSV |
| Ch. 1: accuracy, precision, recall, F1 | All four on one common held-out partition | Macro (default) or weighted averaging explicitly recorded |
| Ch. 1: individual vs ensemble | Equal-weight soft voting of LR/RF/XGBoost; baseline-base and optimized-base ensembles | Replaces the legacy hard-voting lab; ensemble weights are fixed, not separately optimized |
| Ch. 2: input–process–output | Data/configuration → training-only preprocessing/CV/fitting → metrics/evidence | Overview page, metadata, code modules |
| Ch. 3: missing data and encoding | Numerical median imputation/scaling; categorical missing marker/one-hot encoding | Fitted inside model pipelines and CV training folds; unseen categories ignored at transform |
| Ch. 3: feature selection | Researcher-selected input columns, fixed before running | Automatic feature selection/ranking is not implemented or claimed |
| Ch. 3: train/test separation | First fold of seeded stratified grouped holdout; grouped three-fold training CV | Participant groups when supplied; otherwise identical input profiles. Record and disclose actual partition sizes. |
| Ch. 3: optimization does not use test data | Search on training CV only; saved-model choice uses training CV F1 | Holdout metrics are not used by the selection rule. Repeated manual experiments after seeing holdout results can still introduce bias. |
| Ch. 4: before/after tables | Four algorithms × two phases, plus metric deltas | Zero/negative outcomes retained; no assumed improvement |
| Ch. 4: correctness | Metrics, per-class reports, confusion matrices, row-indexed holdout predictions | Dataset labels are not clinical diagnoses or patient outcomes validated by this app |
| Ch. 4: time efficiency | Separate CV/search, final fit, and prediction time | Single warm-process measurements; not isolated repeated performance benchmarks |
| Ch. 4: space efficiency | Peak incremental Python-tracked allocations during fit/predict; uncompressed serialized estimator size | **Not total/native process RAM.** Label encoder is separate from estimator size. Revise measurement definition or add full-process profiling before claiming total memory usage. |
| Ch. 4: execution time vs size | Optional fixed-parameter baseline runs on 25/50/75/100% stratified training subsets, same held-out partition | X-axis is actual training records. Unsupported tiny subsets may be skipped; no invented 100/500/1,000/5,000/10,000-row results. |
| Appendices: experimental configuration | Dataset hash, versions, machine/OS description, seed, grouping, parameters, search spaces | Each run saved under `research_runs/<run_id>/`; ZIP excludes raw feature CSV and executable model files |

## Actual experiment procedure now implemented

1. Record dataset provenance and permission. Do not upload identifying patient information.
2. Inspect column types, missingness, record count, and distinct values. Select target and defensible features. Exclude direct identifiers, target proxies, post-outcome variables, and group IDs.
3. Normalize feature types and reject missing target labels, an all-missing feature, or infinite numbers. Remove exact duplicate selected records; when a participant identifier is supplied, include it in duplicate identity.
4. Encode the target labels. Construct a seeded stratified grouped holdout. Without participant IDs, identical complete input profiles form groups; with IDs, participant grouping takes precedence. If different participants share profiles, those profiles may cross partitions; participant IDs remain disjoint.
5. Verify that each class is present in every training/validation partition. Group insufficiency stops the experiment with an actionable error instead of returning misleading results.
6. Baseline LR/RF/XGBoost receive the same split and preprocessing procedures. Fit preprocessing separately within each training fold; no transformation learns from the holdout.
7. Use `RandomizedSearchCV`, fixed seed 42, three inner grouped folds, and the chosen F1 averaging. The UI offers 3/5/8/10 sampled configurations per base model. Save the spaces and winning parameters. The search uses `refit=False`; perform a separate final fit for timing.
8. Fit equal-weight soft-voting baseline and optimized-base ensembles. Optimized ensemble means tuned base estimators, not separately tuned voting weights. Probabilities are used internally to combine dataset classifiers, not displayed as patient disease likelihoods.
9. Compute held-out metrics, per-class reports, matrices, fit/predict timings, Python allocation peaks, and estimator bytes. Select the saved configuration using the largest training CV mean F1, not the largest holdout F1. Ties follow the predefined evaluation order.
10. Optionally fit baseline models on nested-intent stratified fractions of the training partition using a fixed seed; evaluate timing on the same test partition. Fractions are sampled independently by the same seeded split routine; they should not be claimed to be strictly nested samples. Every subset refits preprocessing.
11. Save the run and download the evidence ZIP. Interpret results within dataset and evaluation limits.

### Measurement and research limitations to retain

- Python `tracemalloc` measures tracked allocations, including only the native allocations visible to Python's tracing hooks. It cannot substantiate a claim about total working-set RAM. Other concurrent sessions or unrelated work also undermine resource comparisons; run benchmarks on an otherwise idle machine.
- One fit and one predict timing per configuration are descriptive. There are no confidence intervals, statistical significance tests, repeated seeds, or isolated per-model worker processes in this implementation.
- The same holdout supports all planned baseline/optimized comparisons. Choosing additional features/settings after inspecting it contaminates final-test independence; freeze the protocol or reserve a further external test set.
- A high inner-CV or holdout score is not proof of clinical validity, transportability, fairness, or safe deployment. There is no claim of calibrated disease risk.
- Manual feature selection and equal voting weights are deliberate concrete protocol choices. No automatic feature ranking or ensemble weight optimization is claimed.
- Class balancing is configured in baseline LR/RF; XGBoost uses its documented default sample weighting. These are recorded algorithm configurations, not a claim that every class-imbalance issue is solved.
- The user-declared source and de-identification cannot be verified automatically. Uploading synthetic observations cannot transform them into clinical evidence, even if the run metadata labels the mode “research.”

## How to fill Chapter 4 from real evidence

| Manuscript output | Export source | Reporting instruction |
| --- | --- | --- |
| Tables 4.1–4.4 / baseline–optimized evaluations | `evaluation_results.csv`, grouped by Algorithm and Phase | Copy observed Accuracy/Precision/Recall/F1 and state averaging. Resolve manuscript table numbering consistently. |
| Accuracy, Precision, Recall, F1 comparison figures (listed Figures 11–14) | Corresponding evaluation columns and in-app comparison chart | Keep 0–1 metric scale or explicitly convert to percent; label both phases. |
| Training and prediction efficiency tables / Figure 15 | Separate Training time and Prediction time columns | State measurement method, hardware, versions, and that CV/search time is separate. |
| Space-efficiency table | Peak traced Python allocations and serialized model size columns | Use these exact metric names. Do not relabel traced allocations as total RAM. |
| Dataset-size experiment / Figure 16 | `scalability.csv` | Use actual Training rows and Fixed holdout rows. If absent, write “not measured,” not zero. |
| Overall comparison / findings | Metrics, deltas, per-class reports, configuration evidence | Improvements, ties, and degradation all constitute valid findings. Do not declare the ensemble superior without results. |

The run package also includes `experiment_metadata.json`, `hyperparameters.json`, `search_spaces.json`, `per_class_reports.json`, `holdout_predictions.csv`, and one confusion-matrix CSV per algorithm/phase. Held-out labels can still be sensitive; protect the exports.

## Suggested manuscript additions for adviser review

These are draft wording proposals, **not changes to the supplied manuscript**:

**Chapter 3 — Experimental computing environment**

> A local Streamlit interface was implemented as an experimental computing environment for configuring and documenting the comparison of Logistic Regression, Random Forest, XGBoost, and an equal-weight soft-voting ensemble. The interface supports dataset inspection, researcher-specified feature selection, training-only preprocessing, grouped cross-validation, hyperparameter search, and export of evaluation evidence. It is not a deployed clinical decision support system. Supplementary educational symptom interfaces are excluded from the experimental model evaluation.

Use past tense only after the described implementation/procedures have actually been completed with your selected dataset; otherwise use future tense consistently.

**Chapter 3 — Data partitioning and selection**

> The selected dataset will be divided using a fixed-seed stratified grouped holdout. Repeated participants will be grouped by their documented identifier where available; otherwise grouping will be based on identical input profiles. Three-fold grouped cross-validation within the training partition will support model configuration and randomized hyperparameter search. The configuration saved by the environment will be selected using mean training cross-validation F1 rather than held-out test performance. The selected metric averaging method and realized partition sizes will be reported.

**Chapter 3/4 — Resource measurements**

> Training time and prediction time will be recorded separately using a high-resolution performance clock, with cross-validation/search duration reported separately. The current implementation will report peak incremental Python-tracked allocations during fitting and prediction and uncompressed serialized estimator size. Traced allocations will not be interpreted as total native or process memory consumption. Timing measurements will be described as single-run observations unless repeated isolated benchmarking is added.

**Appendix — Supplementary features**

> The educational chatbot retrieves project-authored, source-linked information using local phrase matching and user-confirmed symptom topics. It neither invokes the trained thesis classifiers nor constitutes a clinical consultation. Chatbot behavior is outside the study's comparative algorithm findings and requires separate usability, language, privacy, and clinical validation for any proposed future patient-facing use.

## Items still pending in the manuscript

1. Select and document the real dataset, source/license, population, record counts, target meaning, variables, and inclusion/exclusion rules. Do not relabel unrelated dataset variables as the ten symptom questions.
2. Freeze the split/group policy, feature rationale, averaging, tuning budget, and evaluation protocol with your adviser before treating a holdout as final.
3. Run the experiments on that dataset. All supplied manuscript TBD cells remain unfilled until real runs exist. Existing synthetic software-test results are excluded.
4. Record actual hardware/RAM specification and the final environment. The export contains OS, CPU description, logical CPU count, Python and package versions, but does not automatically certify physical RAM capacity or benchmark isolation.
5. Decide whether to retain the precisely named traced-allocation metric or implement full-process memory sampling. Add repeated resource benchmarks if making stable time/space superiority claims.
6. Resolve inconsistent numbering (e.g., mixed Tables 11/4.1 and the scalability section's reference to Table 4.4), spelling, missing process stage 3, and damaged mathematical notation in the pasted manuscript. Recommended metric notation: Accuracy = (TP + TN)/(TP + TN + FP + FN), Precision = TP/(TP + FP), Recall = TP/(TP + FN), F1 = 2PR/(P + R); define multiclass averaging separately.
7. Use one scope throughout: algorithm evaluation/comparison, not doctor-level diagnosis, patient monitoring, or cure recommendation. Software correctness tests do not validate diagnostic accuracy.
8. Audit the literature references and DOI metadata separately before submission. This alignment does not claim that the supplied bibliography or prior-study claims were verified.

## Defense explanation

“Our application is the controlled experimental environment described in the manuscript. Its main contribution is comparing baseline and optimized Logistic Regression, Random Forest, XGBoost, and a soft-voting ensemble on the selected dataset under a recorded protocol. The outputs are held-out classification metrics and computational measurements, not clinical diagnoses. The optional educational chatbot is separate and is not evidence that the ensemble can diagnose or treat patients.”
