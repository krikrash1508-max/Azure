import sys, zipfile, re, os, html
def para_text(xml, tag_p, tag_t):
    out=[]
    for p in re.findall(r'<%s[ >].*?</%s>'%(tag_p,tag_p), xml, re.S):
        t=''.join(re.findall(r'<%s(?: [^>]*)?>(.*?)</%s>'%(tag_t,tag_t), p, re.S))
        t=html.unescape(t).strip()
        if t: out.append(t)
    return out
src, dst = sys.argv[1], sys.argv[2]
z=zipfile.ZipFile(src)
lines=[]
if src.endswith('.pptx'):
    slides=sorted([n for n in z.namelist() if re.match(r'ppt/slides/slide\d+\.xml$',n)], key=lambda n:int(re.findall(r'\d+',n)[0]))
    for s in slides:
        num=re.findall(r'\d+',s)[0]
        lines.append(f'\n=== Slide {num} ===')
        lines+=para_text(z.read(s).decode('utf8'),'a:p','a:t')
        nn=f'ppt/notesSlides/notesSlide{num}.xml'
        if nn in z.namelist():
            notes=[l for l in para_text(z.read(nn).decode('utf8'),'a:p','a:t') if not l.isdigit()]
            if notes: lines.append('[notes] '+' | '.join(notes))
        imgs=[]
        rel=f'ppt/slides/_rels/slide{num}.xml.rels'
        if rel in z.namelist():
            imgs=re.findall(r'Target="\.\./media/([^"]+)"', z.read(rel).decode('utf8'))
        if imgs: lines.append('[images] '+', '.join(imgs))
else:
    lines+=para_text(z.read('word/document.xml').decode('utf8'),'w:p','w:t')
open(dst,'w').write('\n'.join(lines))
print(dst, len(lines))
