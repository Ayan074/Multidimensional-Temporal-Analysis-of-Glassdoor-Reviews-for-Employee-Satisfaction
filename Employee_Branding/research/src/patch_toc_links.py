"""
Patch FLAME_Research_Report_Final_Draft.docx:
1. Fix TOC field so Word can populate it on open (F9)
2. Fix reference hyperlinks using correct python-docx approach
"""
from docx import Document
from docx.shared import Pt, RGBColor
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement
from pathlib import Path
import copy

PATH = Path(r"D:\Employee_Branding\FLAME_Research_Report_Final_Draft.docx")
doc  = Document(str(PATH))

# ── Helper: build a proper TOC field paragraph ───────────────────────────────
def make_toc_field():
    """Return a paragraph element containing a Word TOC field."""
    p = OxmlElement("w:p")
    r = OxmlElement("w:r")

    # field begin
    b = OxmlElement("w:fldChar"); b.set(qn("w:fldCharType"), "begin")
    b.set(qn("w:dirty"), "true")          # forces Word to update on open
    r.append(b)
    p.append(copy.deepcopy(r)); r.clear()

    # instruction
    ins = OxmlElement("w:instrText")
    ins.set(qn("xml:space"), "preserve")
    ins.text = ' TOC \\o "1-2" \\h \\z \\u '
    r.append(ins)
    p.append(copy.deepcopy(r)); r.clear()

    # separate
    s = OxmlElement("w:fldChar"); s.set(qn("w:fldCharType"), "separate")
    r.append(s)
    p.append(copy.deepcopy(r)); r.clear()

    # placeholder text (shown before first update)
    t = OxmlElement("w:t")
    t.text = "[Table of Contents — press F9 in Word to update]"
    r.append(t)
    p.append(copy.deepcopy(r)); r.clear()

    # end
    e = OxmlElement("w:fldChar"); e.set(qn("w:fldCharType"), "end")
    r.append(e)
    p.append(copy.deepcopy(r))

    return p


# ── Helper: add hyperlink run to an existing paragraph ───────────────────────
def add_hyperlink_run(para, url, display_text, font_size=11):
    """Append a blue-underlined hyperlink run to para._p."""
    r_id = para.part.relate_to(
        url,
        "http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink",
        is_external=True,
    )
    hl = OxmlElement("w:hyperlink")
    hl.set(qn("r:id"), r_id)

    run = OxmlElement("w:r")
    rPr = OxmlElement("w:rPr")

    # font name + size
    rFonts = OxmlElement("w:rFonts")
    rFonts.set(qn("w:ascii"), "Cambria")
    rFonts.set(qn("w:hAnsi"), "Cambria")
    rPr.append(rFonts)
    sz = OxmlElement("w:sz"); sz.set(qn("w:val"), str(font_size * 2))
    rPr.append(sz)

    # blue colour
    color = OxmlElement("w:color"); color.set(qn("w:val"), "0563C1")
    rPr.append(color)

    # underline
    u = OxmlElement("w:u"); u.set(qn("w:val"), "single")
    rPr.append(u)

    run.append(rPr)
    t = OxmlElement("w:t"); t.text = display_text
    t.set(qn("xml:space"), "preserve")
    run.append(t)
    hl.append(run)
    para._p.append(hl)
    return hl


# ════════════════════════════════════════════════════════════
# FIX 1 — Replace the broken TOC paragraph
# ════════════════════════════════════════════════════════════
body = doc.element.body
toc_fixed = False

for i, para in enumerate(doc.paragraphs):
    # Find the TOC placeholder paragraph (contains "F9" or "Update Field" or "Right-click")
    txt = para.text.strip()
    if ("Update Field" in txt or "F9" in txt or "Right-click" in txt or
            "Table of Contents" in txt.lower() and "press" in txt.lower()):
        # Replace this paragraph with the proper TOC field
        new_toc = make_toc_field()
        para._p.getparent().replace(para._p, new_toc)
        print(f"TOC field inserted at paragraph index {i}")
        toc_fixed = True
        break

