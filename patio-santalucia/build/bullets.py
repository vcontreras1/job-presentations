import sys
from pptx import Presentation
from pptx.oxml.ns import qn
from lxml import etree
path=sys.argv[1]; prs=Presentation(path); n=0; stray=0
for sl in prs.slides:
    for p in sl.shapes._spTree.iter(qn('a:p')):
        for i,e in enumerate(p.findall(qn('a:pPr'))):
            if p.index(e)!=0: p.remove(e); stray+=1
print('stray pPr removed:',stray)
for sl in prs.slides:
    for sh in sl.shapes:
        if not sh.name.startswith('BUL-'): continue
        after=int(sh.name.split('-')[1])
        for para in sh.text_frame.paragraphs:
            pPr=para._p.get_or_add_pPr()
            pPr.set('marL','177800'); pPr.set('indent','-177800')
            for tag in ('a:lnSpc','a:spcBef','a:spcAft','a:buClr','a:buSzPct','a:buFont','a:buChar','a:buNone','a:buAutoNum'):
                for e in pPr.findall(qn(tag)): pPr.remove(e)
            spc=etree.SubElement(pPr,qn('a:spcAft')); etree.SubElement(spc,qn('a:spcPts')).set('val',str(after*100))
            etree.SubElement(pPr,qn('a:buFont')).set('typeface','Arial')
            etree.SubElement(pPr,qn('a:buChar')).set('char','•')
            # pPr children must precede defRPr/extLst; move to front-ordered: spcAft before bu*
            n+=1
prs.save(path); print('bulleted paragraphs:',n)
