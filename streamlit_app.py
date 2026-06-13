import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import itertools
from groq import Groq
from dotenv import load_dotenv
import os
load_dotenv()

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="WC 2026 · Group C Analyzer",
    page_icon="⚽",
    layout="wide",
)

# ── Global styles ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;500;700&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background-color: #f2ede8;
    color: #111;
}
[data-testid="stSidebar"] { display: none; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stDecoration"] { display: none; }
.block-container { padding: 0 !important; max-width: 100% !important; }

/* ── HERO ── */
.hero-wrap {
    background: #111;
    padding: 3rem 4rem 2.5rem 4rem;
    position: relative;
    overflow: hidden;
}
.hero-splash {
    position: absolute;
    top: -40px; right: -60px;
    width: 340px; height: 340px;
    background: conic-gradient(
        #009c3b 0deg 60deg,
        #FFCD00 60deg 120deg,
        #CE1126 120deg 180deg,
        #003DA5 180deg 240deg,
        #E8111A 240deg 300deg,
        #009c3b 300deg 360deg
    );
    border-radius: 50%;
    opacity: 0.18;
    filter: blur(2px);
}
.hero-eyebrow {
    font-family: 'Inter', sans-serif;
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 0.35em;
    color: #D4A800;
    text-transform: uppercase;
    margin-bottom: 0.5rem;
}
.hero-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 6.5rem;
    line-height: 0.9;
    color: #fff;
    letter-spacing: 0.04em;
    margin: 0;
}
.hero-title span {
    color: #D4A800;
}
.hero-sub {
    font-family: 'Inter', sans-serif;
    font-size: 0.82rem;
    font-weight: 300;
    letter-spacing: 0.2em;
    color: #555;
    text-transform: uppercase;
    margin-top: 0.8rem;
}
.hero-kick {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1rem;
    letter-spacing: 0.18em;
    color: #D4A800;
    background: rgba(212,168,0,0.1);
    border: 1px solid #D4A800;
    padding: 0.4rem 1rem;
    display: inline-block;
    margin-top: 1.2rem;
    border-radius: 2px;
}

/* ── CONTENT AREA ── */
.content-wrap {
    padding: 2.5rem 4rem 4rem 4rem;
    background: #f2ede8;
}

/* ── SECTION HEADER ── */
.sec-head {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.5rem;
    letter-spacing: 0.18em;
    color: #111;
    border-left: 5px solid #D4A800;
    padding-left: 0.8rem;
    margin: 2.5rem 0 1.2rem 0;
    text-transform: uppercase;
}

/* ── TEAM CARDS ── */
.team-grid {
    display: grid;
    grid-template-columns: repeat(4, 1fr);
    gap: 1rem;
    margin-bottom: 1.5rem;
}
.team-card {
    background: #fff;
    border-radius: 4px;
    overflow: hidden;
    box-shadow: 0 2px 8px rgba(0,0,0,0.07);
}
.team-card-top {
    height: 8px;
}
.team-card-body {
    padding: 1.2rem 1.4rem;
}
.team-card-name {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.5rem;
    letter-spacing: 0.08em;
    color: #111;
    line-height: 1;
}
.team-card-hpi {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 3.2rem;
    line-height: 1;
    margin: 0.3rem 0 0.2rem 0;
}
.team-card-meta {
    font-family: 'Inter', sans-serif;
    font-size: 0.7rem;
    color: #999;
    letter-spacing: 0.05em;
}
.team-card-rank {
    font-family: 'Inter', sans-serif;
    font-size: 0.65rem;
    font-weight: 700;
    letter-spacing: 0.15em;
    text-transform: uppercase;
    color: #bbb;
    margin-bottom: 0.3rem;
}

/* ── H2H ── */
.h2h-card {
    background: #fff;
    border-radius: 4px;
    padding: 1rem 1.4rem;
    margin-bottom: 0.6rem;
    box-shadow: 0 1px 4px rgba(0,0,0,0.05);
    display: flex;
    align-items: center;
    gap: 1.5rem;
}
.h2h-teams {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.15rem;
    letter-spacing: 0.06em;
    color: #111;
    min-width: 220px;
}
.h2h-stat {
    font-family: 'Inter', sans-serif;
    font-size: 0.78rem;
    color: #777;
}
.h2h-stat strong {
    color: #111;
    font-weight: 700;
}
.h2h-none {
    font-family: 'Inter', sans-serif;
    font-size: 0.78rem;
    color: #bbb;
    font-style: italic;
}

