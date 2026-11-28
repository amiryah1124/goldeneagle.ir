"""Restore only the recorded public originals, validating their archived SHA-256."""
from pathlib import Path
import json,hashlib,urllib.request,time
from concurrent.futures import ThreadPoolExecutor
ROOT=Path(__file__).resolve().parents[1]
def restore(a):
 path=ROOT/a['local_path']
 if path.exists() and hashlib.sha256(path.read_bytes()).hexdigest()==a['sha256']:return
 for attempt in range(3):
  try:
   with urllib.request.urlopen(a['source_url'],timeout=60) as r:b=r.read()
   assert hashlib.sha256(b).hexdigest()==a['sha256'], 'Source changed: '+a['source_url']
   path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(b);return
  except Exception:
   if attempt==2:raise
   time.sleep(2)
with ThreadPoolExecutor(max_workers=4) as pool:list(pool.map(restore,json.loads((ROOT/'archive/asset-manifest.json').read_text())['assets']))
print('All 48 archived originals restored and hash-verified.')
