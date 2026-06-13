import pandas as pd
from dotenv import load_dotenv
import os
load_dotenv()
# Load the data
df = pd.read_csv("matches_1930_2022.csv", encoding="latin1")

# Define Group C teams
group_c_teams = ["Brazil", "Morocco", "Scotland", "Haiti"]

# Filter only Group C matches
group_c_matches = df[
    df["home_team"].isin(group_c_teams) | 
    df["away_team"].isin(group_c_teams)
]

print(f"Total Group C historical matches: {len(group_c_matches)}")
print(group_c_matches.head())

# Calculate Tournament DNA for each Group C team
for team in group_c_teams:
    
    # Matches where team won
    wins = group_c_matches[
        ((group_c_matches["home_team"] == team) & (group_c_matches["home_score"] > group_c_matches["away_score"])) |
        ((group_c_matches["away_team"] == team) & (group_c_matches["away_score"] > group_c_matches["home_score"]))
    ]
    
    # Total matches played
    total = group_c_matches[
        (group_c_matches["home_team"] == team) | 
        (group_c_matches["away_team"] == team)
    ]
    
    win_rate = len(wins) / len(total) * 100
    print(f"{team}: {len(total)} matches, {len(wins)} wins, Win Rate: {win_rate:.1f}%")


win_rates = {
    "Brazil": 66.7,
    "Morocco": 21.7,
    "Scotland": 17.4,
    "Haiti": 0.0
}
print(max(win_rates.values()))
print(max(win_rates, key=win_rates.get))

max_rate = max(win_rates.values())
dna_scores = {}

# Brazil first
dna_scores["Brazil"] = (win_rates["Brazil"] / max_rate) * 100

print(dna_scores)

max_rate = max(win_rates.values())
dna_scores = {}

# Brazil first
dna_scores["Morocco"] = (win_rates["Morocco"] / max_rate) * 100

print(dna_scores)

max_rate = max(win_rates.values())
dna_scores = {}

# Brazil first
dna_scores["Scotland"] = (win_rates["Scotland"] / max_rate) * 100

print(dna_scores)

max_rate = max(win_rates.values())
dna_scores = {}

# Brazil first
dna_scores["Haiti"] = (win_rates["Haiti"] / max_rate) * 100

print(dna_scores)

max_rate = max(win_rates.values())
dna_scores = {}

for team, rate in win_rates.items():
    dna_scores[team] = round((rate / max_rate) * 100, 1)

print("Tournament DNA Scores:")
for team, score in dna_scores.items():
    print(f"{team}: {score}")

# Load ELO ratings
elo_df = pd.read_csv("elo_ratings_wc2026.csv")

# Filter Group C teams only
group_c_elo = elo_df[elo_df["country"].isin(group_c_teams)]

print(group_c_elo[["country", "year", "rating"]].tail(20))

# Get only 2026 ratings (most recent)
latest_elo = group_c_elo[group_c_elo["year"] == 2026].groupby("country")["rating"].last()
print("\nCurrent ELO Ratings (2026):")
print(latest_elo)

# Normalize ELO to 0-100
max_elo = latest_elo.max()
elo_scores = {}

for country, rating in latest_elo.items():
    elo_scores[country] = round((rating / max_elo) * 100, 1)

print("\nELO Strength Scores:")
for team, score in elo_scores.items():
    print(f"{team}: {score}/100")

# Combine into HPI Score
print("\n=== HUMAN PERFORMANCE INDEX - GROUP C ===")
hpi_scores = {}

for team in group_c_teams:
    dna = dna_scores[team]
    elo = elo_scores[team]
    hpi = round((dna * 0.5) + (elo * 0.5), 1)
    hpi_scores[team] = hpi
    print(f"{team}: {hpi}/100  (DNA: {dna} | ELO: {elo})")



import matplotlib.pyplot as plt

teams = list(hpi_scores.keys())
scores = list(hpi_scores.values())

plt.figure(figsize=(10, 6))
plt.barh(teams, scores, color=["#009B3A", "#C1272D", "#003F87", "#00209F"])
plt.xlabel("HPI Score")
plt.title("Human Performance Index - WC 2026 Group C")
plt.xlim(0, 100)
for i, score in enumerate(scores):
    plt.text(score + 1, i, str(score), va="center")
plt.tight_layout()
plt.savefig("hpi_group_c.png")
plt.show()


from groq import Groq

