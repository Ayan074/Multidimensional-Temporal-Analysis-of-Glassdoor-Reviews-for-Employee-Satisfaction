"""Read the FLAME template structure."""
from docx import Document
from docx.oxml.ns import qn

doc = Document(r"D:\Employee_Branding\FLAME_Research_Report_Template.docx")

print("=== SECTIONS IN TEMPLATE ===")
print(f"Total paragraphs: {len(doc.paragraphs)}")
print(f"Total tables    : {len(doc.tables)}")
print()

print("=== ALL PARAGRAPH TEXT ===")
for i, para in enumerate(doc.paragraphs):
    txt = para.text.strip()
    if txt:
        print(f"[{i:03}] {para.style.name:35} | {txt[:100]}")

print()
print("=== PAGE SETUP ===")
for section in doc.sections:
    print(f"  Page width : {section.page_width.inches:.2f} in")
    print(f"  Page height: {section.page_height.inches:.2f} in")
    print(f"  Top margin : {section.top_margin.inches:.2f} in")
    print(f"  Bottom     : {section.bottom_margin.inches:.2f} in")
    print(f"  Left       : {section.left_margin.inches:.2f} in")
    print(f"  Right      : {section.right_margin.inches:.2f} in")

print()
print("=== FONTS IN USE ===")
fonts = set()
for para in doc.paragraphs:
    for run in para.runs:
        if run.font.name:
            fonts.add(run.font.name)
print("  Fonts found:", fonts)
