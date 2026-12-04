import json, threading, functools, pathlib, http.server, base64, io, subprocess, hashlib
from PIL import Image, ImageOps, ImageDraw
from playwright.sync_api import sync_playwright
ROOT=pathlib.Path.cwd()
OUT=ROOT/'.bdh-review'; OUT.mkdir(exist_ok=True)
class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self,*args): pass
server=http.server.ThreadingHTTPServer(('127.0.0.1',0),functools.partial(Quiet,directory=str(ROOT)))
threading.Thread(target=server.serve_forever,daemon=True).start()
base=f'http://127.0.0.1:{server.server_port}/'
data=json.loads((ROOT/'docs/data/repository_status.json').read_text())
routes=sorted(p.relative_to(ROOT).as_posix() for p in (ROOT/'docs').rglob('*.html'))
charts=sorted(p.relative_to(ROOT).as_posix() for p in (ROOT/'analytics/charts').glob('*.svg'))
results=[]; shots=[]
def check(name,condition,detail=''):
    results.append(dict(test=name,pass_=bool(condition),detail=str(detail)))
# If an attestation exists, verify every inspected visual/data dependency against its exact Git blob.
review=ROOT/'.ff-brand/output-review.json'
if review.exists():
    record=json.loads(review.read_text())
    for path,sha in record.get('reviewedBlobHashes',{}).items():
        f=ROOT/path
        actual=subprocess.check_output(['git','hash-object',str(f)],text=True).strip() if f.is_file() else 'MISSING'
        check('attested bytes '+path,actual==sha,actual)
