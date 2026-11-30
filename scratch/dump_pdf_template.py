import fitz

doc = fitz.open('Capstone_PPT_Template.pdf')

for page_idx in range(len(doc)):
    page = doc[page_idx]
    print(f"\n================ PAGE {page_idx + 1} ================")
    blocks = page.get_text("dict")["blocks"]
    for b in blocks:
        if "lines" in b:
            for line in b["lines"]:
                for span in line["spans"]:
                    text = span["text"].strip()
                    if text:
                        color_hex = f"#{span['color']:06x}"
                        print(f"[{span['font']}] ({span['size']:.1f}pt, {color_hex}) (bbox: {span['bbox']}): {text}")
        elif "image" in b:
            print(f"[IMAGE] bbox: {b['bbox']}")
