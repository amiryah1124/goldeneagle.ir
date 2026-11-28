from pathlib import Path
from html.parser import HTMLParser
import json,hashlib,re,urllib.parse
ROOT=Path(__file__).resolve().parents[1]
class Inspect(HTMLParser):
 def __init__(self):super().__init__();self.text=[];self.refs=[];self.img=[];self.article=False;self.articletext=[]
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag=='article':self.article=True
  if tag=='img':self.img.append(d.get('src'))
  for k in ['src','href']:
   if k in d:self.refs.append(d[k])
 def handle_endtag(self,tag):
  if tag=='article':self.article=False
 def handle_data(self,d):
  self.text.append(d)
  if self.article:self.articletext.append(d)
def norm(s):return re.sub(r'\s+',' ',s).strip()
manifest=json.loads((ROOT/'archive/asset-manifest.json').read_text())
assert not manifest['failures']
for a in manifest['assets']:
 b=(ROOT/a['local_path']).read_bytes();assert len(b)==a['bytes'];assert hashlib.sha256(b).hexdigest()==a['sha256']
checked=0
for kind in ['pages','posts']:
 for p in json.loads((ROOT/f'archive/{kind}.json').read_text()):
  path='index.html' if p['slug']=='home' else (p['slug']+'/index.html' if kind=='pages' else '2021/03/21/'+p['slug']+'/index.html')
  original=Inspect();original.feed(p['content']['rendered'])
  migrated=Inspect();migrated.feed((ROOT/path).read_text())
  assert norm(''.join(original.text))==norm(''.join(migrated.articletext)),path+' text mismatch'
  assert len(original.img)<=len(migrated.img),path+' missing image'
  checked+=1
missing=[];dependencies=[]
for f in ROOT.rglob('*.html'):
 if 'templates' in f.relative_to(ROOT).parts:continue
 if 'archive' in f.relative_to(ROOT).parts and f.name!='index.html':continue
 p=Inspect();p.feed(f.read_text())
 for ref in p.refs:
  u=urllib.parse.urlparse(ref)
  if u.scheme or ref.startswith('//'):
   if '/wp-content/uploads/' in ref:dependencies.append((str(f),ref))
   continue
  if not ref or ref.startswith('#'):continue
  dest=(f.parent/urllib.parse.unquote(u.path))
  if not dest.exists():missing.append((str(f),ref))
assert not missing,missing
assert not dependencies,dependencies
report={'verified_original_assets':len(manifest['assets']),'verified_content_entries':checked,'missing_local_links':len(missing),'images_depending_on_old_host':len(dependencies),'external_dependency':'Two TeliportMe panorama embeds on DO HV Laboratory page; external links remain external.'}
(ROOT/'archive/verification.json').write_text(json.dumps(report,indent=2))
print(json.dumps(report))
