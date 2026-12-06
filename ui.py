"""Visual design system for the Streamlit app.

Pure HTML/CSS components (no JS, no external UI libraries): a 3D animated hero,
glass panels, a HUD camera frame with a scanning line, 3D-tilt metric tiles,
a risk gauge, hazard cards and more. All model-generated text is HTML-escaped
before it is rendered.
"""

from __future__ import annotations

import base64
import html
import json

import streamlit as st

SEVERITY_COLOR = {"low": "#34D399", "medium": "#FBBF24", "high": "#FB923C", "critical": "#F43F5E"}
SEVERITY_PCT = {"low": 25, "medium": 50, "high": 75, "critical": 100}
URGENCY_COLOR = {"info": "#60A5FA", "service_soon": "#FBBF24", "stop_safely_now": "#F43F5E"}
LAMP_COLOR = {"red": "#F43F5E", "amber": "#FBBF24", "green": "#34D399", "blue": "#60A5FA", "white": "#E5E9F5"}
LIGHT_COLOR = {"red": "#F43F5E", "yellow": "#FBBF24", "green": "#34D399"}
DRIVER_COLOR = {"attentive": "#34D399", "distracted": "#FB923C", "drowsy": "#F43F5E"}
CATEGORY_ICON = {
    "vehicle": "🚗", "pedestrian": "🚶", "cyclist": "🚴", "traffic_sign": "🛑", "traffic_light": "🚦",
    "road_marking": "🛣️", "obstacle": "🚧", "animal": "🦌", "other": "◆",
}
RELEVANCE_LEVEL = {"low": 1, "medium": 2, "high": 3}


def esc(value) -> str:
    return html.escape(str(value), quote=True)


def nice(value: str) -> str:
    return esc(str(value).replace("_", " "))


def render(markup: str) -> None:
    st.html(markup)


# --------------------------------------------------------------------------- #
# Theme
# --------------------------------------------------------------------------- #
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400;500;600;700&family=JetBrains+Mono:wght@400;600&display=swap');

