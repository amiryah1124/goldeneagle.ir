from pathlib import Path
from html.parser import HTMLParser
import json,html,re,posixpath,hashlib
ROOT=Path(__file__).resolve().parents[1]
pages=json.loads((ROOT/'archive/pages.json').read_text());posts=json.loads((ROOT/'archive/posts.json').read_text());media=json.loads((ROOT/'archive/media.json').read_text());urlmap=json.loads((ROOT/'archive/url-map.json').read_text())
byid={x['id']:x for x in media}
routes={p['link']:('index.html' if p['slug']=='home' else (p['slug']+'/index.html')) for p in pages}
routes.update({p['link']:'2021/03/21/'+p['slug']+'/index.html' for p in posts})
class Rewrite(HTMLParser):
 def __init__(self,prefix):super().__init__(convert_charrefs=False);self.out=[];self.prefix=prefix
 def handle_starttag(self,tag,attrs):
  d=dict(attrs)
  if tag=='img':
   d={k:v for k,v in d.items() if k not in ['srcset','sizes','width','height','style']};d['loading']='lazy';d['decoding']='async'
  if tag=='iframe':d['title']='DO HV Laboratory panorama';d['loading']='lazy'
  for k,v in list(d.items()):
   if v and k in ['src','href']:
    clean=v.replace('http://goldeneagle.ir/','https://goldeneagle.ir/').replace('https://www.goldeneagle.ir/','https://goldeneagle.ir/')
    if clean in urlmap:d[k]=self.prefix+urlmap[clean]
    elif clean in routes:d[k]=self.prefix+routes[clean]
  self.out.append('<'+tag+''.join(' '+k+('="'+html.escape(v,quote=True)+'"' if v is not None else '') for k,v in d.items())+'>')
 def handle_startendtag(self,tag,attrs):self.handle_starttag(tag,attrs)
 def handle_endtag(self,tag):self.out.append('</'+tag+'>')
 def handle_data(self,data):self.out.append(data)
 def handle_entityref(self,name):self.out.append('&'+name+';')
 def handle_charref(self,name):self.out.append('&#'+name+';')
 def handle_comment(self,data):self.out.append('<!--'+data+'-->')
def rewrite(s,prefix):p=Rewrite(prefix);p.feed(s);return ''.join(p.out)
def image(mid,prefix='',caption=''):
 m=byid[mid];return '<figure><a href="'+prefix+urlmap[m['source_url']]+'"><img src="'+prefix+urlmap[m['source_url']]+'" alt="'+html.escape(m.get('alt_text') or html.unescape(m['title']['rendered']),quote=True)+'" loading="lazy"></a>'+('<figcaption>'+caption+'</figcaption>' if caption else '')+'</figure>'
def introduction():
 sections=json.loads((ROOT/'content/introduction.json').read_text())
 def paragraph(s):
  escaped=html.escape(s)
  return '<p>'+re.sub(r'\*\*(.+?)\*\*',r'<strong>\1</strong>',escaped)+'</p>'
 return ''.join('<section class="story" lang="'+s['language']+'" dir="'+s['direction']+'" aria-labelledby="story-'+s['language']+'"><h2 id="story-'+s['language']+'">'+html.escape(s['heading'])+'</h2>'+''.join(paragraph(p) for p in s['paragraphs'])+'</section>' for s in sections)
def shell(path,title,content,extra=''):
 depth=len(Path(path).parts)-1;prefix='../'*depth
 nav=[('index.html','Home'),('about-me/index.html','About us'),('gallery/index.html','Photo archive'),('call-me/index.html','Call us')]
 navhtml=''.join('<a '+('aria-current="page" ' if x==path else '')+'href="'+prefix+x+'">'+label+'</a>' for x,label in nav)
 s='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>'''+html.escape(title)+''' | Golden Eagle 4×4</title><meta name="description" content="Golden Eagle 4×4 Center — AmirAbbas Yahyaeian's classic four-wheel-drive restoration and engineering archive, since 2016."><link rel="stylesheet" href="'''+prefix+'''assets/site.css"></head><body><header><a class="brand" href="'''+prefix+'''index.html">GOLDEN EAGLE <span>4×4 CENTER · SINCE 2016</span></a><nav aria-label="Main navigation">'''+navhtml+'''</nav></header><main><div class="eyebrow">AMIRABBAS YAHYAEIAN · GOLDEN EAGLE</div><h1>'''+html.escape(title)+'''</h1>'''+extra+'''<article class="content">'''+content+'''</article></main><footer><strong>Golden Eagle — Since 2016</strong><p>Digital archive of the original goldeneagle.ir website. Original text, photographs and captions preserved.</p><p>Historical contact details and service descriptions are retained as part of the archive. The original site reports temporary closure from May 2022.</p><div><a href="'''+prefix+'''archive/index.html">Archive records</a> · <a href="https://github.com/amiryah1124/goldeneagle.ir">GitHub</a></div></footer></body></html>'''
 dest=ROOT/path;dest.parent.mkdir(parents=True,exist_ok=True);dest.write_text(s)
for p in pages+posts:
 path=routes[p['link']];prefix='../'*(len(Path(path).parts)-1);extra='';content=rewrite(p['content']['rendered'],prefix)
 if p['featured_media']:extra=image(p['featured_media'],prefix)
 if p['slug']=='home':extra='<p class="subtitle">Classic 4×4 restoration, engineering, and a family story.</p>'+introduction()+'<h2>From the original website</h2>'+extra
 if p['slug']=='do-hv-laboratory':extra='<p class="archive-note">The panoramas below are embedded from TeliportMe and require that external service to remain available.</p>'
 shell(path,html.unescape(p['title']['rendered']),content,extra)
gallery='<div class="gallery">'
for m in sorted(media,key=lambda x:x['id']):
 caption=m.get('caption',{}).get('rendered') or html.escape(html.unescape(m['title']['rendered']))
 gallery+=image(m['id'],'../',caption)
gallery+='</div>'
shell('gallery/index.html','Photo archive',gallery,'<p class="subtitle">All 48 photographs and image assets from the original media collection. Select a photograph to open the original file.</p>')
records='<h2>Original pages and posts</h2><ul>'
for p in pages+posts:records+='<li><a href="../'+routes[p['link']]+'">'+p['title']['rendered']+'</a> · <a href="'+('page-' if p in pages else 'post-')+str(p['id'])+'.html">Original HTML</a></li>'
records+='</ul><h2>Preservation records</h2><ul>'+''.join('<li><a href="'+x+'">'+x+'</a></li>' for x in ['pages.json','posts.json','media.json','asset-manifest.json','url-map.json'])+'</ul><p>The Sample Page is the original WordPress example page. It is preserved for completeness. Raw HTML captures are source records; their WordPress styles and scripts may reference the former host.</p>'
shell('archive/index.html','Archive records',records)
(ROOT/'.nojekyll').write_text('')
print('Built 8 HTML pages with local image references.')
