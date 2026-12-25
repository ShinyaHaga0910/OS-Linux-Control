"""Check the Japanese HTML/PDF against chapter headings, code and table cells."""
from pathlib import Path
import re
import subprocess
import fitz
from lxml import html

ROOT = Path(__file__).resolve().parents[1]
JA = ROOT / 'docs/ja'

def norm(text):
    return re.sub(r'\s+', '', text)

def audit(stem, sources):
    path = ROOT / f'output/html/ubuntu_os_{stem}_ja.html'
    tree = html.parse(str(path),parser=html.HTMLParser(encoding="utf-8"))
    with fitz.open(ROOT / f'output/pdf/ubuntu_os_{stem}_ja.pdf') as doc:
        pages = [norm(p.get_text()) for p in doc]
        all_text = ''.join(pages)
        for p, page in zip(doc,pages):
            assert abs(p.rect.width-595.28)<1 and abs(p.rect.height-841.89)<1
            assert len(page)>90 and '\ufffd' not in page, (stem,p.number+1)
            assert all(w[0]>20 and w[2]<575 for w in p.get_text('words')), (stem,p.number+1)
        for node in tree.xpath('//main//*[self::h1 or self::h2 or self::h3 or self::h4 or self::pre or self::td or self::th or self::figcaption]'):
            assert norm(node.text_content()) in all_text,(stem,node.text_content()[:50])
        for a in tree.xpath('//nav/a'):
            heading,=tree.xpath('//*[@id=$key]',key=a.get('href')[1:])
            page=int(a.findtext('i'))-1
            assert norm(heading.text_content()) in pages[page],(stem,heading.text_content(),page)
            assert page in [x.get('page') for x in doc[0].get_links()]
        for dest in tree.xpath('//img/@src | //a/@href'):
            if not dest.startswith(('#','https:','http:')):
                assert (path.parent/dest).is_file(),dest
        src='\n'.join(f.read_text(encoding="utf-8") for f in sources)
        assert len(re.findall('^#{1,4} ',re.sub(r"(?ms)^```.*?^```","",src),re.M))==len(tree.xpath('//main//*[self::h1 or self::h2 or self::h3 or self::h4]'))
        blocks=re.findall(r'^```(\w*)\n(.*?)^```',src,re.S|re.M)
        assert [c.rstrip() for _,c in blocks]==[e.text_content().rstrip() for e in tree.xpath('//pre/code')]
        for syntax,code in blocks:
            if syntax=='bash':
                subprocess.run(['bash','-n'],input=code,text=True,check=True)
        if stem=='textbook':
            assert len(tree.xpath('//figure'))==21
            questions=[i for i,p in enumerate(pages) if '章末問題' in p]
            assert len(questions)==12 and all('章末解答' in pages[i+1] for i in questions)
            assert len(tree.xpath('//h3[starts-with(.,"実践問題")]'))==24
        print(f'{stem}: {len(doc)} pages, {len(blocks)} code samples, {len(tree.xpath("//table"))} tables')

if __name__=='__main__':
    audit('textbook',sorted((JA/'textbook').glob('*.md')))
    for stem,file in [('guided_practice','practice'),('missions','missions'),('reference','reference')]:
        audit(stem,[JA/(file+'.md')])
