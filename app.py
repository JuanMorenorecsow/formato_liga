"""
Formato de Liga · Liga BetPlay (Fase final 2026)

Ejecutar:  streamlit run app.py

LOGO: guarda tu imagen como  logo.png  en la MISMA carpeta que app.py
(o dentro de assets/logo.png). También acepta .jpg, .jpeg, .webp o .svg. Mientras no exista, se muestra
un espacio reservado.
"""
import base64
import json
from pathlib import Path

import streamlit as st
import streamlit.components.v1 as components

st.set_page_config(page_title="Formato de Liga · Liga BetPlay", page_icon="⚽", layout="wide")

BASE = Path(__file__).parent

# ─────────────────────────────────────────────────────────────
# DATOS  (editables)
# ─────────────────────────────────────────────────────────────
# nombre, código, color, PJ, G, E, P, GF, GC, DG, Pts   (ya vienen en orden de posición)
RAW = [
    ("Atlético Nacional", "NAL", "#22c55e", 19, 12, 4, 3, 38, 18, 20, 40),
    ("América", "AME", "#f43f5e", 19, 10, 6, 3, 31, 15, 16, 36),
    ("Deportivo Cali", "CAL", "#84cc16", 19, 9, 8, 2, 28, 12, 16, 35),
    ("Bucaramanga", "BUC", "#eab308", 19, 9, 8, 2, 31, 17, 14, 35),
    ("Santa Fe", "SFE", "#ef4444", 19, 10, 4, 5, 30, 18, 12, 34),
    ("Medellín", "MED", "#f97316", 19, 10, 2, 7, 29, 25, 4, 32),
    ("Millonarios", "MIL", "#60a5fa", 19, 7, 9, 3, 27, 16, 11, 30),
    ("Once Caldas", "ONC", "#e5e7eb", 19, 7, 7, 5, 23, 19, 4, 28),
    ("Tolima", "TOL", "#c084fc", 19, 7, 6, 6, 25, 23, 2, 27),
    ("Cúcuta", "CUC", "#f87171", 19, 8, 3, 8, 21, 26, -5, 27),
    ("Águilas Doradas", "AGU", "#fbbf24", 19, 6, 7, 6, 22, 22, 0, 25),
    ("Llaneros", "LLA", "#fb923c", 19, 7, 3, 9, 21, 24, -3, 24),
    ("Internacional de Bogotá", "INT", "#38bdf8", 19, 5, 8, 6, 25, 25, 0, 23),
    ("Junior", "JUN", "#fb7185", 19, 5, 7, 7, 26, 27, -1, 22),
    ("Boyacá Chicó", "BOY", "#a3e635", 19, 5, 5, 9, 15, 29, -14, 20),
    ("Alianza", "ALI", "#93c5fd", 19, 5, 3, 11, 18, 33, -15, 18),
    ("Deportivo Pereira", "PER", "#facc15", 19, 3, 8, 8, 16, 28, -12, 17),
    ("Pasto", "PAS", "#f59e0b", 19, 4, 3, 12, 13, 30, -17, 15),
    ("Jaguares", "JAG", "#94a3b8", 19, 3, 4, 12, 17, 37, -20, 13),
    ("Fortaleza", "FOR", "#e879f9", 19, 1, 9, 9, 17, 29, -12, 12),
]
KEYS = ["name", "code", "color", "pj", "g", "e", "p", "gf", "gc", "dg", "pts"]
TEAMS = [dict(zip(KEYS, r), pos=i + 1) for i, r in enumerate(RAW)]
QUALIFIED = TEAMS[:6]
SEED = {t["pos"]: t for t in QUALIFIED}

# Fechas (ajústalas cuando se confirmen)
WHEN = {
    "Q1": "Fecha por definir",
    "Q2": "Fecha por definir",
    "S1": "10 DIC · 19:30",
    "S2": "11 DIC · 20:00",
    "F": "20 DIC · 18:00",
}