:root {
  --bg: #05070F; --text: #E5E9F5; --muted: #8B95B0; --border: rgba(130,160,255,.14);
  --cyan: #22D3EE; --violet: #A78BFA; --pink: #F472B6; --green: #34D399;
  --mono: 'JetBrains Mono', ui-monospace, monospace;
}
.stApp {
  font-family: 'Space Grotesk', system-ui, sans-serif; color: var(--text);
  background:
    radial-gradient(1100px 600px at 8% -10%, rgba(124,58,237,.20), transparent 60%),
    radial-gradient(900px 520px at 100% 0%, rgba(34,211,238,.13), transparent 60%),
    radial-gradient(800px 500px at 50% 110%, rgba(219,39,119,.10), transparent 60%),
    var(--bg);
}
.stApp::before {
  content: ""; position: fixed; inset: 0; pointer-events: none; z-index: 0;
  background-image: linear-gradient(rgba(255,255,255,.028) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(255,255,255,.028) 1px, transparent 1px);
  background-size: 46px 46px;
  -webkit-mask-image: radial-gradient(ellipse at 50% 30%, #000 30%, transparent 80%);
          mask-image: radial-gradient(ellipse at 50% 30%, #000 30%, transparent 80%);
}
header[data-testid="stHeader"] { background: transparent; }
.block-container { padding-top: 1.4rem; max-width: 1440px; }
h1, h2, h3, h4 { font-family: 'Space Grotesk', system-ui, sans-serif; letter-spacing: -.01em; }

/* ---------- sidebar ---------- */
[data-testid="stSidebar"] {
  background: linear-gradient(180deg, rgba(14,20,40,.96), rgba(7,9,20,.98));
  border-right: 1px solid var(--border);
}
[data-testid="stSidebar"] label p { color: var(--muted); font-size: .78rem; letter-spacing: .08em; text-transform: uppercase; font-family: var(--mono); }

/* ---------- inputs ---------- */
[data-baseweb="input"], [data-baseweb="select"] > div, [data-baseweb="base-input"] {
  background: rgba(255,255,255,.035) !important; border-radius: 12px !important; border-color: var(--border) !important;
}
[data-testid="stFileUploaderDropzone"] {
  background: linear-gradient(135deg, rgba(34,211,238,.05), rgba(167,139,250,.05));
  border: 1.5px dashed rgba(34,211,238,.38); border-radius: 18px; transition: all .25s ease;
}
[data-testid="stFileUploaderDropzone"]:hover { border-color: var(--violet); box-shadow: 0 0 40px -12px rgba(167,139,250,.7); }

/* ---------- buttons ---------- */
.stButton > button, .stDownloadButton > button {
  border-radius: 12px; border: 1px solid var(--border); background: rgba(255,255,255,.035);
  color: var(--text); font-weight: 600; transition: all .22s ease;
}
.stButton > button:hover, .stDownloadButton > button:hover {
  border-color: var(--cyan); color: #fff; transform: translateY(-1px);
  box-shadow: 0 0 0 1px rgba(34,211,238,.3), 0 12px 30px -12px rgba(34,211,238,.6);
}
[data-testid="stBaseButton-primary"] {
  background: linear-gradient(120deg, #06B6D4, #7C3AED 50%, #DB2777, #7C3AED, #06B6D4) !important;
  background-size: 300% 100% !important; animation: shimmer 8s linear infinite;
  border: none !important; color: #fff !important; letter-spacing: .02em;
  box-shadow: 0 12px 34px -10px rgba(124,58,237,.8), inset 0 1px 0 rgba(255,255,255,.25) !important;
}
[data-testid="stBaseButton-primary"]:hover { transform: translateY(-2px) scale(1.01); filter: brightness(1.12); }
@keyframes shimmer { to { background-position: 300% 0; } }

/* ---------- tabs ---------- */
.stTabs [data-baseweb="tab-list"] {
  gap: 6px; padding: 6px; border-radius: 18px; overflow-x: auto;
  background: rgba(13,19,38,.7); border: 1px solid var(--border); backdrop-filter: blur(12px);
}
.stTabs [data-baseweb="tab"] {
  height: 44px; padding: 0 16px; border-radius: 13px; background: transparent;
  color: var(--muted); font-weight: 600; transition: all .25s ease; white-space: nowrap;
}
.stTabs [data-baseweb="tab"]:hover { color: #fff; background: rgba(255,255,255,.04); }
.stTabs [aria-selected="true"] {
  color: #fff !important;
  background: linear-gradient(135deg, rgba(34,211,238,.20), rgba(167,139,250,.26)) !important;
  box-shadow: inset 0 0 0 1px rgba(167,139,250,.5), 0 10px 26px -10px rgba(124,58,237,.8);
}
.stTabs [data-baseweb="tab-highlight"], .stTabs [data-baseweb="tab-border"] { display: none; }
.stTabs [data-baseweb="tab-panel"] { padding-top: 1.1rem; }

/* ---------- chat ---------- */
[data-testid="stChatMessage"] {
  background: rgba(17,24,45,.6); border: 1px solid var(--border); border-radius: 18px; backdrop-filter: blur(10px);
}
[data-testid="stChatInput"] { border-radius: 18px; }
[data-testid="stChatInput"] > div { border-color: rgba(167,139,250,.45) !important; box-shadow: 0 0 34px -12px rgba(124,58,237,.8); }
[data-testid="stBottomBlockContainer"] { background: linear-gradient(0deg, var(--bg) 60%, transparent); }

/* ---------- generic ---------- */
.glass {
  position: relative; padding: 20px 22px; border-radius: 20px; margin-bottom: 14px;
  background: linear-gradient(160deg, rgba(255,255,255,.055), rgba(255,255,255,.012));
  border: 1px solid var(--border); backdrop-filter: blur(14px);
  box-shadow: 0 24px 60px -30px rgba(0,0,0,.8), inset 0 1px 0 rgba(255,255,255,.05);
}
.label { font: 600 .68rem var(--mono); letter-spacing: .14em; text-transform: uppercase; color: var(--muted); }
.muted { color: var(--muted); }
.mono { font-family: var(--mono); }
.chip {
  display: inline-flex; align-items: center; gap: 6px; padding: 6px 12px; margin: 0 6px 8px 0;
  border-radius: 999px; font-size: .82rem; background: rgba(255,255,255,.045); border: 1px solid var(--border);
  transition: all .2s ease;
}
.chip:hover { border-color: rgba(34,211,238,.5); background: rgba(34,211,238,.08); }
.chip.code { font-family: var(--mono); color: #A5F3FC; }
.pill {
  display: inline-block; font: 600 .66rem var(--mono); padding: 3px 9px; border-radius: 999px;
  letter-spacing: .08em; text-transform: uppercase; white-space: nowrap; color: var(--c);
  background: color-mix(in srgb, var(--c) 16%, transparent); border: 1px solid color-mix(in srgb, var(--c) 45%, transparent);
}
.dot { display: inline-block; width: 9px; height: 9px; border-radius: 50%; background: var(--c); box-shadow: 0 0 10px var(--c); }
.dot.pulse { animation: pulse 1.8s ease-in-out infinite; }
@keyframes pulse { 0%,100% { opacity: 1; transform: scale(1); } 50% { opacity: .45; transform: scale(.8); } }

/* ---------- hero ---------- */
.hero {
  position: relative; overflow: hidden; border-radius: 26px; padding: 44px 48px 52px; min-height: 270px;
  background: linear-gradient(180deg, #0A1024 0%, #120B2C 62%, #1C0B2F 100%);
  border: 1px solid rgba(167,139,250,.22);
  box-shadow: 0 40px 90px -30px rgba(124,58,237,.55), inset 0 1px 0 rgba(255,255,255,.07);
}
.hero-sun {
  position: absolute; right: 9%; top: 6%; width: 260px; height: 260px; border-radius: 50%;
  background: radial-gradient(circle, rgba(244,114,182,.55), rgba(124,58,237,.25) 45%, transparent 70%);
  filter: blur(8px);
}
.hero-floor {
  position: absolute; left: -40%; right: -40%; bottom: 0; height: 64%; opacity: .55;
  background-image: linear-gradient(rgba(34,211,238,.55) 1px, transparent 1px),
                    linear-gradient(90deg, rgba(167,139,250,.5) 1px, transparent 1px);
  background-size: 58px 58px; transform-origin: 50% 100%; transform: perspective(240px) rotateX(58deg);
  animation: floor 1.4s linear infinite;
  -webkit-mask-image: linear-gradient(to top, #000 0%, transparent 88%); mask-image: linear-gradient(to top, #000 0%, transparent 88%);
}
@keyframes floor { to { background-position: 0 58px; } }
.hero-content { position: relative; z-index: 2; max-width: 640px; }
.eyebrow { display: inline-flex; align-items: center; gap: 10px; padding: 6px 14px; border-radius: 999px;
  font: 600 .7rem var(--mono); letter-spacing: .16em; color: #A5F3FC;
  background: rgba(34,211,238,.08); border: 1px solid rgba(34,211,238,.3); }
.hero h1 {
  margin: 18px 0 10px; font-size: clamp(2.1rem, 4.2vw, 3.5rem); line-height: 1.04; font-weight: 700; letter-spacing: -.03em;
  background: linear-gradient(92deg, #FFFFFF 0%, #A5F3FC 38%, #C4B5FD 68%, #F9A8D4 100%);
  -webkit-background-clip: text; background-clip: text; color: transparent;
}
.hero p { color: #B9C2DA; font-size: 1.05rem; line-height: 1.6; margin: 0 0 18px; }
.hero .chip { background: rgba(10,14,30,.6); }

/* 3D sensor orb */
.orb-wrap { position: absolute; right: 7%; top: 50%; width: 210px; height: 210px; margin-top: -105px; perspective: 900px; z-index: 1; }
.orb { position: absolute; inset: 0; transform-style: preserve-3d; animation: orbspin 18s linear infinite; }
.ring { position: absolute; inset: 0; border-radius: 50%; border: 1.5px solid rgba(34,211,238,.6);
  box-shadow: 0 0 14px rgba(34,211,238,.28), inset 0 0 14px rgba(34,211,238,.14); }
.ring.lat { border-color: rgba(196,181,253,.6); box-shadow: 0 0 14px rgba(167,139,250,.3); }
.orb-core { position: absolute; inset: 37%; border-radius: 50%;
  background: radial-gradient(circle at 35% 30%, #fff, #67E8F9 30%, #7C3AED 72%, #3B0764);
  box-shadow: 0 0 40px rgba(34,211,238,.9), 0 0 100px rgba(124,58,237,.8); animation: pulse 2.6s ease-in-out infinite; }
.orb-shadow { position: absolute; left: 15%; right: 15%; bottom: -34px; height: 18px; border-radius: 50%;
  background: radial-gradient(ellipse, rgba(34,211,238,.45), transparent 70%); filter: blur(6px); }
@keyframes orbspin { from { transform: rotateX(-22deg) rotateY(0deg); } to { transform: rotateX(-22deg) rotateY(360deg); } }
@media (max-width: 1100px) { .orb-wrap, .hero-sun { display: none; } .hero-content { max-width: 100%; } }

/* ---------- tiles ---------- */
.tiles { display: grid; grid-template-columns: repeat(auto-fit, minmax(150px, 1fr)); gap: 12px; margin: 16px 0; }
.tile {
  position: relative; overflow: hidden; padding: 16px 18px; border-radius: 18px;
  background: linear-gradient(160deg, rgba(255,255,255,.065), rgba(255,255,255,.012));
  border: 1px solid var(--border); transform-style: preserve-3d;
  transition: transform .45s cubic-bezier(.2,.8,.2,1), box-shadow .45s ease, border-color .45s ease;
}
.tile::before { content: ""; position: absolute; inset: 0 0 auto 0; height: 2px;
  background: linear-gradient(90deg, transparent, var(--accent, #22D3EE), transparent); }
.tile::after { content: ""; position: absolute; width: 120px; height: 120px; right: -40px; top: -40px; border-radius: 50%;
  background: radial-gradient(circle, color-mix(in srgb, var(--accent, #22D3EE) 35%, transparent), transparent 70%); }
.tile:hover { transform: perspective(700px) rotateX(9deg) rotateY(-9deg) translateY(-5px);
  border-color: color-mix(in srgb, var(--accent, #22D3EE) 50%, transparent);
  box-shadow: 0 26px 46px -22px var(--accent, #22D3EE); }
.tile-value { position: relative; font-size: 1.55rem; font-weight: 700; color: #fff; margin-top: 6px; display: flex; align-items: center; gap: 10px; text-transform: capitalize; }
.tile-sub { position: relative; color: var(--muted); font-size: .8rem; margin-top: 2px; }

/* ---------- section headers ---------- */
.sec { display: flex; align-items: center; gap: 14px; margin: 6px 0 14px; }
.sec-n { font: 700 .8rem var(--mono); color: var(--cyan); padding: 7px 10px; border-radius: 10px;
  background: rgba(34,211,238,.08); border: 1px solid rgba(34,211,238,.3); }
.sec-t { font-size: 1.15rem; font-weight: 700; color: #fff; }
.sec-d { color: var(--muted); font-size: .86rem; }

/* ---------- HUD camera frame ---------- */
.hud { position: relative; border-radius: 20px; overflow: hidden; background: #000;
  border: 1px solid rgba(34,211,238,.3);
  box-shadow: 0 34px 70px -28px rgba(34,211,238,.45), 0 0 0 6px rgba(34,211,238,.04);
  transform: perspective(1400px) rotateY(-5deg) rotateX(3deg); transition: transform .7s cubic-bezier(.2,.8,.2,1); }
.hud:hover { transform: perspective(1400px) rotateY(0) rotateX(0); }
.hud img { display: block; width: 100%; height: auto; }
.hud-grid { position: absolute; inset: 0; pointer-events: none; opacity: .14;
  background-image: linear-gradient(rgba(34,211,238,1) 1px, transparent 1px), linear-gradient(90deg, rgba(34,211,238,1) 1px, transparent 1px);
  background-size: 40px 40px; }
.hud-scan { position: absolute; left: 0; right: 0; height: 90px; top: -90px; pointer-events: none;
  background: linear-gradient(180deg, transparent, rgba(34,211,238,.25) 85%, rgba(165,243,252,.9) 100%);
  animation: scan 3.4s cubic-bezier(.5,0,.5,1) infinite; mix-blend-mode: screen; }
@keyframes scan { to { top: 100%; } }
.hud .c { position: absolute; width: 26px; height: 26px; border: 2px solid var(--cyan); filter: drop-shadow(0 0 6px var(--cyan)); }
.hud .tl { top: 12px; left: 12px; border-right: 0; border-bottom: 0; border-top-left-radius: 8px; }
.hud .tr { top: 12px; right: 12px; border-left: 0; border-bottom: 0; border-top-right-radius: 8px; }
.hud .bl { bottom: 12px; left: 12px; border-right: 0; border-top: 0; border-bottom-left-radius: 8px; }
.hud .br { bottom: 12px; right: 12px; border-left: 0; border-top: 0; border-bottom-right-radius: 8px; }
.hud-tag { position: absolute; font: 600 .66rem var(--mono); letter-spacing: .12em; color: #A5F3FC;
  background: rgba(2,6,16,.65); padding: 4px 9px; border-radius: 7px; border: 1px solid rgba(34,211,238,.25); backdrop-filter: blur(4px); }
.hud-tag.tl-tag { top: 18px; left: 46px; }
.hud-tag.tr-tag { top: 18px; right: 46px; color: #FDA4AF; border-color: rgba(244,63,94,.35); }
.hud-tag.bl-tag { bottom: 18px; left: 46px; }
.hud-empty { aspect-ratio: 16/10; display: grid; place-items: center; text-align: center;
  background: repeating-linear-gradient(0deg, rgba(255,255,255,.025) 0 2px, transparent 2px 4px),
              radial-gradient(ellipse at center, #0B1430, #02040A 75%); }
.hud-empty .big { font: 700 1.5rem var(--mono); letter-spacing: .4em; color: rgba(165,243,252,.8); text-shadow: 0 0 18px rgba(34,211,238,.8); animation: flicker 3s infinite; }
@keyframes flicker { 0%,100% { opacity: 1; } 92% { opacity: 1; } 94% { opacity: .3; } 96% { opacity: .9; } 97% { opacity: .4; } }

/* ---------- feature cards ---------- */
.features { display: grid; grid-template-columns: repeat(auto-fit, minmax(220px, 1fr)); gap: 14px; }
.feature { padding: 20px; border-radius: 20px; background: linear-gradient(160deg, rgba(255,255,255,.06), rgba(255,255,255,.012));
  border: 1px solid var(--border); transition: transform .45s cubic-bezier(.2,.8,.2,1), box-shadow .45s, border-color .45s; }
.feature:hover { transform: perspective(800px) rotateX(7deg) rotateY(7deg) translateY(-6px); border-color: rgba(167,139,250,.5);
  box-shadow: 0 28px 50px -24px rgba(124,58,237,.9); }
.feature .ic { width: 46px; height: 46px; border-radius: 14px; display: grid; place-items: center; font-size: 1.35rem; margin-bottom: 12px;
  background: linear-gradient(135deg, rgba(34,211,238,.2), rgba(167,139,250,.25)); border: 1px solid rgba(167,139,250,.35);
  box-shadow: 0 10px 24px -10px rgba(124,58,237,.9); }
.feature .t { font-weight: 700; color: #fff; margin-bottom: 4px; }
.feature .d { color: var(--muted); font-size: .86rem; line-height: 1.5; }

/* ---------- risk gauge ---------- */
.risk { display: flex; gap: 22px; align-items: center; flex-wrap: wrap; }
.gauge { flex: none; width: 158px; height: 158px; border-radius: 50%; display: grid; place-items: center;
  background: conic-gradient(from 220deg, var(--c) calc(var(--pct) * 0.78%), rgba(255,255,255,.07) 0 78%, transparent 0);
  filter: drop-shadow(0 0 22px color-mix(in srgb, var(--c) 60%, transparent)); animation: gaugein .9s cubic-bezier(.2,.8,.2,1); }
.gauge-in { width: 124px; height: 124px; border-radius: 50%; display: grid; place-items: center; text-align: center;
  background: radial-gradient(circle at 50% 35%, #131B36, #070A16); box-shadow: inset 0 0 22px rgba(0,0,0,.7); }
.gauge-v { font-size: 1.5rem; font-weight: 700; color: var(--c); text-transform: uppercase; letter-spacing: .04em; }
@keyframes gaugein { from { transform: rotate(-90deg) scale(.7); opacity: 0; } }
.risk .tiles { flex: 1; margin: 0; grid-template-columns: repeat(2, minmax(140px, 1fr)); }

.action { display: flex; gap: 14px; align-items: center; padding: 16px 20px; border-radius: 18px; margin: 4px 0 16px;
  background: linear-gradient(135deg, rgba(52,211,153,.14), rgba(34,211,238,.07)); border: 1px solid rgba(52,211,153,.38);
  box-shadow: 0 16px 40px -24px rgba(52,211,153,.9); }
.action .ic { font-size: 1.6rem; }
.action .txt { color: #ECFDF5; font-weight: 600; font-size: 1.02rem; }

/* ---------- hazards / indicators ---------- */
.hz { display: flex; gap: 14px; align-items: flex-start; padding: 14px 16px; border-radius: 16px; margin-bottom: 10px;
  background: rgba(255,255,255,.03); border: 1px solid var(--border); border-left: 3px solid var(--c);
  box-shadow: -10px 0 30px -18px var(--c); transition: transform .25s ease, background .25s; }
.hz:hover { transform: translateX(5px); background: rgba(255,255,255,.05); }
.hz .t { font-weight: 700; color: #fff; margin-bottom: 3px; }
.hz .d { color: var(--muted); font-size: .88rem; line-height: 1.5; }

/* ---------- objects ---------- */
.objs { display: grid; grid-template-columns: repeat(auto-fill, minmax(215px, 1fr)); gap: 10px; }
.obj { padding: 13px 14px; border-radius: 16px; background: rgba(255,255,255,.035); border: 1px solid var(--border);
  transition: transform .35s cubic-bezier(.2,.8,.2,1), border-color .35s; }
.obj:hover { transform: perspective(600px) rotateX(6deg) translateY(-3px); border-color: rgba(34,211,238,.45); }
.obj .top { display: flex; gap: 10px; align-items: center; }
.obj .ic { font-size: 1.2rem; }
.obj .t { font-weight: 600; color: #fff; text-transform: capitalize; }
.obj .p { color: var(--muted); font-size: .8rem; margin: 6px 0 8px; }
.rel { display: flex; gap: 3px; align-items: center; }
.rel span { width: 18px; height: 5px; border-radius: 3px; background: rgba(255,255,255,.1); }
.rel span.on { background: linear-gradient(90deg, var(--cyan), var(--violet)); box-shadow: 0 0 8px rgba(34,211,238,.6); }

/* ---------- reasoning ---------- */
.answer { position: relative; padding: 22px 24px; border-radius: 20px; margin-bottom: 14px;
  background: linear-gradient(#0B1126, #0B1126) padding-box, linear-gradient(120deg, #22D3EE, #A78BFA, #F472B6) border-box;
  border: 1.5px solid transparent; box-shadow: 0 24px 60px -30px rgba(124,58,237,.9); }
.answer .q { font-size: 1.25rem; font-weight: 700; color: #fff; line-height: 1.45; }
.bar { height: 8px; border-radius: 99px; background: rgba(255,255,255,.07); overflow: hidden; margin-top: 14px; }
.bar > span { display: block; height: 100%; border-radius: 99px; background: linear-gradient(90deg, #22D3EE, #A78BFA, #F472B6);
  box-shadow: 0 0 14px rgba(167,139,250,.8); animation: grow 1s cubic-bezier(.2,.8,.2,1); }
@keyframes grow { from { width: 0 !important; } }
.steps { position: relative; padding-left: 6px; }
.step { position: relative; display: flex; gap: 14px; padding-bottom: 14px; }
.step:not(:last-child)::before { content: ""; position: absolute; left: 13px; top: 30px; bottom: 0; width: 2px;
  background: linear-gradient(var(--violet), transparent); }
.step .n { flex: none; width: 28px; height: 28px; border-radius: 50%; display: grid; place-items: center; font: 700 .75rem var(--mono);
  color: #fff; background: linear-gradient(135deg, #06B6D4, #7C3AED); box-shadow: 0 0 16px rgba(124,58,237,.7); }
.step .s { color: #D3DAEC; padding-top: 3px; line-height: 1.5; }
.obs { padding: 9px 12px; border-radius: 12px; margin-bottom: 8px; background: rgba(34,211,238,.05); border: 1px solid rgba(34,211,238,.18); color: #D3DAEC; font-size: .9rem; }

/* ---------- cabin ---------- */
.bubble { display: flex; gap: 16px; align-items: center; padding: 18px 20px; border-radius: 20px; margin-bottom: 8px;
  background: linear-gradient(135deg, rgba(34,211,238,.10), rgba(167,139,250,.12)); border: 1px solid rgba(167,139,250,.35);
  box-shadow: 0 20px 50px -28px rgba(124,58,237,1); }
.avatar { flex: none; width: 54px; height: 54px; border-radius: 50%; position: relative;
  background: radial-gradient(circle at 35% 30%, #fff, #67E8F9 30%, #7C3AED 75%); box-shadow: 0 0 26px rgba(34,211,238,.8); }
.avatar::after { content: ""; position: absolute; inset: -7px; border-radius: 50%; border: 2px solid rgba(34,211,238,.45); animation: ripple 2s ease-out infinite; }
@keyframes ripple { from { transform: scale(.9); opacity: 1; } to { transform: scale(1.35); opacity: 0; } }
.bubble .msg { color: #fff; font-size: 1.08rem; font-weight: 500; line-height: 1.5; }

/* ---------- description ---------- */
.caption { font-size: 1.45rem; font-weight: 700; line-height: 1.35; color: #fff; margin-bottom: 10px; }
.para { color: #C3CBE0; line-height: 1.7; }

.foot { text-align: center; color: var(--muted); font-size: .78rem; padding: 28px 0 8px; }
.foot a { color: #A5F3FC; text-decoration: none; }
</style>
"""


def inject_theme() -> None:
    st.html(CSS)


# --------------------------------------------------------------------------- #
# Layout pieces
# --------------------------------------------------------------------------- #
def hero(model: str) -> None:
    meridians = "".join(f'<div class="ring" style="transform: rotateY({a}deg)"></div>' for a in range(0, 180, 30))
    latitudes = "".join(
        f'<div class="ring lat" style="transform: rotateX(90deg) translateZ({z}px) scale({s})"></div>'
        for z, s in [(0, 1), (62, 0.79), (-62, 0.79)]
    )
    render(f"""
<div class="hero">
  <div class="hero-sun"></div>
  <div class="hero-floor"></div>
  <div class="orb-wrap"><div class="orb">{meridians}{latitudes}</div><div class="orb-core"></div><div class="orb-shadow"></div></div>
  <div class="hero-content">
    <span class="eyebrow"><span class="dot pulse" style="--c:#34D399"></span>LIVE · MULTIMODAL PERCEPTION</span>
    <h1>VisionAI<br>Perception Console</h1>
    <p>Gemini Vision turns camera frames into grounded descriptions, visual answers and
       schema-validated scene understanding for <b>vehicle perception</b> and <b>in-cabin assistance</b>.</p>
    <span class="chip">⚡ {esc(model)}</span><span class="chip">🧩 Structured JSON</span>
    <span class="chip">🎯 Object detection</span><span class="chip">🦙 Local Llama option</span>
  </div>
</div>""")


def tiles(items: list[tuple[str, str, str, str]]) -> str:
    """items: (label, value_html, sub_html, accent_color). Values must already be escaped."""
    cells = "".join(
        f'<div class="tile" style="--accent:{accent}"><div class="label">{label}</div>'
        f'<div class="tile-value">{value}</div><div class="tile-sub">{sub}</div></div>'
        for label, value, sub, accent in items
    )
    return f'<div class="tiles">{cells}</div>'


def section(num: str, title: str, desc: str) -> None:
    render(f'<div class="sec"><span class="sec-n">{num}</span><div><div class="sec-t">{title}</div>'
           f'<div class="sec-d">{desc}</div></div></div>')


def sidebar_brand() -> None:
    render("""
<div style="display:flex;align-items:center;gap:12px;margin:4px 0 18px">
  <div class="avatar" style="width:40px;height:40px"></div>
  <div><div style="font-weight:700;font-size:1.15rem;color:#fff">VisionAI</div>
  <div class="label">perception console</div></div>
</div>""")


def status_card(provider: str, model: str, ready: bool) -> None:
    color = "#34D399" if ready else "#F43F5E"
    state = "ONLINE" if ready else "API KEY MISSING"
    render(f"""
<div class="glass" style="padding:14px 16px;margin-top:10px">
  <div class="label" style="margin-bottom:8px">system status</div>
  <div style="display:flex;align-items:center;gap:9px;font-weight:700;color:{color}">
    <span class="dot pulse" style="--c:{color}"></span>{state}</div>
  <div class="muted mono" style="font-size:.76rem;margin-top:8px">{esc(provider)} › {esc(model)}</div>
</div>""")


def hud_image(image_bytes: bytes, mime: str, tag_left: str, tag_right: str = "● REC", tag_bottom: str = "") -> None:
    b64 = base64.b64encode(image_bytes).decode("ascii")
    bottom = f'<span class="hud-tag bl-tag">{esc(tag_bottom)}</span>' if tag_bottom else ""
    render(f"""
<div class="hud">
  <img src="data:{mime};base64,{b64}" alt="input frame">
  <div class="hud-grid"></div><div class="hud-scan"></div>
  <span class="c tl"></span><span class="c tr"></span><span class="c bl"></span><span class="c br"></span>
  <span class="hud-tag tl-tag">{esc(tag_left)}</span><span class="hud-tag tr-tag">{esc(tag_right)}</span>{bottom}
</div>""")


def hud_empty() -> None:
    render("""
<div class="hud"><div class="hud-empty"><div><div class="big">NO SIGNAL</div>
<div class="label" style="margin-top:10px">awaiting camera frame</div></div></div>
<div class="hud-scan"></div>
<span class="c tl"></span><span class="c tr"></span><span class="c bl"></span><span class="c br"></span>
<span class="hud-tag tl-tag">CAM_FRONT · STANDBY</span></div>""")


def features() -> None:
    items = [
        ("📝", "Describe", "Caption, rich description, visible text (OCR) and tags."),
        ("💬", "Visual Q&A", "Multi-turn chat about the image with conversational memory."),
        ("🛣️", "Driving scene", "ADAS-style objects, hazards, risk level and a recommended action."),
        ("🎯", "Detect", "Labelled bounding boxes drawn straight onto the frame."),
        ("🧑‍✈️", "In-cabin", "Driver-attention cues and dashboard warning-light explanations, spoken aloud."),
        ("🧠", "Reasoning", "Observations, step-by-step logic, an answer and calibrated confidence."),
    ]
    cards = "".join(
        f'<div class="feature"><div class="ic">{i}</div><div class="t">{t}</div><div class="d">{d}</div></div>'
        for i, t, d in items
    )
    render(f'<div class="features">{cards}</div>')


def footer() -> None:
    render('<div class="foot">Built with Gemini Vision · Streamlit · Pydantic — portfolio demo, '
           'not a certified safety system.</div>')


def speak_button(text: str) -> None:
    """Read text aloud with the browser's built-in speech synthesis (free, no API).

    The text comes from the model, so it is JSON-encoded (a safe JS string literal)
    and then HTML-escaped for the attribute: entities are decoded before the JS is
    parsed, so quotes or tags in the text cannot break out of the handler.
    """
    js = f"speechSynthesis.cancel();speechSynthesis.speak(new SpeechSynthesisUtterance({json.dumps(text)}))"
    st.iframe(
        f"""<button onclick="{html.escape(js, quote=True)}"
        style="font-family:system-ui,sans-serif;font-weight:600;font-size:14px;color:#fff;cursor:pointer;border:none;
        padding:9px 18px;border-radius:12px;background:linear-gradient(120deg,#06B6D4,#7C3AED,#DB2777);
        box-shadow:0 10px 26px -10px rgba(124,58,237,.9)">🔊&nbsp; Speak message</button>""",
        height=50,
    )


# --------------------------------------------------------------------------- #
# Result renderers
# --------------------------------------------------------------------------- #
def description(r) -> None:
    objs = "".join(f'<span class="chip">◆ {esc(o)}</span>' for o in r.key_objects)
    text = "".join(f'<span class="chip code">“{esc(t)}”</span>' for t in r.text_in_image) or '<span class="muted">none</span>'
    tags = "".join(f'<span class="chip">#{esc(t)}</span>' for t in r.tags)
    render(f"""
<div class="glass"><div class="label" style="margin-bottom:8px">caption</div>
<div class="caption">{esc(r.caption)}</div><div class="para">{esc(r.detailed_description)}</div></div>
<div class="glass"><div class="label" style="margin-bottom:10px">key objects</div>{objs}
<div class="label" style="margin:10px 0">text in image</div>{text}
<div class="label" style="margin:10px 0">tags</div>{tags}</div>""")


def driving(r) -> None:
    c = SEVERITY_COLOR[r.overall_risk]
    light = r.traffic_light_state
    lc = LIGHT_COLOR.get(light, "#8B95B0")
    stats = tiles([
        ("traffic light", f'<span class="dot" style="--c:{lc}"></span>{nice(light)}', "signal state", lc),
        ("hazards", str(len(r.hazards)), "identified", c),
        ("objects", str(len(r.objects)), "tracked", "#22D3EE"),
        ("confidence", f"{r.confidence:.0%}", "model self-estimate", "#A78BFA"),
    ])
    env = r.environment
    env_chips = "".join(
        f'<span class="chip"><span class="label" style="font-size:.6rem">{k}</span>{esc(v)}</span>'
        for k, v in [("weather", env.weather), ("light", env.lighting), ("road", env.road_type), ("surface", env.road_condition)]
    )
    render(f"""
<div class="glass">
  <div class="risk">
    <div class="gauge" style="--c:{c};--pct:{SEVERITY_PCT[r.overall_risk]}"><div class="gauge-in"><div>
      <div class="gauge-v">{esc(r.overall_risk)}</div><div class="label">overall risk</div></div></div></div>
    {stats}
  </div>
</div>
<div class="action"><span class="ic">🧭</span><div><div class="label" style="color:#6EE7B7">recommended action</div>
<div class="txt">{esc(r.recommended_action)}</div></div></div>
<div class="glass"><div class="label" style="margin-bottom:8px">scene</div><div class="para">{esc(r.scene_summary)}</div>
<div style="margin-top:12px">{env_chips}</div></div>""")

    if r.hazards:
        order = ["critical", "high", "medium", "low"]
        cards = "".join(
            f'<div class="hz" style="--c:{SEVERITY_COLOR[h.severity]}"><span class="pill">{esc(h.severity)}</span>'
            f'<div><div class="t">{esc(h.description)}</div><div class="d">{esc(h.reasoning)}</div></div></div>'
            for h in sorted(r.hazards, key=lambda h: order.index(h.severity))
        )
        section("⚠", "Hazards", "Ranked by severity, each with grounded reasoning")
        render(cards)

    if r.objects:
        cards = ""
        for o in r.objects:
            level = RELEVANCE_LEVEL[o.relevance]
            bars = "".join(f'<span class="{"on" if i < level else ""}"></span>' for i in range(3))
            cards += (
                f'<div class="obj"><div class="top"><span class="ic">{CATEGORY_ICON.get(o.category, "◆")}</span>'
                f'<span class="t">{esc(o.label)}</span></div><div class="p">{esc(o.position)}</div>'
                f'<div style="display:flex;justify-content:space-between;align-items:center">'
                f'<span class="pill" style="--c:#22D3EE">{nice(o.distance)}</span>'
                f'<span class="rel" title="relevance: {esc(o.relevance)}">{bars}</span></div></div>'
            )
        section("◎", "Detected objects", "Position, distance and relevance to the ego vehicle")
        render(f'<div class="objs">{cards}</div>')

    if r.traffic_signs:
        section("🛑", "Traffic signs", "Readable signs and their meaning")
        render("".join(f'<span class="chip">{esc(s)}</span>' for s in r.traffic_signs))


def detections(r) -> None:
    counts: dict[str, int] = {}
    for o in r.objects:
        counts[o.label] = counts.get(o.label, 0) + 1
    chips = "".join(f'<span class="chip">◆ {esc(k)} <b style="color:#A5F3FC">×{v}</b></span>' for k, v in counts.items())
    render(f'<div class="glass"><div class="label" style="margin-bottom:10px">{len(r.objects)} objects detected</div>{chips}</div>')


def cabin(r) -> None:
    dc = DRIVER_COLOR.get(r.driver_state, "#8B95B0")
    urgent = sum(d.urgency == "stop_safely_now" for d in r.dashboard_indicators)
    render(f"""
<div class="bubble"><div class="avatar"></div><div><div class="label" style="margin-bottom:4px">in-car assistant</div>
<div class="msg">{esc(r.assistant_message)}</div></div></div>""")
    speak_button(r.assistant_message)
    render(tiles([
        ("driver state", f'<span class="dot pulse" style="--c:{dc}"></span>{nice(r.driver_state)}', "visible cues only", dc),
        ("occupants", str(r.occupant_count), "visible people", "#22D3EE"),
        ("warning lights", str(len(r.dashboard_indicators)), f"{urgent} urgent", "#F43F5E" if urgent else "#A78BFA"),
    ]) + f'<div class="glass"><div class="label" style="margin-bottom:8px">summary</div><div class="para">{esc(r.summary)}</div></div>')

    if r.dashboard_indicators:
        cards = "".join(
            f'<div class="hz" style="--c:{URGENCY_COLOR[d.urgency]}"><span class="pill">{nice(d.urgency)}</span><div>'
            f'<div class="t"><span class="dot" style="--c:{LAMP_COLOR.get(d.color, "#8B95B0")};margin-right:8px"></span>'
            f'{esc(d.name)}</div><div class="d">{esc(d.meaning)}</div>'
            f'<div class="d" style="color:#E5E9F5;margin-top:4px">→ {esc(d.suggested_action)}</div></div></div>'
            for d in r.dashboard_indicators
        )
        section("💡", "Dashboard indicators", "What each warning light means and what to do")
        render(cards)
    if r.driver_observations:
        section("👁", "Driver cues", "Observable behaviour only, no identity inference")
        render("".join(f'<div class="obs">{esc(o)}</div>' for o in r.driver_observations))
    if r.safety_concerns:
        section("⚠", "Safety concerns", "")
        render("".join(f'<div class="hz" style="--c:#FB923C"><div class="d" style="color:#fff">{esc(c)}</div></div>'
                       for c in r.safety_concerns))


def reasoning(r) -> None:
    pct = max(0.0, min(1.0, r.confidence))
    obs = "".join(f'<div class="obs">◆ {esc(o)}</div>' for o in r.observations)
    steps = "".join(f'<div class="step"><span class="n">{i}</span><div class="s">{esc(s)}</div></div>'
                    for i, s in enumerate(r.reasoning_steps, 1))
    unc = ""
    if r.uncertainties:
        unc = ('<div class="glass"><div class="label" style="margin-bottom:8px">uncertain</div>'
               + "".join(f'<span class="chip">? {esc(u)}</span>' for u in r.uncertainties) + "</div>")
    render(f"""
<div class="answer"><div class="label" style="margin-bottom:8px">answer</div><div class="q">{esc(r.answer)}</div>
<div class="bar"><span style="width:{pct * 100:.0f}%"></span></div>
<div class="label" style="margin-top:8px">confidence {pct:.0%}</div></div>
<div style="display:grid;grid-template-columns:repeat(auto-fit,minmax(260px,1fr));gap:14px">
  <div class="glass"><div class="label" style="margin-bottom:10px">observations</div>{obs}</div>
  <div class="glass"><div class="label" style="margin-bottom:12px">reasoning chain</div><div class="steps">{steps}</div></div>
</div>{unc}""")
