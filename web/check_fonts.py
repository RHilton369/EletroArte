import fitz
import sys

def check_fonts(pdf_path):
    doc = fitz.open(pdf_path)
    page = doc[0]
    blocks = page.get_text("dict")["blocks"]
    for b in blocks:
        if "lines" in b:
            for l in b["lines"]:
                for s in l["spans"]:
                    if any(word in s["text"] for word in ["ITEM", "DESCRIÇÃO", "SUBTOTAL", "ACRÉSCIMO", "DESCONTO", "TOTAL"]):
                        print(f"Text: '{s['text']}' -> Font: {s['font']}, Size: {s['size']}")

if __name__ == "__main__":
    check_fonts(sys.argv[1])
