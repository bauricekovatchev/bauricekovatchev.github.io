#!/usr/bin/env python3
"""
Edit Baurice_Kovatchev_Engineering_Portfolio.pptx:
- Add two new Coursework projects as the 1st and 2nd projects:
    1. Diode Fabrication Laboratory
    2. Machine Learning Sailing Navigation
- Update the Table of Contents (names + page numbers, incl. internal hyperlinks)
- Renumber all following page numbers by +4 (4 new slides inserted)

Run on the user's device (python-pptx + Pillow already installed there).
"""
import copy
import os
import sys
from PIL import Image
from pptx import Presentation
from pptx.oxml.ns import qn
from pptx.opc.constants import RELATIONSHIP_TYPE as RT

HOME = os.path.expanduser("~")
SRC = os.path.join(HOME, "mnt", "Website", "Baurice_Kovatchev_Engineering_Portfolio.pptx")
OUT = sys.argv[1] if len(sys.argv) > 1 else "/tmp/pptxwork/Portfolio_edited.pptx"

DIODE_IMG_1 = "/tmp/pptxwork/diode_imgs/img-001.png"   # KLayout wafer design
DIODE_IMG_2 = "/tmp/pptxwork/diode_imgs/img-008.png"   # 500x500um diode I-V characteristics
SAIL_IMG_1 = "/tmp/pptxwork/sail_imgs/img-002.png"     # Route du Rhum start line
SAIL_IMG_2 = "/tmp/pptxwork/sail_imgs/img-003.png"     # Sail Mary route vs wind field

# ---------------------------------------------------------------------------
prs = Presentation(SRC)
slides = prs.slides

TEMPLATE_INTRO_IDX = 11  # slide12 (0-indexed 11): "Mass Launcher" slide 1 pattern
TEMPLATE_DETAIL_IDX = 12  # slide13 (0-indexed 12): "Mass Launcher" slide 2 pattern

PIC_BOX_INTRO = (7015977, 1379964, 5898992, 3869315)          # right-side picture box on intro slide
PIC_BOX_DETAIL = (8400481, 521473, 3330602, 5665128)           # combined box spanning both detail pics


def clone_text_only_slide(template_idx):
    """Create a new slide from the template's layout, copying every shape
    from the template EXCEPT pictures (pictures are re-added fresh later,
    since copying <p:pic> XML directly would leave a dangling image relationship)."""
    template = prs.slides[template_idx]
    layout = template.slide_layout
    new_slide = prs.slides.add_slide(layout)

    # remove placeholder shapes python-pptx auto-added from the layout
    for shp in list(new_slide.shapes):
        shp._element.getparent().remove(shp._element)

    for shp in template.shapes:
        if shp.shape_type == 13:  # PICTURE - skip, handled separately
            continue
        new_el = copy.deepcopy(shp._element)
        new_slide.shapes._spTree.append(new_el)

    return new_slide


def get_shape(slide, name):
    for sh in slide.shapes:
        if sh.name == name:
            return sh
    raise KeyError(f"shape {name!r} not found")


def set_para_text(paragraph, text):
    runs = paragraph.runs
    if not runs:
        return
    runs[0].text = text
    for r in runs[1:]:
        r.text = ""


def add_fitted_picture(slide, image_path, box):
    left, top, width, height = box
    with Image.open(image_path) as im:
        iw, ih = im.size
    box_ratio = width / height
    im_ratio = iw / ih
    if im_ratio > box_ratio:
        w = width
        h = int(w / im_ratio)
    else:
        h = height
        w = int(h * im_ratio)
    l = left + (width - w) // 2
    t = top + (height - h) // 2
    slide.shapes.add_picture(image_path, l, t, width=w, height=h)


def build_project(name, breadcrumb_prefix, intro_paras, detail_title, detail_paras, img1, img2):
    """Builds the 2-slide (intro + detail) pattern for one new project. Returns (slide1, slide2)."""
    # ---- Slide 1: intro ----
    s1 = clone_text_only_slide(TEMPLATE_INTRO_IDX)
    title = get_shape(s1, "Title 1")
    # title has 2 runs: "Project: " (bold) + name
    truns = title.text_frame.paragraphs[0].runs
    truns[0].text = "Project: "
    truns[1].text = name
    breadcrumb = get_shape(s1, "TextBox 5")
    breadcrumb.text_frame.paragraphs[0].runs[0].text = f"{breadcrumb_prefix} | {name} | Slide 1"
    content = get_shape(s1, "Content Placeholder 4")
    for i, t in enumerate(intro_paras):
        set_para_text(content.text_frame.paragraphs[i], t)
    add_fitted_picture(s1, img1, PIC_BOX_INTRO)

    # ---- Slide 2: detail ----
    s2 = clone_text_only_slide(TEMPLATE_DETAIL_IDX)
    title2 = get_shape(s2, "Title 1")
    title2.text_frame.paragraphs[0].runs[0].text = detail_title
    breadcrumb2 = get_shape(s2, "TextBox 5")
    breadcrumb2.text_frame.paragraphs[0].runs[0].text = f"{breadcrumb_prefix} | {name} | Slide 2"
    content2 = get_shape(s2, "Content Placeholder 4")
    for i, t in enumerate(detail_paras):
        set_para_text(content2.text_frame.paragraphs[i], t)
    add_fitted_picture(s2, img2, PIC_BOX_DETAIL)

    return s1, s2