with sync_playwright() as pw:
    browser=pw.chromium.launch()
    for width,height in [(1440,1000),(390,844)]:
        context=browser.new_context(viewport={'width':width,'height':height},reduced_motion='reduce')
        context.route('**/*',lambda route: route.continue_() if route.request.url.startswith(base) else route.abort())
        page=context.new_page()
        errors=[];page.on('pageerror',lambda e: errors.append(str(e)))
        for route in routes:
            errors.clear()
            name=route.replace('/','_').replace('.html','')+f'_{width}'
            try:
                page.goto(base+route,wait_until='domcontentloaded')
                page.locator('#view h1').wait_for(timeout=15000)
                page.evaluate('document.fonts.ready')
                text=page.locator('#view').inner_text()
                check(name+' rendered', 'Läsfel i analyssystemet' not in text and len(text)>80, text[:180])
                check(name+' errors', not errors, errors)
                overflow=page.evaluate('document.documentElement.scrollWidth - innerWidth')
                check(name+' reflow',overflow<=2,overflow)
                check(name+' heading',page.locator('h1').count()==1)
                check(name+' navigation',page.locator('nav[aria-label=Huvudmeny] a').count()==11)
                check(name+' table keyboard access',page.locator('.table-wrap:not([tabindex="0"])').count()==0)
                check(name+' reduced motion',page.evaluate("getComputedStyle(document.documentElement).scrollBehavior")== 'auto')
                missing=page.locator('a[href]').evaluate_all("(els)=>els.filter(e=>e.href.startsWith(location.origin)&&!e.getAttribute('href').startsWith('#')).map(e=>e.href)")
                from urllib.parse import urlparse,unquote
                bad=[x for x in missing if not (ROOT/unquote(urlparse(x).path).lstrip('/')).exists()]
                check(name+' local links',not bad,bad[:10])
                page.screenshot(path=str(OUT/(name+'.png')),animations='disabled')
                shots.append((name,OUT/(name+'.png')))
                if route=='docs/works.html':
                    check(name+' complete archive',page.locator('.work-item').count()==data['canonical_sources'])
                    check(name+' no misleading page total', 'Samtliga wiki-textsidor' not in text and 'Verkshem i registret' in text)
                    page.locator('#q').fill('zzzz_no_matching_text_zzzz')
                    check(name+' zero search',page.locator('.work-item').count()==0)
                    page.locator('#q').fill('Gemener')
                    check(name+' text search',page.locator('.work-item').count()>0)
                    page.locator('.work-item').first.focus()
                    page.keyboard.press('Enter')
                    check(name+' keyboard selection',page.locator('#work-detail h3').count()==1)
                elif route=='docs/artists.html':
                    check(name+' artist index',page.locator('.alias-card').count()==8)
                elif route.startswith('docs/artists/'):
                    artist=route.rsplit('/',1)[1][:-5]
                    atlas=json.loads((ROOT/'docs/data/atlas.json').read_text())
                    credited=[d for d in atlas['documents'] if d.get('publication_credit_id')==artist]
                    metrics=page.locator('.metric strong').all_inner_texts()
                    norm=lambda s:int(''.join(c for c in s if c.isdigit()))
                    check(name+' credit counts',len(metrics)>=2 and norm(metrics[0])==len(credited) and norm(metrics[1])==sum(d['tokens'] for d in credited))
                elif route=='docs/homes.html':
                    check(name+' complete homes',page.locator('#hlist tbody tr').count()==data['work_homes'])
                    page.locator('#hs').select_option('awaiting_original')
                    check(name+' missing filter',page.locator('#hlist tbody tr').count()==data['home_status']['awaiting_original'])
                elif route=='docs/wp02.html':
                    check(name+' reports',page.locator('#view a').filter(has_text='R01 Corpus Analysis').count()==1)
                    check(name+' WP02 count',str(data['canonical_sources']) in text and str(data['work_homes']) in text)
                elif route=='docs/words.html':
                    page.locator('#ww').fill('zzzznonwordzzzz')
                    check(name+' word search zero', 'Inga belagda textrader' in page.locator('#word-detail').inner_text())
                elif route=='docs/publications.html':
                    page.locator('#pq').fill('zzzznonpublicationzzzz')
                    check(name+' publication filter', '0 kandidater' in page.locator('#pub-results').inner_text())
            except Exception as e: check(name+' exception',False,e)
        context.close()
    context=browser.new_context(viewport={'width':1100,'height':700})
    page=context.new_page()
    for route in charts:
        name=route.replace('/','_').replace('.svg','')
        page.goto(base+route)
        check(name+' SVG rendered',page.locator('svg[role=img]').count()==1 and bool(page.locator('svg').get_attribute('aria-label')))
        page.screenshot(path=str(OUT/(name+'.png')))
        shots.append((name,OUT/(name+'.png')))
    browser.close()
server.shutdown()
receipt={'revision':subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),'routes':routes,'charts':charts,'tests':results,'failures':sum(not x['pass_'] for x in results),'external_network':'blocked; system font fallback allowed; no public SEO or external rights certification','screenshots':[n+'.png' for n,_ in shots]}
(OUT/'receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2))
print('BDH_RECEIPT '+json.dumps(receipt,ensure_ascii=False,separators=(',',':')))
# Contact sheets with labels; full-size images retained as workflow artifact.
for start in range(0,len(shots),6):
    batch=shots[start:start+6]
    canvas=Image.new('RGB',(960,3*340),'white'); draw=ImageDraw.Draw(canvas)
    for i,(name,path) in enumerate(batch):
        x=(i%2)*480;y=(i//2)*340
        im=Image.open(path).convert('RGB');im.thumbnail((475,310))
        canvas.paste(im,(x+(480-im.width)//2,y+22))
        draw.text((x+4,y+3),name,fill='black')
    buf=io.BytesIO();canvas.save(buf,format='JPEG',quality=65)
    (OUT/f'contact-{start//6}.jpg').write_bytes(buf.getvalue())
    enc=base64.b64encode(buf.getvalue()).decode()
    for part in range(0,len(enc),3000): print(f'BDH_IMAGE {start//6} {part//3000} '+enc[part:part+3000])
print('BDH rendered-review failures',receipt['failures'])
# Keep screenshots and receipt even for failed controls; gate on actual tests.
raise SystemExit(1 if receipt['failures'] else 0)
