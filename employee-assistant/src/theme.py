"""
src/theme.py  —  Editorial warm theme for the Employee Assistant
Place in: employee-assistant/src/

Add these two lines in app.py right after st.set_page_config(...):
    from src.theme import apply_theme
    apply_theme()

THEME VERSION: v3.1  (2026-05-10)  — "Sunset Editorial"
   · cream-white base
   · coral → rose → crimson warm gradient accents
   · Fraunces (variable serif) + Inter Light + Noto Serif SC

A small "v3.1" pill appears top-right when this loads correctly.
If you don't see it, fully quit launcher.py and restart.
"""

import streamlit as st


def apply_theme():
    st.markdown(_THEME_HTML, unsafe_allow_html=True)
    st.markdown(_OVERLAY_HTML, unsafe_allow_html=True)


# ════════════════════════════════════════════════════════════════════
#  STYLES & FONTS
# ════════════════════════════════════════════════════════════════════
_THEME_HTML = """
<!-- THEME v3.1 — Sunset Editorial -->
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Fraunces:ital,opsz,wght@0,9..144,300;0,9..144,400;0,9..144,500;0,9..144,600;0,9..144,700;1,9..144,300;1,9..144,400;1,9..144,500&family=Inter:wght@200;300;400;500;600&family=JetBrains+Mono:wght@300;400&family=Noto+Serif+SC:wght@300;400;500;600;700&display=swap" rel="stylesheet">

<style>
/* ══════════════════════════════════════════
   DESIGN TOKENS — Sunset Editorial
══════════════════════════════════════════ */
:root {
    /* Surfaces — predominantly white with warm tints */
    --base:        #fefdfb;
    --base-2:      #fdfaf4;
    --base-3:      #faf5ec;
    --paper:       #ffffff;
    --surface:     rgba(255, 255, 255, 0.85);
    --surface-2:   rgba(255, 252, 247, 0.78);
    --surface-3:   rgba(255, 248, 240, 0.62);

    /* Warm accent palette */
    --peach:       #ffb088;
    --coral:       #ff8a65;
    --orange:      #ff6b35;
    --rose:        #ff3d6e;
    --crimson:     #d43864;
    --mulberry:    #b21e58;
    --gold:        #f5a623;
    --apricot:     #ffd0a8;

    /* Text — warm darks */
    --txt:         #2a1a14;
    --txt-2:       #4a3528;
    --txt-3:       #6b5142;
    --txt-dim:     #9a8270;
    --txt-faint:   #c4b3a0;

    /* Lines & glows — warm tints */
    --border:      rgba(255, 107, 53, 0.14);
    --border-hi:   rgba(255, 107, 53, 0.42);
    --glow:        rgba(255, 107, 53, 0.28);
    --glow-soft:   rgba(255, 107, 53, 0.14);
    --shadow-sm:   0 1px 3px rgba(146, 78, 41, 0.06), 0 1px 2px rgba(146, 78, 41, 0.04);
    --shadow:      0 4px 16px rgba(146, 78, 41, 0.07), 0 1px 4px rgba(146, 78, 41, 0.05);
    --shadow-lg:   0 12px 40px rgba(146, 78, 41, 0.10), 0 4px 12px rgba(146, 78, 41, 0.05);

    /* Geometry */
    --radius-sm:   10px;
    --radius:      18px;
    --radius-lg:   24px;
    --ease:        cubic-bezier(.4, 0, .2, 1);
    --ease-out:    cubic-bezier(.16, 1, .3, 1);

    /* Type — editorial serif system */
    --font-display: "Fraunces", "Noto Serif SC", "Songti SC", "STSong", Georgia, serif;
    --font-body:    "Inter", "Noto Serif SC", -apple-system, "PingFang SC", "SF Pro Text", sans-serif;
    --font-serif:   "Fraunces", "Noto Serif SC", Georgia, serif;
    --font-mono:    "JetBrains Mono", ui-monospace, "SF Mono", Menlo, monospace;
}

/* ══════════════════════════════════════════
   STREAMLIT CHROME RESET
══════════════════════════════════════════ */
#MainMenu, footer, header,
.stDeployButton,
[data-testid="stToolbar"],
[data-testid="stStatusWidget"],
[data-testid="stDecoration"] { display: none !important; }

/* ══════════════════════════════════════════
   PRESERVE MATERIAL SYMBOL ICONS
   Streamlit renders chevrons / send arrows /
   etc. as text ligatures from the Material
   Symbols font.  If we let our body font win
   on these spans the ligature breaks and the
   raw text ("keyboard_arrow_right") leaks.
══════════════════════════════════════════ */
[data-testid="stIconMaterial"],
[data-testid="stIconMaterial"] *,
[data-testid="stExpanderToggleIcon"],
[data-testid="stExpanderToggleIcon"] *,
span[data-testid*="Icon"],
span[data-testid*="icon"],
.material-symbols-outlined,
.material-symbols-rounded,
.material-icons,
i.material-icons {
    font-family:
        "Material Symbols Outlined",
        "Material Symbols Rounded",
        "Material Icons" !important;
    font-feature-settings: "liga" !important;
    -webkit-font-feature-settings: "liga" !important;
    font-variation-settings: "FILL" 0, "wght" 400, "GRAD" 0, "opsz" 24 !important;
    letter-spacing: 0 !important;
    text-transform: none !important;
    white-space: nowrap !important;
    word-wrap: normal !important;
    direction: ltr !important;
}

/* ══════════════════════════════════════════
   BASE
══════════════════════════════════════════ */
html, body, .stApp, [data-testid="stAppViewContainer"] {
    background: var(--base) !important;
    font-family: var(--font-body) !important;
    color: var(--txt) !important;
    font-weight: 300 !important;
    -webkit-font-smoothing: antialiased;
    -moz-osx-font-smoothing: grayscale;
    text-rendering: optimizeLegibility;
    font-feature-settings: "ss01", "calt", "liga", "kern";
}

/* ══════════════════════════════════════════
   ATMOSPHERIC BACKGROUND — sunrise wash
══════════════════════════════════════════ */
/* White-dominant base with subtle warm wash (~30% intensity) */
.stApp, [data-testid="stAppViewContainer"] {
    background:
        radial-gradient(ellipse 55% 50% at 15% 15%,  rgba(255,176,136,.14) 0%, transparent 60%),
        radial-gradient(ellipse 50% 45% at 88% 12%,  rgba(255,61,110,.08)  0%, transparent 55%),
        radial-gradient(ellipse 45% 45% at 75% 92%,  rgba(245,166,35,.07)  0%, transparent 55%),
        radial-gradient(ellipse 50% 45% at 8% 88%,   rgba(255,138,101,.10) 0%, transparent 55%),
        var(--base) !important;
    background-size: 200% 200% !important;
    animation: meshDrift 28s ease-in-out infinite !important;
}
@keyframes meshDrift {
    0%,100% { background-position: 0% 0%; }
    25%      { background-position: 8% 5%; }
    50%      { background-position: 4% 10%; }
    75%      { background-position: -4% 5%; }
}

/* Subtle paper-grain dot grid (very faint) */
.stApp::before {
    content: '';
    position: fixed; inset: 0;
    background-image: radial-gradient(rgba(146, 78, 41, .045) 1px, transparent 1px);
    background-size: 32px 32px;
    pointer-events: none; z-index: 0;
    -webkit-mask-image: radial-gradient(ellipse 80% 70% at 50% 40%, #000 30%, transparent 90%);
            mask-image: radial-gradient(ellipse 80% 70% at 50% 40%, #000 30%, transparent 90%);
    opacity: .55;
}

/* ══════════════════════════════════════════
   LAYOUT
══════════════════════════════════════════ */
.main .block-container,
[data-testid="stMainBlockContainer"] {
    position: relative; z-index: 1;
    max-width: 1260px !important;
    padding-top: 3rem !important;
    padding-bottom: 7rem !important;
    padding-left: 1.6rem !important;
    padding-right: 1.6rem !important;
}

/* ══════════════════════════════════════════
   TYPOGRAPHY — editorial serif
══════════════════════════════════════════ */
.stApp h1 {
    font-family: var(--font-display) !important;
    font-size: 3.05rem !important;
    font-weight: 300 !important;
    font-variation-settings: "opsz" 144, "SOFT" 100;
    letter-spacing: -1.4px !important;
    line-height: 1.05 !important;
    margin-bottom: .5rem !important;
    background: linear-gradient(110deg,
        #ff8a65 0%, #ff3d6e 35%, #c2185b 60%, #ff6b35 90%) !important;
    background-size: 280% auto !important;
    -webkit-background-clip: text !important;
    -webkit-text-fill-color: transparent !important;
            background-clip: text !important;
            color: transparent !important;
    animation: shimmer 11s linear infinite !important;
    filter: drop-shadow(0 1px 18px rgba(255, 107, 53, .12));
}
@keyframes shimmer {
    0%   { background-position: 0%   center; }
    100% { background-position: 280% center; }
}

.stApp h2 {
    font-family: var(--font-display) !important;
    font-size: 1.55rem !important;
    font-weight: 400 !important;
    font-variation-settings: "opsz" 60;
    letter-spacing: -.4px !important;
    color: var(--txt) !important;
}

.stApp h3 {
    font-family: var(--font-body) !important;
    font-weight: 500 !important;
    text-transform: uppercase !important;
    font-size: .72rem !important;
    letter-spacing: .22em !important;
    color: var(--txt-dim) !important;
    margin-top: 1.6rem !important;
    margin-bottom: .65rem !important;
}

/* Body text — careful NOT to catch icon spans (Material Symbols) */
.stApp p, .stApp li,
.stApp span:not([data-testid*="Icon"]):not([data-testid*="icon"]):not([class*="material"]),
.stApp div, .stApp label {
    font-family: var(--font-body) !important;
    color: var(--txt-2) !important;
    font-size: .92rem !important;
    line-height: 1.7 !important;
    font-weight: 300 !important;
}

.stApp strong, .stApp b {
    font-weight: 500 !important;
    color: var(--txt) !important;
}

/* Caption right under H1 — italic editorial */
.stApp [data-testid="stCaptionContainer"] {
    color: var(--txt-3) !important;
    font-size: .95rem !important;
    font-family: var(--font-serif) !important;
    font-style: italic !important;
    font-weight: 300 !important;
    margin-top: -.2rem !important;
    margin-bottom: 1.6rem !important;
    letter-spacing: .005em;
}

/* ══════════════════════════════════════════
   SIDEBAR — like a feathered paper card
══════════════════════════════════════════ */
[data-testid="stSidebar"] {
    background:
        linear-gradient(180deg,
            rgba(255, 248, 238, 0.92) 0%,
            rgba(255, 240, 224, 0.86) 100%) !important;
    backdrop-filter: blur(28px) saturate(160%) !important;
    -webkit-backdrop-filter: blur(28px) saturate(160%) !important;
    border-right: 1px solid rgba(255, 107, 53, 0.10) !important;
    position: relative; z-index: 10;
    box-shadow: 6px 0 40px rgba(146, 78, 41, .08);
}

[data-testid="stSidebar"] > div:first-child {
    padding: 1.6rem 1.3rem !important;
}

/* Running gradient top accent */
[data-testid="stSidebar"]::after {
    content: '';
    position: absolute; top: 0; left: 0; right: 0; height: 2px;
    background: linear-gradient(90deg,
        transparent, var(--peach), var(--coral), var(--rose), var(--crimson), transparent);
    background-size: 280% auto;
    animation: shimmer 8s linear infinite;
    opacity: .85;
}

[data-testid="stSidebar"] h1 {
    font-size: 1.7rem !important;
    line-height: 1.15 !important;
    margin-bottom: .5rem !important;
}
[data-testid="stSidebar"] [data-testid="stCaptionContainer"] {
    font-size: .82rem !important;
    color: var(--txt-3) !important;
    font-style: italic;
    font-family: var(--font-serif) !important;
    line-height: 1.6 !important;
    margin-bottom: 0 !important;
}

/* Section divider line */
[data-testid="stSidebar"] hr {
    border-color: rgba(255, 107, 53, 0.12) !important;
    margin: 1.4rem 0 1rem !important;
    opacity: 1;
}

/* ══════════════════════════════════════════
   QUICK-START BUTTONS — glass cards w/ warm hover
   Strategy: pin EVERY main-area button to a
   fixed 5rem height and vertically center the
   wrapped text inside it. The shortest button
   (1 line of text) and longest (3 wrapped
   lines) both render as the same 5rem card.
══════════════════════════════════════════ */
[data-testid="stMainBlockContainer"] .stButton > button,
.main .stButton > button,
section.main .stButton > button {
    height: 4.4rem !important;
    min-height: 4.4rem !important;
    max-height: 4.4rem !important;
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    text-align: center !important;
}

/* Inner wrapper that Streamlit adds — also flex-center,
   so the text sits dead-center vertically when it's only
   2 lines instead of 3. */
[data-testid="stMainBlockContainer"] .stButton > button > div,
[data-testid="stMainBlockContainer"] .stButton > button > div > p,
.main .stButton > button > div,
.main .stButton > button > div > p,
section.main .stButton > button > div,
section.main .stButton > button > div > p {
    margin: 0 !important;
    padding: 0 !important;
    width: 100% !important;
    line-height: 1.35 !important;
    text-align: center !important;
    display: flex !important;
    flex-direction: column !important;
    align-items: center !important;
    justify-content: center !important;
}

.stApp .stButton > button {
    font-family: var(--font-serif) !important;
    font-size: .82rem !important;
    font-weight: 400 !important;
    letter-spacing: -.01em !important;
    color: var(--txt) !important;
    background:
        linear-gradient(135deg,
            rgba(255, 247, 236, 0.65) 0%,
            rgba(255, 230, 210, 0.55) 22%,
            rgba(255, 216, 216, 0.55) 45%,
            rgba(255, 225, 196, 0.55) 68%,
            rgba(255, 240, 220, 0.60) 88%,
            rgba(255, 247, 236, 0.65) 100%) !important;
    background-size: 280% 280% !important;
    border: 1px solid rgba(255, 107, 53, 0.22) !important;
    border-radius: var(--radius) !important;
    padding: .55rem .85rem !important;
    /* height/min-height intentionally OMITTED here so this rule
       doesn't force size on sidebar buttons too. The main-area
       fixed-height rule sits above this block. */
    backdrop-filter: blur(18px) saturate(150%) !important;
    -webkit-backdrop-filter: blur(18px) saturate(150%) !important;
    position: relative; overflow: hidden;
    box-shadow:
        var(--shadow-sm),
        inset 0 1px 0 rgba(255, 255, 255, 0.55);
    line-height: 1.4 !important;
    animation:
        fadeRise .6s var(--ease-out) both,
        btnFlow 14s ease-in-out infinite;
    transition:
        color .3s var(--ease),
        border-color .35s var(--ease),
        box-shadow .35s var(--ease),
        transform .3s var(--ease-out) !important;
}

/* Slow warm-gradient drift inside buttons */
@keyframes btnFlow {
    0%,100% { background-position:   0% 50%; }
    50%      { background-position: 100% 50%; }
}

/* Sheen sweep across the button on hover */
.stApp .stButton > button::after {
    content: '';
    position: absolute; top: 0; left: -120%;
    width: 60%; height: 100%;
    background: linear-gradient(105deg,
        transparent 0%,
        rgba(255, 138, 101, 0.18) 50%,
        transparent 100%);
    transition: left .75s var(--ease-out);
    pointer-events: none;
}
.stApp .stButton > button:hover::after { left: 130%; }

/* Soft warm gradient bar at bottom on hover */
.stApp .stButton > button::before {
    content: '';
    position: absolute; left: 0; right: 0; bottom: 0; height: 2px;
    background: linear-gradient(90deg, var(--peach), var(--rose), var(--crimson));
    transform: scaleX(0);
    transform-origin: left center;
    transition: transform .45s var(--ease-out);
}
.stApp .stButton > button:hover::before { transform: scaleX(1); }

.stApp .stButton > button:hover {
    background:
        linear-gradient(135deg,
            #ffe9d4 0%,
            #ffd0b8 25%,
            #ffbcc8 50%,
            #ffc8a8 75%,
            #ffe0c4 100%) !important;
    background-size: 280% 280% !important;
    border-color: rgba(255, 61, 110, 0.40) !important;
    box-shadow:
        0 16px 36px rgba(255, 107, 53, .18),
        0 0 0 1px rgba(255, 107, 53, .10),
        inset 0 1px 0 rgba(255, 255, 255, 0.65),
        var(--shadow-sm) !important;
    transform: translateY(-3px) !important;
    color: var(--mulberry) !important;
    animation:
        fadeRise .6s var(--ease-out) both,
        btnFlow 5s ease-in-out infinite !important;  /* speed up on hover */
}

.stApp .stButton > button:active {
    transform: translateY(-1px) !important;
    box-shadow: var(--shadow-sm) !important;
}

/* Stagger entrance + offset the warm-gradient drift on each button
   (1st value = fadeRise delay, 2nd value = btnFlow phase offset) */
.stApp [data-testid="stHorizontalBlock"] > div:nth-child(1) .stButton > button {
    animation-delay: .05s, 0s;
}
.stApp [data-testid="stHorizontalBlock"] > div:nth-child(2) .stButton > button {
    animation-delay: .14s, -3.5s;
}
.stApp [data-testid="stHorizontalBlock"] > div:nth-child(3) .stButton > button {
    animation-delay: .23s, -7s;
}
.stApp [data-testid="stHorizontalBlock"] > div:nth-child(4) .stButton > button {
    animation-delay: .32s, -10.5s;
}

@keyframes fadeRise {
    from { opacity: 0; transform: translateY(20px) scale(.97); }
    to   { opacity: 1; transform: translateY(0)    scale(1);   }
}

/* ══════════════════════════════════════════
   CHAT MESSAGES — frosted glass cards
══════════════════════════════════════════ */
[data-testid="stChatMessage"] {
    background: rgba(255, 255, 255, 0.62) !important;
    border: 1px solid rgba(255, 107, 53, 0.14) !important;
    border-radius: var(--radius-lg) !important;
    backdrop-filter: blur(24px) saturate(160%) !important;
    -webkit-backdrop-filter: blur(24px) saturate(160%) !important;
    padding: 1.25rem 1.55rem !important;
    margin-bottom: 1rem !important;
    position: relative; z-index: 1;
    box-shadow:
        var(--shadow),
        inset 0 1px 0 rgba(255, 255, 255, 0.55);
    transition:
        border-color .35s var(--ease),
        box-shadow .35s var(--ease),
        transform .35s var(--ease) !important;
    animation: msgIn .55s var(--ease-out) both;
}

/* User bubble — warm peach tinted glass */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarUser"]) {
    background: linear-gradient(135deg,
        rgba(255, 176, 136, 0.20),
        rgba(255, 61, 110, 0.10)) !important;
    border-color: rgba(255, 107, 53, 0.26) !important;
}

/* Assistant accent — left rail in coral→rose */
[data-testid="stChatMessage"]:has([data-testid="stChatMessageAvatarAssistant"])::before {
    content: '';
    position: absolute; left: 0; top: 18%; bottom: 18%; width: 2px;
    border-radius: 2px;
    background: linear-gradient(180deg, var(--coral), var(--rose), var(--crimson));
    opacity: .65;
}

[data-testid="stChatMessage"]:hover {
    border-color: rgba(255, 107, 53, 0.30) !important;
    box-shadow: var(--shadow-lg) !important;
    transform: translateY(-1px) !important;
}

@keyframes msgIn {
    from { opacity: 0; transform: translateY(20px) scale(.97); }
    to   { opacity: 1; transform: translateY(0)    scale(1);   }
}

[data-testid="stChatMessage"] p,
[data-testid="stChatMessage"] li {
    font-family: var(--font-body) !important;
    font-size: .96rem !important;
    line-height: 1.75 !important;
    color: var(--txt) !important;
    font-weight: 300 !important;
}

/* ══════════════════════════════════════════
   AI AVATAR — warm pulse halo
══════════════════════════════════════════ */
[data-testid="stChatMessageAvatarAssistant"] {
    border-radius: 50% !important;
    background: linear-gradient(135deg, var(--coral), var(--rose), var(--crimson)) !important;
    animation: avatarPulse 3.6s ease-in-out infinite !important;
}
@keyframes avatarPulse {
    0%,100% { box-shadow: 0 0 0 0   rgba(255, 107, 53, .55), 0 0 18px rgba(255, 107, 53, .35); }
    50%      { box-shadow: 0 0 0 12px rgba(255, 107, 53, 0),   0 0 22px rgba(255, 61, 110, .35); }
}

/* ══════════════════════════════════════════
   BOTTOM BAR — dissolve Streamlit's white strip,
   replace with a slow warm-gradient wash so the
   chat input feels embedded in the background.
══════════════════════════════════════════ */
[data-testid="stBottom"],
[data-testid="stBottomBlockContainer"],
.stBottom,
[data-testid="stBottom"] > div {
    background: transparent !important;
    border-top: none !important;
    box-shadow: none !important;
}

/* Animated warm wash painted directly onto the bottom container —
   gentle and white-dominant, just a hint of color */
[data-testid="stBottom"] {
    position: relative;
}
[data-testid="stBottom"]::before {
    content: '';
    position: absolute; inset: 0;
    background:
        radial-gradient(ellipse 80% 100% at 50% 100%,
            rgba(255, 138, 101, .12) 0%,
            rgba(255, 61, 110, .06) 40%,
            transparent 75%),
        linear-gradient(180deg,
            transparent 0%,
            rgba(255, 240, 224, .25) 60%,
            rgba(255, 224, 196, .35) 100%);
    background-size: 220% 220%, 100% 100%;
    animation: bottomWash 18s ease-in-out infinite;
    pointer-events: none;
    z-index: 0;
    -webkit-mask-image: linear-gradient(180deg, transparent 0%, #000 35%, #000 100%);
            mask-image: linear-gradient(180deg, transparent 0%, #000 35%, #000 100%);
}
@keyframes bottomWash {
    0%,100% { background-position: 0% 50%, 0 0; }
    50%      { background-position: 100% 50%, 0 0; }
}

/* Make sure the chat input itself sits ABOVE the wash */
[data-testid="stBottom"] > div,
[data-testid="stBottomBlockContainer"] {
    position: relative;
    z-index: 1;
}

/* ══════════════════════════════════════════
   CHAT INPUT — frosted glass
══════════════════════════════════════════ */
[data-testid="stChatInputContainer"],
[data-testid="stChatInput"] {
    background: rgba(255, 255, 255, 0.65) !important;
    border: 1px solid rgba(255, 107, 53, 0.20) !important;
    border-radius: 18px !important;
    box-shadow:
        var(--shadow),
        inset 0 1px 0 rgba(255, 255, 255, 0.6);
    backdrop-filter: blur(26px) saturate(170%) !important;
    -webkit-backdrop-filter: blur(26px) saturate(170%) !important;
    transition:
        border-color .35s var(--ease),
        box-shadow .35s var(--ease) !important;
}

[data-testid="stChatInputContainer"]:focus-within,
[data-testid="stChatInput"]:focus-within {
    border-color: var(--coral) !important;
    box-shadow:
        0 0 0 3px rgba(255, 138, 101, .14),
        0 0 36px rgba(255, 107, 53, .18),
        var(--shadow-lg) !important;
}

[data-testid="stChatInputContainer"] textarea,
[data-testid="stChatInput"] textarea {
    background: transparent !important;
    color: var(--txt) !important;
    font-family: var(--font-body) !important;
    font-size: .95rem !important;
    font-weight: 300 !important;
    caret-color: var(--coral) !important;
}
[data-testid="stChatInputContainer"] textarea::placeholder,
[data-testid="stChatInput"] textarea::placeholder {
    color: var(--txt-faint) !important;
    font-style: italic;
    font-family: var(--font-serif) !important;
    font-weight: 300 !important;
}

[data-testid="stChatInputSubmitButton"] button {
    background: linear-gradient(135deg, var(--coral), var(--rose)) !important;
    border: none !important;
    border-radius: 12px !important;
    box-shadow: 0 4px 14px rgba(255, 107, 53, .28);
    transition: transform .25s var(--ease-out), box-shadow .25s var(--ease) !important;
}
[data-testid="stChatInputSubmitButton"] button:hover {
    transform: scale(1.12) rotate(-4deg) !important;
    box-shadow: 0 6px 22px rgba(255, 61, 110, .42), 0 0 32px rgba(255, 107, 53, .28) !important;
}

/* ══════════════════════════════════════════
   SIDEBAR CONTROLS — radios, checkboxes, sliders
══════════════════════════════════════════ */
.stRadio label, .stCheckbox label {
    color: var(--txt-2) !important;
    font-family: var(--font-body) !important;
    font-size: .89rem !important;
    font-weight: 300 !important;
    transition:
        color .25s var(--ease),
        transform .25s var(--ease),
        text-shadow .25s var(--ease) !important;
    cursor: pointer;
    padding: .15rem 0 !important;
}
.stRadio label:hover  {
    color: var(--coral) !important;
    transform: translateX(2px);
    text-shadow: 0 0 14px rgba(255, 138, 101, .35);
}
.stCheckbox label:hover {
    color: var(--rose) !important;
    transform: translateX(2px);
    text-shadow: 0 0 14px rgba(255, 61, 110, .35);
}

/* Radio dot color when selected — warm coral */
.stRadio [data-baseweb="radio"] [aria-checked="true"] svg circle {
    fill: var(--coral) !important;
}
.stRadio [data-baseweb="radio"] [aria-checked="true"] {
    filter: drop-shadow(0 0 8px rgba(255, 138, 101, .45));
}

/* Slider thumb glow on hover */
.stSlider [data-baseweb="slider"] [role="slider"]:hover {
    box-shadow: 0 0 0 6px rgba(255, 107, 53, 0.16),
                0 0 14px rgba(255, 107, 53, 0.32) !important;
}

/* ══════════════════════════════════════════
   EXPANDER  (retrieval inspector / sources)
   NOTE: do NOT override font-family on the
   <summary> itself — Streamlit uses Material
   Symbols ligatures inside for the chevron
   icon.  Scope font changes to the text only.
══════════════════════════════════════════ */
.streamlit-expanderHeader,
[data-testid="stExpander"] summary {
    background: rgba(255, 255, 255, 0.55) !important;
    border: 1px solid rgba(255, 107, 53, 0.18) !important;
    border-radius: 12px !important;
    color: var(--txt) !important;
    backdrop-filter: blur(18px) saturate(160%) !important;
    -webkit-backdrop-filter: blur(18px) saturate(160%) !important;
    box-shadow: inset 0 1px 0 rgba(255, 255, 255, 0.6);
    transition: all .3s var(--ease) !important;
}
/* Apply our font only to the text children, never the icon span */
[data-testid="stExpander"] summary p,
[data-testid="stExpander"] summary [data-testid="stMarkdownContainer"],
[data-testid="stExpander"] summary > div > div:not([data-testid="stExpanderToggleIcon"]) {
    font-family: var(--font-body) !important;
    font-size: .88rem !important;
    font-weight: 400 !important;
    color: var(--txt) !important;
}

/* Force Material Symbols font BACK onto the chevron icon */
[data-testid="stExpanderToggleIcon"],
[data-testid="stExpanderToggleIcon"] span,
[data-testid="stIconMaterial"],
[data-testid="stExpander"] summary [data-testid="stExpanderToggleIcon"] *,
[data-testid="stExpander"] summary span[data-testid*="Icon"] {
    font-family:
        "Material Symbols Outlined",
        "Material Symbols Rounded",
        "Material Icons" !important;
    font-feature-settings: "liga" !important;
    -webkit-font-feature-settings: "liga" !important;
    font-variation-settings: "FILL" 0, "wght" 400, "GRAD" 0, "opsz" 24 !important;
    color: var(--coral) !important;
}

.streamlit-expanderHeader:hover,
[data-testid="stExpander"] summary:hover {
    border-color: rgba(255, 107, 53, 0.42) !important;
    box-shadow:
        0 6px 22px rgba(255, 107, 53, .16),
        inset 0 1px 0 rgba(255, 255, 255, 0.7) !important;
    background: rgba(255, 245, 232, 0.75) !important;
}
.streamlit-expanderContent {
    background: rgba(255, 255, 255, 0.55) !important;
    border: 1px solid rgba(255, 107, 53, 0.14) !important;
    border-top: none !important;
    border-radius: 0 0 12px 12px !important;
    backdrop-filter: blur(18px);
    -webkit-backdrop-filter: blur(18px);
}

/* ══════════════════════════════════════════
   MISC
══════════════════════════════════════════ */
[data-testid="stAlert"] {
    background: var(--surface-2) !important;
    border: 1px solid rgba(255, 107, 53, 0.16) !important;
    border-radius: 12px !important;
    backdrop-filter: blur(12px);
}

code, pre, kbd {
    background: rgba(255, 107, 53, 0.08) !important;
    border: 1px solid rgba(255, 107, 53, 0.16) !important;
    border-radius: 8px !important;
    color: var(--crimson) !important;
    font-family: var(--font-mono) !important;
    font-weight: 400 !important;
    font-size: .82rem !important;
    padding: .1rem .42rem !important;
}
pre code {
    border: none !important;
    padding: 0 !important;
    background: transparent !important;
}

hr { border-color: rgba(255, 107, 53, 0.12) !important; opacity: 1; }

::-webkit-scrollbar              { width: 6px; height: 6px; }
::-webkit-scrollbar-track        { background: transparent; }
::-webkit-scrollbar-thumb        {
    background: linear-gradient(var(--coral), var(--crimson));
    border-radius: 3px;
}
::-webkit-scrollbar-thumb:hover  {
    background: linear-gradient(var(--peach), var(--rose));
}

::selection { background: rgba(255, 107, 53, .25); color: var(--txt); }


/* ══════════════════════════════════════════
   CHAT HISTORY  (sidebar)
══════════════════════════════════════════ */

/* "New chat" primary button — full-width, gradient fill */
[data-testid="stSidebar"] .stButton > button[kind="primary"],
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"] {
    background: linear-gradient(135deg, var(--coral), var(--rose), var(--crimson)) !important;
    background-size: 220% 220% !important;
    color: white !important;
    border: none !important;
    border-radius: 14px !important;
    font-family: var(--font-body) !important;
    font-weight: 500 !important;
    font-size: .88rem !important;
    letter-spacing: .01em !important;
    min-height: 2.6rem !important;
    padding: .6rem 1rem !important;
    box-shadow: 0 4px 14px rgba(255, 107, 53, .28),
                inset 0 1px 0 rgba(255, 255, 255, 0.3) !important;
    animation: btnFlow 10s ease-in-out infinite;
    transition:
        transform .25s var(--ease-out),
        box-shadow .25s var(--ease) !important;
}
[data-testid="stSidebar"] .stButton > button[kind="primary"]:hover,
[data-testid="stSidebar"] button[data-testid="stBaseButton-primary"]:hover {
    transform: translateY(-2px) !important;
    box-shadow: 0 8px 24px rgba(255, 61, 110, .42),
                0 0 0 1px rgba(255, 107, 53, .25),
                inset 0 1px 0 rgba(255, 255, 255, 0.4) !important;
    color: white !important;
}

/* ── Chat history rows — glass + warm gradient + equal height ── */

/* Both columns of the chat row stretch to the same height */
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] {
    align-items: stretch !important;
    gap: 6px !important;
}
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"],
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > div {
    display: flex !important;
    flex-direction: column !important;
}
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] .stButton {
    flex: 1 1 auto !important;
    display: flex !important;
}
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] .stButton > button {
    flex: 1 1 auto !important;
    height: 100% !important;
}

/* Secondary buttons in sidebar (chat titles, X buttons) */
[data-testid="stSidebar"] .stButton > button[kind="secondary"],
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"] {
    background:
        linear-gradient(135deg,
            rgba(255, 248, 240, 0.62) 0%,
            rgba(255, 232, 218, 0.58) 50%,
            rgba(255, 220, 224, 0.55) 100%) !important;
    background-size: 220% 220% !important;
    border: 1px solid rgba(255, 107, 53, 0.22) !important;
    border-radius: 12px !important;
    color: var(--txt-2) !important;
    font-family: var(--font-body) !important;
    font-weight: 400 !important;
    font-size: .8rem !important;
    padding: .5rem .75rem !important;
    min-height: 2.4rem !important;
    backdrop-filter: blur(14px) saturate(160%) !important;
    -webkit-backdrop-filter: blur(14px) saturate(160%) !important;
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.6),
        0 1px 3px rgba(146, 78, 41, 0.06) !important;
    animation: btnFlow 18s ease-in-out infinite !important;
    transition:
        color .3s var(--ease),
        border-color .3s var(--ease),
        background .3s var(--ease),
        box-shadow .35s var(--ease),
        transform .25s var(--ease-out) !important;
}

/* Chat title button (1st column, 5/6 width) — text on the left */
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:first-child
.stButton > button {
    text-align: left !important;
    justify-content: flex-start !important;
    padding-left: .85rem !important;
}

/* X button (2nd column, narrow) — text centered vertically + horizontally */
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2)
.stButton > button {
    text-align: center !important;
    justify-content: center !important;
    align-items: center !important;
    padding: .25rem !important;
    font-size: .95rem !important;
    line-height: 1 !important;
    color: var(--txt-dim) !important;
}
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2)
.stButton > button > div,
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2)
.stButton > button > div > p {
    display: flex !important;
    align-items: center !important;
    justify-content: center !important;
    margin: 0 !important;
    line-height: 1 !important;
}

/* Hover state — warm glow + brighter gradient */
[data-testid="stSidebar"] .stButton > button[kind="secondary"]:hover,
[data-testid="stSidebar"] button[data-testid="stBaseButton-secondary"]:hover {
    background:
        linear-gradient(135deg,
            rgba(255, 236, 220, 0.85) 0%,
            rgba(255, 210, 192, 0.78) 50%,
            rgba(255, 196, 204, 0.75) 100%) !important;
    background-size: 220% 220% !important;
    border-color: rgba(255, 107, 53, 0.45) !important;
    color: var(--crimson) !important;
    transform: translateY(-1px) !important;
    box-shadow:
        inset 0 1px 0 rgba(255, 255, 255, 0.7),
        0 6px 18px rgba(255, 107, 53, 0.20),
        0 0 0 1px rgba(255, 107, 53, 0.12) !important;
}

/* X button hover — stronger crimson */
[data-testid="stSidebar"] [data-testid="stHorizontalBlock"] > [data-testid="stColumn"]:nth-child(2)
.stButton > button:hover {
    color: var(--mulberry) !important;
    transform: scale(1.05) !important;
}

/* Slider track */
.stSlider [data-baseweb="slider"] > div > div {
    background: linear-gradient(90deg, var(--coral), var(--rose)) !important;
}
.stSlider label {
    color: var(--txt-2) !important;
    font-size: .82rem !important;
    font-weight: 400 !important;
}

/* Selectbox in sidebar */
[data-testid="stSidebar"] .stSelectbox label {
    color: var(--txt-2) !important;
    font-size: .82rem !important;
}
[data-testid="stSidebar"] .stSelectbox > div > div {
    background: rgba(255, 255, 255, 0.7) !important;
    border-color: rgba(255, 107, 53, 0.18) !important;
    border-radius: 10px !important;
    color: var(--txt) !important;
}

/* ══════════════════════════════════════════
   OVERLAY:  warm orbs · bot mascot · version pill
══════════════════════════════════════════ */

/* Floating warm orbs — 6 blobs each on its own random path,
   different sizes, different speeds, prime-ish durations so
   they never sync up.  Net effect: warm light slowly emerging
   and dissolving in random places across a mostly-white page. */
.ea-orb {
    position: fixed; border-radius: 50%;
    pointer-events: none; z-index: 0;
    will-change: transform;
}
.ea-o1 {
    width: 520px; height: 520px;
    background: radial-gradient(circle, rgba(255, 138, 101, .22) 0%, transparent 70%);
    top: -120px; left: -160px; filter: blur(80px);
    animation: drift1 38s ease-in-out infinite;
}
.ea-o2 {
    width: 460px; height: 460px;
    background: radial-gradient(circle, rgba(255, 61, 110, .15) 0%, transparent 70%);
    top: 12%; right: -140px; filter: blur(85px);
    animation: drift2 47s ease-in-out infinite;
}
.ea-o3 {
    width: 380px; height: 380px;
    background: radial-gradient(circle, rgba(245, 166, 35, .14) 0%, transparent 70%);
    top: 45%; left: 38%; filter: blur(70px);
    animation: drift3 31s ease-in-out infinite;
}
.ea-o4 {
    width: 420px; height: 420px;
    background: radial-gradient(circle, rgba(255, 176, 136, .18) 0%, transparent 70%);
    bottom: -100px; left: 35%; filter: blur(75px);
    animation: drift4 53s ease-in-out infinite;
}
.ea-o5 {
    width: 320px; height: 320px;
    background: radial-gradient(circle, rgba(255, 107, 53, .12) 0%, transparent 70%);
    top: 65%; right: 12%; filter: blur(60px);
    animation: drift5 41s ease-in-out infinite;
}
.ea-o6 {
    width: 360px; height: 360px;
    background: radial-gradient(circle, rgba(255, 208, 168, .20) 0%, transparent 70%);
    top: 28%; left: 18%; filter: blur(70px);
    animation: drift6 35s ease-in-out infinite;
}

@keyframes drift1 {
    0%,100% { transform: translate(0,    0)    scale(1); }
    25%      { transform: translate(28vw, 18vh) scale(1.15); }
    50%      { transform: translate(40vw, 5vh)  scale(0.92); }
    75%      { transform: translate(12vw, -8vh) scale(1.08); }
}
@keyframes drift2 {
    0%,100% { transform: translate(0,    0)    scale(1); }
    20%      { transform: translate(-30vw, 25vh) scale(0.88); }
    45%      { transform: translate(-50vw, 10vh) scale(1.18); }
    70%      { transform: translate(-22vw, -15vh) scale(1.02); }
}
@keyframes drift3 {
    0%,100% { transform: translate(0,    0)    scale(1); }
    33%      { transform: translate(-20vw, -22vh) scale(1.20); }
    66%      { transform: translate(25vw,  18vh) scale(0.85); }
}
@keyframes drift4 {
    0%,100% { transform: translate(0,    0)    scale(1); }
    25%      { transform: translate(-25vw, -12vh) scale(1.10); }
    50%      { transform: translate(20vw,  -28vh) scale(0.90); }
    75%      { transform: translate(35vw,  -8vh)  scale(1.18); }
}
@keyframes drift5 {
    0%,100% { transform: translate(0,    0)    scale(1); }
    30%      { transform: translate(-32vw, -20vh) scale(1.15); }
    65%      { transform: translate(8vw,   -38vh) scale(0.85); }
}
@keyframes drift6 {
    0%,100% { transform: translate(0,    0)    scale(1); }
    40%      { transform: translate(35vw,  20vh) scale(1.12); }
    70%      { transform: translate(50vw,  35vh) scale(0.92); }
}

/* CSS particle field — warm tones */
.ea-stars {
    position: fixed; top: 0; left: 0;
    width: 2px; height: 2px;
    pointer-events: none; z-index: 0;
    border-radius: 50%;
    background: rgba(255, 138, 101, .55);
    box-shadow:
        120px  80px 0 rgba(255, 138, 101, .45),  240px 160px 0 rgba(255, 61, 110, .35),
        380px  60px 0 rgba(245, 166, 35, .40),   500px 200px 0 rgba(255, 107, 53, .30),
        640px 120px 0 rgba(255, 61, 110, .42),   780px 300px 0 rgba(245, 166, 35, .32),
        920px  90px 0 rgba(255, 138, 101, .36),  70px  380px 0 rgba(255, 61, 110, .28),
        190px 500px 0 rgba(255, 107, 53, .42),   340px 420px 0 rgba(245, 166, 35, .35),
        460px 550px 0 rgba(255, 61, 110, .28),   600px 450px 0 rgba(255, 107, 53, .35),
        730px 520px 0 rgba(245, 166, 35, .42),   860px 480px 0 rgba(255, 61, 110, .28),
        980px 600px 0 rgba(255, 138, 101, .35),  50px  650px 0 rgba(245, 166, 35, .28),
        200px 720px 0 rgba(255, 107, 53, .35),   350px 680px 0 rgba(255, 61, 110, .35),
        490px 750px 0 rgba(245, 166, 35, .28),   640px 700px 0 rgba(255, 138, 101, .42),
        800px 780px 0 rgba(255, 61, 110, .28),   950px 710px 0 rgba(245, 166, 35, .35),
        1100px 200px 0 rgba(255, 107, 53, .28),  1200px 400px 0 rgba(255, 61, 110, .35),
        1300px 600px 0 rgba(245, 166, 35, .28);
    animation: starsTwinkle 8s ease-in-out infinite;
}
@keyframes starsTwinkle {
    0%,100% { opacity: .55; }
    50%      { opacity: .9;  }
}

/* ──────────────────────────────────────────
   Interactive chatbot mascot (bottom-right)
   Hover  → grows, tilts, shows tooltip
   Click  → opens a tip panel (pure CSS,
            checkbox-hack, no JS required)
────────────────────────────────────────── */

/* The hidden checkbox is the source of truth */
.ea-bot-state { display: none; }

.ea-bot {
    position: fixed;
    right: 28px; bottom: 110px;
    width: 60px; height: 60px;
    z-index: 50;
    cursor: pointer;
    pointer-events: auto;
    animation: botFloat 5s ease-in-out infinite;
    filter: drop-shadow(0 6px 22px rgba(255, 107, 53, .42));
    transition:
        filter .35s var(--ease),
        transform .35s var(--ease-out);
}
.ea-bot svg {
    width: 100%; height: 100%; display: block;
    transition: transform .4s var(--ease-out);
}

/* Floating ping rings */
.ea-bot::before {
    content: '';
    position: absolute; inset: -8px;
    border-radius: 50%;
    border: 1.5px solid rgba(255, 107, 53, .42);
    animation: botPing 2.8s ease-out infinite;
    pointer-events: none;
}
.ea-bot::after {
    content: '';
    position: absolute; inset: -16px;
    border-radius: 50%;
    border: 1px solid rgba(255, 61, 110, .28);
    animation: botPing 2.8s ease-out infinite .9s;
    pointer-events: none;
}

/* HOVER state: scale up, tilt head, brighter glow */
.ea-bot:hover {
    filter: drop-shadow(0 10px 30px rgba(255, 61, 110, .55));
}
.ea-bot:hover svg {
    transform: scale(1.14) rotate(-8deg);
}

/* ACTIVE state (mouse down): satisfying squish */
.ea-bot:active svg {
    transform: scale(0.92) rotate(4deg);
    transition: transform .12s var(--ease);
}

@keyframes botFloat {
    0%,100% { transform: translateY(0)    rotate(0deg); }
    50%      { transform: translateY(-8px) rotate(-3deg); }
}
@keyframes botPing {
    0%   { opacity: .8; transform: scale(.9); }
    100% { opacity: 0;  transform: scale(1.6); }
}

/* ── Hover tooltip (small text bubble to the LEFT of the bot) ── */
.ea-bot-tooltip {
    position: fixed;
    right: 100px;     /* right of bot is at 28px + 60px width = 88px */
    bottom: 128px;
    z-index: 49;
    padding: 8px 14px;
    border-radius: 14px 14px 4px 14px;
    background: rgba(255, 255, 255, 0.95);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    border: 1px solid rgba(255, 107, 53, 0.22);
    box-shadow: 0 6px 22px rgba(255, 107, 53, .18);
    color: var(--crimson);
    font-family: var(--font-serif);
    font-size: .82rem;
    font-style: italic;
    font-weight: 400;
    white-space: nowrap;
    opacity: 0;
    transform: translateX(8px) scale(0.92);
    transition: opacity .25s var(--ease), transform .25s var(--ease-out);
    pointer-events: none;
}
.ea-bot:hover ~ .ea-bot-tooltip,
.ea-bot-state:checked ~ .ea-bot-tooltip { display: none; }
.ea-bot:hover ~ .ea-bot-tooltip {
    display: block;
    opacity: 1;
    transform: translateX(0) scale(1);
}

/* ── Click-to-open tip panel (above the bot) ── */
.ea-bot-panel {
    position: fixed;
    right: 28px; bottom: 188px;
    width: 320px;
    z-index: 55;
    padding: 1.4rem 1.4rem 1.2rem;
    border-radius: 20px 20px 6px 20px;
    background: rgba(255, 255, 255, 0.96);
    backdrop-filter: blur(24px) saturate(170%);
    -webkit-backdrop-filter: blur(24px) saturate(170%);
    border: 1px solid rgba(255, 107, 53, 0.18);
    box-shadow:
        0 24px 60px rgba(255, 107, 53, .18),
        0 8px 22px rgba(146, 78, 41, .08);
    opacity: 0;
    pointer-events: none;
    transform: translateY(14px) scale(0.96);
    transform-origin: bottom right;
    transition:
        opacity .3s var(--ease),
        transform .35s var(--ease-out);
}
.ea-bot-state:checked ~ .ea-bot-panel {
    opacity: 1;
    pointer-events: auto;
    transform: translateY(0) scale(1);
}

.ea-bot-panel h4 {
    font-family: var(--font-display) !important;
    font-size: 1.05rem !important;
    font-weight: 500 !important;
    font-variation-settings: "opsz" 60;
    color: var(--crimson) !important;
    margin: 0 0 .6rem !important;
    letter-spacing: -.2px;
}
.ea-bot-panel p {
    font-family: var(--font-body) !important;
    font-size: .82rem !important;
    color: var(--txt-2) !important;
    line-height: 1.65 !important;
    margin: 0 0 .6rem !important;
}
.ea-bot-panel p strong {
    color: var(--crimson) !important;
    font-weight: 600 !important;
}
.ea-bot-panel .ea-bot-close {
    display: inline-flex; align-items: center; justify-content: center;
    margin-top: .4rem;
    padding: .35rem .9rem;
    border-radius: 999px;
    background: linear-gradient(135deg, var(--coral), var(--rose));
    color: white !important;
    font-family: var(--font-body);
    font-size: .72rem;
    font-weight: 500;
    letter-spacing: .04em;
    text-transform: uppercase;
    cursor: pointer;
    transition: transform .25s var(--ease-out), box-shadow .25s var(--ease);
    box-shadow: 0 4px 14px rgba(255, 107, 53, .28);
}
.ea-bot-panel .ea-bot-close:hover {
    transform: translateY(-1px);
    box-shadow: 0 6px 22px rgba(255, 61, 110, .42);
}

/* Version pill — top-right corner.
   IF YOU SEE THIS, the new theme is loaded. */
.ea-version {
    position: fixed;
    top: 18px; right: 22px;
    z-index: 60;
    display: inline-flex; align-items: center; gap: 7px;
    padding: 5px 11px;
    border-radius: 999px;
    font-family: var(--font-body);
    font-size: .65rem;
    font-weight: 500;
    letter-spacing: .18em;
    text-transform: uppercase;
    color: var(--crimson) !important;
    background: rgba(255, 255, 255, 0.78);
    border: 1px solid rgba(255, 107, 53, 0.22);
    backdrop-filter: blur(14px);
    -webkit-backdrop-filter: blur(14px);
    box-shadow: 0 4px 18px rgba(255, 107, 53, .14), inset 0 0 0 1px rgba(255, 255, 255, .4);
    pointer-events: none;
}
.ea-version .ea-dot {
    width: 6px; height: 6px;
    border-radius: 50%;
    background: var(--rose);
    box-shadow: 0 0 10px var(--rose);
    animation: dotBlink 1.6s ease-in-out infinite;
}
@keyframes dotBlink {
    0%,100% { opacity: 1;  }
    50%      { opacity: .35; }
}
</style>
"""