client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

prompt = f"""You are a football analyst. Analyze WC 2026 Group C using this data:

HPI Scores (combined Tournament DNA + ELO strength, out of 100):
- Brazil: {hpi_scores['Brazil']}
- Morocco: {hpi_scores['Morocco']}
- Scotland: {hpi_scores['Scotland']}
- Haiti: {hpi_scores['Haiti']}

Keep it punchy and factual.

Format your response like this:
- Start with a header line: === GROUP C BREAKDOWN ===
- One short paragraph per team (2 sentences max), each separated by a blank line
- End with a "PREDICTION:" line"""

response = client.chat.completions.create(
     model="llama-3.3-70b-versatile",
    messages=[{"role": "user", "content": prompt}]
)

print("\n=== AI ANALYSIS - GROUP C ===")
print(response.choices[0].message.content)


# H2H Records
import itertools

print("\n=== HEAD TO HEAD RECORDS ===")

for team1, team2 in itertools.combinations(group_c_teams, 2):
    h2h = df[
        ((df["home_team"] == team1) & (df["away_team"] == team2)) |
        ((df["home_team"] == team2) & (df["away_team"] == team1))
    ]
    
    total = len(h2h)
    
    if total == 0:
        print(f"{team1} vs {team2}: No historical matches found")
        continue
    
    team1_wins = len(h2h[
        ((h2h["home_team"] == team1) & (h2h["home_score"] > h2h["away_score"])) |
        ((h2h["away_team"] == team1) & (h2h["away_score"] > h2h["home_score"]))
    ])
    
    team2_wins = len(h2h[
        ((h2h["home_team"] == team2) & (h2h["home_score"] > h2h["away_score"])) |
        ((h2h["away_team"] == team2) & (h2h["away_score"] > h2h["home_score"]))
    ])
    
    draws = total - team1_wins - team2_wins
    
    print(f"{team1} vs {team2}: {total} matches played — {team1} {team1_wins} Wins, {team2} {team2_wins} Wins, {draws} Draws")

    import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
import itertools
from groq import Groq

# ── Page config ────────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="WC 2026 · Group C Analyzer",
    page_icon="⚽",
    layout="wide",
)

# ── Global styles ──────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Bebas+Neue&family=Inter:wght@300;400;600&display=swap');

html, body, [data-testid="stAppViewContainer"] {
    background-color: #0a0a0a;
    color: #e8e8e8;
}

[data-testid="stSidebar"] { display: none; }
[data-testid="stToolbar"] { display: none; }
[data-testid="stDecoration"] { display: none; }

/* Kill default padding */
.block-container { padding: 2rem 3rem 4rem 3rem; max-width: 1200px; }

/* Hero */
.hero-title {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 5rem;
    letter-spacing: 0.08em;
    line-height: 1;
    color: #f5c518;
    margin: 0;
}
.hero-sub {
    font-family: 'Inter', sans-serif;
    font-size: 0.85rem;
    font-weight: 300;
    letter-spacing: 0.25em;
    color: #888;
    text-transform: uppercase;
    margin-top: 0.4rem;
}
.countdown-box {
    background: #111;
    border: 1px solid #f5c518;
    border-radius: 4px;
    padding: 1rem 1.5rem;
    display: inline-block;
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2.2rem;
    color: #f5c518;
    letter-spacing: 0.1em;
}
.countdown-label {
    font-family: 'Inter', sans-serif;
    font-size: 0.7rem;
    letter-spacing: 0.2em;
    color: #555;
    text-transform: uppercase;
    margin-top: 0.3rem;
}

/* Section headers */
.section-header {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.6rem;
    letter-spacing: 0.12em;
    color: #f5c518;
    border-bottom: 1px solid #222;
    padding-bottom: 0.4rem;
    margin-top: 2.5rem;
    margin-bottom: 1.2rem;
}

/* Team cards */
.team-card {
    background: #111;
    border: 1px solid #1e1e1e;
    border-radius: 6px;
    padding: 1.2rem 1.4rem;
    position: relative;
    overflow: hidden;
}
.team-card::before {
    content: '';
    position: absolute;
    top: 0; left: 0;
    width: 3px; height: 100%;
    background: #f5c518;
}
.team-name {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.4rem;
    letter-spacing: 0.1em;
    color: #fff;
    margin-bottom: 0.3rem;
}
.hpi-score {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 2.8rem;
    color: #f5c518;
    line-height: 1;
}
.hpi-breakdown {
    font-family: 'Inter', sans-serif;
    font-size: 0.72rem;
    color: #555;
    letter-spacing: 0.05em;
    margin-top: 0.3rem;
}