if not toc_fixed:
    # Fallback: find paragraph right after "Table of Contents" heading
    for i, para in enumerate(doc.paragraphs):
        if para.style.name == "Heading 1" and "Table of Contents" in para.text:
            # Insert TOC field paragraph after this heading
            heading_p = para._p
            new_toc = make_toc_field()
            heading_p.addnext(new_toc)
            print(f"TOC field inserted after heading at index {i}")
            toc_fixed = True
            break

print("TOC fixed:", toc_fixed)


# ════════════════════════════════════════════════════════════
# FIX 2 — Rebuild reference paragraphs with real hyperlinks
# ════════════════════════════════════════════════════════════
REFS = [
    (1, "P.D. Hutchison, R.J. Daigle, B. George, Application of latent semantic analysis in AIS academic research, "
        "Int. J. Account. Inf. Syst. 31 (2018) 83\u201396. ",
        "https://doi.org/10.1016/j.accinf.2018.09.003"),
    (2, "S. Goyal, M. Ahuja, J. Guan, Information systems research themes: A seventeen-year data-driven temporal "
        "analysis, Commun. Assoc. Inf. Syst. 43 (2018) 404\u2013431. ",
        "https://doi.org/10.17705/1CAIS.04323"),
    (3, "Y. Guo, S. Yu, M. Fu, C. Jiang, Extracting policy attention from Chinese texts: An LLM-enhanced dynamic "
        "topic modeling approach for the \u2018Dual Carbon\u2019 agenda, "
        "Inf. Process. Manag. 63 (2026) 104760. ",
        "https://doi.org/10.1016/j.ipm.2026.104760"),
    (4, "D. Levy, T. Mayer, A. Raviv, Economists in the 2008 financial crisis: Slow to see, fast to act, "
        "J. Financ. Stab. 60 (2022) 100986. ",
        "https://doi.org/10.1016/j.jfs.2022.100986"),
    (5, "C. Altunta\u015f Vural, S. Ba\u015ftu\u011f, S. G\u00fclmez, Sustainable brand positioning by container "
        "shipping firms: Evidence from social media communications, "
        "Transp. Res. Part D 97 (2021) 102938. ",
        "https://doi.org/10.1016/j.trd.2021.102938"),
]

# Find reference paragraphs by their [n] prefix and rebuild them
refs_found = 0
for para in doc.paragraphs:
    txt = para.text.strip()
    for num, body_text, url in REFS:
        if txt.startswith(f"[{num}]"):
            # Clear all existing runs in this paragraph
            for child in list(para._p):
                tag = child.tag.split("}")[-1]
                if tag in ("r", "hyperlink", "bookmarkStart", "bookmarkEnd"):
                    para._p.remove(child)

            # Add plain-text run: [n] + reference text
            r_el = OxmlElement("w:r")
            rPr = OxmlElement("w:rPr")
            rFonts = OxmlElement("w:rFonts")
            rFonts.set(qn("w:ascii"), "Cambria"); rFonts.set(qn("w:hAnsi"), "Cambria")
            rPr.append(rFonts)
            sz = OxmlElement("w:sz"); sz.set(qn("w:val"), "22")
            rPr.append(sz)
            r_el.append(rPr)
            t_el = OxmlElement("w:t")
            t_el.text = f"[{num}] {body_text}"
            t_el.set(qn("xml:space"), "preserve")
            r_el.append(t_el)
            para._p.append(r_el)

            # Add hyperlink run with the DOI URL
            add_hyperlink_run(para, url, url, font_size=11)

            refs_found += 1
            print(f"  Ref [{num}] hyperlink fixed -> {url}")
            break

print(f"References fixed: {refs_found}/5")


# ════════════════════════════════════════════════════════════
# Save
# ════════════════════════════════════════════════════════════
doc.save(str(PATH))
print(f"\nSaved: {PATH}")
print(f"Size:  {PATH.stat().st_size/1024:.1f} KB")
