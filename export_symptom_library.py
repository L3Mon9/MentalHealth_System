"""Export the curated vocabulary for inspection; never creates clinical patient records."""
from pathlib import Path
import csv
import json
from chatbot import PHRASES, REVIEWED_ON, CHAT_SOURCES
from mental_health_library import CHAT_SYMPTOMS, TOPICS
from wording_packs import wording_rows


def export_library():
    folder = Path(__file__).parent / 'data'
    folder.mkdir(exist_ok=True)
    rows = list(wording_rows())
    columns = ['symptom_key', 'bilingual_label', 'language', 'phrase', 'origin', 'clinical_validation']
    for language, filename in [(None, 'symptom_wordings_all.csv'), ('English', 'symptom_wordings_english.csv'),
                                ('Filipino', 'symptom_wordings_filipino.csv'), ('Taglish', 'symptom_wordings_taglish.csv')]:
        with (folder / filename).open('w', encoding='utf-8-sig', newline='') as handle:
            writer = csv.DictWriter(handle, fieldnames=columns)
            writer.writeheader()
            for row in rows:
                if language is None or row['language'] == language:
                    writer.writerow(row | {'bilingual_label': CHAT_SYMPTOMS[row['symptom_key']]})
    with (folder / 'symptom_phrase_library.csv').open('w', encoding='utf-8-sig', newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=['symptom_key', 'bilingual_label', 'phrase_regex', 'related_information_topics', 'source_links', 'data_kind'])
        writer.writeheader()
        for key, patterns in PHRASES.items():
            related = {name: topic for name, topic in TOPICS.items()
                       if key in set(topic.get('any', []) + topic.get('anchor', []) + topic.get('companions', []))}
            for pattern in patterns:
                writer.writerow({'symptom_key': key, 'bilingual_label': CHAT_SYMPTOMS[key], 'phrase_regex': pattern,
                                 'related_information_topics': '; '.join(related),
                                 'source_links': '; '.join(dict.fromkeys(topic['source'] for topic in related.values())),
                                 'data_kind': 'Project-authored educational vocabulary; NOT patient training data or diagnostic criteria'})
    manifest = {'purpose': 'Curated medical-information topic library, not a clinically labeled training dataset',
                'sources_checked': REVIEWED_ON, 'symptom_tags': len(CHAT_SYMPTOMS),
                'phrase_patterns': sum(map(len, PHRASES.values())), 'information_topics': len(TOPICS),
                'literal_wording_examples': len(rows),
                'wording_language_counts': {lang: sum(row['language'] == lang for row in rows) for lang in ['English', 'Filipino', 'Taglish']},
                'clinical_validation': False, 'translation_review': 'Project-authored; independent language/clinical review pending',
                'sources': CHAT_SOURCES, 'topics': TOPICS}
    (folder / 'mental_health_topic_library.json').write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding='utf-8')
    print(f"Exported {manifest['symptom_tags']} tags, {manifest['phrase_patterns']} phrase patterns, {len(rows)} wording examples, and {manifest['information_topics']} information topics.")


if __name__ == '__main__':
    export_library()