# Ruta de cada cabeza de serie hasta la final
ROUTE = {
    1: {"S1", "F"},
    2: {"S2", "F"},
    3: {"Q1", "S2", "F"},
    5: {"Q1", "S2", "F"},
    4: {"Q2", "S1", "F"},
    6: {"Q2", "S1", "F"},
}

# ─────────────────────────────────────────────────────────────
# ESTILOS
# ─────────────────────────────────────────────────────────────
CSS = """
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;700&display=swap');
:root{--bg:#08090d;--panel:#0f1018;--line:#1d1f2e;--tx:#ececf3;--mut:#8b90a6;--y:#fcd116;--b:#2f5bd1;--r:#ce1126}
.stApp{background:var(--bg);color:var(--tx);font-family:'Inter',sans-serif}
header[data-testid="stHeader"],footer,#MainMenu,[data-testid="stToolbar"]{display:none!important}
.block-container{max-width:1180px;padding:0 1.5rem 4rem!important}
.flag{position:fixed;top:0;left:0;right:0;height:4px;z-index:999;background:linear-gradient(90deg,var(--y) 0 50%,var(--b) 50% 75%,var(--r) 75%)}
.mono{font-family:'JetBrains Mono',monospace;letter-spacing:.16em;text-transform:uppercase;font-size:.68rem;color:var(--mut)}
.disp{font-family:'Bebas Neue',sans-serif;font-weight:400;letter-spacing:.01em}

/* encabezado */
.top{display:flex;align-items:center;justify-content:space-between;padding:28px 0 18px}
.brand{display:flex;align-items:center;gap:14px}
.logo{height:46px;min-width:46px;display:flex;align-items:center;justify-content:center}
.logo img{height:46px;max-width:160px;object-fit:contain}
.logo.empty{width:46px;border:1.5px dashed #3a3d52;border-radius:6px;font:500 .5rem 'JetBrains Mono',monospace;letter-spacing:.14em;color:#5d6178}
.bn{font-family:'Bebas Neue',sans-serif;font-size:1.5rem;letter-spacing:.12em;color:#fff}
.tagbox{border:1px solid var(--line);padding:9px 14px;border-radius:4px}

/* pestañas */
div[data-baseweb="tab-list"]{gap:10px;border-bottom:1px solid var(--line)}
button[data-baseweb="tab"]{background:transparent;padding:14px 14px}
button[data-baseweb="tab"] p{font-family:'JetBrains Mono',monospace!important;letter-spacing:.16em;text-transform:uppercase;font-size:.74rem!important;color:var(--mut)!important}
button[data-baseweb="tab"][aria-selected="true"] p{color:var(--y)!important}
div[data-baseweb="tab-highlight"]{background:var(--y)!important}
div[data-baseweb="tab-border"]{display:none}

/* portada */
.hero{display:grid;grid-template-columns:1.25fr 1fr;gap:56px;align-items:center;padding:64px 0 36px}
.eyebrow{display:flex;align-items:center;gap:10px;margin-bottom:22px}
.dot{width:11px;height:11px;border-radius:50%;background:var(--y);box-shadow:0 0 0 3px rgba(252,209,22,.18)}
.big{font-family:'Bebas Neue',sans-serif;font-size:clamp(70px,11vw,128px);line-height:.9;margin:0;color:#fff}
.big span{color:var(--y);display:block}
.lead{font-size:1.12rem;line-height:1.7;color:#b4b8cb;max-width:520px;margin:26px 0 0}
.lead b{color:#fff}
.route{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:26px 28px}
.rs{position:relative;padding:0 0 26px 34px}
.rs:last-child{padding-bottom:0}
.rs::before{content:"";position:absolute;left:5px;top:20px;bottom:-4px;width:1px;background:var(--line)}
.rs:last-child::before{display:none}
.rs i{position:absolute;left:0;top:5px;width:11px;height:11px;border-radius:50%;border:1.5px solid #3a3d52;background:var(--bg)}
.rs.on i{background:var(--y);border-color:var(--y)}
.rs h4{font-family:'Bebas Neue',sans-serif;font-weight:400;font-size:1.65rem;letter-spacing:.02em;color:#fff;margin:0 0 4px}
.rules{display:grid;grid-template-columns:repeat(4,1fr);gap:14px;margin:10px 0 28px}
.rule{background:var(--panel);border:1px solid var(--line);border-radius:8px;padding:20px 20px 22px}
.rule .n{font-family:'Bebas Neue',sans-serif;font-size:2.7rem;line-height:1;color:var(--y)}
.rule p{margin:10px 0 0;color:#b4b8cb;font-size:.92rem;line-height:1.55}
.qrow{display:flex;flex-wrap:wrap;gap:22px;border-top:1px solid var(--line);padding-top:22px}
.q{display:flex;align-items:center;gap:10px}

/* escudos */
.chip{display:inline-flex;align-items:center;justify-content:center;width:32px;height:32px;border-radius:50%;font:700 .55rem 'JetBrains Mono',monospace;letter-spacing:.02em;color:var(--c);border:1px solid color-mix(in srgb,var(--c) 50%,transparent);background:color-mix(in srgb,var(--c) 14%,transparent);flex:none}
.chip.empty{border:1px dashed #2c2f42;background:none}

/* secciones */
.sechead{display:flex;align-items:flex-end;justify-content:space-between;flex-wrap:wrap;gap:12px;padding:44px 0 18px}
.sechead h2{font-family:'Bebas Neue',sans-serif;font-weight:400;font-size:clamp(44px,6vw,64px);line-height:1;margin:6px 0 0;color:#fff}
.sub{color:#9a9fb5;margin:0 0 22px;font-size:1rem}
.y{color:var(--y)}

/* tabla */
.tw{overflow-x:auto;border:1px solid var(--line);border-radius:8px;background:var(--panel)}
table.t{width:100%;border-collapse:collapse;min-width:640px}
.t th{font:500 .66rem 'JetBrains Mono',monospace;letter-spacing:.14em;text-transform:uppercase;color:var(--mut);text-align:center;padding:14px 8px;border-bottom:1px solid var(--line)}
.t th.l{text-align:left;padding-left:20px}
.t td{text-align:center;padding:11px 8px;border-bottom:1px solid #151725;font-variant-numeric:tabular-nums;color:#c9ccdb;font-size:.95rem}
.t td.club{text-align:left;padding-left:20px}
.t td.club div{display:flex;align-items:center;gap:14px}
.t td.pos{width:44px;color:var(--mut);font-family:'JetBrains Mono',monospace}
.t td.pts{font-weight:700;color:var(--y);font-size:1.05rem}
.t td .cn{color:#fff;font-weight:600}
.t tr.sf td:first-child{box-shadow:inset 3px 0 0 var(--y)}
.t tr.qf td:first-child{box-shadow:inset 3px 0 0 var(--b)}
.t tr.cut td{border-bottom:1px dashed #5b4c10}
.t tr.out td{opacity:.62}
.t tr:hover td{background:#13141f}
.legend{display:flex;gap:26px;flex-wrap:wrap;margin-top:16px}
.legend span{display:flex;align-items:center;gap:9px}
.legend i{width:12px;height:12px;border-radius:2px;display:inline-block}

/* llave */
.bracket{display:grid;grid-template-columns:repeat(3,1fr);gap:28px;margin:8px 0 8px}
.colh{display:flex;justify-content:space-between;align-items:baseline;border-bottom:1px solid var(--line);padding-bottom:10px;margin-bottom:16px}
.colh h3{font-family:'Bebas Neue',sans-serif;font-weight:400;font-size:1.7rem;letter-spacing:.04em;color:#fff;margin:0}
.stack{display:flex;flex-direction:column;gap:18px}
.card{background:var(--panel);border:1px solid var(--line);border-radius:6px;transition:opacity .25s,border-color .25s,box-shadow .25s}
.card.dim{opacity:.32}
.card.hl{border-color:var(--y);box-shadow:0 0 0 1px rgba(252,209,22,.28),0 8px 30px rgba(252,209,22,.06)}
.ch,.cf{display:flex;justify-content:space-between;gap:10px;padding:10px 16px;font:500 .64rem 'JetBrains Mono',monospace;letter-spacing:.14em;text-transform:uppercase;color:var(--mut)}
.ch{border-bottom:1px solid var(--line)}
.cf{border-top:1px solid var(--line)}
.s-y{color:var(--y)}.s-b{color:#5b86f0}.s-m{color:var(--mut)}
.tm{display:flex;align-items:center;gap:12px;padding:12px 16px}
.tm + .tm{border-top:1px solid var(--line)}
.tm .nm{flex:1;font-weight:600;color:#e6e8f2}
.tm .sc{font:700 1.15rem 'JetBrains Mono',monospace;color:#fff}
.tm.win .nm{color:#fff}
.tm.lose{opacity:.5}
.tm.ph .nm{color:#6e7390;font-weight:500}
.tm.sel{background:rgba(252,209,22,.1)}
.fin{padding:18px 16px 4px;display:flex;align-items:center;gap:14px}
.trophy{width:44px;height:44px;border-radius:50%;background:rgba(252,209,22,.12);display:flex;align-items:center;justify-content:center;flex:none}
.fin h4{font-family:'Bebas Neue',sans-serif;font-weight:400;font-size:1.6rem;margin:0;color:#fff;letter-spacing:.03em}
.slots{padding:12px 16px 16px;display:flex;flex-direction:column;gap:10px}
.slot{display:flex;align-items:center;gap:12px;padding:14px;border:1px dashed #2c2f42;border-radius:4px}
.slot.on{border:1px solid var(--line);border-style:solid;padding:0}
.slot.on .tm{width:100%;padding:12px 14px}
.champ{margin:0 16px 16px;padding:14px;text-align:center;background:var(--y);color:#111;border-radius:4px;font-family:'Bebas Neue',sans-serif;font-size:1.5rem;letter-spacing:.06em}

/* simulador */
.simlbl{font:500 .66rem 'JetBrains Mono',monospace;letter-spacing:.14em;text-transform:uppercase;color:var(--mut);margin:22px 0 6px}
.simt{display:flex;align-items:center;gap:10px;font-weight:600;color:#fff}
.simt.r{justify-content:flex-end}
div[data-testid="stNumberInput"] input{text-align:center;font-family:'JetBrains Mono',monospace;font-weight:700}

@media(max-width:900px){
 .hero{grid-template-columns:1fr;gap:32px;padding-top:36px}
 .rules{grid-template-columns:1fr 1fr}
 .bracket{grid-template-columns:1fr}
}
"""


