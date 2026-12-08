# Mental Health Symptom Checker (Research Prototype)

A local Streamlit application with a symptom questionnaire, research model training/evaluation, comparison charts, and experiment history.

## Important safety and validity notes

- This is **not a diagnostic tool, medical device, or validated screening instrument**.
- The symptom questionnaire is an illustrative interface. It must be reviewed and validated by qualified mental-health professionals before any public or research deployment.
- A model output is only a category learned from the supplied dataset. It is not a diagnosis, clinical risk score, or probability of having a disorder.
- Do not use synthetic/demo data to claim research performance or clinical validity.
- Only use appropriately licensed datasets with documented provenance, consent/ethics approvals where required, and labels that are suitable for the intended research.
- Do not upload identifiable personal health information.
- The app does not save questionnaire answers. It saves the trained model, model metadata, and experiment evaluation metadata locally.
- The safety question is not a suicide-risk assessment. A “yes” response bypasses model prediction and displays urgent human-support guidance.

## Requirements

- Windows 10/11
- Python 3.10 or newer (Python 3.11 recommended)
- VS Code (recommended)

## Run on Windows

1. Extract the ZIP file.
2. Open the extracted `mental_health_symptom_checker` folder in VS Code.
3. Open **Terminal → New Terminal**.
4. Install dependencies:

   ```powershell
   py -m pip install -r requirements.txt
   ```

5. Start the app:

   ```powershell
   py -m streamlit run app.py
   ```

6. Open the local URL shown in the terminal, usually `http://localhost:8501`.

## Training data format

The training CSV must contain these exact numeric symptom feature columns:

`low_mood, loss_interest, worry, sleep, energy, concentration, appetite, worthlessness, panic, social_withdrawal`

Each feature must use the same scale:

- `0` = Not at all
- `1` = A few days
- `2` = More than half the days
- `3` = Nearly every day

It must also contain a target-label column selected in the app. The target labels must come from the dataset's documented source and methodology. Ensure the questionnaire items genuinely correspond to the dataset variables before training. Do not simply rename unrelated columns to fit the required schema.

## Pages

- **Symptom Checker:** user-facing symptom questionnaire and research estimate, enabled only after a model is trained.
- **Research Dashboard:** active model and experiment summary.
- **Train & Evaluate:** CSV validation, Logistic Regression, Random Forest, optional XGBoost, hard-voting ensemble, metrics, confusion matrix, and optional Random Forest parameter search.
- **Experiment History:** locally stored evaluation records.
- **About & Safety:** intended use, limitations, and safety information.

## Local files created at runtime

- `trained_model.joblib` — active model
- `model_metadata.json` — model information and expected feature names
- `experiments.db` — local experiment evaluation history

Keep these files private. Deleting them removes the saved model and local experiment history.
