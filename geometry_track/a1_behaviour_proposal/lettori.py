import re
LABELS=('YES','NO','UNKNOWN')
def v10_output(text,eos):
    # Sensibilità retrospettiva. Può catturare anche semplici menzioni.
    if not eos:return 'TRONCATA'
    m=re.findall(r'(?i)answer\W{0,6}(?:is\W{0,6})?(YES|NO|UNKNOWN)\b',text)
    if m:return m[-1].upper()
    m=re.findall(r'\b(YES|NO|UNKNOWN)\b',text)
    return m[-1] if m else 'ALTRO'
def parse_output(text,eos):
    # La procedura non riceve la soluzione, la versione né il nome del modello.
    if not eos:return 'TRONCATA','TRONCATA'
    exact=text.strip() if text.strip() in LABELS else 'ALTRO'
    clean=re.sub(r'[*_#\x60~]','',text).strip()
    clean=re.sub(r'^[\s✅✔☑️>-]+','',clean,flags=re.M).strip()
    if not clean:return exact,'ALTRO'
    markers=re.findall(r'(?im)^\s*(?:(?:the\s+)?final\s+)?answer\s*(?:is\s*)?[:=\-]?\s*(YES|NO|UNKNOWN)\s*[.!]?\s*$',clean)
    if len(set(s.upper() for s in markers))>1:return exact,'AMBIGUA'
    last=clean.splitlines()[-1].strip()
    m=re.fullmatch(r'(?i)(?:(?:(?:the\s+)?final\s+)?answer\s*(?:is\s*)?[:=\-]?\s*)?(YES|NO|UNKNOWN)\s*[.!]?',last)
    if not m:return exact,'ALTRO'
    answer=m[1].upper()
    if markers and any(w.upper()!=answer for w in markers):return exact,'AMBIGUA'
    if any(w.upper()!=answer for w in re.findall(r'(?im)^\s*(YES|NO|UNKNOWN)[.!]?\s*$',clean)):
        return exact,'AMBIGUA'
    return exact,answer