def H(s: str) -> str:
    """Compacta HTML en una sola línea (evita que Markdown lo interprete como código)."""
    return "".join(line.strip() for line in s.splitlines())


def chip(team) -> str:
    if team is None:
        return '<span class="chip empty"></span>'
    return f'<span class="chip" style="--c:{team["color"]}">{team["code"]}</span>'


def logo_html() -> str:
    mimes = {".png": "image/png", ".jpg": "image/jpeg", ".jpeg": "image/jpeg",
             ".webp": "image/webp", ".svg": "image/svg+xml"}
    for folder in (BASE, BASE / "assets"):
      for ext, mime in mimes.items():
        p = folder / f"logo{ext}"
        if p.exists():
            b64 = base64.b64encode(p.read_bytes()).decode()
            return f'<div class="logo"><img src="data:{mime};base64,{b64}" alt="Liga BetPlay"></div>'
    # Espacio reservado para tu imagen
    return '<div class="logo empty">LOGO</div>'


# ─────────────────────────────────────────────────────────────
# LÓGICA DE LA LLAVE
# ─────────────────────────────────────────────────────────────
def bracket_document() -> str:
    """Llave 100 % en el navegador: clic en un equipo = gana y avanza a la siguiente ronda."""
    data = {
        "teams": [{k: tm[k] for k in ("code", "name", "color", "pts", "pos")} for tm in QUALIFIED],
        "when": WHEN,
    }
    extra = """
    body{margin:0;background:#08090d;font-family:'Inter',sans-serif;color:#ececf3}
    .bracket{min-width:860px;grid-template-columns:repeat(3,1fr)!important}
    .topbar{display:flex;justify-content:space-between;align-items:center;gap:12px;margin:4px 0 18px}
    .hint{color:#8b90a6}.hint.on{color:#fcd116}
    .reset{background:none;border:1px solid #1d1f2e;border-radius:4px;padding:8px 12px;cursor:pointer;color:#8b90a6}
    .reset:hover{color:#fcd116;border-color:#fcd116}
    .tm.pick{cursor:pointer;outline:none}
    .tm.pick:hover,.tm.pick:focus-visible{background:#171926}
    .tm.win{background:rgba(252,209,22,.1)}
    .tm.win .nm{color:#fcd116}
    .tm.lose{opacity:.45}
    .tm.pop{animation:pop .9s ease-out}
    @keyframes pop{0%{background:rgba(252,209,22,.45)}100%{background:transparent}}
    @media (prefers-reduced-motion:reduce){.tm.pop{animation:none}}
    """
    script = """
    const DATA = __DATA__;
    const T = DATA.teams, WHEN = DATA.when, BY = {};
    T.forEach(t => BY[t.code] = t);
    const W = {Q1:null, Q2:null, S1:null, S2:null, F:null};
    const NEXT = {Q1:'S2', Q2:'S1', S1:'F', S2:'F'};
    const PH = {S1:['','Ganador cuarto 2'], S2:['','Ganador cuarto 1'], F:['Ganador semifinal 1','Ganador semifinal 2']};
    const CHECK = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="#fcd116" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>';
    const TROPHY = '<svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="#fcd116" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M8 21h8M12 17v4M7 4h10v5a5 5 0 0 1-10 0V4z"/><path d="M17 5h3v2a3 3 0 0 1-3 3M7 5H4v2a3 3 0 0 0 3 3"/></svg>';
    let last = null;
    const app = document.getElementById('app'), hint = document.getElementById('hint');
    const tm = c => c ? BY[c] : null;
    const chip = t => t ? `<span class="chip" style="--c:${t.color}">${t.code}</span>` : '<span class="chip empty"></span>';

    function slots(m){
      if (m === 'Q1') return [T[2], T[4]];
      if (m === 'Q2') return [T[3], T[5]];
      if (m === 'S1') return [T[0], tm(W.Q2)];
      if (m === 'S2') return [T[1], tm(W.Q1)];
      return [tm(W.S1), tm(W.S2)];
    }
    function ordered(m){
      const s = slots(m);
      if (s[0] && s[1]) return s.slice().sort((x, y) => y.pts - x.pts || x.pos - y.pos);
      return s;
    }
    function clean(){
      let changed = true;
      while (changed){
        changed = false;
        for (const m of ['S1','S2','F']){
          if (W[m] && !slots(m).some(t => t && t.code === W[m])){ W[m] = null; changed = true; }
        }
      }
    }
    function row(m, t, ph, both){
      if (!t) return `<div class="tm ph">${chip(null)}<span class="nm">${ph}</span><span class="sc">–</span></div>`;
      const w = W[m];
      let cls = 'tm';
      if (both) cls += ' pick';
      if (w) cls += (w === t.code) ? ' win' : ' lose';
      if (last && last.m === m && last.c === t.code) cls += ' pop';
      const sc = !w ? '–' : (w === t.code ? CHECK : '');
      const a11y = both ? ' role="button" tabindex="0"' : '';
      return `<div class="${cls}" data-m="${m}" data-team="${t.code}"${a11y}>${chip(t)}<span class="nm">${t.name}</span><span class="sc">${sc}</span></div>`;
    }
    function card(m, label){
      const o = ordered(m), both = !!(o[0] && o[1]), ph = PH[m] || ['',''];
      const st = W[m] ? ['Finalizado','s-y'] : both ? ['Por jugar','s-b'] : ['Por definir','s-m'];
      const local = (o[0] && (both || m === 'S1' || m === 'S2')) ? `Local: ${o[0].name}` : 'Local por definir';
      return `<div class="card"><div class="ch"><span>${label}</span><span class="${st[1]}">${st[0]}</span></div>`
        + row(m, o[0], ph[0], both) + row(m, o[1], ph[1], both)
        + `<div class="cf"><span>${WHEN[m]}</span><span>${local}</span></div></div>`;
    }
    function finalCard(){
      const o = ordered('F'), both = !!(o[0] && o[1]), ph = PH.F;
      const slot = (t, p) => t ? `<div class="slot on">${row('F', t, p, both)}</div>`
        : `<div class="slot">${chip(null)}<span class="mono">${p}</span></div>`;
      const champ = W.F ? `<div class="champ">Campeón · ${BY[W.F].name}</div>` : '';
      const st = W.F ? ['Finalizado','s-y'] : both ? ['Por jugar','s-b'] : ['Por definir','s-m'];
      return `<div class="card"><div class="fin"><div class="trophy">${TROPHY}</div><div><h4>Gran final</h4>`
        + `<div class="mono" style="margin-top:4px">${WHEN.F}</div></div></div>`
        + `<div class="slots">${slot(o[0], ph[0])}${slot(o[1], ph[1])}</div>${champ}`
        + `<div class="cf"><span class="${st[1]}">${st[0]}</span><span>Sede por confirmar</span></div></div>`;
    }
    function render(){
      clean();
      app.innerHTML = `<div class="bracket">`
        + `<div><div class="colh"><h3>Cuartos</h3><span class="mono">3.º al 6.º</span></div><div class="stack">${card('Q1','Cuarto 1')}${card('Q2','Cuarto 2')}</div></div>`
        + `<div><div class="colh"><h3>Semifinales</h3><span class="mono">1.º y 2.º esperan</span></div><div class="stack">${card('S1','Semifinal 1')}${card('S2','Semifinal 2')}</div></div>`
        + `<div><div class="colh"><h3>Final</h3><span class="mono">Título en juego</span></div><div class="stack">${finalCard()}</div></div></div>`;
      hint.textContent = W.F ? `Campeón: ${BY[W.F].name}` : 'Toca el equipo que gana cada partido para avanzarlo a la siguiente ronda';
      hint.classList.toggle('on', !!W.F);
    }
    document.addEventListener('click', e => {
      if (e.target.closest('#reset')){ Object.keys(W).forEach(k => W[k] = null); last = null; render(); return; }
      const r = e.target.closest('.tm.pick');
      if (!r) return;
      const m = r.dataset.m, c = r.dataset.team;
      if (W[m] === c){ W[m] = null; last = null; }
      else { W[m] = c; last = NEXT[m] ? {m: NEXT[m], c: c} : null; }
      render();
    });
    document.addEventListener('keydown', e => {
      if (e.key !== 'Enter' && e.key !== ' ') return;
      const r = e.target.closest && e.target.closest('.tm.pick');
      if (r){ e.preventDefault(); r.click(); }
    });
    render();
    """.replace("__DATA__", json.dumps(data, ensure_ascii=False))
    body = ('<div class="topbar"><span class="mono hint" id="hint"></span>'
            '<button class="reset mono" id="reset" type="button">Reiniciar</button></div><div id="app"></div>')
    return f"<style>{H(CSS)}{H(extra)}</style>{body}<script>{script}</script>"


