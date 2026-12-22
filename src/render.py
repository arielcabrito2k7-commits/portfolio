"""Rebuild the home page: src/index.tpl.html + src/work.py -> index.html (repo root).
Run from the repo root:  python3 src/render.py"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE); import work as W
cat = lambda f: 'ads' if (f in ('aircon-ad', 'food-grill') or f.startswith('ad-') or f.startswith('sample-')) else ('series' if f.startswith('mythos') else 'animation')
order = ['aircon-ad', 'food-grill'] + [v[0] for v in W.VIDEOS if v[0] not in ('aircon-ad', 'food-grill')]
W.VIDEOS = sorted(W.VIDEOS, key=lambda v: order.index(v[0]))
# client ads first in the work wall
W.VIDEOS = [('ad-chase-edited', 'Client ad', 'Highly edited talking-head ad', 'Ad · captions · B-roll'),
            ('ad-social-hotspot', 'Social Hotspot', 'Promo ad', 'Ad · captions · motion'),
            ('ad-homecraft', 'HomeCraft Furniture', 'Cozy Minimalist Collection', 'Product ad'),
            ('ad-chase-simple', 'Client ad', 'Simpler cut, same campaign', 'Ad · captions'),
            ('sample-altenew-card', 'Altenew concept', 'Craft tutorial ad (spec)', 'Concept ad · not official'),
            ('sample-zenvia-haircare', 'ZENVIA concept', 'Hair care ad (spec)', 'Concept ad · not official')] + W.VIDEOS
html = W.cards()
for f, *_ in W.VIDEOS:
    html = html.replace(f'class="wk-card" type="button" data-video="media/{f}.mp4"', f'class="wk-card" type="button" data-cat="{cat(f)}" data-video="media/{f}.mp4"', 1)
s = open(os.path.join(HERE, 'index.tpl.html')).read()
css = W.CSS.replace('var(--wk-line)', 'var(--line-2)').replace('var(--wk-accent)', 'var(--accent)').replace('var(--wk-mono,monospace)', 'var(--mono)')
s = s.replace('{{CARDS}}', html).replace('{{LIGHTBOX}}', W.LIGHTBOX).replace('{{WKCSS}}', css).replace('{{WKJS}}', W.JS)
assert '{{' not in s, 'unfilled placeholder'
open(os.path.join(ROOT, 'index.html'), 'w').write(s); print('wrote index.html')
