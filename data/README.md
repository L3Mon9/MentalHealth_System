# Educational symptom vocabulary

`symptom_phrase_library.csv` and `mental_health_topic_library.json` are inspection/export views of the local source library. The runtime definitions live in `mental_health_library.py` and `chatbot.py`; editing an exported CSV does not automatically alter the matcher.

These are **not patient records, diagnostic criteria, validated bilingual screening instruments, or clinical model-training datasets**. The aliases, Tagalog translations, and display rules are project-authored. Medical links support the general educational concepts; the institutions did not validate the phrase mappings or the software. No model is trained on these rows.

Additional literal wording packs are exported as `symptom_wordings_english.csv`, `symptom_wordings_filipino.csv`, `symptom_wordings_taglish.csv`, and `symptom_wordings_all.csv`. These contain 658 authored examples (282 English, 282 Filipino, 94 Taglish), covering all 47 editable symptom tags. They use natural descriptions, spelling/spacing variants, and conversational language rather than fabricated patient outcomes. They do not constitute 658 clinically confirmed cases.

The authoritative wording definitions are in `wording_packs.py`. The runtime adds escaped literal aliases to the existing pattern library and compiles one matcher per tag. Spaces and hyphens can vary, and context corrections and the existing negation checks still apply. Adding more aliases does not establish diagnostic sensitivity, specificity, or language understanding beyond these rules. The exported CSV files are inspection views; changing them alone does not update the runtime.

Regenerate the views from the project folder:

```powershell
.\.venv\Scripts\python.exe export_symptom_library.py
```

The library covers the condition groups requested for this project; it does not cover every mental disorder or every possible symptom. There is no diagnostic confidence score, likelihood ranking, or guaranteed detection rate.