# ════════════════════════════════════════════════════════════════════
#  OVERLAY  (background orbs + bot + version pill)
# ════════════════════════════════════════════════════════════════════
_OVERLAY_HTML = """
<!-- background atmospheric layer (6 randomly drifting warm orbs) -->
<div class="ea-orb ea-o1"></div>
<div class="ea-orb ea-o2"></div>
<div class="ea-orb ea-o3"></div>
<div class="ea-orb ea-o4"></div>
<div class="ea-orb ea-o5"></div>
<div class="ea-orb ea-o6"></div>
<div class="ea-stars"></div>

<!-- ── Interactive chatbot mascot ──
     The hidden checkbox holds the open/closed state of the panel.
     Hovering the bot shows the small tooltip; clicking it toggles
     the larger tip panel.  100% CSS, no JS.                      -->
<input type="checkbox" id="ea-bot-trigger" class="ea-bot-state">

<label for="ea-bot-trigger" class="ea-bot" aria-label="Open assistant tips">
  <svg viewBox="0 0 64 64" xmlns="http://www.w3.org/2000/svg">
    <defs>
      <linearGradient id="ea-bot-grad" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0"   stop-color="#ffb088"/>
        <stop offset=".45" stop-color="#ff6b35"/>
        <stop offset="1"   stop-color="#d43864"/>
      </linearGradient>
      <radialGradient id="ea-bot-eye" cx=".5" cy=".5" r=".5">
        <stop offset="0" stop-color="#ffffff"/>
        <stop offset="1" stop-color="#fff0e0"/>
      </radialGradient>
    </defs>
    <line x1="32" y1="6" x2="32" y2="14" stroke="url(#ea-bot-grad)" stroke-width="2.5" stroke-linecap="round"/>
    <circle cx="32" cy="5" r="2.4" fill="#ff6b35">
      <animate attributeName="r" values="2.2;3;2.2" dur="1.6s" repeatCount="indefinite"/>
    </circle>
    <rect x="12" y="14" width="40" height="34" rx="12" fill="url(#ea-bot-grad)" opacity=".26"/>
    <rect x="12" y="14" width="40" height="34" rx="12" fill="none" stroke="url(#ea-bot-grad)" stroke-width="1.6"/>
    <circle cx="24" cy="30" r="3.4" fill="url(#ea-bot-eye)"/>
    <circle cx="40" cy="30" r="3.4" fill="url(#ea-bot-eye)"/>
    <path d="M22 38 Q32 44 42 38" stroke="#ffffff" stroke-width="1.8" stroke-linecap="round" fill="none" opacity=".95"/>
    <rect x="8"  y="24" width="3" height="14" rx="1.5" fill="url(#ea-bot-grad)"/>
    <rect x="53" y="24" width="3" height="14" rx="1.5" fill="url(#ea-bot-grad)"/>
  </svg>
</label>

<!-- Hover tooltip (visible only on hover, hidden when panel is open) -->
<div class="ea-bot-tooltip">点我看小贴士 ✨</div>

<!-- Click-to-open tip panel -->
<div class="ea-bot-panel">
  <h4>💡 使用小贴士</h4>
  <p><strong>双语提问 · Bilingual</strong><br>中英文都可以，混用也行 — 比如 "我的 VPN 怎么设置 from home?"</p>
  <p><strong>快捷按钮 · Quick start</strong><br>点上方四个卡片直接发起常见问题。</p>
  <p><strong>分类筛选 · Filter</strong><br>侧边栏可以指定只查 policies / FAQs / onboarding / announcements。</p>
  <p><strong>追问上下文 · Follow-up</strong><br>同一对话里直接继续提问，会自动带上文。</p>
  <p><strong>新建对话 · New chat</strong><br>侧边栏顶部点「新建对话」开启全新会话。</p>
  <label for="ea-bot-trigger" class="ea-bot-close">知道了 · Got it</label>
</div>

<!-- version pill  (top-right) — diagnostic indicator -->
<div class="ea-version">
  <span class="ea-dot"></span>THEME&nbsp;v3.6&nbsp;·&nbsp;SUNSET
</div>
"""
