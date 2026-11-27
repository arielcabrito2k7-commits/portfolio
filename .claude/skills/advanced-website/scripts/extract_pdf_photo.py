#!/usr/bin/env python3
"""Extract every image from a PDF (e.g. a resume), combining soft masks so cut-out
portraits keep their transparency. Prints size + placement so you can pick the photo.
Usage: python3 -I extract_pdf_photo.py <file.pdf> <out_dir>
Needs: pip install pymupdf pillow"""
import sys, os, pymupdf as fitz
pdf, out = sys.argv[1], sys.argv[2]; os.makedirs(out, exist_ok=True)
d = fitz.open(pdf)
for pn, page in enumerate(d):
    print('page', pn, 'links:', [l.get('uri') for l in page.get_links() if l.get('uri')])
    for i, img in enumerate(page.get_images(full=True)):
        xref, smask = img[0], img[1]
        pix = fitz.Pixmap(d, xref)
        if smask: pix = fitz.Pixmap(pix, fitz.Pixmap(d, smask))
        if pix.n - pix.alpha >= 4: pix = fitz.Pixmap(fitz.csRGB, pix)
        fn = os.path.join(out, f'p{pn}_img{i}{"_alpha" if pix.alpha else ""}.png'); pix.save(fn)
        rects = [tuple(round(v) for v in r) for r in page.get_image_rects(xref)]
        print(f'  {fn}  {pix.width}x{pix.height}  alpha={pix.alpha}  at {rects}')
