# MindCheck — thesis experimental environment

A local Streamlit environment aligned with **Evaluation and Optimization of Ensemble Learning Algorithms for Mental Health Prediction**, a PLMUN BS Computer Science thesis. It compares baseline and optimized Logistic Regression, Random Forest, XGBoost, and an equal-weight soft-voting ensemble. Educational symptom interfaces remain supplementary.

**Research scope:** experimental/comparative algorithm evaluation, not a deployed clinical decision support system. No selected real dataset or completed thesis results have been supplied. The app cannot diagnose, prescribe, or promise a cure. Research models never determine personal guidance.

The user app exposes only **Symptom Chat**, **Symptom Checker**, and **About & Safety**. Research tools are in a separate local entry point, `researcher_app.py`, with no link or role switch in the user app. See [THESIS_ALIGNMENT.md](THESIS_ALIGNMENT.md) for the objective-to-feature mapping, Chapter 4 evidence guide, remaining methodological limits, and proposed manuscript wording. The supplied manuscript is preserved as `thesis_manuscript_source.txt`.

## Run on Windows

Python 3.13 is the tested environment. From this folder:

```powershell
# First-time installation only
py -3.13 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt

# Start the app
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Open **http://localhost:8501**. Stop the server with Ctrl+C in its terminal. Alternatively, run `powershell -ExecutionPolicy Bypass -File .\run_app.ps1` after installing dependencies.

## Type your symptoms in the chatbot

The refreshed chat has a single language/new-conversation/download toolbar, four general-information topic starters, a welcome panel, and a three-step tag/context/safety review form. Topic starters retrieve information without declaring that the user has those symptoms. Starting a new conversation preserves the chosen language.

`wording_packs.py` adds 658 project-authored English, Filipino, and Taglish descriptions across the 47 tags. Language-specific and combined wording CSVs are generated in `data/`. These expand editable phrase recognition, not the clinical validity of the system. No patient records or diagnostic-training labels are invented.

The expanded chat supports the requested mood, anxiety/panic, OCD, trauma/PTSD, psychosis, ADHD, autism, eating, and personality-related information topics, plus English/Filipino reply selection. It shows possible topic matches immediately, then asks users to correct tags and confirm context before a fuller explanation. Topic matches are educational associations, not diagnoses or clinical probabilities.

The chat keeps prior tags across follow-ups; users can remove them or explicitly deny a symptom. “How did the chat recognize these words?” shows matched wording. Repeated pasted text does not increase a score. General questions such as “Ano ang OCD?” receive information without inventing symptoms. User navigation contains only chat, questionnaire, and safety pages.

The expanded vocabulary exports are in [data/README.md](data/README.md). They are curated educational data, not a patient dataset or evidence of diagnostic performance. A clinical dataset has not been added or fabricated.

Choose **Symptom Chat** in the sidebar. It is outside the thesis's evaluated prediction algorithms.

1. Type your symptoms in the bottom chat box, for example: `Dalawang linggo na akong malungkot at hirap matulog`.
2. Read the suggested symptom tags and add or remove them so they accurately reflect your experience.
3. Select duration, daily-life impact, and immediate-safety context.
4. Click **Explain my confirmed symptoms** for source-linked information and care options.
5. Send another message to update the topics, download a transcript for a clinician, or click **Start a new conversation** to clear the chat.

Replies use curated information from NIMH/NHS with links. This is a local phrase-matching chatbot, not a generative AI model or consultation with a doctor. Messages are not sent to an external AI API. It supports selected mental-health topics, not diagnosis of general illness. Some harm/chest/breathing phrases pause suggestions and display human-support guidance. The matcher can miss emergencies: always seek real emergency help if needed.

## Use the structured symptom checker

1. Choose a frequency for each of the ten symptoms, including “Not at all” for absent symptoms.
2. Add duration and effect on everyday life.
3. Answer the immediate-safety question.
4. Select **Show my guidance / Tingnan ang gabay**.
5. Read the next-step suggestion, possible conditions to discuss, and general coping ideas. Download a summary if you choose.

Information cards explain depression/anxiety topics and overlapping causes; they do not rank disorders or estimate likelihood. Guidance works before training. Immediate danger or a physical-emergency selection bypasses condition cards and directs users to in-person support. Skipping the safety question produces no personalized interpretation.

## Train research models

Researchers must start the separate local tool manually in another terminal:

```powershell
.\.venv\Scripts\python.exe -m streamlit run researcher_app.py --server.address 127.0.0.1 --server.port 8502
```

Only that separate process contains Thesis Overview, Train & Evaluate, Research Dashboard, and Experiment History. It is not started by the user app. It has no account authentication and must remain a local researcher tool, not a public admin portal.

Open **Train & Evaluate**, upload the documented thesis CSV, select its actual numerical/categorical features and target, and optionally specify a participant grouping column. Supply provenance and permission acknowledgement, choose averaging and search budget, then run the baseline/optimized experiment. The older fixed ten-symptom schema is not required by this lab.

All three base algorithms receive training-only randomized search. The ensemble uses equal-weight soft voting of baseline or tuned base models. Every phase shares the same holdout; three-fold grouped training CV selects configurations and the saved model. Results include before/after deltas, per-class reports, confusion matrices, separate fit/predict/search times, Python-tracked allocation peaks, and serialized model size. Optional scalability runs use training subsets and a fixed holdout.

Download the Chapter 4 evidence ZIP. Each run also persists under `research_runs/<run_id>/`. Memory values are **not total process/native RAM**; timings are single-run observations, not statistically stable speed claims. Manual feature selection, search budgets, grouping, class weighting, and environment versions are recorded explicitly.

Synthetic training controls and earlier demo evaluation rows have been removed from the visible app. Existing demo files remain as archival developer/test artifacts and are never used for chat or personal guidance. No real clinical dataset, validated medical model, or clinician review has been supplied.

For real research, upload a licensed, de-identified dataset with defensible input features and documented labels. The older `symptom_dataset_template.csv` belongs to the legacy questionnaire-schema prototype, not a required thesis dataset or a clinical dataset.

## Tests and explanation

```powershell
.\.venv\Scripts\python.exe -m unittest -v test_wording_refresh test_expanded_chat test_thesis test_chatbot test_project
```

Read [PROJECT_GUIDE.md](PROJECT_GUIDE.md) for the code walkthrough, guidance rules, data requirements, training method, evaluation limitations, saved artifacts, privacy behavior, and source links.

Chat and questionnaire answers stay in the current session and can be cleared in the sidebar. Downloaded summaries contain sensitive information. Model artifacts and experiment metadata persist locally; keep them private. The server binds to this computer only and has no public-deployment access controls. It is an educational local prototype, not a clinically validated patient-care service.
#   M e n t a l H e a l t h _ S y s t e m  
 