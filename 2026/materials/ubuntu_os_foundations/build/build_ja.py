"""Build all four Japanese volumes from Markdown using Pandoc and WeasyPrint."""
from pathlib import Path
import html
import re
import subprocess
import sys
from weasyprint import HTML
from lxml import html as dom

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "docs/ja"
OUT = ROOT / "output"
BUILD = ROOT / "build"
BOOKS = [
    ("textbook", "オペレーティングシステムとLinuxの基本操作", sorted((SRC/"textbook").glob("*.md")), "教科書", "コマンドを実行し、出力から仕組みを読み解く。"),
    ("guided_practice", "練習帳", [SRC/"practice.md"], "P0 – P6", "課題の条件を読み、操作例と自分の結果を比べる。"),
    ("missions", "自力課題", [SRC/"missions.md"], "M1 – M7", "必要な操作を自分で選び、完成した状態を確かめる。"),
    ("reference", "用語集・コマンド早見表", [SRC/"reference.md"], "参照資料", "症状から調べる場所を選び、出力の意味を確かめる。"),
]

def render(path):
    text = re.sub(r"^\[日本語\].*$", "",path.read_text(encoding="utf-8"),flags=re.M)
    text = re.sub(r"^<!-- page -->$",'\n<hr>\n',text,flags=re.M)
    for source,target in [('GUIDED_PRACTICE','guided_practice'),('practice','guided_practice'),
                          ('missions','missions'),('reference','reference')]:
        text = re.sub(r'\((?:\.\./)?'+source+r'\.md\)',f'(ubuntu_os_{target}_ja.html)',text)
    text = text.replace('../../../assets/','../../assets/')
    return subprocess.check_output(['pandoc','-f','gfm+raw_html','-t','html5','--wrap=none',
                                    '--no-highlight'],input=text,encoding='utf8')

def build(kind,title,paths,label,desc):
    key = f"ubuntu_os_{kind}_ja"
    out = OUT / "html"/(key+".html")
    heading = "オペレーティングシステム<br>とLinuxの基本操作" if kind=="textbook" else title
    style = (BUILD/'ja.css').read_text(encoding='utf8')
    body = dom.fromstring('<div>'+'\n'.join(render(p) for p in paths)+'</div>')
    for img in body.xpath('.//img'):
        fig = img.getparent()
        cap = fig.getnext()
        fig.tag = 'figure'
        cap.tag = 'figcaption'
        fig.append(cap)
    for table in body.xpath('.//table'):
        table.set('class','c'+str(len(table.xpath('.//th'))))
    for pre in body.xpath('.//pre[@class="bash"]/code'):
        s=html.escape(pre.text_content())
        pre.getparent().replace(pre,dom.fromstring('<code>'+re.sub(r'^# .+$',r'<span class="note">\g<0></span>',s,flags=re.M)+'</code>'))
    toc=[]
    groups=[]
    sizes={}
    quiz=False
    for idx,node in enumerate(body):
        tag=node.tag
        h=node.text_content().strip()
        if tag in ('h1','h2','h3','h4'):node.set('id',f's{idx}')
        is_task=tag=='h2' and re.match(r'^[PM]\d ',h)
        if tag in ('h1','hr') or is_task or (kind=='reference' and h in ['用語集','必須コマンド','コマンドの読み方']):
            groups.append([])
        if tag=='hr':continue
        if tag=='h2' or tag=='h1':
            quiz=h=='章末問題'
            if h=='参考資料':node.set('class','sources')
        if tag=='h3' and quiz:node.set('class','question'+(' last' if h.startswith('実践') else ''))
        if (tag=='h1' and kind!='reference') or is_task or (tag=='h2' and (kind=='reference' or h in ['学習順序','操作の範囲と困ったときの確認'])):
            m=re.match(r'^(?:第(\d+)章|([PM]\d)) (.*)$',h)
            num=(m[1] or m[2]).zfill(2) if m else '—'
            toc.append(f'<a href="#s{idx}"><b>{num}</b>{html.escape(m[3] if m else h)}<i></i></a>')
        groups[-1].append(dom.tostring(node,encoding='unicode'))
    blocks='\n'.join(f'<section class="pg{n}"><main>{"".join(group)}</main></section>' for n,group in enumerate(groups,1))
    contents=f"""<!doctype html><html lang="ja"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{html.escape(title)}</title><style>{style}</style>
<body class="{kind}"><section class="cover" id="contents">
<div class="brand">JDU　 /　 CYBER SECURITY <span>2026　　{label}</span></div>
<div class="banner"><div>UBUNTU SERVER　 24.04 LTS</div><h1>{heading}</h1>{desc}</div>
<div class="index">目次<span>開始ページ</span></div><nav>{''.join(toc)}</nav></section>
{blocks}</body></html>"""
    out.write_text(contents,encoding="utf8")
    doc=HTML(filename=str(out)).render()
    if kind=='textbook':
        for _ in range(5):
            spill=[]; seen=set()
            for p in doc.pages[1:]:
                for box in p._page_box.descendants():
                    if box.element_tag=='section':
                        cls=box.element.get('class')
                        if cls in spill:continue
                        if cls in seen:spill.append(cls)
                        seen.add(cls)
            if not spill:break
            for cls in spill:
                n=int(cls[2:])
                value=round(sizes.get(n,15)-.7,1)
                sizes[n]=value
                contents=contents.replace('</style>',f'@media print{{.{cls} main{{font-size:{value}px}}}}</style>')
            out.write_text(contents,encoding='utf8')
            doc=HTML(filename=str(out)).render()
        print('Adjusted',sizes,flush=True)
        assert len(doc.pages)==len(groups)+1,(len(doc.pages),len(groups))
    targets={a:i for i,p in enumerate(doc.pages,1) for a in p.anchors}
    contents=re.sub(r'(<a href="#(s\d+)"><b>.*?<i>)</i>',
                    lambda m:m[1]+str(targets[m[2]])+'</i>',contents)
    out.write_text(contents,encoding='utf8')
    doc=HTML(filename=str(out)).render()
    assert all(targets[a]==i for i,p in enumerate(doc.pages,1) for a in p.anchors)
    print(kind,len(doc.pages),flush=True)
    doc.write_pdf(str(OUT/'pdf'/(key+'.pdf')))

if __name__=="__main__":
    subprocess.run([sys.executable,ROOT/'assets/figure-sources-v1.2/draw_ja.py'],check=True)
    for directory in ['html','pdf']:
        (OUT/directory).mkdir(exist_ok=True,parents=True)
    for book in BOOKS:
        if not sys.argv[1:] or book[0] in sys.argv[1:]:
            build(*book)