# ---------------------------------------------------------------------------
# Build the four new slides (appended at the end of the deck for now)
# ---------------------------------------------------------------------------
diode_s1, diode_s2 = build_project(
    name="Diode Fabrication Laboratory",
    breadcrumb_prefix="Coursework",
    intro_paras=[
        "For ENGN 1590: Semiconductor Devices, my team designed, fabricated, and electrically "
        "characterized junction-isolated silicon diodes on a 2-inch p-Si wafer in Brown's "
        "Engineering Research Center cleanroom.",
        "Diode layouts were drafted in KLayout and patterned in four square sizes (100 to 500 "
        "µm) through photolithography, dopant diffusion, and aluminum metallization to study "
        "current-area scaling and ohmic contact behavior.",
    ],
    detail_title="Diode Fabrication Laboratory",
    detail_paras=[
        "Achieved a 95.2% device yield (40 of 42 diodes tested), meeting both target specs: a "
        "rectification ratio ≥ 10³ and forward-bias current ≥ 0.75 mA at 1.2 V.",
        "Manufactured at $0.0299 per diode — at this yield and cost, the process is commercially "
        "viable at scale.",
    ],
    img1=DIODE_IMG_1,
    img2=DIODE_IMG_2,
)

sail_s1, sail_s2 = build_project(
    name="Machine Learning Sailing Navigation",
    breadcrumb_prefix="Coursework",
    intro_paras=[
        "For ENGN 2520: Pattern Recognition and Machine Learning, my team built ‘Sail Mary,’ a "
        "Deep Q-Network agent that learns to autonomously navigate the Route du Rhum — a "
        "transatlantic sailing race from Saint-Malo, France to Guadeloupe.",
        "The agent selects among 24 discrete headings using real Copernicus Marine wind-field "
        "data and an IMOCA 60 racing polar, trained across five separate years of November wind "
        "data to generalize beyond any single weather pattern.",
    ],
    detail_title="Machine Learning Sailing Navigation",
    detail_paras=[
        "Against a 24-day, 3,475 nm direct-line baseline, Sail Mary sailed a longer 4,723 nm "
        "route in 13 days 15 hours — a 43% faster crossing by routing toward favorable wind "
        "instead of the shortest path.",
        "The agent learned velocity-made-good routing and Azores High avoidance purely through "
        "reinforcement learning, with no hand-coded routing heuristics.",
    ],
    img1=SAIL_IMG_1,
    img2=SAIL_IMG_2,
)

new_slides_in_order = [diode_s1, diode_s2, sail_s1, sail_s2]
print("Built new slides:", [s.slide_id for s in new_slides_in_order])

# ---------------------------------------------------------------------------
# Reorder: move the 4 new slides to right after slide index 2 (old slide 3,
# the "Coursework Projects" divider) and before old slide 4 (Quadcopter).
# ---------------------------------------------------------------------------
sldIdLst = prs.slides._sldIdLst
all_ids = list(sldIdLst)
assert len(all_ids) == 44, f"expected 44 slide entries, got {len(all_ids)}"
# add_slide() always appends at the end, and we called build_project() twice in
# order (diode then sail), each adding 2 slides - so the last 4 sldId entries
# are exactly [diode_s1, diode_s2, sail_s1, sail_s2], already in the right order.
new_elements = all_ids[-4:]
anchor = all_ids[2]  # element for old slide index 2 (slide 3, the divider)
for el in new_elements:
    sldIdLst.remove(el)
for el in reversed(new_elements):
    anchor.addnext(el)

print("New slide order (ids):", [sid.get(qn("r:id")) for sid in sldIdLst])
print("Total slides now:", len(sldIdLst))

# ---------------------------------------------------------------------------
# Update the Table of Contents (slide index 1 = old slide 2)
# ---------------------------------------------------------------------------
toc_slide = prs.slides[1]
names_shape = get_shape(toc_slide, "Content Placeholder 2")
# there are two shapes named "Content Placeholder 2" on this slide (names list + numbers list);
# disambiguate by position (names box is the left/first one, numbers box is TEXT_BOX further right)
candidates = [sh for sh in toc_slide.shapes if sh.name == "Content Placeholder 2"]
candidates.sort(key=lambda sh: sh.left)
names_box, numbers_box = candidates[0], candidates[1]

