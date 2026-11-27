# Shared "Selected work" markup, CSS and JS for every Ariel portfolio version.
DRIVE='https://drive.google.com/drive/folders/1u2-NFp68kIiSiIoJ_yl_r04vHjIwRYlZ?usp=drive_link'
VIDEOS=[
 ('mythos-ep08','Filipino Mythos','Ep. 08, scene 3','AI series · edit, sound'),
 ('pinky-cupcake','Pinky &amp; Browny','The cupcake climb','AI animated short'),
 ('aircon-ad','Aircon ad','Beat the heat, 30 s','Commercial · motion'),
 ('mythos-tanods','Filipino Mythos','The tanods and the winged creature','AI horror scene'),
 ('pinky-snack','Pinky &amp; Browny','The cookie jar','AI animated short'),
 ('food-grill','Food promo','Dito nagsisimula ang sarap','Promo · colour grade'),
 ('mythos-alley','Filipino Mythos','The man who vanished','AI horror scene'),
 ('browny-dance','Pinky &amp; Browny','Secret kitchen dance','AI animated short'),
 ('mythos-tricycle','Filipino Mythos','Night ride','AI horror scene'),
 ('pinky-jealous','Pinky &amp; Browny','Pinky gets jealous','AI animated short'),
 ('mythos-mirror','Filipino Mythos','The mirror vlog','AI found-footage scene'),
 ('mice-market','Pinky &amp; Browny','The tiny market','AI animated short'),
]
def cards(cls='wk'):
    out=[]
    for i,(f,proj,title,kind) in enumerate(VIDEOS,1):
        out.append(f'''<button class="{cls}-card" type="button" data-video="media/{f}.mp4" data-title="{proj}: {title}" aria-label="Play {proj}: {title}">
          <video muted loop playsinline preload="none" poster="media/{f}-poster.webp" aria-hidden="true"><source src="media/{f}.mp4" type="video/mp4"></video>
          <span class="{cls}-meta"><b>{proj}</b><span>{title}</span><small>{kind}</small></span>
          <span class="{cls}-play" aria-hidden="true"><svg viewBox="0 0 24 24" fill="currentColor"><path d="M7 4.6v14.8a1 1 0 0 0 1.5.86l12-7.4a1 1 0 0 0 0-1.72l-12-7.4A1 1 0 0 0 7 4.6Z"/></svg></span>
        </button>''')
    return '\n        '.join(out)
