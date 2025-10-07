from pdf2image import convert_from_path
import os

pdf_path = "Quran.pdf"  # اسم ملف المصحف
output_folder = "pages"

os.makedirs(output_folder, exist_ok=True)

pages = convert_from_path(pdf_path, dpi=300)
for i, page in enumerate(pages, start=1):
    filename = f"{output_folder}/page_{i:03d}.png"
    page.save(filename, "PNG")
    print(f"Saved {filename}")
    