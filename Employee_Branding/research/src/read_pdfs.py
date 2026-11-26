import pypdf, os

base = r"D:\Employee_Branding\Temporal Thematic Analysis"
for i in range(1, 6):
    path = os.path.join(base, f"TA{i}.pdf")
    reader = pypdf.PdfReader(path)
    text = ""
    for pg in range(min(3, len(reader.pages))):
        text += reader.pages[pg].extract_text() or ""
    print(f"=== TA{i} ({len(reader.pages)} pages) ===")
    print(text[:2000])
    print()
