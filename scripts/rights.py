"""Explicit source eligibility shared by collection and saved-data cleanup."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def load_policy():
    return json.loads((ROOT / 'source-rights.json').read_text(encoding='utf-8'))

def enabled_names(policy):
    return {name for name, row in policy['sources'].items()
            if row.get('status') == 'enabled'
            and (not row.get('noncommercialOnly') or policy.get('operatingMode') == 'noncommercial')}

def item_allowed(title, notices=''):
    # Conservative screen, not proof of ownership. Do not rewrite publisher titles.
    return (0 < len(title.split()) <= 60 and not re.search(
        r'\b(?:associated press|reuters|agence france.presse|Getty Images|'
        r'not for (?:republication|redistribution)|third.party copyright)\b',
        title + ' ' + notices, re.I))

def permitted_archive(articles, policy):
    allowed = enabled_names(policy)
    return [a for a in articles if a.get('source') in allowed and item_allowed(a.get('title',''))]