LIGHTBOX='''<div class="wk-box" id="wkBox" role="dialog" aria-modal="true" aria-label="Video player" hidden>
  <div class="wk-box-in">
    <video id="wkVideo" controls playsinline></video>
    <p class="wk-box-t" id="wkTitle"></p>
    <button class="wk-close" id="wkClose" type="button">Close</button>
  </div>
</div>'''
CSS='''
/* ---- selected work (shared) ---- */
.wk-grid{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:12px}
.wk-card{position:relative;display:block;width:100%;padding:0;border:1px solid var(--wk-line);background:#000;aspect-ratio:9/16;overflow:hidden;cursor:pointer;color:#fff;text-align:left;font:inherit;border-radius:var(--wk-r,10px);transition:transform .35s cubic-bezier(.2,.7,.1,1),border-color .3s}
.wk-card:hover{transform:translateY(-4px);border-color:var(--wk-accent)}
.wk-card video{position:absolute;inset:0;width:100%;height:100%;object-fit:cover;transition:transform .8s cubic-bezier(.2,.7,.1,1)}
.wk-card:hover video{transform:scale(1.03)}
.wk-card::after{content:"";position:absolute;inset:0;background:linear-gradient(180deg,rgba(0,0,0,.35) 0,transparent 26%,transparent 55%,rgba(0,0,0,.88) 100%);pointer-events:none}
.wk-meta{position:absolute;z-index:2;left:12px;right:12px;bottom:12px;display:grid;gap:3px}
.wk-meta b{font-size:15px;font-weight:700;letter-spacing:.01em}
.wk-meta span:not(.wk-n){font-size:13px;line-height:1.3;color:rgba(255,255,255,.82)}
.wk-meta small{font-family:var(--wk-mono,monospace);font-size:10.5px;letter-spacing:.06em;text-transform:uppercase;color:var(--wk-accent);margin-top:4px}
.wk-n{position:absolute;bottom:calc(100% + 0px);font-family:var(--wk-mono,monospace);font-size:11px;color:rgba(255,255,255,.7);transform:translateY(-200%)}
.wk-play{position:absolute;z-index:2;top:12px;right:12px;width:40px;height:40px;border-radius:50%;display:grid;place-items:center;background:var(--wk-accent);color:#fff;transition:transform .3s}
.wk-card:hover .wk-play{transform:scale(1.1)}
.wk-play svg{width:16px;height:16px;margin-left:2px}
.wk-card .wk-n{top:12px;bottom:auto;left:0;transform:none;position:absolute;left:12px;top:22px}
.wk-box{position:fixed;inset:0;z-index:200;background:rgba(0,0,0,.92);display:flex;align-items:center;justify-content:center;padding:max(16px,env(safe-area-inset-top,0px)) 16px}
.wk-box[hidden]{display:none}
.wk-box-in{position:relative;display:grid;gap:12px;justify-items:center;max-width:min(92vw,560px)}
.wk-box video{max-height:80vh;max-width:100%;width:auto;border-radius:10px;background:#000}
.wk-box-t{margin:0;color:#ddd;font-size:15px;text-align:center}
.wk-close{min-height:44px;padding:0 20px;border-radius:999px;border:1px solid rgba(255,255,255,.35);background:transparent;color:#fff;font:600 14px/1 sans-serif;cursor:pointer}
.wk-close:hover{border-color:#fff}
.wk-ai{display:grid;grid-template-columns:minmax(0,.9fr) minmax(0,1.1fr);gap:clamp(20px,4vw,56px);align-items:center;margin-top:clamp(48px,8vh,88px)}
.wk-ai-art{display:grid;grid-template-columns:1.25fr 1fr;gap:12px;align-items:end}
.wk-ai-art img{width:100%;height:auto;border-radius:var(--wk-r,10px);border:1px solid var(--wk-line)}
@media (max-width:1100px){.wk-grid{grid-template-columns:repeat(3,minmax(0,1fr))}}
@media (max-width:700px){.wk-grid{grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}.wk-ai{grid-template-columns:1fr}.wk-meta span:not(.wk-n){display:none}}
'''
JS='''
/* ---- selected work: preview in view, play with sound in a lightbox ---- */
(function(){
  const reduceWk = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const cardsWk = [...document.querySelectorAll('[data-video]')];
  if (!reduceWk && 'IntersectionObserver' in window) {
    const io = new IntersectionObserver((es) => es.forEach((e) => {
      const v = e.target.querySelector('video'); if (!v) return;
      if (e.isIntersecting) { v.play().catch(() => {}); } else { v.pause(); }
    }), { threshold: 0.35 });
    cardsWk.forEach((c) => io.observe(c));
  }
  const box = document.getElementById('wkBox'), vid = document.getElementById('wkVideo'), ttl = document.getElementById('wkTitle'), cls = document.getElementById('wkClose');
  let last = null;
  const close = () => { vid.pause(); vid.removeAttribute('src'); vid.load(); box.hidden = true; if (window.__lenis) window.__lenis.start(); if (last) last.focus(); };
  cardsWk.forEach((c) => c.addEventListener('click', () => {
    last = c; vid.src = c.dataset.video; ttl.textContent = c.dataset.title; box.hidden = false;
    if (window.__lenis) window.__lenis.stop();
    vid.muted = false; vid.play().catch(() => {}); cls.focus();
  }));
  cls.addEventListener('click', close);
  box.addEventListener('click', (e) => { if (e.target === box) close(); });
  addEventListener('keydown', (e) => { if (e.key === 'Escape' && !box.hidden) close(); });
})();
'''
