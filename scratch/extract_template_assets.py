import fitz
import os

doc = fitz.open('Capstone_PPT_Template.pdf')
print('Page count:', len(doc))
os.makedirs('template_assets', exist_ok=True)

seen_xrefs = set()
for page_num in range(len(doc)):
    page = doc[page_num]
    image_list = page.get_images(full=True)
    for img_idx, img in enumerate(image_list):
        xref = img[0]
        if xref in seen_xrefs:
            continue
        seen_xrefs.add(xref)
        base_image = doc.extract_image(xref)
        image_bytes = base_image['image']
        image_ext = base_image['ext']
        w = base_image['width']
        h = base_image['height']
        image_filename = f"template_assets/img_xref_{xref}_{w}x{h}.{image_ext}"
        with open(image_filename, 'wb') as f:
            f.write(image_bytes)
        print(f"Extracted: {image_filename} ({w}x{h}, {len(image_bytes)} bytes)")

print(f"Total unique images extracted: {len(seen_xrefs)}")