# ─────────────────────────────────────────────────────────────
# INTERFAZ
# ─────────────────────────────────────────────────────────────
st.markdown(f"<style>{H(CSS)}</style>", unsafe_allow_html=True)
st.markdown('<div class="flag"></div>', unsafe_allow_html=True)
st.markdown(H(f"""
<div class="top">
  <div class="brand">{logo_html()}<span class="bn">Liga BetPlay</span></div>
  <span class="mono tagbox">Fase final 2026</span>
</div>"""), unsafe_allow_html=True)

tab_portada, tab_tabla, tab_llave = st.tabs(["Portada", "Tabla", "Llave"])

# ───────────── PORTADA ─────────────
with tab_portada:
    chips = "".join(f'<div class="q">{chip(t)}<span class="mono">{t["pos"]}.º {t["name"]}</span></div>'
                    for t in QUALIFIED)
    st.markdown(H(f"""
    <div class="hero">
      <div>
        <div class="eyebrow"><span class="dot"></span><span class="mono">Fase final 2026 · Colombia</span></div>
        <h1 class="big">Formato<span>De Liga</span></h1>
        <p class="lead">Seis clasificados, una sola llave. El <b>1.º</b> y el <b>2.º</b> esperan en
        semifinales; del <b>3.º</b> al <b>6.º</b> se juegan los cuartos.</p>
      </div>
      <div class="route">
        <div class="mono" style="margin-bottom:22px">Ruta al título</div>
        <div class="rs on"><i></i><h4>Cuartos de final</h4><div class="mono">3.º vs 5.º · 4.º vs 6.º</div></div>
        <div class="rs"><i></i><h4>Semifinales</h4><div class="mono">10 y 11 de diciembre</div></div>
        <div class="rs"><i></i><h4>Gran final</h4><div class="mono">20 de diciembre</div></div>
      </div>
    </div>
    <div class="rules">
      <div class="rule"><div class="n">6</div><p>equipos clasifican a la fase final.</p></div>
      <div class="rule"><div class="n">1.º y 2.º</div><p>pasan directo a las semifinales.</p></div>
      <div class="rule"><div class="n">3.º – 6.º</div><p>juegan cuartos de final: el 3.º con el 5.º y el 4.º con el 6.º.</p></div>
      <div class="rule"><div class="n">Local</div><p>el equipo con más puntos siempre define de local.</p></div>
    </div>
    <div class="qrow">{chips}</div>
    """), unsafe_allow_html=True)

