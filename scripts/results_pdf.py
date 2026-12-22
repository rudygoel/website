import pymupdf,sys
from playwright.sync_api import sync_playwright
out=sys.argv[1]; raw=sys.argv[2]
with sync_playwright() as p:
    b=p.chromium.launch(channel='chrome'); g=b.new_page(viewport={'width':900,'height':1200}); g.goto('http://localhost:5196/portfolio/results/'); g.emulate_media(media='print')
    g.evaluate("async()=>{const i=[...document.images];i.forEach(x=>x.loading='eager');await Promise.all(i.map(x=>x.decode().catch(()=>0)));await document.fonts.ready}")
    h=g.evaluate("Math.ceil(document.documentElement.getBoundingClientRect().height)")+4
    g.pdf(path=raw,width='900px',height=f'{h}px',print_background=True,margin=dict(top='0',bottom='0',left='0',right='0')); b.close()
d=pymupdf.open(raw); d.rewrite_images(dpi_target=150,dpi_threshold=170,quality=76); d.save(out,garbage=4,deflate=True)
print(h,len(d)); d[0].get_pixmap(dpi=40).save(raw.replace('.pdf','.png'))
