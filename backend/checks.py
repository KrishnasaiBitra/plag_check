import re
from collections import Counter

PATTERNS = {
    'numbers': r'(?<!\w)[+-]?\d+(?:[.,:/-]\d+)*(?:\s?%)?',
    'URLs': r'https?://[^\s<>"\]]+',
    'quotations': r'"[^"\n]+"|“[^”\n]+”',
    'citations': r'\[[^\]\n]+\]',
}

def protected_changes(original, revised):
    warnings = []
    for label, pattern in PATTERNS.items():
        before = Counter(re.findall(pattern, original))
        after = Counter(re.findall(pattern, revised))
        if before != after:
            warnings.append(f'Check {label}: protected details changed.')
    return warnings
