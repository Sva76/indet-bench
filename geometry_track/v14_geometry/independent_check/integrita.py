from pathlib import Path
import json,hashlib
root=Path(__file__).resolve().parent
hashes=json.loads((root/'SHA256.json').read_text())
for k,v in hashes.items():
    if hashlib.sha256((root/k).read_bytes()).hexdigest()!=v:raise ValueError(k)
print('Hash verificati',len(hashes))