names_tf = names_box.text_frame
numbers_tf = numbers_box.text_frame

# ---- find the "Quadcopter Drone Simulation" paragraph in the names box (insertion anchor) ----
# each sub-item paragraph has 2 runs: an indent run ("          ") and the
# clickable name run (which carries the a:hlinkClick).
quad_para = None
for p in names_tf.paragraphs:
    if any(r.text == "Quadcopter Drone Simulation" for r in p.runs):
        quad_para = p
        break
assert quad_para is not None, "could not find Quadcopter Drone Simulation TOC entry"

quad_p_el = quad_para._p


def make_toc_name_para(template_p_el, new_text, new_rid):
    new_p = copy.deepcopy(template_p_el)
    r_els = new_p.findall(qn("a:r"))
    # last run is the clickable name run; keep the leading indent run(s) as-is
    name_r = r_els[-1]
    t_el = name_r.find(qn("a:t"))
    t_el.text = new_text
    rPr = name_r.find(qn("a:rPr"))
    if rPr is not None:
        hlink = rPr.find(qn("a:hlinkClick"))
        if hlink is not None:
            hlink.set(qn("r:id"), new_rid)
    return new_p


# add relationships from the TOC slide part to the two new slides' parts
rid_diode = toc_slide.part.relate_to(diode_s1.part, RT.SLIDE)
rid_sail = toc_slide.part.relate_to(sail_s1.part, RT.SLIDE)

p_diode = make_toc_name_para(quad_p_el, "Diode Fabrication Laboratory", rid_diode)
p_sail = make_toc_name_para(quad_p_el, "Machine Learning Sailing Navigation", rid_sail)
quad_p_el.addprevious(p_diode)
quad_p_el.addprevious(p_sail)
# fix order: addprevious each time inserts immediately before quad_p_el, so doing
# diode then sail results in [..., p_diode, p_sail, quad_p_el] - correct order already.

# ---- numbers box: insert "4" and "6", then shift every following number by +4 ----
quad_num_para = None
for p in numbers_tf.paragraphs:
    if p.runs and p.runs[0].text.strip() == "4":
        quad_num_para = p
        break
assert quad_num_para is not None, "could not find page-number '4' entry (Quadcopter)"
quad_num_p_el = quad_num_para._p


def make_toc_num_para(template_p_el, number):
    new_p = copy.deepcopy(template_p_el)
    r_el = new_p.find(qn("a:r"))
    t_el = r_el.find(qn("a:t"))
    t_el.text = "          " + str(number)
    return new_p


p_num_diode = make_toc_num_para(quad_num_p_el, 4)
p_num_sail = make_toc_num_para(quad_num_p_el, 6)
quad_num_p_el.addprevious(p_num_diode)
quad_num_p_el.addprevious(p_num_sail)

# re-walk paragraphs in document order and bump every one at or after the
# original Quadcopter paragraph (skip the two we just inserted, which are
# identifiable because they equal 4 or 6 verbatim AND come before quad_num_para)
seen_quad = False
for p in list(numbers_tf.paragraphs):
    p_el = p._p
    if p_el is p_num_diode or p_el is p_num_sail:
        continue
    if p_el is quad_num_p_el:
        seen_quad = True
    if seen_quad:
        r = p.runs[0]
        txt = r.text
        stripped = txt.strip()
        if stripped.isdigit():
            leading_ws = txt[: len(txt) - len(txt.lstrip())]
            r.text = leading_ws + str(int(stripped) + 4)

print("TOC updated.")

# ---------------------------------------------------------------------------
# Refresh every slide-number placeholder's cached text to match its new
# position (the underlying field is dynamic and PowerPoint will recompute it
# anyway, but keeping the cache correct makes non-PowerPoint renderers, e.g.
# a PDF export, correct too).
# ---------------------------------------------------------------------------
from pptx.enum.shapes import PP_PLACEHOLDER

fixed = 0
for idx, slide in enumerate(prs.slides, start=1):
    for shape in slide.shapes:
        if shape.is_placeholder and shape.placeholder_format.type == PP_PLACEHOLDER.SLIDE_NUMBER:
            fld = shape.text_frame._txBody.find(".//" + qn("a:fld"))
            if fld is not None and fld.get("type") == "slidenum":
                t_el = fld.find(qn("a:t"))
                if t_el is not None:
                    t_el.text = str(idx)
                    fixed += 1
print(f"Refreshed {fixed} slide-number caches.")

# ---------------------------------------------------------------------------
os.makedirs(os.path.dirname(OUT), exist_ok=True)
prs.save(OUT)
print("Saved to", OUT)