# ───────────── TABLA ─────────────
with tab_tabla:
    rows = ""
    for t in TEAMS:
        cls = "sf" if t["pos"] <= 2 else "qf" if t["pos"] <= 6 else "out"
        if t["pos"] == 6:
            cls += " cut"
        rows += H(f"""
        <tr class="{cls}">
          <td class="pos">{t["pos"]}</td>
          <td class="club"><div>{chip(t)}<span class="cn">{t["name"]}</span></div></td>
          <td>{t["pj"]}</td><td>{t["g"]}</td><td>{t["e"]}</td><td>{t["p"]}</td>
          <td>{t["gf"]}</td><td>{t["gc"]}</td><td>{t["dg"]}</td><td class="pts">{t["pts"]}</td>
        </tr>""")
    st.markdown(H(f"""
    <div class="sechead"><div><span class="mono y">Posiciones</span><h2>Tabla de posiciones</h2></div>
      <span class="mono">20 equipos · 19 fechas</span></div>
    <div class="tw"><table class="t">
      <thead><tr><th></th><th class="l">Club</th><th>PJ</th><th>G</th><th>E</th><th>P</th>
      <th>GF</th><th>GC</th><th>DG</th><th>Pts</th></tr></thead>
      <tbody>{rows}</tbody>
    </table></div>
    <div class="legend">
      <span class="mono"><i style="background:var(--y)"></i>1.º–2.º · Semifinales directas</span>
      <span class="mono"><i style="background:var(--b)"></i>3.º–6.º · Cuartos de final</span>
    </div>
    """), unsafe_allow_html=True)

# ───────────── LLAVE ─────────────
with tab_llave:
    st.markdown(H("""
    <div class="sechead"><div><span class="mono y">La llave</span><h2>Camino al título</h2></div>
      <span class="mono y">6 equipos · 5 partidos</span></div>
    """), unsafe_allow_html=True)
    doc = bracket_document()
    if hasattr(st, "iframe"):          # Streamlit recientes
        st.iframe(doc, height=660)
    else:                              # versiones anteriores
        components.html(doc, height=660, scrolling=True)