/* ── CHAT ── */
.chat-wrap {
    background: #fff;
    border-radius: 6px;
    padding: 1.5rem;
    box-shadow: 0 2px 12px rgba(0,0,0,0.06);
    margin-top: 0.5rem;
}
.chat-msg-user {
    background: #111;
    color: #fff;
    border-radius: 4px;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    font-family: 'Inter', sans-serif;
    font-size: 0.85rem;
}
.chat-msg-user .chat-who {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    color: #D4A800;
    margin-bottom: 0.3rem;
}
.chat-msg-ai {
    background: #f9f6f2;
    border-left: 3px solid #D4A800;
    border-radius: 0 4px 4px 0;
    padding: 0.75rem 1rem;
    margin-bottom: 0.5rem;
    font-family: 'Inter', sans-serif;
    font-size: 0.85rem;
    color: #333;
    line-height: 1.65;
}
.chat-msg-ai .chat-who {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 0.65rem;
    letter-spacing: 0.2em;
    color: #999;
    margin-bottom: 0.3rem;
}
.chat-empty {
    font-family: 'Inter', sans-serif;
    font-size: 0.82rem;
    color: #bbb;
    text-align: center;
    padding: 2rem 0;
    font-style: italic;
}

/* ── INPUT OVERRIDE ── */
.stTextInput > div > div > input {
    background: #f9f6f2 !important;
    border: 1px solid #ddd !important;
    color: #111 !important;
    border-radius: 3px !important;
    font-family: 'Inter', sans-serif !important;
    font-size: 0.88rem !important;
}
.stButton > button {
    background: #111 !important;
    color: #D4A800 !important;
    font-family: 'Bebas Neue', sans-serif !important;
    font-size: 1.05rem !important;
    letter-spacing: 0.12em !important;
    border: none !important;
    border-radius: 3px !important;
    padding: 0.5rem 1.6rem !important;
    transition: background 0.2s !important;
}
.stButton > button:hover {
    background: #2a2a2a !important;
}
</style>
""", unsafe_allow_html=True)


# ── Data ───────────────────────────────────────────────────────────────────────
@st.cache_data
def load_and_compute():
    df = pd.read_csv("matches_1930_2022.csv", encoding="latin1")
    elo_df = pd.read_csv("elo_ratings_wc2026.csv")
    group_c_teams = ["Brazil", "Morocco", "Scotland", "Haiti"]

    group_c_matches = df[
        df["home_team"].isin(group_c_teams) |
        df["away_team"].isin(group_c_teams)
    ]

    win_rates = {}
    for team in group_c_teams:
        tm = group_c_matches[
            (group_c_matches["home_team"] == team) |
            (group_c_matches["away_team"] == team)
        ]
        wins = tm[
            ((tm["home_team"] == team) & (tm["home_score"] > tm["away_score"])) |
            ((tm["away_team"] == team) & (tm["away_score"] > tm["home_score"]))
        ]
        win_rates[team] = (len(wins) / len(tm) * 100) if len(tm) > 0 else 0

    max_rate = max(win_rates.values())
    dna_scores = {t: round((r / max_rate) * 100, 1) for t, r in win_rates.items()}

    group_c_elo = elo_df[elo_df["country"].isin(group_c_teams)]
    latest_elo = group_c_elo[group_c_elo["year"] == 2026].groupby("country")["rating"].last()
    max_elo = latest_elo.max()
    elo_scores = {t: round((latest_elo[t] / max_elo) * 100, 1) for t in group_c_teams}

    hpi_scores = {
        t: round((dna_scores[t] * 0.5) + (elo_scores[t] * 0.5), 1)
        for t in group_c_teams
    }

    h2h_records = {}
    for t1, t2 in itertools.combinations(group_c_teams, 2):
        h2h = df[
            ((df["home_team"] == t1) & (df["away_team"] == t2)) |
            ((df["home_team"] == t2) & (df["away_team"] == t1))
        ]
        total = len(h2h)
        if total == 0:
            h2h_records[(t1, t2)] = None
            continue
        t1w = len(h2h[
            ((h2h["home_team"] == t1) & (h2h["home_score"] > h2h["away_score"])) |
            ((h2h["away_team"] == t1) & (h2h["away_score"] > h2h["home_score"]))
        ])
        t2w = len(h2h[
            ((h2h["home_team"] == t2) & (h2h["home_score"] > h2h["away_score"])) |
            ((h2h["away_team"] == t2) & (h2h["away_score"] > h2h["home_score"]))
        ])
        h2h_records[(t1, t2)] = {"total": total, t1: t1w, t2: t2w, "draws": total - t1w - t2w}

    return group_c_teams, dna_scores, elo_scores, hpi_scores, h2h_records


def build_chart(hpi_scores):
    team_colors_map = {
        "Brazil": "#009c3b",
        "Morocco": "#CE1126",
        "Scotland": "#003DA5",
        "Haiti": "#D21034"
    }
    sorted_items = sorted(hpi_scores.items(), key=lambda x: x[1])
    teams = [t for t, _ in sorted_items]
    scores = [s for _, s in sorted_items]
    colors = [team_colors_map.get(t, "#999") for t in teams]

    fig, ax = plt.subplots(figsize=(10, 3.5))
    fig.patch.set_facecolor("#ffffff")
    ax.set_facecolor("#ffffff")

    bars = ax.barh(teams, scores, color=colors, height=0.5)
    for i, (bar, score) in enumerate(zip(bars, scores)):
        ax.text(score + 1, i, str(score), va="center", color="#555", fontsize=10, fontweight="bold")

    ax.set_xlim(0, 115)
    for spine in ax.spines.values():
        spine.set_edgecolor("#eee")
    ax.tick_params(colors="#888", labelsize=10)
    ax.xaxis.label.set_color("#aaa")
    ax.grid(axis="x", color="#f0f0f0", linewidth=0.8)
    plt.tight_layout()
    return fig


def build_context(hpi_scores, dna_scores, elo_scores, h2h_records):
    ctx = "WC 2026 GROUP C CALCULATED DATA:\n\n"
    ctx += "HPI SCORES (DNA 50% + ELO 50%):\n"
    for t, s in sorted(hpi_scores.items(), key=lambda x: -x[1]):
        ctx += f"  {t}: {s}/100  (DNA: {dna_scores[t]} | ELO: {elo_scores[t]})\n"
    ctx += "\nH2H RECORDS:\n"
    for (t1, t2), rec in h2h_records.items():
        if rec is None:
            ctx += f"  {t1} vs {t2}: No historical matches\n"
        else:
            ctx += f"  {t1} vs {t2}: {rec['total']} played — {t1} {rec[t1]} Wins, {t2} {rec[t2]} Wins, {rec['draws']} Draws\n"
    ctx += "\nSCHEDULE: Brazil vs Morocco & Scotland vs Haiti on June 13 (USA) / June 14 (India)\n"
    return ctx


# ── Load ───────────────────────────────────────────────────────────────────────
group_c_teams, dna_scores, elo_scores, hpi_scores, h2h_records = load_and_compute()
context = build_context(hpi_scores, dna_scores, elo_scores, h2h_records)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = f"""You are a sharp, no-nonsense football analyst covering WC 2026 Group C.
Use the data below as your primary source. For player names, tactics, recent form — use your own football knowledge.
Keep answers punchy and direct. No filler.

