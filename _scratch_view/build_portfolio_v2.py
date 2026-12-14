import copy, re, sys, os
from PIL import Image
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT
from lxml import etree
sys.path.insert(0, os.path.dirname(__file__))
from content import PROJECTS

HOME=os.path.expanduser('~')
SRC=os.path.join(HOME,'mnt/Website/_backup/Baurice_Kovatchev_Engineering_Portfolio_ORIGINAL.pptx')
OUT=sys.argv[1]
CHECK = len(sys.argv)>2 and sys.argv[2]=='check'   # noAutofit everywhere new, to expose overflow
FIG=os.path.join(HOME,'work/figs')
BULLET_SZ=2000
prs=Presentation(SRC)
SW,SH=prs.slide_width,prs.slide_height
N_ORIG=len(prs.slides); assert N_ORIG==40
INTRO_T=prs.slides[3]; FOLLOW_T=prs.slides[5]
P_NS='http://schemas.openxmlformats.org/presentationml/2006/main'

def shape(slide,name,nth=0):
    c=[s for s in slide.shapes if s.name==name]; return c[nth]

def clone(tmpl):
    s=prs.slides.add_slide(tmpl.slide_layout)
    tree=s.shapes._spTree
    for sh in list(s.shapes): tree.remove(sh._element)
    for sh in tmpl.shapes:
        if sh.shape_type==13: continue
        tree.append(copy.deepcopy(sh._element))
    return s

def set_runs(p_el, text, rpr_tmpl):
    """replace runs of paragraph p_el by runs from text with _{sub} markup, using rpr_tmpl (a:rPr element or None)"""
    for r in p_el.findall(qn('a:r'))+p_el.findall(qn('a:fld'))+p_el.findall(qn('a:br')): p_el.remove(r)
    end=p_el.find(qn('a:endParaRPr'))
    parts=re.split(r'(_\{[^}]*\})',text)
    for part in parts:
        if not part: continue
        sub=part.startswith('_{')
        t=part[2:-1] if sub else part
        r=etree.SubElement(p_el,qn('a:r'))
        rpr=copy.deepcopy(rpr_tmpl) if rpr_tmpl is not None else etree.Element(qn('a:rPr'))
        rpr.tag=qn('a:rPr')
        for a in ('baseline',): rpr.attrib.pop(a,None)
        if sub: rpr.set('baseline','-25000')
        rpr.set('lang','en-US')
        # rPr must be first child of a:r
        r.append(rpr)
        te=etree.SubElement(r,qn('a:t')); te.text=t
        if end is not None: end.addprevious(r)

def set_paras(txBody_shape, texts, size=None):
    tf=txBody_shape.text_frame; txb=tf._txBody
    ps=txb.findall(qn('a:p'))
    tmpl=ps[0]
    for p in ps[1:]: txb.remove(p)
    first=True
    for t in texts:
        p=tmpl if first else copy.deepcopy(tmpl)
        if not first: txb.append(p)
        r0=p.find(qn('a:r'))
        rpr=copy.deepcopy(r0.find(qn('a:rPr'))) if r0 is not None and r0.find(qn('a:rPr')) is not None else etree.Element(qn('a:rPr'))
        if size: rpr.set('sz',str(size))
        set_runs(p,t,rpr)
        first=False

def set_autofit(sh):
    bp=sh.text_frame._txBody.find(qn('a:bodyPr'))
    for c in list(bp):
        if c.tag in (qn('a:normAutofit'),qn('a:noAutofit'),qn('a:spAutoFit')): bp.remove(c)
    etree.SubElement(bp, qn('a:noAutofit') if CHECK else qn('a:normAutofit'))

def fit_pic(slide,path,x,y,w,h,name,descr):
    iw,ih=Image.open(path).size
    if iw/ih > w/h: pw=w; ph=int(w*ih/iw)
    else: ph=h; pw=int(h*iw/ih)
    px=x+(w-pw)//2
    pic=slide.shapes.add_picture(path,px,y,pw,ph)
    pic.name=name; pic._element.nvPicPr.cNvPr.set('descr',descr)
    return pic,pw,ph

def footer(slide,name,txt):
    sh=shape(slide,name); r=sh.text_frame.paragraphs[0].runs[0]; r.text=txt