/* H2H table */
.h2h-row {
    background: #111;
    border: 1px solid #1e1e1e;
    border-radius: 4px;
    padding: 0.8rem 1.2rem;
    margin-bottom: 0.5rem;
    font-family: 'Inter', sans-serif;
    font-size: 0.85rem;
    color: #ccc;
}
.h2h-matchup {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 1.1rem;
    color: #fff;
    letter-spacing: 0.05em;
}

/* Chat */
.chat-container {
    background: #0d0d0d;
    border: 1px solid #1e1e1e;
    border-radius: 8px;
    padding: 1.5rem;
    min-height: 200px;
    max-height: 500px;
    overflow-y: auto;
    margin-bottom: 1rem;
}
.chat-user {
    background: #1a1a1a;
    border-left: 3px solid #f5c518;
    border-radius: 4px;
    padding: 0.7rem 1rem;
    margin-bottom: 0.8rem;
    font-family: 'Inter', sans-serif;
    font-size: 0.88rem;
    color: #ddd;
}
.chat-ai {
    background: #111;
    border-left: 3px solid #444;
    border-radius: 4px;
    padding: 0.7rem 1rem;
    margin-bottom: 0.8rem;
    font-family: 'Inter', sans-serif;
    font-size: 0.88rem;
    color: #aaa;
    line-height: 1.6;
}
.chat-label {
    font-family: 'Bebas Neue', sans-serif;
    font-size: 0.7rem;
    letter-spacing: 0.15em;
    margin-bottom: 0.3rem;
}
.chat-label-user { color: #f5c518; }
.chat-label-ai { color: #444; }

/* Streamlit input override */
.stTextInput > div > div > input {
    background: #111 !important;
    border: 1px solid #333 !important;
    color: #e8e8e8 !important;
    border-radius: 4px !important;
    font-family: 'Inter', sans-serif !important;
}
.stButton > button {
    background: #f5c518 !important;
    color: #0a0a0a !important;
    font-family: 'Bebas Neue', sans-serif !important;
    font-size: 1rem !important;
    letter-spacing: 0.1em !important;
    border: none !important;
    border-radius: 4px !important;
    padding: 0.5rem 1.5rem !important;
}
.stButton > button:hover {
    background: #d4a800 !important;
}
</style>
""", unsafe_allow_html=True)


# ── Data calculation (cached) ──────────────────────────────────────────────────
@st.cache_data
def load_and_compute():
    df = pd.read_csv("matches_1930_2022.csv", encoding="latin1")
    elo_df = pd.read_csv("elo_ratings_wc2026.csv")

    group_c_teams = ["Brazil", "Morocco", "Scotland", "Haiti"]

    group_c_matches = df[
        df["home_team"].isin(group_c_teams) |
        df["away_team"].isin(group_c_teams)
    ]

    # Win rates
    win_rates = {}
    for team in group_c_teams:
        team_matches = group_c_matches[
            (group_c_matches["home_team"] == team) |
            (group_c_matches["away_team"] == team)
        ]
        wins = team_matches[
            ((team_matches["home_team"] == team) & (team_matches["home_score"] > team_matches["away_score"])) |
            ((team_matches["away_team"] == team) & (team_matches["away_score"] > team_matches["home_score"]))
        ]
        total = len(team_matches)
        win_rates[team] = (len(wins) / total * 100) if total > 0 else 0

    max_rate = max(win_rates.values())
    dna_scores = {team: round((rate / max_rate) * 100, 1) for team, rate in win_rates.items()}

    # ELO
    group_c_elo = elo_df[elo_df["country"].isin(group_c_teams)]
    latest_elo = group_c_elo[group_c_elo["year"] == 2026].groupby("country")["rating"].last()
    max_elo = latest_elo.max()
    elo_scores = {team: round((latest_elo[team] / max_elo) * 100, 1) for team in group_c_teams}

    # HPI
    hpi_scores = {
        team: round((dna_scores[team] * 0.5) + (elo_scores[team] * 0.5), 1)
        for team in group_c_teams
    }

    # H2H
    h2h_records = {}
    for team1, team2 in itertools.combinations(group_c_teams, 2):
        h2h = df[
            ((df["home_team"] == team1) & (df["away_team"] == team2)) |
            ((df["home_team"] == team2) & (df["away_team"] == team1))
        ]
        total = len(h2h)
        if total == 0:
            h2h_records[(team1, team2)] = None
            continue
        t1w = len(h2h[
            ((h2h["home_team"] == team1) & (h2h["home_score"] > h2h["away_score"])) |
            ((h2h["away_team"] == team1) & (h2h["away_score"] > h2h["home_score"]))
        ])
        t2w = len(h2h[
            ((h2h["home_team"] == team2) & (h2h["home_score"] > h2h["away_score"])) |
            ((h2h["away_team"] == team2) & (h2h["away_score"] > h2h["home_score"]))
        ])
        draws = total - t1w - t2w
        h2h_records[(team1, team2)] = {"total": total, team1: t1w, team2: t2w, "draws": draws}

    return group_c_teams, dna_scores, elo_scores, hpi_scores, h2h_records



def build_chart(hpi_scores):
    teams = list(hpi_scores.keys())
    scores = list(hpi_scores.values())
    colors = ["#f5c518", "#c0392b", "#003f87", "#006b3f"]

    fig, ax = plt.subplots(figsize=(9, 4))
    fig.patch.set_facecolor("#0a0a0a")
    ax.set_facecolor("#0a0a0a")

    bars = ax.barh(teams, scores, color=colors, height=0.55)

    for i, (bar, score) in enumerate(zip(bars, scores)):
        ax.text(score + 1, i, str(score), va="center",
                color="#888", fontsize=10, fontweight="bold")

    ax.set_xlim(0, 115)
    ax.set_xlabel("HPI Score", color="#555", fontsize=9)
    ax.tick_params(colors="#888", labelsize=10)
    for spine in ax.spines.values():
        spine.set_edgecolor("#1e1e1e")
    ax.xaxis.label.set_color("#555")
    ax.tick_params(axis="x", colors="#555")
    ax.tick_params(axis="y", colors="#ccc")
    ax.grid(axis="x", color="#1a1a1a", linewidth=0.8)

    plt.tight_layout()
    return fig


# ── Build context string for Groq ─────────────────────────────────────────────
def build_context(hpi_scores, dna_scores, elo_scores, h2h_records):
    ctx = "=== WC 2026 GROUP C DATA ===\n\n"
    ctx += "HPI SCORES (Tournament DNA 50% + ELO Strength 50%):\n"
    for team, score in sorted(hpi_scores.items(), key=lambda x: -x[1]):
        ctx += f"  {team}: {score}/100  (DNA: {dna_scores[team]} | ELO: {elo_scores[team]})\n"

    ctx += "\nHEAD TO HEAD RECORDS:\n"
    for (t1, t2), record in h2h_records.items():
        if record is None:
            ctx += f"  {t1} vs {t2}: No historical matches\n"
        else:
            ctx += f"  {t1} vs {t2}: {record['total']} matches — {t1} {record[t1]} Wins, {t2} {record[t2]} Wins, {record['draws']} Draws\n"

    ctx += "\nMATCH SCHEDULE (Group C):\n"
    ctx += "  Brazil vs Morocco — June 13 (USA) / June 14 (India)\n"
    ctx += "  Scotland vs Haiti — June 13 (USA) / June 14 (India)\n"

    return ctx


# ── Load data ──────────────────────────────────────────────────────────────────
group_c_teams, dna_scores, elo_scores, hpi_scores, h2h_records = load_and_compute()
context = build_context(hpi_scores, dna_scores, elo_scores, h2h_records)
client = Groq(api_key=os.environ.get("GROQ_API_KEY"))

SYSTEM_PROMPT = f"""You are an expert football analyst for WC 2026 Group C.
You have access to the following calculated data — always use it as your primary source.
For squad info, player names, recent form, and tactics, use your own football knowledge.
Be direct, punchy, and analytical. No waffle.

{context}
"""

# ── Chat state ─────────────────────────────────────────────────────────────────
if "messages" not in st.session_state:
    st.session_state.messages = []


# ══════════════════════════════════════════════════════════════════════════════
#  LAYOUT
# ══════════════════════════════════════════════════════════════════════════════

# Hero
col_title, col_countdown = st.columns([3, 1])
with col_title:
    st.markdown('<p class="hero-title">GROUP C<br>ANALYZER</p>', unsafe_allow_html=True)
    st.markdown('<p class="hero-sub">FIFA World Cup 2026 · Human Performance Index</p>', unsafe_allow_html=True)
with col_countdown:
    st.markdown("<br><br>", unsafe_allow_html=True)
    st.markdown('<div class="countdown-box">3 DAYS</div><div class="countdown-label">Until Kickoff</div>', unsafe_allow_html=True)

st.markdown("---")

# ── HPI Scores ────────────────────────────────────────────────────────────────
st.markdown('<p class="section-header">⚡ HUMAN PERFORMANCE INDEX</p>', unsafe_allow_html=True)

team_colors = {"Brazil": "#f5c518", "Morocco": "#c0392b", "Scotland": "#003f87", "Haiti": "#006b3f"}
sorted_teams = sorted(hpi_scores.items(), key=lambda x: -x[1])

cols = st.columns(4)
for col, (team, score) in zip(cols, sorted_teams):
    with col:
        st.markdown(f"""
        <div class="team-card">
            <div class="team-name">{team}</div>
            <div class="hpi-score">{score}</div>
            <div class="hpi-breakdown">DNA {dna_scores[team]} · ELO {elo_scores[team]}</div>
        </div>
        """, unsafe_allow_html=True)

st.markdown("<br>", unsafe_allow_html=True)
fig = build_chart(hpi_scores)
st.pyplot(fig, use_container_width=True)
plt.close()

# ── H2H Records ───────────────────────────────────────────────────────────────
st.markdown('<p class="section-header">🔁 HEAD TO HEAD RECORDS</p>', unsafe_allow_html=True)

for (t1, t2), record in h2h_records.items():
    if record is None:
        st.markdown(f"""
        <div class="h2h-row">
            <span class="h2h-matchup">{t1} vs {t2}</span>
            &nbsp;&nbsp;<span style="color:#444">No historical matches found</span>
        </div>""", unsafe_allow_html=True)
    else:
        st.markdown(f"""
        <div class="h2h-row">
            <span class="h2h-matchup">{t1} vs {t2}</span>
            &nbsp;&nbsp;·&nbsp;&nbsp;
            {record['total']} matches played
            &nbsp;&nbsp;·&nbsp;&nbsp;
            <span style="color:#f5c518">{t1} {record[t1]} Wins</span>
            &nbsp;·&nbsp;
            <span style="color:#aaa">{t2} {record[t2]} Wins</span>
            &nbsp;·&nbsp;
            <span style="color:#555">{record['draws']} Draws</span>
        </div>""", unsafe_allow_html=True)

# ── AI Chat ───────────────────────────────────────────────────────────────────
st.markdown('<p class="section-header">🤖 ASK THE ANALYST</p>', unsafe_allow_html=True)
st.markdown('<p style="font-family:Inter,sans-serif;font-size:0.8rem;color:#444;margin-bottom:1rem;">Ask anything about Group C — predictions, matchups, tactics, who qualifies.</p>', unsafe_allow_html=True)

# Render chat history
chat_html = '<div class="chat-container">'
if not st.session_state.messages:
    chat_html += '<p style="color:#333;font-family:Inter,sans-serif;font-size:0.85rem;">No questions yet. Ask something below.</p>'
for msg in st.session_state.messages:
    if msg["role"] == "user":
        chat_html += f'<div class="chat-user"><div class="chat-label chat-label-user">YOU</div>{msg["content"]}</div>'
    else:
        chat_html += f'<div class="chat-ai"><div class="chat-label chat-label-ai">ANALYST</div>{msg["content"]}</div>'
chat_html += '</div>'
st.markdown(chat_html, unsafe_allow_html=True)

# Input
input_col, btn_col = st.columns([5, 1])
with input_col:
    user_input = st.text_input(
        label="question",
        label_visibility="hidden",
        placeholder="Who wins Brazil vs Morocco? Will Scotland qualify? How dangerous is Haiti?",
        key="chat_input"
    )
with btn_col:
    st.markdown("<br>", unsafe_allow_html=True)
    send = st.button("ASK →")

if send and user_input.strip():
    st.session_state.messages.append({"role": "user", "content": user_input.strip()})

    with st.spinner("Analyzing..."):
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

# Clear chat
if st.session_state.messages:
    if st.button("Clear chat"):
        st.session_state.messages = []
        st.rerun()