{context}"""

if "messages" not in st.session_state:
    st.session_state.messages = []

# ══════════════════════════════════════════════════════════════════════
# HERO
# ══════════════════════════════════════════════════════════════════════
st.markdown("""
<div class="hero-wrap">
    <div class="hero-splash"></div>
    <div class="hero-eyebrow">FIFA World Cup 2026</div>
    <div class="hero-title">GROUP <span>C</span><br>ANALYZER</div>
    <div class="hero-sub">Human Performance Index · Data-Driven Analysis</div>
    <div class="hero-kick">⚽ Kickoff in 3 Days · June 13 USA / June 14 India</div>
</div>
""", unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════
# CONTENT
# ══════════════════════════════════════════════════════════════════════
st.markdown('<div class="content-wrap">', unsafe_allow_html=True)

# Team cards
st.markdown('<div class="sec-head">Human Performance Index</div>', unsafe_allow_html=True)

TEAM_COLORS = {
    "Brazil":   {"bar": "#009c3b", "score": "#009c3b"},
    "Morocco":  {"bar": "#CE1126", "score": "#CE1126"},
    "Scotland": {"bar": "#003DA5", "score": "#003DA5"},
    "Haiti":    {"bar": "#D21034", "score": "#D21034"},
}
RANK_LABELS = ["🥇 FAVORITE", "🥈 DARK HORSE", "🥉 CONTENDER", "4TH · UNDERDOG"]
sorted_teams = sorted(hpi_scores.items(), key=lambda x: -x[1])

cards_html = '<div class="team-grid">'
for rank, (team, score) in enumerate(sorted_teams):
    color = TEAM_COLORS[team]["score"]
    cards_html += f"""
    <div class="team-card">
        <div class="team-card-top" style="background:{color}"></div>
        <div class="team-card-body">
            <div class="team-card-rank">{RANK_LABELS[rank]}</div>
            <div class="team-card-name">{team}</div>
            <div class="team-card-hpi" style="color:{color}">{score}</div>
            <div class="team-card-meta">DNA {dna_scores[team]} &nbsp;·&nbsp; ELO {elo_scores[team]}</div>
        </div>
    </div>"""
cards_html += '</div>'
st.markdown(cards_html, unsafe_allow_html=True)

fig = build_chart(hpi_scores)
st.pyplot(fig, use_container_width=True)
plt.close()

# H2H
st.markdown('<div class="sec-head">Head to Head Records</div>', unsafe_allow_html=True)
for (t1, t2), rec in h2h_records.items():
    if rec is None:
        st.markdown(f"""
        <div class="h2h-card">
            <div class="h2h-teams">{t1} <span style="color:#ccc">vs</span> {t2}</div>
            <div class="h2h-none">No historical matches on record</div>
        </div>""", unsafe_allow_html=True)
    else:
        c1 = TEAM_COLORS[t1]["bar"]
        c2 = TEAM_COLORS[t2]["bar"]
        st.markdown(f"""
        <div class="h2h-card">
            <div class="h2h-teams">{t1} <span style="color:#ccc">vs</span> {t2}</div>
            <div class="h2h-stat"><strong>{rec['total']}</strong> matches played</div>
            <div class="h2h-stat" style="color:{c1}"><strong>{rec[t1]}</strong> {t1} Wins</div>
            <div class="h2h-stat" style="color:{c2}"><strong>{rec[t2]}</strong> {t2} Wins</div>
            <div class="h2h-stat"><strong>{rec['draws']}</strong> Draws</div>
        </div>""", unsafe_allow_html=True)

# Chat
st.markdown('<div class="sec-head">Ask the Analyst</div>', unsafe_allow_html=True)
st.markdown('<p style="font-family:Inter,sans-serif;font-size:0.78rem;color:#aaa;margin-bottom:1rem;">Ask anything about Group C — predictions, matchups, who qualifies, player form.</p>', unsafe_allow_html=True)

chat_html = '<div class="chat-wrap">'
if not st.session_state.messages:
    chat_html += '<div class="chat-empty">No questions yet. Type something below ↓</div>'
for msg in st.session_state.messages:
    if msg["role"] == "user":
        chat_html += f'<div class="chat-msg-user"><div class="chat-who">YOU</div>{msg["content"]}</div>'
    else:
        chat_html += f'<div class="chat-msg-ai"><div class="chat-who">ANALYST</div>{msg["content"]}</div>'
chat_html += '</div>'
st.markdown(chat_html, unsafe_allow_html=True)

col_in, col_btn = st.columns([5, 1])
with col_in:
    user_input = st.text_input(
        label="q",
        label_visibility="hidden",
        placeholder="Who wins Brazil vs Morocco? Can Scotland qualify? How dangerous is Haiti?",
        key="chat_input"
    )
with col_btn:
    st.markdown("<br>", unsafe_allow_html=True)
    send = st.button("ASK →")

if send and user_input.strip():
    st.session_state.messages.append({"role": "user", "content": user_input.strip()})
    with st.spinner(""):
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=[
                {"role": "system", "content": SYSTEM_PROMPT},
                *st.session_state.messages
            ]
        )
        answer = response.choices[0].message.content
    st.session_state.messages.append({"role": "assistant", "content": answer})
    st.rerun()

if st.session_state.messages:
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()

st.markdown('</div>', unsafe_allow_html=True)