new_slides=[]   # (slide, project_idx, is_intro)
for pi,P in enumerate(PROJECTS):
    # ---- intro ----
    s=clone(INTRO_T)
    t=shape(s,'Title 1'); runs=t.text_frame.paragraphs[0].runs; runs[0].text='Project: '; runs[1].text=P['name']
    body=shape(s,'Content Placeholder 2'); set_paras(body,P['intro']); set_autofit(body)
    footer(s,'TextBox 7',f"Coursework | {P['name']} | Slide 1")
    new_slides.append((s,pi,True))
    # ---- follow-ups ----
    for k,D in enumerate(P['slides'],start=2):
        s=clone(FOLLOW_T)
        shape(s,'Title 1').text_frame.paragraphs[0].runs[0].text=D['title']
        footer(s,'TextBox 5',f"Coursework | {P['name']} | Slide {k}")
        caps=[x for x in s.shapes if x.name=='Content Placeholder 4']
        colw=D['colw']; right_margin=250000; colx=SW-right_margin-colw
        top=380000; bottom=6330000; cap_h=420000; gap=120000
        figs=D['figs']; n=len(figs)
        avail=(bottom-top-n*cap_h-(n-1)*gap)
        # allocate height proportional to each fig's natural height at colw
        nat=[]
        for f,_ in figs:
            iw,ih=Image.open(os.path.join(FIG,f)).size; nat.append(colw*ih/iw)
        scale=min(1.0, avail/sum(nat))
        hs=[int(h*scale) for h in nat]
        used=sum(hs)+n*cap_h+(n-1)*gap
        y=top+max(0,(bottom-top-used)//2)
        for j,(f,cap) in enumerate(figs):
            c=caps[j]
            c.left=colx-100000; c.width=colw+200000; c.top=y; c.height=cap_h
            c.text_frame.paragraphs[0].runs[0].text=cap
            set_autofit(c)
            pic,pw,ph=fit_pic(s,os.path.join(FIG,f),colx,y+cap_h,colw,hs[j],f"Picture {f}",cap)
            y+=cap_h+ph+gap
        for c in caps[n:]: c._element.getparent().remove(c._element)
        b=shape(s,'Content Placeholder 14')
        b.left=612889; b.top=1690688; b.width=colx-250000-612889; b.height=6250000-1690688
        set_paras(b,D['bullets'],size=BULLET_SZ); set_autofit(b)
        new_slides.append((s,pi,False))

# ---- move new slides after old slide 3 ----
lst=prs.slides._sldIdLst; ids=list(lst)
new_ids=ids[N_ORIG:]; anchor=ids[2]
for e in new_ids: lst.remove(e)
for e in reversed(new_ids): anchor.addnext(e)
NNEW=len(new_ids)
print('inserted',NNEW,'slides; total',len(prs.slides))

# ---- slide numbers (cached field text + leading "0" for 1-digit numbers) ----
for idx,s in enumerate(prs.slides,start=1):
    for sh in s.shapes:
        if sh.is_placeholder and sh.placeholder_format.type==13:
            p=sh.text_frame._txBody.find(qn('a:p'))
            fld=p.find(qn('a:fld'))
            if fld is None: print('slide',idx,'sldNum without field!'); continue
            fld.find(qn('a:t')).text=str(idx)
            runs=[r for r in p.findall(qn('a:r')) if r.getnext() is fld or r.find(qn('a:t')).text=='0']
            zero=[r for r in p.findall(qn('a:r')) if r.find(qn('a:t')).text=='0']
            if idx<10 and not zero:
                r=etree.Element(qn('a:r')); rp=copy.deepcopy(fld.find(qn('a:rPr'))); rp.attrib.pop('smtClean',None); r.append(rp)
                te=etree.SubElement(r,qn('a:t')); te.text='0'; fld.addprevious(r)
            if idx>=10:
                for r in zero: p.remove(r)

# ---- divider slide 3 ----
div=prs.slides[2]
body=shape(div,'Content Placeholder 2')
DIV=[
 "My coursework projects span semiconductor devices, photovoltaics, machine learning, control systems, and dynamics. Across them, I have modeled, built, and tested real electrical and mechanical systems and compared analytical models with measured performance. ",
 "In the semiconductor and photovoltaics labs, I fabricated silicon diodes in a cleanroom and characterized solar cells, gaining hands-on experience with device processing, I-V measurement, and explaining non-ideal results. In machine learning, my team trained a reinforcement learning agent to route a sailboat across the Atlantic using real wind data. ",
 "The drone controller project allowed me to tune and implement PID control loops, address nonlinear effects such as actuator saturation and integrator windup, and refine performance using frequency-domain methods. Projects in dynamic system optimization and vibration isolation further strengthened my understanding of how physical parameters and control strategies interact to govern system response.",
]
set_paras(body,DIV); set_autofit(body)

# ---- TOC ----
toc=prs.slides[1]
boxes=sorted([x for x in toc.shapes if x.name=='Content Placeholder 2'],key=lambda x:x.left)
names,nums=boxes
nps=names.text_frame._txBody.findall(qn('a:p')); mps=nums.text_frame._txBody.findall(qn('a:p'))
assert len(nps)==len(mps)==14
quad_i=[i for i,p in enumerate(nps) if 'Quadcopter' in ''.join(p.itertext())][0]
qn_p, qm_p = nps[quad_i], mps[quad_i]
# shift all existing numbers from Quadcopter onward
for p in mps[quad_i:]:
    t=p.find(qn('a:r')).find(qn('a:t')); s=t.text; st=s.strip()
    t.text=s[:len(s)-len(s.lstrip())]+str(int(st)+NNEW)
# new entries
pos=4; idx_map=[]
first_slide_of={}
for k,(s,pi,intro) in enumerate(new_slides):
    if intro: first_slide_of[pi]=(s, 4+k)
for pi,P in enumerate(PROJECTS):
    s,num=first_slide_of[pi]
    rid=toc.part.relate_to(s.part,RT.SLIDE)
    np_=copy.deepcopy(qn_p)
    rs=np_.findall(qn('a:r')); link_r=[r for r in rs if r.find(qn('a:rPr')).find(qn('a:hlinkClick')) is not None][0]
    link_r.find(qn('a:t')).text=P['name']; link_r.find(qn('a:rPr')).find(qn('a:hlinkClick')).set(qn('r:id'),rid)
    qn_p.addprevious(np_)
    mp=copy.deepcopy(qm_p); t=mp.find(qn('a:r')).find(qn('a:t')); t.text=t.text[:len(t.text)-len(t.text.lstrip())]+str(num)
    qm_p.addprevious(mp)
# give TOC boxes more room
for b in boxes:
    b.top=1600000; b.height=6480000-1600000
    if CHECK: set_autofit(b)
prs.save(OUT); print('saved',OUT)
