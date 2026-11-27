import json
import os
import re
import socket
import time
import warnings
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import requests
import streamlit as st
import yfinance as yf

warnings.filterwarnings("ignore")

# ==============================================================================
# PAGE CONFIG & CLASSIFIED BLOOMBERG-FOR-SPIES TERMINAL STYLING
# ==============================================================================
st.set_page_config(
    page_title="LIBE INTEL // BLOOMBERG SPY TERMINAL v3.5",
    page_icon="🕵️",
    layout="wide",
    initial_sidebar_state="collapsed",
)

st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;600;700&family=Inter:wght@400;600;700&display=swap');

    .stApp {
        background-color: #05080F;
        color: #E2E8F0;
        font-family: 'Inter', sans-serif;
    }
    .block-container { padding-top: 0.8rem; padding-bottom: 2.5rem; max-width: 1360px; }

    /* Top Classified Bloomberg Header Bar */
    .spy-topbar {
        background: linear-gradient(90deg, #0A0F1C 0%, #111827 50%, #0A0F1C 100%);
        border-top: 2px solid #FF9900;
        border-bottom: 1px solid #1E293B;
        border-left: 1px solid #1E293B;
        border-right: 1px solid #1E293B;
        padding: 10px 16px;
        margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace;
        display: flex;
        justify-content: space-between;
        align-items: center;
        flex-wrap: wrap;
        gap: 8px;
    }
    .spy-title { color: #FF9900; font-weight: 700; font-size: 1.05rem; letter-spacing: 1px; }
    .spy-badge {
        background-color: #052E16; color: #00FF9C; border: 1px solid #00FF9C;
        padding: 2px 8px; border-radius: 3px; font-size: 0.74rem; font-weight: 700;
    }
    .spy-badge-amber {
        background-color: #2A1A04; color: #FF9900; border: 1px solid #FF9900;
        padding: 2px 8px; border-radius: 3px; font-size: 0.74rem; font-weight: 700;
    }

    /* Tactical Section Headers */
    .sec-hdr {
        font-family: 'JetBrains Mono', monospace;
        color: #FF9900;
        font-size: 0.96rem;
        font-weight: 700;
        letter-spacing: 0.8px;
        text-transform: uppercase;
        border-bottom: 1px solid #1F2937;
        padding-bottom: 4px;
        margin-top: 14px;
        margin-bottom: 10px;
    }

    /* Verdict Dossier Banners */
    .verdict-buynow {
        background: linear-gradient(135deg, #032B1E 0%, #073B28 100%);
        border: 2px solid #00FF9C; border-left: 6px solid #00FF9C;
        border-radius: 6px; padding: 14px 18px; color: #ECFDF5; margin-bottom: 10px;
        box-shadow: 0 0 22px rgba(0, 255, 156, 0.20);
        font-family: 'JetBrains Mono', monospace;
    }
    .verdict-buy {
        background-color: #092418; border: 1.5px solid #22C55E; border-left: 6px solid #22C55E;
        border-radius: 6px; padding: 13px 18px; color: #DCFCE7; margin-bottom: 10px;
        font-family: 'JetBrains Mono', monospace;
    }
    .verdict-hold {
        background-color: #1F1707; border: 1.5px solid #FF9900; border-left: 6px solid #FF9900;
        border-radius: 6px; padding: 13px 18px; color: #FEF3C7; margin-bottom: 10px;
        font-family: 'JetBrains Mono', monospace;
    }
    .verdict-avoid {
        background-color: #2B0A10; border: 1.5px solid #FF3355; border-left: 6px solid #FF3355;
        border-radius: 6px; padding: 13px 18px; color: #FFE4E6; margin-bottom: 10px;
        font-family: 'JetBrains Mono', monospace;
    }

    /* Tactical Cards */
    .intel-box {
        background-color: #0B111E; border: 1px solid #1E293B; border-left: 3px solid #00D4FF;
        border-radius: 6px; padding: 13px 15px; margin-bottom: 10px;
    }
    .execution-box {
        background-color: #0A1422; border: 1px solid #FF9900; border-left: 5px solid #FF9900;
        border-radius: 6px; padding: 13px 16px; margin-bottom: 12px;
        font-family: 'JetBrains Mono', monospace; font-size: 0.88rem;
    }
    .boardroom-box {
        background-color: #0A0E18; border: 1px solid #334155; border-left: 4px solid #A855F7;
        border-radius: 6px; padding: 16px 18px; margin-top: 8px; margin-bottom: 14px;
    }
    .lesson-box {
        background-color: #091628; border: 1px solid #1E3A5F; border-left: 4px solid #00D4FF;
        border-radius: 6px; padding: 10px 14px; margin: 7px 0; color: #DBEAFE; font-size: 0.91rem;
    }
    .filing-scan-clean {
        background-color: #062118; border: 1px solid #10B981; border-radius: 6px;
        padding: 10px 14px; color: #A7F3D0; margin-bottom: 10px; font-family: 'JetBrains Mono', monospace; font-size: 0.85rem;
    }
    .filing-scan-warn {
        background-color: #2D0C14; border: 1px solid #FF3355; border-radius: 6px;
        padding: 10px 14px; color: #FECDD3; margin-bottom: 10px; font-family: 'JetBrains Mono', monospace; font-size: 0.85rem;
    }
    .hold-context-box {
        background-color: #0D1B33; border: 1.5px solid #00D4FF;
        border-radius: 6px; padding: 13px 15px; margin-bottom: 10px; color: #E0F2FE;
    }
    .alert-trigger-buy {
        background-color: #042F20; border: 2px solid #00FF9C;
        border-radius: 6px; padding: 12px 15px; margin-bottom: 10px; color: #D1FAE5;
    }
    .alert-trigger-avoid {
        background-color: #360813; border: 2px solid #FF3355;
        border-radius: 6px; padding: 12px 15px; margin-bottom: 10px; color: #FFE4E6;
    }

    /* Executive Spy Dossier Cards (8 Archetypes) */
    .exec-card-elite {
        background-color: #071D26; border: 1px solid #00D4FF; border-top: 3px solid #00FF9C;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }
    .exec-card-mid {
        background-color: #19150A; border: 1px solid #785513; border-top: 3px solid #FF9900;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }
    .exec-card-danger {
        background-color: #240A10; border: 1px solid #7F1D1D; border-top: 3px solid #FF3355;
        border-radius: 6px; padding: 11px 13px; margin-bottom: 8px;
    }

    .insider-alert-red {
        background-color: #2B0B12; border: 1px solid #FF3355; border-left: 4px solid #FF3355;
        border-radius: 6px; padding: 11px 14px; color: #FECACA; margin-bottom: 10px;
    }
    .insider-alert-green {
        background-color: #062519; border: 1px solid #00FF9C; border-left: 4px solid #00FF9C;
        border-radius: 6px; padding: 11px 14px; color: #BBF7D0; margin-bottom: 10px;
    }
    .insider-alert-neutral {
        background-color: #0E1626; border: 1px solid #334155; border-left: 4px solid #64748B;
        border-radius: 6px; padding: 11px 14px; color: #CBD5E1; margin-bottom: 10px;
    }

    .flag-green { color: #00FF9C; font-weight: 600; }
    .flag-red   { color: #FF5577; font-weight: 600; }
    .mono { font-family: 'JetBrains Mono', monospace; }

    /* Streamlit metric styling */
    div[data-testid="stMetric"] {
        background-color: #0B111E;
        border: 1px solid #1E293B;
        border-radius: 6px;
        padding: 10px 12px;
    }
    div[data-testid="stMetricLabel"] { color: #94A3B8 !important; font-family: 'JetBrains Mono', monospace; font-size: 0.78rem !important; }
    div[data-testid="stMetricValue"] { color: #F8FAFC !important; font-family: 'JetBrains Mono', monospace; font-size: 1.28rem !important; }

    @media (max-width: 768px) {
        .block-container { padding-left: 0.5rem; padding-right: 0.5rem; }
        .spy-title { font-size: 0.88rem; }
    }
</style>
""", unsafe_allow_html=True)

SEC_HEADERS = {"User-Agent": "LibeFundSpyTerminal/3.5 (contact: research@libefund.local)"}
WATCHLIST_FILE = "whisperer_watchlist.json"
DILUTION_FORMS = {"S-3", "S-3/A", "424B5", "S-1", "S-1/A", "F-3", "F-3/A", "424B4", "RW"}

PENNY_UNIVERSE = [
    "EGHT", "GCTS", "CGTX", "QSI", "PSEC", "CAN", "INO", "BITF",
    "BBAI", "OPEN", "PLUG", "SNDL", "RIG", "DNA", "BLNK", "GSAT",
    "CLOV", "KULR", "MVST", "SES", "OUST", "WKHS", "NNOX", "ARBE"
]
MID_LARGE_UNIVERSE = [
    "SOFI", "RKLB", "ASTS", "INTC", "PYPL", "UBER", "NU", "HOOD",
    "PATH", "MARA", "CLSK", "RIVN", "SNAP", "F", "BABA", "KBH",
    "TOL", "LEN", "DHI", "AFRM", "UPST", "ON", "MRVL", "MU",
    "ARM", "SMCI", "AMD", "HIMS", "CELH", "DKNG", "RBLX", "U",
    "IONQ", "RGTI", "QBTS", "OKLO", "SMR", "CCJ", "HAL", "SLB"
]
FULL_UNIVERSE = list(dict.fromkeys(PENNY_UNIVERSE + MID_LARGE_UNIVERSE))

POSITIVE_NEWS_KW = [
    "contract", "award", "fda", "approval", "approved", "clearance", "beat",
    "raises guidance", "raised guidance", "upgrade", "partnership", "deal",
    "acquisition", "buyout", "merger", "refinanc", "credit facility",
    "buyback", "repurchase", "record revenue", "breakthrough", "milestone",
    "order", "backlog", "expansion", "positive results", "phase 3", "pdufa"
]
TOXIC_NEWS_KW = [
    "offering", "public offering", "direct offering", "registered direct",
    "at-the-market", "atm ", "dilution", "warrant", "reverse split",
    "delisting", "sec investigation", "subpoena", "lawsuit", "class action",
    "bankruptcy", "chapter 11", "going concern", "misses", "missed",
    "cuts guidance", "lowers guidance", "downgrade", "cfo resigns", "ceo resigns",
    "restatement", "clinical hold", "failed trial", "halts trial", "convertible note"
]

# Forensic scanner regexes for reading 6-K / 8-K / 10-Q / 10-K / 20-F raw text
FILING_RED_PATTERNS = [
    ("Going Concern (Κίνδυνος επιβίωσης)", r"going\s+concern|substantial\s+doubt"),
    ("Offering / ATM / Νέες Μετοχές", r"at-the-market|public\s+offering|registered\s+direct|equity\s+distribution\s+agreement|shelf\s+registration"),
    ("Convertible Debt / Warrants (Παγίδα dilution)", r"convertible\s+senior\s+notes|convertible\s+notes|pre-funded\s+warrants|warrant\s+exercise"),
    ("Reverse Split / Delisting", r"reverse\s+stock\s+split|nasdaq\s+deficiency|minimum\s+bid\s+price|delisting"),
    ("SEC Investigation / Αγωγές / Restatement", r"sec\s+investigation|subpoena|restatement\s+of\s+financial|material\s+weakness|class\s+action"),
    ("Παραίτηση CFO / CEO / Ελεγκτή", r"resignation\s+of\s+(?:chief|cfo|ceo)|change\s+in\s+certifying\s+accountant"),
    ("Παραβίαση Όρων Δανείου (Covenant Default)", r"event\s+of\s+default|covenant\s+breach|waiver\s+agreement"),
]
FILING_GREEN_PATTERNS = [
    ("Αγορά Ιδίων Μετοχών (Share Buyback)", r"share\s+repurchase|buyback\s+program"),
    ("Αύξηση Backlog / RPO (Κρυφές Παραγγελίες)", r"remaining\s+performance\s+obligations|record\s+backlog|order\s+backlog"),
    ("Νέο Μεγάλο Συμβόλαιο / Έγκριση", r"multi-year\s+agreement|master\s+services\s+agreement|fda\s+approval|strategic\s+partnership"),
]


# ==============================================================================
# FORMATTING & STORAGE HELPERS
# ==============================================================================
def fmt_big_usd(val) -> str:
    """Formats large USD amounts cleanly without overflowing KPI cards ($302.4B, $261.8M, $450K)."""
    if val is None or (isinstance(val, float) and np.isnan(val)):
        return "N/A"
    av = abs(float(val))
    sign = "-" if float(val) < 0 else ""
    if av >= 1e12:
        return f"{sign}${av/1e12:.2f}T"
    if av >= 1e9:
        return f"{sign}${av/1e9:.2f}B"
    if av >= 1e6:
        return f"{sign}${av/1e6:.1f}M"
    if av >= 1e3:
        return f"{sign}${av/1e3:.0f}K"
    return f"{sign}${av:,.0f}"


def load_watchlist() -> dict:
    if "watchlist" not in st.session_state:
        data = {}
        if os.path.exists(WATCHLIST_FILE):
            try:
                with open(WATCHLIST_FILE, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}
        st.session_state["watchlist"] = data
    return st.session_state["watchlist"]


def save_watchlist(wl: dict):
    st.session_state["watchlist"] = wl
    try:
        with open(WATCHLIST_FILE, "w", encoding="utf-8") as f:
            json.dump(wl, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


def get_local_ip() -> str:
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except Exception:
        return "127.0.0.1"


def get_saved_gemini_key() -> str:
    """Reads GEMINI_API_KEY from Streamlit Cloud Secrets automatically if configured."""
    try:
        return st.secrets.get("GEMINI_API_KEY", "")
    except Exception:
        return os.environ.get("GEMINI_API_KEY", "")


# ==============================================================================
# SECTOR-SPECIFIC MACRO OVERLAY MAPPER
# ==============================================================================
def get_sector_macro_profile(sector: str, industry: str, ism_mfg: float, ism_srv: float) -> dict:
    blob = f"{sector} {industry}".lower()
    if any(k in blob for k in ("homebuild", "residential", "construction", "building", "real estate", "reit", "lumber", "engineering")):
        return {
            "sector_tag": "🏗️ Κατασκευές / Real Estate",
            "indicators": [
                "US Building Permits (Άδειες Οικοδομής — πρόδρομος δείκτης ζήτησης 3-6 μήνες μπροστά)",
                "Housing Starts & NAHB Housing Market Index (κλίμα κατασκευαστών)",
                "30-Year Fixed Mortgage Rates (κάθε -0.5% στα επιτόκια εκτοξεύει τις πωλήσεις σπιτιών)",
                "Κόστος Ξυλείας (Lumber) & Χαλκού (Copper) — χτυπάει απευθείας το Gross Margin",
            ],
            "regime_note": f"Με ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}, έλεγξε αν οι Building Permits ανεβαίνουν 2 συνεχόμενους μήνες και αν τα 30ετή στεγαστικά υποχωρούν κάτω από το 6.5%."
        }
    if any(k in blob for k in ("semiconductor", "software", "technology", "hardware", "ai", "cloud", "communication", "internet", "quantum")):
        return {
            "sector_tag": "💻 Τεχνολογία / AI / Quantum / Chips",
            "indicators": [
                "ISM Manufacturing & Services New Orders (εταιρικές δαπάνες IT & κεφαλαιουχικός εξοπλισμός)",
                "Hyperscaler CapEx Guidance (MSFT, GOOGL, META, AMZN — το καύσιμο για AI & chips)",
                "Semiconductor Book-to-Bill Ratio (>1.0 = οι παραγγελίες ξεπερνούν τις παραδόσεις)",
                "10-Year US Treasury Yield (υψηλά επιτόκια πιέζουν τις αποτιμήσεις growth/deep-tech μετοχών)",
            ],
            "regime_note": f"ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}: " + ("Ούριος άνεμος (>50) για enterprise IT/CapEx budgets." if ism_mfg >= 50 and ism_srv >= 50 else "Πίεση στα budgets — απαιτείται αυτόνομη ανάπτυξη >25%.")
        }
    if any(k in blob for k in ("biotech", "pharma", "drug", "health", "medical", "therapeut", "diagnostic")):
        return {
            "sector_tag": "🧬 Biotech / Υγεία",
            "indicators": [
                "Ημερολόγιο FDA / PDUFA Dates & AdComm Meetings (δυαδικοί καταλύτες +100% ή -60%)",
                "Κλινικά Δεδομένα Φάσης 2/3 & Cash Runway (οι biotech τυπώνουν μετοχές αμέσως μετά από καλά νέα!)",
                "Δείκτης XBI (SPDR S&P Biotech ETF) — δείχνει αν οι θεσμικοί βάζουν χρήμα στον κλάδο",
                "Πορεία Επιτοκίων Fed (οι κλινικές biotech εξαρτώνται από φθηνή χρηματοδότηση)",
            ],
            "regime_note": "Στις biotech το #1 κριτήριο είναι το Cash Runway (>12 μήνες) και η ημερομηνία FDA/κλινικών αποτελεσμάτων."
        }
    if any(k in blob for k in ("oil", "gas", "energy", "drilling", "mining", "metal", "uranium", "solar", "utilities")):
        return {
            "sector_tag": "⛽ Ενέργεια / Πρώτες Ύλες",
            "indicators": [
                "Baker Hughes Rig Count (πόσες γεωτρήσεις ανοίγουν/κλείνουν κάθε εβδομάδα)",
                "EIA Weekly Petroleum / Natural Gas Inventories (αποθέματα ΗΠΑ)",
                "Τιμή Spot & Forward Curve (WTI, Brent, Uranium, Copper, Gold)",
                "ISM Manufacturing PMI & Κινεζική Βιομηχανική Παραγωγή",
            ],
            "regime_note": f"Με ISM Mfg στο {ism_mfg:.1f}, παρακολούθησε τα εβδομαδιαία αποθέματα EIA και το Rig Count."
        }
    if any(k in blob for k in ("bank", "financial", "fintech", "credit", "insurance", "capital market")):
        return {
            "sector_tag": "🏦 Χρηματοοικονομικά / Fintech",
            "indicators": [
                "Καμπύλη Αποδόσεων (2s10s Yield Curve) — απότομη καμπύλη = υψηλότερα καθαρά έσοδα τόκων (NIM)",
                "Fed Funds / Κεντρική Τράπεζα Επιτόκια (π.χ. Selic για Βραζιλία, Fed για ΗΠΑ)",
                "Consumer Credit Card & Loan Delinquencies (καθυστερήσεις δανείων νοικοκυριών)",
                "ISM Services PMI (υγεία κατανάλωσης & δανεισμού)",
            ],
            "regime_note": f"ISM Services {ism_srv:.1f}: Πρόσεξε τις προβλέψεις επισφαλών δανείων (credit loss provisions) και το κόστος χρηματοδότησης."
        }
    return {
        "sector_tag": f"🏭 Βιομηχανία / Εμπόριο ({sector or 'General'})",
        "indicators": [
            "ISM Manufacturing PMI & New Orders vs Inventories (πρόδρομος δείκτης παραγγελιών)",
            "ISM Services PMI & US Retail Sales (ένταση τελικής ζήτησης)",
            "Durable Goods Orders & Freight/Shipping Rates (Baltic Dry / Freightos)",
            "Κόστος Ενέργειας & Πρώτων Υλών (πίεση στα περιθώρια κέρδους)",
        ],
        "regime_note": f"ISM Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}: " + ("Επέκταση (>50) — ευνοεί breakouts και αύξηση παραγγελιών." if ism_mfg >= 50 else "Συρρίκνωση (<50) — προσοχή σε αποθέματα.")
    }


# ==============================================================================
# LIVE MARKET MOVERS FETCHER
# ==============================================================================
@st.cache_data(ttl=900)
def fetch_live_movers() -> list:
    movers = []
    endpoints = [
        "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&scrIds=most_actives&count=30",
        "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&scrIds=day_gainers&count=25",
        "https://query1.finance.yahoo.com/v1/finance/screener/predefined/saved?formatted=false&scrIds=small_cap_gainers&count=25",
    ]
    headers = {"User-Agent": "Mozilla/5.0"}
    for url in endpoints:
        try:
            r = requests.get(url, headers=headers, timeout=8)
            if r.status_code == 200:
                quotes = r.json().get("finance", {}).get("result", [{}])[0].get("quotes", [])
                for q in quotes:
                    sym = q.get("symbol", "")
                    px = q.get("regularMarketPrice") or 0
                    if sym and sym.isalpha() and len(sym) <= 5 and 0.20 <= px <= 125.0:
                        movers.append(sym.upper())
        except Exception:
            continue
    return list(dict.fromkeys(movers))


# ==============================================================================
# SEC EDGAR LIVE ENGINE + REAL FORM 4 XML + 6-K / 8-K / 10-K TEXT FORENSICS
# ==============================================================================
@st.cache_data(ttl=86400)
def load_sec_ticker_map() -> dict:
    url = "https://www.sec.gov/files/company_tickers.json"
    r = requests.get(url, headers=SEC_HEADERS, timeout=15)
    r.raise_for_status()
    raw = r.json()
    return {v["ticker"].upper(): str(v["cik_str"]).zfill(10) for v in raw.values()}


def _xml_text(parent, path: str, default: str = "") -> str:
    if parent is None:
        return default
    el = parent.find(path)
    return el.text.strip() if (el is not None and el.text) else default


def _parse_single_form4_xml(xml_url: str) -> list:
    txns = []
    try:
        r = requests.get(xml_url, headers=SEC_HEADERS, timeout=10)
        if r.status_code != 200:
            return txns
        root = ET.fromstring(r.content)

        owner_name = _xml_text(root, ".//reportingOwner/reportingOwnerId/rptOwnerName", "Unknown")
        is_dir = _xml_text(root, ".//reportingOwner/reportingOwnerRelationship/isDirector", "0").lower() in ("1", "true")
        is_10p = _xml_text(root, ".//reportingOwner/reportingOwnerRelationship/isTenPercentOwner", "0").lower() in ("1", "true")
        title = _xml_text(root, ".//reportingOwner/reportingOwnerRelationship/officerTitle", "")
        if not title:
            roles = []
            if is_dir:
                roles.append("Director")
            if is_10p:
                roles.append("10% Owner")
            title = " / ".join(roles) if roles else "Insider"

        aff_10b5 = _xml_text(root, ".//aff10b5One", "0").lower() in ("1", "true")
        footnotes_txt = " ".join([(fn.text or "") for fn in root.findall(".//footnotes/footnote")]).lower()
        is_10b5_1 = aff_10b5 or ("10b5-1" in footnotes_txt)

        t_upper = title.upper()
        is_c_suite = any(k in t_upper for k in ("CEO", "CHIEF EXECUTIVE", "CFO", "CHIEF FINANCIAL", "PRESIDENT", "COO", "CHAIRMAN", "CTO", "DIRECTOR"))

        for nt in root.findall(".//nonDerivativeTable/nonDerivativeTransaction"):
            t_date = _xml_text(nt, ".//transactionDate/value", "")
            code = _xml_text(nt, ".//transactionCoding/transactionCode", "").upper()
            try:
                shares = float(_xml_text(nt, ".//transactionAmounts/transactionShares/value", "0"))
            except Exception:
                shares = 0.0
            try:
                price = float(_xml_text(nt, ".//transactionAmounts/transactionPricePerShare/value", "0"))
            except Exception:
                price = 0.0
            try:
                post_shares = float(_xml_text(nt, ".//postTransactionAmounts/sharesOwnedFollowingTransaction/value", "0"))
            except Exception:
                post_shares = 0.0

            val_usd = shares * price
            if code in ("P", "S", "M", "A", "F", "G") and shares > 0:
                txns.append({
                    "Date": t_date,
                    "Insider": owner_name,
                    "Role": title,
                    "C_Suite": is_c_suite,
                    "Code": code,
                    "Action": {
                        "P": "BUY (Open Mkt)", "S": "SELL (Open Mkt)", "M": "Option Exer.",
                        "A": "Award/Grant", "F": "Tax Withhold", "G": "Gift"
                    }.get(code, code),
                    "Shares": shares,
                    "Price": price,
                    "Value_USD": val_usd,
                    "Plan_10b5_1": is_10b5_1,
                    "Post_Shares": post_shares,
                })
    except Exception:
        pass
    return txns


@st.cache_data(ttl=3600)
def fetch_sec_filing_text(doc_url: str, max_chars: int = 16000) -> str:
    if not doc_url:
        return ""
    try:
        r = requests.get(doc_url, headers=SEC_HEADERS, timeout=18, stream=True)
        raw_bytes = b""
        for chunk in r.iter_content(chunk_size=65536):
            raw_bytes += chunk
            if len(raw_bytes) > 700_000:
                break
        text = raw_bytes.decode("utf-8", errors="ignore")
        text = re.sub(r"<script.*?>.*?</script>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<style.*?>.*?</style>", " ", text, flags=re.S | re.I)
        text = re.sub(r"<[^>]+>", " ", text)
        text = re.sub(r"&nbsp;|&#160;|&amp;", " ", text)
        text = re.sub(r"\s+", " ", text).strip()
        return text[:max_chars]
    except Exception:
        return ""


def scan_filing_text_for_suspects(text: str) -> dict:
    """Scans raw 6-K / 8-K / 10-Q / 10-K / 20-F text for hidden legal/financial bombshells."""
    if not text:
        return {"red_hits": [], "green_hits": [], "snippets": []}
    red_hits, green_hits, snippets = [], [], []
    for label, pat in FILING_RED_PATTERNS:
        m = re.search(pat, text, flags=re.I)
        if m:
            red_hits.append(label)
            start = max(0, m.start() - 90)
            end = min(len(text), m.end() + 140)
            snippets.append(f"⚠️ [{label}]: \"...{text[start:end].strip()}...\"")
    for label, pat in FILING_GREEN_PATTERNS:
        m = re.search(pat, text, flags=re.I)
        if m:
            green_hits.append(label)
    return {"red_hits": red_hits, "green_hits": green_hits, "snippets": snippets[:4]}


@st.cache_data(ttl=3600)
def fetch_sec_company_data(ticker: str, parse_form4_xml: bool = True, scan_latest_filings: bool = False) -> dict:
    ticker = ticker.upper().strip()
    tmap = load_sec_ticker_map()
    cik = tmap.get(ticker)
    if not cik:
        return {"found": False, "error": f"Δεν βρέθηκε CIK στη SEC για το {ticker} (πιθανώς εκτός SEC/OTC)."}

    sub_url = f"https://data.sec.gov/submissions/CIK{cik}.json"
    facts_url = f"https://data.sec.gov/api/xbrl/companyfacts/CIK{cik}.json"

    r_sub = requests.get(sub_url, headers=SEC_HEADERS, timeout=15)
    r_sub.raise_for_status()
    sub = r_sub.json()

    time.sleep(0.11)
    facts = {}
    try:
        r_f = requests.get(facts_url, headers=SEC_HEADERS, timeout=20)
        if r_f.status_code == 200:
            facts = r_f.json()
    except Exception:
        pass

    recent = sub.get("filings", {}).get("recent", {})
    forms = recent.get("form", [])
    dates = recent.get("filingDate", [])
    acc_nums = recent.get("accessionNumber", [])
    prim_docs = recent.get("primaryDocument", [])
    descs = recent.get("primaryDocDescription", [])

    cutoff_180d = (datetime.utcnow() - timedelta(days=180)).strftime("%Y-%m-%d")
    cutoff_365d = (datetime.utcnow() - timedelta(days=365)).strftime("%Y-%m-%d")

    dilution_hits, form4_recent, recent_events = [], [], []
    latest_annual, latest_interim = None, None
    is_foreign_fpi = False

    for f, d, acc, doc, desc in zip(forms, dates, acc_nums, prim_docs, descs):
        acc_clean = acc.replace("-", "")
        cik_int = str(int(cik))
        doc_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_clean}/{doc}"

        if f in ("20-F", "6-K", "F-1", "F-3"):
            is_foreign_fpi = True
        if f in ("10-K", "20-F") and latest_annual is None:
            latest_annual = {"form": f, "date": d, "url": doc_url}
        if f in ("10-Q", "6-K") and latest_interim is None:
            latest_interim = {"form": f, "date": d, "url": doc_url}
        if f in DILUTION_FORMS and d >= cutoff_365d:
            dilution_hits.append({"form": f, "date": d, "url": doc_url})
        if f == "4" and d >= cutoff_180d and len(form4_recent) < 12:
            raw_xml_doc = doc.split("/")[-1]
            raw_xml_url = f"https://www.sec.gov/Archives/edgar/data/{cik_int}/{acc_clean}/{raw_xml_doc}"
            form4_recent.append({"form": f, "date": d, "url": doc_url, "xml_url": raw_xml_url})
        if f in ("8-K", "6-K") and d >= cutoff_180d and len(recent_events) < 8:
            recent_events.append({"form": f, "date": d, "desc": desc or f, "url": doc_url})

    # Parse actual Form 4 XML
    insider_txns = []
    if parse_form4_xml and form4_recent:
        for f4 in form4_recent[:10]:
            if f4["xml_url"].lower().endswith(".xml"):
                time.sleep(0.10)
                insider_txns.extend(_parse_single_form4_xml(f4["xml_url"]))

    insider_summary = {
        "open_buys_usd": 0.0,
        "open_sells_usd": 0.0,
        "c_suite_buys_usd": 0.0,
        "c_suite_sells_usd": 0.0,
        "c_suite_non10b5_sells_usd": 0.0,
        "buy_insiders": set(),
        "sell_insiders": set(),
        "status": "NEUTRAL",
        "headline": "Καμία αξιοσημείωτη αγορά/πώληση ανοιχτής αγοράς (Form 4) το τελευταίο 6μηνο.",
        "txns": insider_txns,
    }
    for tx in insider_txns:
        if tx["Code"] == "P":
            insider_summary["open_buys_usd"] += tx["Value_USD"]
            insider_summary["buy_insiders"].add(tx["Insider"])
            if tx["C_Suite"]:
                insider_summary["c_suite_buys_usd"] += tx["Value_USD"]
        elif tx["Code"] == "S":
            insider_summary["open_sells_usd"] += tx["Value_USD"]
            insider_summary["sell_insiders"].add(tx["Insider"])
            if tx["C_Suite"]:
                insider_summary["c_suite_sells_usd"] += tx["Value_USD"]
                if not tx["Plan_10b5_1"]:
                    insider_summary["c_suite_non10b5_sells_usd"] += tx["Value_USD"]

    n_buyers = len(insider_summary["buy_insiders"])
    n_sellers = len(insider_summary["sell_insiders"])
    if insider_summary["c_suite_non10b5_sells_usd"] >= 150_000 or (insider_summary["open_sells_usd"] > 500_000 and insider_summary["open_buys_usd"] == 0 and n_sellers >= 2):
        insider_summary["status"] = "SUSPICIOUS_DUMP"
        insider_summary["headline"] = (
            f"ΥΠΟΠΤΕΣ ΠΩΛΗΣΕΙΣ C-SUITE/Δ.Σ.! Ανοιχτές πωλήσεις ${insider_summary['open_sells_usd']:,.0f} "
            f"({n_sellers} στελέχη | εκτός 10b5-1: ${insider_summary['c_suite_non10b5_sells_usd']:,.0f}) vs Αγορές $0."
        )
    elif insider_summary["c_suite_buys_usd"] >= 50_000 or (n_buyers >= 2 and insider_summary["open_buys_usd"] >= 50_000):
        insider_summary["status"] = "BULLISH_CLUSTER"
        insider_summary["headline"] = (
            f"ΙΣΧΥΡΗ ΑΓΟΡΑ INSIDERS (Code P)! {n_buyers} στελέχη αγόρασαν με δικά τους μετρητά "
            f"${insider_summary['open_buys_usd']:,.0f} (C-Suite: ${insider_summary['c_suite_buys_usd']:,.0f})."
        )
    elif insider_summary["open_sells_usd"] > 0:
        insider_summary["status"] = "ROUTINE_SELL"
        insider_summary["headline"] = f"Πωλήσεις ${insider_summary['open_sells_usd']:,.0f} ({n_sellers} στελέχη — κυρίως 10b5-1 ή μικρά ποσά)."
    elif insider_summary["open_buys_usd"] > 0:
        insider_summary["status"] = "MINOR_BUY"
        insider_summary["headline"] = f"Μικρές αγορές ανοιχτής αγοράς ${insider_summary['open_buys_usd']:,.0f} ({n_buyers} στελέχη)."
    elif is_foreign_fpi and len(form4_recent) == 0:
        insider_summary["headline"] = "Ξένος Εκδότης (FPI — 20-F/6-K): Οι ξένες εταιρείες συχνά εξαιρούνται από το αμερικανικό Form 4 (γι' αυτό εμφανίζει 0)."

    insider_summary["buy_insiders"] = list(insider_summary["buy_insiders"])
    insider_summary["sell_insiders"] = list(insider_summary["sell_insiders"])

    # Scan the actual text of the latest 6-K / 10-Q / 8-K and 10-K / 20-F for hidden red flags!
    filing_audit = {"red_hits": [], "green_hits": [], "snippets": [], "excerpt": "", "scanned_doc": ""}
    if scan_latest_filings:
        combined_text = ""
        scanned_labels = []
        if latest_interim:
            t1 = fetch_sec_filing_text(latest_interim["url"], max_chars=9000)
            if t1:
                combined_text += f"\n--- {latest_interim['form']} ({latest_interim['date']}) ---\n" + t1
                scanned_labels.append(f"{latest_interim['form']} ({latest_interim['date']})")
        if latest_annual:
            t2 = fetch_sec_filing_text(latest_annual["url"], max_chars=7000)
            if t2:
                combined_text += f"\n--- {latest_annual['form']} ({latest_annual['date']}) ---\n" + t2
                scanned_labels.append(f"{latest_annual['form']} ({latest_annual['date']})")
        res_scan = scan_filing_text_for_suspects(combined_text)
        filing_audit = {
            **res_scan,
            "excerpt": combined_text[:13000],
            "scanned_doc": " + ".join(scanned_labels),
        }

    # XBRL Facts
    us_gaap = facts.get("facts", {}).get("us-gaap", {})
    dei = facts.get("facts", {}).get("dei", {})

    def latest_series(namespace, tags, unit="USD", annual_only=False):
        for tag in tags:
            if tag not in namespace:
                continue
            units = namespace[tag].get("units", {})
            if unit not in units:
                continue
            items = [x for x in units[unit] if x.get("val") is not None]
            if annual_only:
                items = [x for x in items if x.get("form") in ("10-K", "20-F")]
            if not items:
                continue
            df_x = pd.DataFrame(items)
            df_x["end"] = pd.to_datetime(df_x["end"], errors="coerce")
            df_x = df_x.dropna(subset=["end"]).sort_values(["end", "filed"]).drop_duplicates("end", keep="last")
            if len(df_x) > 0:
                return df_x
        return pd.DataFrame()

    cash_df = latest_series(us_gaap, ["CashAndCashEquivalentsAtCarryingValue", "CashCashEquivalentsRestrictedCashAndRestrictedCashEquivalents", "Cash"])
    debt_df = latest_series(us_gaap, ["LongTermDebt", "LongTermDebtNoncurrent", "DebtCurrent", "LongTermDebtAndCapitalLeaseObligations"])
    rev_df = latest_series(us_gaap, ["RevenueFromContractWithCustomerExcludingAssessedTax", "Revenues", "SalesRevenueNet"], annual_only=True)
    rd_df = latest_series(us_gaap, ["ResearchAndDevelopmentExpense"], annual_only=True)
    ocf_df = latest_series(us_gaap, ["NetCashProvidedByUsedInOperatingActivities"])
    sh_df = latest_series(dei, ["EntityCommonStockSharesOutstanding"], unit="shares")
    if sh_df.empty:
        sh_df = latest_series(us_gaap, ["CommonStockSharesOutstanding", "WeightedAverageNumberOfDilutedSharesOutstanding"], unit="shares")

    def last_val(df_x):
        return float(df_x["val"].iloc[-1]) if not df_x.empty else None

    def yoy_growth(df_x):
        if len(df_x) < 2:
            return None
        v1, v0 = float(df_x["val"].iloc[-1]), float(df_x["val"].iloc[-2])
        return ((v1 / abs(v0)) - 1.0) * 100.0 if v0 != 0 else None

    share_dilution_yoy = None
    if len(sh_df) >= 2:
        latest_sh = float(sh_df["val"].iloc[-1])
        latest_dt = sh_df["end"].iloc[-1]
        prior_c = sh_df[sh_df["end"] <= latest_dt - pd.Timedelta(days=300)]
        if not prior_c.empty and float(prior_c["val"].iloc[-1]) > 0:
            share_dilution_yoy = (latest_sh / float(prior_c["val"].iloc[-1]) - 1.0) * 100.0

    return {
        "found": True,
        "cik": cik,
        "company_name": sub.get("name", ticker),
        "sic_desc": sub.get("sicDescription", "N/A"),
        "is_foreign_fpi": is_foreign_fpi,
        "latest_10k": latest_annual,
        "latest_10q": latest_interim,
        "dilution_filings_12m": dilution_hits,
        "form4_6m": form4_recent,
        "recent_events": recent_events,
        "insider_summary": insider_summary,
        "filing_audit": filing_audit,
        "xbrl": {
            "cash": last_val(cash_df),
            "debt": last_val(debt_df),
            "rev_latest": last_val(rev_df),
            "rev_yoy_pct": yoy_growth(rev_df),
            "rd_latest": last_val(rd_df),
            "rd_yoy_pct": yoy_growth(rd_df),
            "ocf_latest": last_val(ocf_df),
            "shares_latest": last_val(sh_df),
            "share_dilution_yoy_pct": share_dilution_yoy,
        },
    }


# ==============================================================================
# MARKET DATA ENGINE (STRICT DAILY 1D CANDLES + 20D BREAKOUT + STOP-LOSS LEVELS)
# ==============================================================================
@st.cache_data(ttl=900)
def fetch_market_snapshot(ticker: str) -> dict:
    tk = yf.Ticker(ticker)
    hist = tk.history(period="9mo", interval="1d", auto_adjust=False)
    if hist.empty or len(hist) < 25:
        return {"ok": False, "error": f"Ανεπαρκή ημερήσια δεδομένα τιμής για {ticker}."}

    hist = hist.dropna(subset=["Close", "Volume"]).copy()
    hist["EMA20"] = hist["Close"].ewm(span=20, adjust=False).mean()
    hist["EMA50"] = hist["Close"].ewm(span=50, adjust=False).mean()
    hist["Vol20"] = hist["Volume"].rolling(20).mean()
    hist["RVOL"] = hist["Volume"] / hist["Vol20"].replace(0, np.nan)

    # ATR 14 for realistic tactical Stop-Loss
    tr1 = hist["High"] - hist["Low"]
    tr2 = (hist["High"] - hist["Close"].shift(1)).abs()
    tr3 = (hist["Low"] - hist["Close"].shift(1)).abs()
    hist["ATR14"] = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1).rolling(14).mean()

    sma20 = hist["Close"].rolling(20).mean()
    std20 = hist["Close"].rolling(20).std()
    hist["BB_Upper"] = sma20 + 2 * std20
    hist["BB_Lower"] = sma20 - 2 * std20
    hist["BB_Width_Pct"] = (hist["BB_Upper"] - hist["BB_Lower"]) / sma20 * 100.0

    last = hist.iloc[-1]
    prev = hist.iloc[-2]
    day_chg_pct = (last["Close"] / prev["Close"] - 1.0) * 100.0
    rvol_last = float(last["RVOL"]) if pd.notna(last["RVOL"]) else 1.0
    rvol_5d_max = float(hist["RVOL"].tail(5).max()) if hist["RVOL"].tail(5).notna().any() else 1.0
    bb_now = float(last["BB_Width_Pct"]) if pd.notna(last["BB_Width_Pct"]) else 50.0
    bb_med = float(hist["BB_Width_Pct"].tail(60).median()) if hist["BB_Width_Pct"].tail(60).notna().any() else 50.0
    is_squeezed = bb_now < (bb_med * 0.85)
    atr14 = float(last["ATR14"]) if pd.notna(last["ATR14"]) else float(last["Close"] * 0.05)

    recent_5 = hist.tail(5)
    stealth_days = int(((recent_5["RVOL"] >= 2.0) & (recent_5["Close"].pct_change().abs() <= 0.15)).sum())

    # Breakout level = 20-day resistance high (excluding today if today already broke it)
    prior_20_high = float(hist["High"].iloc[-21:-1].max()) if len(hist) > 21 else float(hist["High"].tail(20).max())
    breakout_lvl = prior_20_high
    broke_out_today = float(last["Close"]) > prior_20_high
    support_lvl = max(0.01, min(float(hist["Low"].tail(12).min()), float(last["Close"]) - 1.5 * atr14))

    info = {}
    try:
        info = tk.info or {}
    except Exception:
        pass

    officers = []
    for off in (info.get("companyOfficers") or [])[:6]:
        if off.get("name"):
            officers.append({
                "name": off.get("name", "Unknown"),
                "title": off.get("title", "Executive"),
                "age": off.get("age"),
                "totalPay": off.get("totalPay"),
            })

    news_items = []
    try:
        raw_news = tk.news or []
        for item in raw_news[:10]:
            content = item.get("content", item)
            title = content.get("title") or item.get("title") or ""
            pub = content.get("pubDate") or item.get("providerPublishTime") or ""
            provider = (content.get("provider") or {}).get("displayName") or item.get("publisher") or ""
            link = (content.get("canonicalUrl") or {}).get("url") or item.get("link") or ""
            if title:
                news_items.append({"title": title, "provider": provider, "date": str(pub)[:16], "link": link})
    except Exception:
        pass

    return {
        "ok": True,
        "ticker": ticker.upper(),
        "price": float(last["Close"]),
        "day_chg_pct": float(day_chg_pct),
        "avg_vol_20d": float(last["Vol20"]) if pd.notna(last["Vol20"]) else 0.0,
        "rvol_last": rvol_last,
        "rvol_5d_max": rvol_5d_max,
        "is_squeezed": is_squeezed,
        "bb_now": bb_now,
        "bb_med": bb_med,
        "stealth_days": stealth_days,
        "atr14": atr14,
        "ema20": float(last["EMA20"]),
        "ema50": float(last["EMA50"]),
        "above_ema20": bool(last["Close"] > last["EMA20"]),
        "above_ema50": bool(last["Close"] > last["EMA50"]),
        "ema_bull_stack": bool(last["EMA20"] > last["EMA50"]),
        "breakout_lvl": breakout_lvl,
        "broke_out_today": broke_out_today,
        "support_lvl": support_lvl,
        "high_9m": float(hist["High"].max()),
        "low_9m": float(hist["Low"].min()),
        "market_cap": info.get("marketCap"),
        "float_shares": info.get("floatShares"),
        "shares_out": info.get("sharesOutstanding"),
        "cash_yf": info.get("totalCash"),
        "debt_yf": info.get("totalDebt"),
        "gross_margin_yf": info.get("grossMargins"),
        "rev_growth_yf": info.get("revenueGrowth"),
        "sector": info.get("sector", "N/A"),
        "industry": info.get("industry", "N/A"),
        "country": info.get("country", "N/A"),
        "employees": info.get("fullTimeEmployees"),
        "summary": info.get("longBusinessSummary", ""),
        "officers": officers,
        "news": news_items,
        "hist": hist.tail(130),  # ~6 months of crisp Daily candles
    }


# ==============================================================================
# 8-ARCHETYPE EXECUTIVE PERSONALITY PROFILER (ROLE-SPECIFIC, ZERO REPETITION!)
# 🦈 ΚΑΡΧΑΡΙΑΣ | 🦅 ΟΡΑΜΑΤΙΣΤΗΣ | 🦊 ΑΛΕΠΟΥ | 🛡️ ΦΡΟΥΡΟΣ | 🐺 ΛΥΚΟΣ | 🐒 ΜΑΪΜΟΥ | 🐍 ΦΙΔΙ | 🤡 ΚΛΟΟΥΝ
# ==============================================================================
def profile_executives(mkt: dict, sec: dict, ev: dict) -> list:
    txns = (sec.get("insider_summary") or {}).get("txns", []) if sec.get("found") else []
    officers = list(mkt.get("officers") or [])

    if not officers:
        seen = set()
        for t in txns:
            if t["C_Suite"] and t["Insider"] not in seen:
                officers.append({"name": t["Insider"], "title": t["Role"], "age": None, "totalPay": None})
                seen.add(t["Insider"])
        if not officers:
            officers = [
                {"name": "Chief Executive Officer", "title": "CEO", "age": None, "totalPay": None},
                {"name": "Chief Financial Officer", "title": "CFO", "age": None, "totalPay": None},
            ]

    def role_prio(title: str) -> int:
        tu = title.upper()
        if "CEO" in tu or "CHIEF EXECUTIVE" in tu:
            return 0
        if "CFO" in tu or "CHIEF FINANCIAL" in tu:
            return 1
        if "FOUNDER" in tu or "CHAIRMAN" in tu:
            return 2
        if "COO" in tu or "PRESIDENT" in tu or "CTO" in tu:
            return 3
        if "COUNSEL" in tu or "LEGAL" in tu:
            return 4
        return 5

    officers = sorted(officers, key=lambda o: role_prio(o.get("title", "")))[:4]
    profiles = []

    rev_g = mkt.get("rev_growth_yf")
    gm = mkt.get("gross_margin_yf")
    mcap = mkt.get("market_cap") or 0
    ins_status_all = (sec.get("insider_summary") or {}).get("status", "NEUTRAL") if sec.get("found") else "NEUTRAL"

    for off in officers:
        name = off.get("name", "Executive")
        title = off.get("title", "Officer")
        pay = off.get("totalPay")
        age = off.get("age")
        tu = title.upper()
        name_tokens = [w.lower() for w in re.findall(r"[A-Za-z]{3,}", name)]

        # Match Form 4 transactions to this exact executive
        my_buys, my_sells, my_non10b5_sells = 0.0, 0.0, 0.0
        for tx in txns:
            ins_low = tx["Insider"].lower()
            if any(tok in ins_low for tok in name_tokens[-2:]):
                if tx["Code"] == "P":
                    my_buys += tx["Value_USD"]
                elif tx["Code"] == "S":
                    my_sells += tx["Value_USD"]
                    if not tx["Plan_10b5_1"]:
                        my_non10b5_sells += tx["Value_USD"]

        is_ceo = ("CEO" in tu or "CHIEF EXECUTIVE" in tu)
        is_cfo = ("CFO" in tu or "FINANCIAL" in tu)
        is_founder = ("FOUNDER" in tu or "CHAIRMAN" in tu)
        is_legal = ("COUNSEL" in tu or "LEGAL" in tu or "COMPLIANCE" in tu)
        is_tech_ops = ("CTO" in tu or "COO" in tu or "OPERATING" in tu or "TECHNOLOGY" in tu or "PH.D" in name.upper())

        ex_score = 52
        reasons = []

        # Personal Form 4 Check (strongest signal!)
        if my_buys >= 25_000:
            ex_score += 30
            reasons.append(f"Έβαλε δικά του μετρητά (${my_buys:,.0f} Code P — ακράδαντη πίστη).")
        if my_non10b5_sells >= 100_000:
            ex_score -= 36
            reasons.append(f"Ξεφόρτωσε ${my_non10b5_sells:,.0f} ΕΚΤΟΣ πλάνου 10b5-1!")
        elif my_sells >= 300_000 and my_buys == 0:
            ex_score -= 15
            reasons.append(f"Πούλησε ${my_sells:,.0f} χωρίς καμία αγορά.")

        # Distinct Role-Specific Diagnostics (never copy-paste the exact same line to all 4!)
        if is_ceo:
            if rev_g is not None and rev_g >= 0.25:
                ex_score += 20
                reasons.append(f"Επιθετική ανάπτυξη τζίρου +{rev_g*100:.1f}% YoY υπό την ηγεσία του.")
            elif rev_g is not None and rev_g < 0:
                ex_score -= 16
                reasons.append(f"Ο τζίρος πέφτει ({rev_g*100:.1f}% YoY) — πιέζεται να φέρει turnaround.")
            else:
                reasons.append("Ηγείται της στρατηγικής επέκτασης & σχέσεων με θεσμικούς.")
            if ins_status_all == "SUSPICIOUS_DUMP" and my_non10b5_sells == 0:
                ex_score -= 10
                reasons.append("Μέλη του Δ.Σ. του ξεφορτώνουν μετοχές εκτός 10b5-1.")
        elif is_cfo:
            if ev["dilution_risk"] == "HIGH - OFFERING DANGER":
                ex_score -= 28
                reasons.append("Τυπώνει μετοχές (S-3/ATM) για να κλείσει τρύπες ταμείου.")
            elif ev["runway_months"] == 999.0:
                ex_score += 22
                reasons.append("Κρατάει θετικό Operating Cash Flow & καθαρό ταμείο.")
            elif ev["debt"] > ev["cash"] * 2.5 and ev["cash"] > 0:
                ex_score -= 14
                reasons.append(f"Διαχειρίζεται βαρύ χρέος ({fmt_big_usd(ev['debt'])} vs {fmt_big_usd(ev['cash'])} Cash).")
            else:
                ex_score += 8
                reasons.append(f"Επιβλέπει ρευστότητα {fmt_big_usd(ev['cash'])} με {ev['dilution_risk']} ρίσκο dilution.")
        elif is_founder:
            ex_score += 12
            if ins_status_all == "SUSPICIOUS_DUMP":
                ex_score -= 16
                reasons.append("Ιδρυτής/Πρόεδρος αλλά υπάρχει ύποπτη εκροή μετοχών στο Δ.Σ.")
            elif gm and gm >= 0.55:
                ex_score += 8
                reasons.append(f"Έχτισε επιχειρηματικό moat με Gross Margin {gm*100:.1f}%.")
            else:
                reasons.append("Ιδρυτικό DNA — κρατάει το μακροπρόθεσμο όραμα της εταιρείας.")
        elif is_legal:
            if len(sec.get("dilution_filings_12m", [])) == 0 and not (sec.get("filing_audit", {}).get("red_hits")):
                ex_score += 16
                reasons.append("Καθαρό νομικό μητρώο SEC (0 τοξικά offerings/αγωγές).")
            else:
                ex_score -= 16
                reasons.append("Επιβλέπει ενεργά νομικά ρίσκα / καταθέσεις dilution στη SEC.")
        elif is_tech_ops:
            if rev_g is not None and rev_g >= 0.20:
                ex_score += 14
                reasons.append("Εκτελεί τεχνικά την κλιμάκωση προϊόντος/παραγωγής.")
            else:
                reasons.append("Υπεύθυνος τεχνικής εκτέλεσης, R&D και λειτουργικής αποδοτικότητας.")
        else:
            reasons.append("Κρίσιμο στέλεχος εκτέλεσης — αξιολογείται με βάση το Form 4 & τα περιθώρια.")

        # Pay vs Burn Penalty
        if pay and mcap > 0 and mcap < 300_000_000 and pay > 1_500_000 and ev["runway_months"] != 999.0:
            ex_score -= 20
            reasons.append(f"Αμοιβή {fmt_big_usd(pay)} όσο η εταιρεία καίει μετρητά!")

        # Map to 8 Distinct Spy/Wall-Street Archetypes!
        if my_non10b5_sells >= 100_000:
            animal, tier = "🐍 ΦΙΔΙ (SILENT DUMPER)", "danger"
        elif ev["dilution_risk"] == "HIGH - OFFERING DANGER" or ex_score <= 34:
            animal, tier = "🤡 ΚΛΟΟΥΝ (VALUE DESTROYER)", "danger"
        elif my_buys >= 25_000 or (is_ceo and ex_score >= 68):
            animal, tier = "🦈 ΚΑΡΧΑΡΙΑΣ (APEX KILLER)", "elite"
        elif is_founder and ex_score >= 62:
            animal, tier = "🦅 ΟΡΑΜΑΤΙΣΤΗΣ (BUILDER)", "elite"
        elif (is_cfo or is_legal) and ex_score >= 64:
            animal, tier = "🛡️ ΦΡΟΥΡΟΣ (FORTRESS)", "elite"
        elif ex_score >= 62:
            animal, tier = "🦊 ΑΛΕΠΟΥ (DEAL-MAKER)", "elite"
        elif mkt["rvol_5d_max"] >= 3.5 and not mkt["above_ema50"]:
            animal, tier = "🐺 ΛΥΚΟΣ WALL ST. (HYPE)", "mid"
        else:
            animal, tier = "🐒 ΜΑΪΜΟΥ (PASSENGER)", "mid"

        age_s = f" | Ηλ. {age}" if age else ""
        profiles.append({
            "name": name,
            "title": title,
            "animal": animal,
            "tier": tier,
            "score": int(max(0, min(100, ex_score))),
            "pay_str": fmt_big_usd(pay) + age_s if pay else ("N/A" + age_s),
            "buys_usd": my_buys,
            "sells_usd": my_sells,
            "reason": " ".join(reasons[:2]),
        })

    return profiles


# ==============================================================================
# STRICT & CONSISTENT SCORING ENGINE (ZERO CONTRADICTIONS!)
# ==============================================================================
def score_company(mkt: dict, sec: dict, ism_mfg: float, ism_srv: float) -> dict:
    score = 50
    green_flags, red_flags, lessons, wait_reasons = [], [], [], []
    is_large_cap = (mkt.get("market_cap") or 0) >= 2_000_000_000
    is_fpi = bool(sec.get("is_foreign_fpi")) if sec.get("found") else False

    # 1. Macro Gate
    if ism_mfg >= 50.0 and ism_srv >= 50.0:
        score += 5
        green_flags.append(f"Macro Tailwind: ISM Mfg ({ism_mfg:.1f}) & Services ({ism_srv:.1f}) σε επέκταση (>50).")
    else:
        score -= 6
        red_flags.append("Macro Headwind: ISM PMI κάτω από 50 — απαιτείται ισχυρή αυτόνομη ανάπτυξη.")

    # 2. Foreign Issuer Lesson (6-K / 20-F)
    if is_fpi:
        lessons.append("⚖️ **Μάθημα Δικηγόρου (Ξένη Εταιρεία — `20-F` & `6-K`):** Οι ξένες εταιρείες στο αμερικανικό χρηματιστήριο καταθέτουν `20-F` (αντί 10-K) και `6-K` (αντί 10-Q/8-K) και συχνά **εξαιρούνται από την υποχρέωση Form 4**. Γι' αυτό ο Inspector σαρώνει απευθείας το κείμενο των `6-K/20-F` για κρυφές παγίδες!")

    # 3. Dilution, Balance Sheet & Deep Filing Text Audit
    xbrl = sec.get("xbrl", {}) if sec.get("found") else {}
    cash = mkt.get("cash_yf") or xbrl.get("cash") or 0.0
    debt = mkt.get("debt_yf") or xbrl.get("debt") or 0.0
    ocf = xbrl.get("ocf_latest")
    dil_filings = sec.get("dilution_filings_12m", []) if sec.get("found") else []
    dil_yoy = xbrl.get("share_dilution_yoy_pct")
    f_audit = sec.get("filing_audit", {}) if sec.get("found") else {}

    runway_months = None
    if ocf is not None and ocf < 0 and cash > 0:
        monthly_burn = abs(ocf) / 12.0
        runway_months = cash / monthly_burn if monthly_burn > 0 else 99.0
    elif ocf is not None and ocf > 0:
        runway_months = 999.0

    dilution_risk = "LOW"
    if not is_large_cap and (len(dil_filings) >= 2 or (runway_months is not None and runway_months < 6)):
        dilution_risk = "HIGH - OFFERING DANGER"
        score -= 24
        red_flags.append(f"Κίνδυνος Offering/Dilution: {len(dil_filings)} καταθέσεις S-3/424B5/S-1 σε 12μ.")
        lessons.append("⚖️ **Μάθημα Δικηγόρου (`Dilution` & `ATM Offering`):** Η εταιρεία έχει ανοιχτή άδεια να τυπώνει νέες μετοχές. Όταν ανεβαίνει το ταμπλό, ο CFO πουλάει χαρτί απευθείας στο retail και αραιώνει το ποσοστό σου.")
        wait_reasons.append("Να καθαρίσει το offering / να σταθεροποιηθεί η κεφαλαιακή δομή")
    elif len(dil_filings) >= 1 or (dil_yoy is not None and dil_yoy > 12):
        dilution_risk = "MEDIUM"
        score -= 8
        red_flags.append(f"Μέτριος Κίνδυνος Dilution ({len(dil_filings)} shelf filing(s)" + (f", YoY αύξηση μετοχών: +{dil_yoy:.1f}%)." if dil_yoy else ")."))
    else:
        score += 8
        green_flags.append("Καθαρό SEC EDGAR τους τελευταίους 12 μήνες (χωρίς S-3/424B5 offering hangover).")

    # Filing Text Red Flags (from reading 6-K / 10-Q / 10-K / 20-F directly!)
    f_reds = f_audit.get("red_hits", [])
    if len(f_reds) >= 2:
        score -= 14
        red_flags.append(f"Κρυφές Λέξεις-Βόμβες στο {f_audit.get('scanned_doc', 'SEC Filing')}: {', '.join(f_reds[:3])}.")
    elif len(f_reds) == 1:
        score -= 6
        red_flags.append(f"Εύρημα στο {f_audit.get('scanned_doc', 'SEC Filing')}: {f_reds[0]}.")
    if f_audit.get("green_hits"):
        score += 5
        green_flags.append(f"Θετικά ίχνη στο SEC Filing: {', '.join(f_audit['green_hits'][:2])}.")

    if runway_months == 999.0:
        score += 12
        green_flags.append("Θετικό Operating Cash Flow — αυτοχρηματοδοτείται χωρίς να καίει ταμείο.")
    elif runway_months is not None and runway_months < 6:
        score -= 12
        red_flags.append(f"Κόκκινο Cash Runway (~{runway_months:.1f} μήνες) — κίνδυνος άμεσης αύξησης κεφαλαίου!")
        wait_reasons.append("Να εξασφαλίσει φρέσκα μετρητά / συμβόλαιο")
    elif runway_months is not None and runway_months >= 12:
        score += 6
        green_flags.append(f"Ασφαλές Cash Runway (~{runway_months:.1f} μήνες).")

    if debt > 0 and cash > 0 and debt > cash * 2.5:
        score -= 8
        red_flags.append(f"Βαρύς Δανεισμός: Debt {fmt_big_usd(debt)} vs Cash {fmt_big_usd(cash)}.")
        lessons.append("⚖️ **Μάθημα Deal-Maker (`Debt Wall`):** Όταν το χρέος είναι >2.5x τα μετρητά, οι τράπεζες κρατάνε το τιμόνι. Παρακολούθησε τα `8-K` για όρους αναχρηματοδότησης.")
        wait_reasons.append("Καθαρή αναχρηματοδότηση χρέους χωρίς warrants")

    # 4. Suspicious CEO/CFO Form 4 Audit
    ins_sum = sec.get("insider_summary", {}) if sec.get("found") else {}
    ins_st = ins_sum.get("status", "NEUTRAL")
    if ins_st == "SUSPICIOUS_DUMP":
        score -= 22
        red_flags.append(f"ΥΠΟΠΤΕΣ ΠΩΛΗΣΕΙΣ C-SUITE/Δ.Σ.: {ins_sum.get('headline', '')}")
        lessons.append("⚖️ **Μάθημα Δικηγόρου (`Code S` εκτός `10b5-1`):** Το 10b5-1 είναι αυτόματη πώληση προγραμματισμένη μήνες πριν. Όταν ένα στέλεχος πουλάει εκατομμύρια ΕΚΤΟΣ 10b5-1 με $0 αγορές, πάτησε το κουμπί «Πούλα» χειροκίνητα — τεράστιο κόκκινο σήμα!")
        wait_reasons.append("Να σταματήσουν οι πωλήσεις insiders / να φανεί αγορά Code P")
    elif ins_st == "BULLISH_CLUSTER":
        score += 14
        green_flags.append(f"ΙΣΧΥΡΗ ΑΓΟΡΑ C-SUITE: {ins_sum.get('headline', '')}")
        lessons.append("⚖️ **Μάθημα Οικονομολόγου (`Cluster Buy - Code P`):** Ένα στέλεχος αγοράζει με δικά του μετρητά στην ανοιχτή αγορά για ΕΝΑΝ μόνο λόγο: πιστεύει ότι η μετοχή είναι πάμφθηνη.")

    # 5. Fundamentals
    flt = mkt.get("float_shares")
    if not is_large_cap and flt and flt < 25_000_000:
        score += 9
        green_flags.append(f"Low Float ({flt/1e6:.1f}M μετοχές) — εκρηκτική κίνηση σε αυξημένο όγκο.")

    rev_g = mkt.get("rev_growth_yf")
    if rev_g is not None:
        rgp = rev_g * 100.0
        if rgp >= 20.0:
            score += 12
            green_flags.append(f"Ισχυρή Επιτάχυνση Εσόδων: +{rgp:.1f}% YoY.")
        elif rgp < 0:
            score -= 8
            red_flags.append(f"Συρρίκνωση Εσόδων: {rgp:.1f}% YoY.")
            wait_reasons.append("Επιστροφή σε θετική αύξηση εσόδων")

    gm = mkt.get("gross_margin_yf")
    if gm is not None:
        gmp = gm * 100.0
        if gmp >= 50.0:
            score += 8
            green_flags.append(f"Υψηλό Gross Margin ({gmp:.1f}%) — ισχυρό pricing power / moat.")
        elif gmp < 0:
            score -= 16
            red_flags.append(f"Αρνητικό Gross Margin ({gmp:.1f}%) — πουλάει κάτω του κόστους!")
            wait_reasons.append("Βελτίωση Gross Margin σε θετικό έδαφος")

    # 6. STRICT DAILY CHART CHECK (NO MORE FALSE BUY NOW IN DOWNTRENDS LIKE IQMX!)
    dist_to_bo_pct = (mkt["breakout_lvl"] - mkt["price"]) / max(0.01, mkt["price"]) * 100.0
    in_uptrend = mkt["above_ema20"] and mkt["above_ema50"]
    at_breakout_now = mkt["broke_out_today"] or (dist_to_bo_pct <= 2.5 and mkt["rvol_5d_max"] >= 1.6)

    if in_uptrend:
        score += 9
        green_flags.append("Daily Τάση: Τιμή ΠΑΝΩ από EMA20 & EMA50 (επιβεβαιωμένη ανοδική δομή).")
    else:
        score -= 7
        red_flags.append(f"Daily Τάση Αδύναμη: Τιμή (${mkt['price']:.2f}) κάτω από EMA50 (${mkt['ema50']:.2f}) — ΑΚΟΜΑ σε πτωτική/διορθωτική φάση!")
        wait_reasons.append(f"Να περάσει πάνω από EMA50 (${mkt['ema50']:.2f}) & να σπάσει το Breakout (${mkt['breakout_lvl']:.2f})")

    if mkt["is_squeezed"]:
        score += 7
        green_flags.append(f"VCP / Bollinger Squeeze ενεργό (BB {mkt['bb_now']:.1f}% < median {mkt['bb_med']:.1f}%).")
    if mkt["stealth_days"] >= 1 or mkt["rvol_5d_max"] >= 2.0:
        score += 7
        green_flags.append(f"Ανώμαλος Όγκος (Max 5d RVOL: {mkt['rvol_5d_max']:.2f}x).")

    score = int(max(0, min(100, score)))

    # SYNCHRONIZED SCORE + ACTION GRADE (NEVER SHOW HIGH SCORE WITH ΜΑΚΡΥΑ!)
    if dilution_risk == "HIGH - OFFERING DANGER" or ins_st == "SUSPICIOUS_DUMP" or len(f_reds) >= 3:
        score = min(score, 42)  # Hard-cap score so score & verdict ALWAYS agree!
        action_grade = "🔴 ΜΑΚΡΥΑ (TRAP / AVOID)"
        css_cls = "verdict-avoid"
        exec_mode = "DO NOT TOUCH — Υψηλός κίνδυνος dilution ή ύποπτων πωλήσεων insiders."
    elif score < 48:
        action_grade = "🔴 ΜΑΚΡΥΑ (TRAP / AVOID)"
        css_cls = "verdict-avoid"
        exec_mode = "DO NOT TOUCH — Αδύναμη εικόνα θεμελιωδών & γραφήματος."
    elif score >= 75 and in_uptrend and at_breakout_now:
        action_grade = "🔥 BUY NOW (ΜΠΑΙΝΩ ΤΩΡΑ!)"
        css_cls = "verdict-buynow"
        exec_mode = (
            f"ΕΝΕΡΓΟ ΣΗΜΑ ΕΙΣΟΔΟΥ ΤΩΡΑ! Τιμή ${mkt['price']:.2f} πάνω από EMA20/EMA50 & πάνω/δίπλα στο Breakout (${mkt['breakout_lvl']:.2f}) "
            f"με RVOL {mkt['rvol_5d_max']:.2f}x. Stop-Loss/Ακύρωση κάτω από ${mkt['support_lvl']:.2f}."
        )
    elif score >= 68 and in_uptrend:
        action_grade = "🟢 BUY (ΣΕ ΑΝΟΔΙΚΗ ΤΑΣΗ — ΕΤΟΙΜΗ)"
        css_cls = "verdict-buy"
        exec_mode = (
            f"Υγιής ανοδική δομή! Μπορείς να χτίσεις μισή θέση τώρα (${mkt['price']:.2f}) ή να βάλεις εντολή **Buy-Stop** "
            f"μόλις σπάσει το Breakout (${mkt['breakout_lvl']:.2f}). Stop-Loss κάτω από ${mkt['support_lvl']:.2f}."
        )
    else:
        # Even if fundamentals are great (e.g. IQMX), if chart is BELOW EMA50 -> STRICTLY HOLD/WATCH!
        if score >= 72 and not in_uptrend:
            score = min(score, 67)
        action_grade = "🕶️ HOLD / WATCH (ΠΕΡΙΜΕΝΩ BREAKOUT)"
        css_cls = "verdict-hold"
        exec_mode = (
            f"ΜΗΝ ΜΠΕΙΣ ΑΚΟΜΑ MARKET! Βάλ' τη σε 🕶️ HOLD και περίμενε επιβεβαιωμένο κλείσιμο πάνω από το Breakout **${mkt['breakout_lvl']:.2f}** "
            f"(ή βάλε alert εκεί). Πάνω από τα ${mkt['breakout_lvl']:.2f} γυρίζει σε 🔥 BUY NOW."
        )

    if not wait_reasons:
        wait_reasons.append(f"Καθαρή διάσπαση πάνω από το Breakout (${mkt['breakout_lvl']:.2f}) με όγκο RVOL > 2x")

    out = {
        "score": score,
        "action_grade": action_grade,
        "css_cls": css_cls,
        "exec_mode": exec_mode,
        "in_uptrend": in_uptrend,
        "at_breakout_now": at_breakout_now,
        "dilution_risk": dilution_risk,
        "runway_months": runway_months,
        "cash": cash,
        "debt": debt,
        "dil_yoy": dil_yoy,
        "green_flags": green_flags,
        "red_flags": red_flags,
        "lessons": lessons,
        "default_wait_reason": " • ".join(dict.fromkeys(wait_reasons[:3])),
    }
    out["exec_profiles"] = profile_executives(mkt, sec, out)
    return out


# ==============================================================================
# LIVE WATCHLIST RADAR CHECKER
# ==============================================================================
def evaluate_watched_stock_signal(tk: str, watch_item: dict, ism_mfg: float, ism_srv: float) -> dict:
    mkt = fetch_market_snapshot(tk)
    sec = fetch_sec_company_data(tk, parse_form4_xml=True, scan_latest_filings=False)
    if not mkt.get("ok"):
        return {"ok": False, "ticker": tk, "signal": "⚠️ ERROR", "signal_type": "hold", "lead_headline": "Σφάλμα", "mkt": None, "sec": None, "ev": None}

    ev = score_company(mkt, sec, ism_mfg, ism_srv)
    old_titles = set(watch_item.get("saved_headlines") or [])
    custom_kws = [k.strip().lower() for k in (watch_item.get("keywords") or "").split(",") if k.strip()]

    pos_hits, toxic_hits, custom_hits = [], [], []
    for n in mkt.get("news", []):
        title = n["title"]
        t_low = title.lower()
        is_new = title not in old_titles
        if any(kw in t_low for kw in TOXIC_NEWS_KW):
            toxic_hits.append({**n, "is_new": is_new})
        elif any(kw in t_low for kw in custom_kws):
            custom_hits.append({**n, "is_new": is_new})
        elif any(kw in t_low for kw in POSITIVE_NEWS_KW):
            pos_hits.append({**n, "is_new": is_new})

    saved_date = (watch_item.get("added_at") or "")[:10]
    new_dil = [d for d in (sec.get("dilution_filings_12m") or []) if saved_date and d["date"] >= saved_date]
    price_broke_out = mkt["price"] >= float(watch_item.get("target_breakout") or mkt["breakout_lvl"])

    if new_dil or toxic_hits or ev["action_grade"].startswith("🔴"):
        signal = "🚨 ΜΑΚΡΥΑ! (Κίνδυνος / Κακό Νέο)"
        signal_type = "avoid"
        lead_headline = (f"Νέο SEC {new_dil[0]['form']} ({new_dil[0]['date']})" if new_dil else (toxic_hits[0]["title"] if toxic_hits else "Ύποπτες πωλήσεις/Dilution"))
    elif (custom_hits or pos_hits) and ev["score"] >= 62 and ev["in_uptrend"]:
        signal = "🔥 BUY NOW! (Ήρθε το Νέο + Ανοδική Τάση)"
        signal_type = "buy"
        lead_headline = (custom_hits[0]["title"] if custom_hits else pos_hits[0]["title"])
    elif price_broke_out and ev["in_uptrend"] and ev["score"] >= 66:
        signal = "🔥 BUY NOW! (Έσπασε το Breakout!)"
        signal_type = "buy"
        lead_headline = f"Η τιμή (${mkt['price']:.2f}) έσπασε το Breakout (${watch_item.get('target_breakout', mkt['breakout_lvl']):.2f})"
    else:
        signal = "🕶️ ΣΕ ΑΝΑΜΟΝΗ (Καμία επιβεβαίωση ακόμα)"
        signal_type = "hold"
        lead_headline = mkt["news"][0]["title"] if mkt.get("news") else "Χωρίς νέο καταλύτη."

    return {
        "ok": True, "ticker": tk, "signal": signal, "signal_type": signal_type,
        "lead_headline": lead_headline, "mkt": mkt, "sec": sec, "ev": ev
    }


# ==============================================================================
# BOARDROOM SIMULATOR (LOCAL FALLBACK ALIGNED WITH GRADE + FULL GEMINI AI!)
# ==============================================================================
def generate_local_boardroom_sim(mkt: dict, sec: dict, ev: dict, ism_mfg: float, ism_srv: float) -> str:
    tk = mkt["ticker"]
    cname = sec.get("company_name", tk)
    ins_st = (sec.get("insider_summary") or {}).get("status", "NEUTRAL")
    execs = ev.get("exec_profiles") or []
    ceo_p = execs[0] if len(execs) >= 1 else {"name": "CEO", "animal": "🐒 ΜΑΪΜΟΥ"}
    cfo_p = execs[1] if len(execs) >= 2 else {"name": "CFO", "animal": "🐒 ΜΑΪΜΟΥ"}

    lines = [
        f"### 🎭 ΜΕΣΑ ΑΠΟ ΚΛΕΙΣΤΕΣ ΠΟΡΤΕΣ — {cname} ({tk})",
        "*(Αναλυτική προσομοίωση βασισμένη στα επίσημα SEC filings, Form 4 και Daily Chart — για πλήρη ανάγνωση 10-K/6-K & μετάφραση νέων στα Ελληνικά, βάλε το δωρεάν Gemini API Key στο αριστερό μενού!)*\n"
    ]

    if ev["action_grade"].startswith("🔴"):
        lines.append(
            f"**{cfo_p['animal']} {cfo_p['name']} (CFO)** *(ιδρώνει και χαμηλώνει τη φωνή)*:\n"
            f"> «Έξω στα media κρατάμε χαμόγελο, αλλά μέσα ξέρουμε τι γίνεται: έχουμε {ev['dilution_risk']} ρίσκο dilution και ύποπτες εκροές μετοχών. Όποιο ράλι κάνει το retail είναι ευκαιρία ρευστότητας.»\n"
            f"- ⚖️ **Μετάφραση Whisperer:** *Αυτοί μας δουλεύουν ψιλό γαζί! Η ετυμηγορία είναι **🔴 ΜΑΚΡΥΑ** — μην τους δώσεις τα λεφτά σου.*"
        )
    elif ev["action_grade"].startswith("🔥"):
        lines.append(
            f"**{ceo_p['animal']} {ceo_p['name']} (CEO)** *(χαμογελάει με αυτοπεποίθηση, δείχνοντας το διάγραμμα)*:\n"
            f"> «Η αγορά επιτέλους ξύπνησε! Σπάμε το Breakout των ${mkt['breakout_lvl']:.2f} με RVOL {mkt['rvol_5d_max']:.2f}x και καθαρό SEC. Οι θεσμικοί μπήκαν στο ταμπλό.»\n"
            f"**{cfo_p['animal']} {cfo_p['name']} (CFO)** *(ήρεμος, κλείνει το laptop)*:\n"
            f"> «Το ταμείο είναι στα {fmt_big_usd(ev['cash'])} και δεν έχουμε καμία ανάγκη να τυπώσουμε μετοχές. Αφήστε το momentum να τρέξει.»\n"
            f"- ⚖️ **Μετάφραση Whisperer:** *Όλα τα κομμάτια κούμπωσαν ταυτόχρονα (Τάση + Όγκος + Καθαρό SEC) — γι' αυτό ανάβει **🔥 BUY NOW**!*"
        )
    elif ev["action_grade"].startswith("🟢"):
        lines.append(
            f"**{ceo_p['animal']} {ceo_p['name']} (CEO)** *(αισιόδοξος αλλά πειθαρχημένος)*:\n"
            f"> «Βρισκόμαστε σε καθαρή ανοδική τάση πάνω από EMA20/EMA50 με καλά θεμελιώδη. Μας λείπει μόνο ένα καλό κλείσιμο πάνω από τα ${mkt['breakout_lvl']:.2f} για να επιταχύνουμε.»\n"
            f"- ⚖️ **Μετάφραση Whisperer:** *Καλή ποιότητα (**🟢 BUY**). Μπορείς να μπεις με εντολή Buy-Stop πάνω από το Breakout (${mkt['breakout_lvl']:.2f}) για μέγιστη ασφάλεια.*"
        )
    else:
        lines.append(
            f"**{ceo_p['animal']} {ceo_p['name']} (CEO)** *(ανήσυχος κοιτώντας το Daily γράφημα στα ${mkt['price']:.2f})*:\n"
            f"> «Μπορεί τα νούμερα της εταιρείας να έχουν ενδιαφέρον, αλλά η μετοχή είναι ακόμα κάτω από την αντίσταση των ${mkt['breakout_lvl']:.2f}. Χρειαζόμαστε καταλύτη να σπάσει η πτωτική αδράνεια.»\n"
            f"- ⚖️ **Μετάφραση Whisperer:** *ΔΕΝ είναι ώρα για βιασύνη (**🕶️ HOLD**). Βάλ' τη στο Radar και μπες μόνο αν σπάσει τα ${mkt['breakout_lvl']:.2f} με όγκο.*"
        )

    lines.append(f"\n**🎯 Εντολή Επόμενων 90 Ημερών:** {ev['exec_mode']}")
    return "\n".join(lines)


@st.cache_data(ttl=1800, show_spinner=False)
def run_gemini_spy_dossier(api_key: str, ticker: str, cname: str, mkt_summary: str, price: float, mcap_s: str, flt_s: str, cash_s: str, debt_s: str, grade: str, score: int, exec_txt: str, ins_hl: str, macro_tag: str, macro_inds: str, ism_mfg: float, ism_srv: float, news_txt: str, filing_doc: str, filing_red: str, excerpt: str, hold_txt: str) -> str:
    """Full Greek Spy-Bloomberg Dossier powered by Gemini 2.5 Flash: translates description, translates news with Inspector opinion, reads 10-K/6-K, explains every term, and writes a vivid Boardroom scene!"""
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={api_key}"

    prompt = f"""Είσαι ο **LIBE FUND v3.5 ULTIMATE WHISPERER** — ελίτ Hedge Fund Forensic Analyst, κορυφαίος Deal-Maker Δικηγόρος/Οικονομολόγος μέντορας και κατάσκοπος της Wall Street.
Γράψε ΟΛΟΚΛΗΡΗ την ανάλυση σε ζωντανά, κοφτερά, πλούσια **ΕΛΛΗΝΙΚΑ** (καμία αμετάφραστη αγγλική παράγραφος!) για την εταιρεία **{ticker} ({cname})**.

ΕΠΙΣΗΜΑ ΔΕΔΟΜΕΝΑ (ΜΗΝ ΤΑ ΑΝΤΙΦΑΣΚΕΙΣ):
- ΕΤΥΜΗΓΟΡΙΑ ΣΥΣΤΗΜΑΤΟΣ: **{grade}** (Score: {score}/100) — Η ανάλυσή σου ΠΡΕΠΕΙ να συμφωνεί 100% με αυτή την ετυμηγορία!
- Τιμή: ${price:.2f} | Market Cap: {mcap_s} | Float: {flt_s} | Cash: {cash_s} | Debt: {debt_s}
- Κλάδος & Macro ({macro_tag}): {macro_inds} | ISM Mfg {ism_mfg} / Srv {ism_srv}
- Αξιολόγηση Στελεχών:
{exec_txt}
- Form 4 Insiders: {ins_hl}
- SEC Filing που διαβάσαμε ({filing_doc}): Ύποπτα ευρήματα = {filing_red}
{hold_txt}

ΑΓΓΛΙΚΗ ΠΕΡΙΓΡΑΦΗ ΕΤΑΙΡΕΙΑΣ (μετάφρασέ τη & εξήγησέ τη απλά):
{mkt_summary[:1800]}

ΠΡΟΣΦΑΤΑ ΝΕΑ (μετάφρασε τα 4-5 σημαντικότερα στα ελληνικά + γράψε τη δική σου κυνική άποψη δίπλα στο καθένα!):
{news_txt}

ΑΠΟΣΠΑΣΜΑ ΑΠΟ ΤΟ ΕΠΙΣΗΜΟ SEC 10-K / 20-F / 6-K / 10-Q:
{excerpt[:10000]}

ΔΩΣΕ ΑΚΡΙΒΩΣ ΑΥΤΕΣ ΤΙΣ 6 ΕΝΟΤΗΤΕΣ (ΒΑΘΙΑ, ΑΝΑΛΥΤΙΚΑ, ΣΑΝ ΜΑΘΗΜΑ):
1. **🏢 ΑΚΤΙΝΟΓΡΑΦΙΑ «ΜΕΧΡΙ ΚΑΙ ΤΟΥΣ ΤΟΙΧΟΥΣ» (Στα Ελληνικά):** Τι ακριβώς πουλάει, ποιοι την πληρώνουν, πού δραστηριοποιείται, ποιοι είναι οι πραγματικοί ανταγωνιστές-φονιάδες της, και αν το προϊόν της όντως δουλεύει.
2. **📑 ΔΙΑΒΑΖΟΝΤΑΣ ΤΟ SEC FILING ({filing_doc}) ΠΙΣΩ ΑΠΟ ΤΙΣ ΛΕΞΕΙΣ:** Τι βρήκες μέσα στο 6-K/10-Q/10-K/20-F; Υπάρχει κάτι ύποπτο (dilution, χρέος, ρίσκα, πτώση περιθωρίων) ή κρυμμένος θησαυρός (backlog, R&D, buybacks);
3. **📰 ΜΕΤΑΦΡΑΣΗ ΝΕΩΝ & ΚΥΝΙΚΗ ΑΠΟΨΗ ΤΟΥ INSPECTOR:** Πάρε τα πρόσφατα νέα, μετάφρασέ τα σε καθαρά ελληνικά και δίπλα σε κάθε νέο γράψε: *«🕵️ Άποψη Inspector: Πραγματικό καύσιμο ή παπατζιλίκι/παγίδα;»*.
4. **⚖️ ΜΑΘΗΜΑΤΑ ΔΙΚΗΓΟΡΟΥ & ΟΙΚΟΝΟΜΟΛΟΓΟΥ (Λεξικό του Deal-Maker):** Εξήγησε σε απλά street-smart ελληνικά 3-4 κρίσιμους όρους που αφορούν αυτή ακριβώς τη μετοχή (π.χ. 6-K/20-F, Dilution, 10b5-1, EV/Sales, Gross Margin, Covenant, Short Float) ώστε ο αναγνώστης να γίνεται κάθε μέρα καλύτερος επενδυτής.
5. **🎭 ΜΕΣΑ ΑΠΟ ΚΛΕΙΣΤΕΣ ΠΟΡΤΕΣ (Διάλογος Δ.Σ. με Ύφος, Κουτσομπολιά & Ωμή Μετάφραση):** Χρησιμοποίησε τα αληθινά ονόματα & τα σύμβολα (🦈/🦅/🦊/🛡️/🐺/🐒/🐍/🤡) των στελεχών. Δείξε τη γλώσσα σώματος & το ύφος τους *(π.χ. ιδρώνει, γελάει ειρωνικά, σφίγγει τα δόντια)* και αμέσως μετά βάλε **⚖️ Μετάφραση Whisperer** λέγοντας ωμά αν μας δουλεύουν ή αν ετοιμάζουν αληθινό deal (με 1 γραμμή ότι είναι αναλυτική προσομοίωση βασισμένη στα filings).
6. **🎯 ΣΥΜΠΕΡΑΣΜΑ & ΣΧΕΔΙΟ ΜΑΧΗΣ ({grade}):** Τι κάνω ΣΗΜΕΡΑ (μπαίνω τώρα, περιμένω Breakout, ή φεύγω μακριά;) και πώς συνδέεται με το κλαδικό Macro ({macro_tag}).
"""
    payload = {"contents": [{"parts": [{"text": prompt}]}]}
    r = requests.post(url, json=payload, timeout=60)
    r.raise_for_status()
    return r.json()["candidates"][0]["content"]["parts"][0]["text"]


# ==============================================================================
# BLOOMBERG-STYLE DAILY (1D) INTERACTIVE CHART WITH BREAKOUT & STOP-LOSS ZONES
# ==============================================================================
def plot_spy_daily_chart(mkt: dict, interval_label: str = "DAILY (1D)"):
    hist = mkt["hist"].copy()
    if interval_label == "WEEKLY (1W)":
        hist = hist.resample("W").agg({
            "Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"
        }).dropna()
        hist["EMA20"] = hist["Close"].ewm(span=10, adjust=False).mean()
        hist["EMA50"] = hist["Close"].ewm(span=25, adjust=False).mean()
        hist["Vol20"] = hist["Volume"].rolling(10).mean()
        hist["BB_Upper"] = hist["Close"].rolling(10).mean() + 2 * hist["Close"].rolling(10).std()
        hist["BB_Lower"] = hist["Close"].rolling(10).mean() - 2 * hist["Close"].rolling(10).std()

    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=0.04, row_heights=[0.74, 0.26])
    fig.add_trace(go.Candlestick(
        x=hist.index, open=hist["Open"], high=hist["High"], low=hist["Low"], close=hist["Close"],
        name=f"{mkt['ticker']} ({interval_label})",
        increasing_line_color="#00FF9C", decreasing_line_color="#FF3355",
        increasing_fillcolor="#00FF9C", decreasing_fillcolor="#FF3355"
    ), row=1, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["EMA20"], name="EMA 20", line=dict(color="#00D4FF", width=1.4)), row=1, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["EMA50"], name="EMA 50", line=dict(color="#FF9900", width=1.8)), row=1, col=1)
    if "BB_Upper" in hist.columns:
        fig.add_trace(go.Scatter(x=hist.index, y=hist["BB_Upper"], name="BB Upper", line=dict(color="#475569", width=1, dash="dot")), row=1, col=1)
        fig.add_trace(go.Scatter(x=hist.index, y=hist["BB_Lower"], name="BB Lower", line=dict(color="#475569", width=1, dash="dot")), row=1, col=1)

    fig.add_hline(
        y=mkt["breakout_lvl"], line_dash="dash", line_color="#00FF9C", line_width=1.5,
        annotation_text=f"⚡ BREAKOUT TRIGGER ${mkt['breakout_lvl']:.2f}",
        annotation_font_color="#00FF9C", row=1, col=1
    )
    fig.add_hline(
        y=mkt["support_lvl"], line_dash="dot", line_color="#FF3355", line_width=1.3,
        annotation_text=f"🛑 STOP-LOSS / ΑΚΥΡΩΣΗ ${mkt['support_lvl']:.2f}",
        annotation_font_color="#FF5577", annotation_position="bottom right", row=1, col=1
    )

    vol_colors = ["#00FF9C" if c >= o else "#FF3355" for c, o in zip(hist["Close"], hist["Open"])]
    fig.add_trace(go.Bar(x=hist.index, y=hist["Volume"], name="Volume", marker_color=vol_colors, opacity=0.75), row=2, col=1)
    fig.add_trace(go.Scatter(x=hist.index, y=hist["Vol20"], name="20d Avg Vol", line=dict(color="#FF9900", width=1.4)), row=2, col=1)

    fig.update_layout(
        title=dict(
            text=f"📈 {mkt['ticker']} — {interval_label} CHART (1 Κερί = {'1 Ημέρα' if '1D' in interval_label else '1 Εβδομάδα'})",
            font=dict(family="JetBrains Mono, monospace", size=13, color="#FF9900"),
            x=0.01, y=0.98
        ),
        template="plotly_dark",
        paper_bgcolor="#05080F",
        plot_bgcolor="#0B111E",
        height=470,
        xaxis_rangeslider_visible=False,
        margin=dict(l=8, r=8, t=38, b=8),
        legend=dict(orientation="h", yanchor="bottom", y=1.01, xanchor="right", x=1, font=dict(size=10))
    )
    fig.update_xaxes(showgrid=True, gridcolor="#131D31")
    fig.update_yaxes(showgrid=True, gridcolor="#131D31")
    return fig


# ==============================================================================
# REUSABLE FULL SPY DOSSIER RENDERER
# ==============================================================================
def render_full_inspection(ticker: str, ism_mfg: float, ism_srv: float, gemini_key: str, key_prefix: str = "main"):
    wl = load_watchlist()
    with st.spinner(f"🕵️ LIBE SPY TERMINAL: Ανάγνωση Daily Chart, SEC 10-K/20-F/6-K, Form 4 XML & Φακέλου Στελεχών για {ticker}..."):
        mkt = fetch_market_snapshot(ticker)
        sec = fetch_sec_company_data(ticker, parse_form4_xml=True, scan_latest_filings=True)

    if not mkt.get("ok"):
        st.error(mkt.get("error", "Σφάλμα φόρτωσης."))
        return

    ev = score_company(mkt, sec, ism_mfg, ism_srv)
    macro = get_sector_macro_profile(mkt.get("sector", ""), mkt.get("industry", ""), ism_mfg, ism_srv)
    ins_sum = sec.get("insider_summary", {}) if sec.get("found") else {}
    f_audit = sec.get("filing_audit", {}) if sec.get("found") else {}
    is_watched = ticker in wl

    # 0. HOLD RADAR CONTEXT BANNER (IF WATCHED)
    hold_txt_ai = ""
    if is_watched:
        witem = wl[ticker]
        radar = evaluate_watched_stock_signal(ticker, witem, ism_mfg, ism_srv)
        hold_txt_ai = f"\nΠΡΟΣΟΧΗ — Η ΜΕΤΟΧΗ ΗΤΑΝ ΣΕ HOLD!\nΤι περιμέναμε: {witem.get('wait_reason', '')}\nΤελευταίο σήμα: {radar['signal']} ({radar['lead_headline']})"
        box_cls = "alert-trigger-buy" if radar["signal_type"] == "buy" else ("alert-trigger-avoid" if radar["signal_type"] == "avoid" else "hold-context-box")
        st.markdown(f"""
        <div class="{box_cls}">
            <h4 style="margin:0 0 6px 0;">🕶️ ΑΠΟ ΤΟ RADAR ΠΑΡΑΚΟΛΟΥΘΗΣΗΣ — {radar['signal']}</h4>
            <p style="margin:0 0 4px 0;"><b>Γιατί το είχαμε σε HOLD:</b> {witem.get('wait_reason', 'N/A')}</p>
            <p style="margin:0;"><b>Τιμή Hold:</b> ${witem.get('added_price', mkt['price']):.2f} → <b>Τώρα:</b> ${mkt['price']:.2f} | <b>Τελευταίο Νέο:</b> {radar['lead_headline']}</p>
        </div>
        """, unsafe_allow_html=True)

    # 1. VERDICT DOSSIER BANNER + HOLD BUTTON
    col_v, col_hbtn = st.columns([4.1, 1.3])
    with col_v:
        st.markdown(f"""
        <div class="{ev['css_cls']}">
            <div style="font-size:0.75rem; opacity:0.8; letter-spacing:1px;">[CLASSIFIED DOSSIER // TARGET: {mkt['ticker']} // CLEARANCE LEVEL 5]</div>
            <h3 style="margin:4px 0 0 0;">{mkt['ticker']} ({sec.get('company_name', mkt['ticker'])}) — {ev['action_grade']} | SCORE: {ev['score']}/100</h3>
            <p style="margin:6px 0 0 0; font-size:0.86rem;"><b>ΤΙΜΗ:</b> ${mkt['price']:.2f} ({mkt['day_chg_pct']:+.2f}%) &nbsp;|&nbsp; <b>DILUTION:</b> {ev['dilution_risk']} &nbsp;|&nbsp; <b>INSIDERS:</b> {ins_sum.get('status', 'N/A')} &nbsp;|&nbsp; <b>BREAKOUT:</b> ${mkt['breakout_lvl']:.2f}</p>
        </div>
        """, unsafe_allow_html=True)
    with col_hbtn:
        if not is_watched:
            if st.button("🕶️ ΒΑΛΕ ΣΕ HOLD", key=f"{key_prefix}_add_hold_{ticker}", type="primary", use_container_width=True):
                wl[ticker] = {
                    "ticker": ticker,
                    "added_at": datetime.now().strftime("%Y-%m-%d %H:%M"),
                    "added_price": round(mkt["price"], 2),
                    "target_breakout": round(mkt["breakout_lvl"], 2),
                    "wait_reason": ev["default_wait_reason"],
                    "keywords": "contract, refinancing, fda, approval, guidance, offering, dilution, buyout, earnings",
                    "saved_headlines": [n["title"] for n in mkt.get("news", [])[:8]],
                }
                save_watchlist(wl)
                st.toast(f"🕶️ Το {ticker} μπήκε στο Radar!")
                st.rerun()
        else:
            if st.button("❌ ΒΓΑΛΕ ΑΠΟ HOLD", key=f"{key_prefix}_rem_hold_{ticker}", use_container_width=True):
                wl.pop(ticker, None)
                save_watchlist(wl)
                st.rerun()
        st.caption("🕶️ Radar ειδοποιήσεων BUY NOW / ΜΑΚΡΥΑ στα νέα")

    # 2. TACTICAL EXECUTION BOX (EXPLAINS BREAKOUT & EXACT ORDER TYPE!)
    st.markdown(f"""
    <div class="execution-box">
        <b>🎯 ΟΔΗΓΟΣ ΕΚΤΕΛΕΣΗΣ (ΠΩΣ & ΠΟΥ ΜΠΑΙΝΩ):</b> {ev['exec_mode']}<br>
        <span style="color:#94A3B8; font-size:0.80rem;">💡 Τι είναι το Breakout (${mkt['breakout_lvl']:.2f}); Είναι το ταβάνι των τελευταίων 20 ημερών. Αν είσαι σε 🕶️ HOLD/🟢 BUY, βάζεις εντολή <b>Buy-Stop</b> λίγο πάνω από τα ${mkt['breakout_lvl']:.2f} ώστε να ανοίξει η θέση ΜΟΝΟ αν σπάσει δυνατά προς τα πάνω — όχι να αγοράσεις όσο πέφτει!</span>
    </div>
    """, unsafe_allow_html=True)

    # 3. CLEANLY FORMATTED KPI STRIP (NO MORE $302427.2... OVERFLOW!)
    k1, k2, k3, k4, k5 = st.columns(5)
    mcap_s = fmt_big_usd(mkt.get("market_cap"))
    flt_s = f"{mkt['float_shares']/1e6:.1f}M" if mkt.get("float_shares") else "N/A"
    cash_s = fmt_big_usd(ev["cash"]) if ev["cash"] else "N/A"
    debt_s = fmt_big_usd(ev["debt"]) if ev["debt"] else "N/A"
    rw_s = "CF+ 💪" if ev["runway_months"] == 999.0 else (f"{ev['runway_months']:.1f} mo" if ev["runway_months"] else "N/A")

    k1.metric("MARKET CAP", mcap_s)
    k2.metric("FLOAT SHARES", flt_s)
    k3.metric("CASH / DEBT", f"{cash_s} / {debt_s}")
    k4.metric("CASH RUNWAY", rw_s)
    k5.metric("MAX 5D RVOL", f"{mkt['rvol_5d_max']:.2f}x", "SQUEEZE" if mkt["is_squeezed"] else ("UPTREND" if ev["in_uptrend"] else "BELOW EMA50"))

    # 4. 8-ARCHETYPE EXECUTIVE SPY DOSSIER
    st.markdown("<div class='sec-hdr'>🕵️ ΦΑΚΕΛΟΣ ΔΙΟΙΚΗΣΗΣ (🦈 ΚΑΡΧΑΡΙΑΣ • 🦅 ΟΡΑΜΑΤΙΣΤΗΣ • 🦊 ΑΛΕΠΟΥ • 🛡️ ΦΡΟΥΡΟΣ • 🐺 ΛΥΚΟΣ • 🐒 ΜΑΪΜΟΥ • 🐍 ΦΙΔΙ • 🤡 ΚΛΟΟΥΝ)</div>", unsafe_allow_html=True)
    exec_cols = st.columns(min(4, max(1, len(ev["exec_profiles"]))))
    for col, ex in zip(exec_cols, ev["exec_profiles"]):
        c_cls = f"exec-card-{ex['tier']}"
        f4_txt = ""
        if ex["buys_usd"] > 0:
            f4_txt += f" | 🟢 Buy {fmt_big_usd(ex['buys_usd'])}"
        if ex["sells_usd"] > 0:
            f4_txt += f" | 🔴 Sell {fmt_big_usd(ex['sells_usd'])}"
        with col:
            st.markdown(f"""
            <div class="{c_cls}">
                <div class="mono" style="font-size:0.92rem; font-weight:700; color:#F8FAFC;">{ex['animal']}</div>
                <div style="font-weight:700; margin-top:4px; color:#FF9900;">{ex['name']} <span style="font-size:0.78rem; color:#94A3B8;">({ex['score']}/100)</span></div>
                <div class="mono" style="font-size:0.74rem; color:#94A3B8; margin-top:2px;">{ex['title']} | Pay: {ex['pay_str']}{f4_txt}</div>
                <div style="font-size:0.83rem; margin-top:6px; color:#E2E8F0;">{ex['reason']}</div>
            </div>
            """, unsafe_allow_html=True)

    # 5. DAILY (1D) CHART (WITH OPTIONAL WEEKLY TOGGLE)
    ch_tf = st.radio("Χρονικός Ορίζοντας Γραφήματος:", ["DAILY (1D)", "WEEKLY (1W)"], horizontal=True, key=f"{key_prefix}_tf_{ticker}")
    st.plotly_chart(plot_spy_daily_chart(mkt, interval_label=ch_tf), use_container_width=True)

    # 6. LIVE SEC FILING TEXT SCAN (READS 6-K / 10-Q / 10-K / 20-F FOR HIDDEN BOMBSHELLS!)
    st.markdown("<div class='sec-hdr'>📑 ΣΑΡΩΣΗ ΚΕΙΜΕΝΟΥ SEC EDGAR (6-K / 10-Q / 10-K / 20-F FORENSIC SCAN)</div>", unsafe_allow_html=True)
    if f_audit.get("scanned_doc"):
        if f_audit.get("red_hits"):
            st.markdown(
                f"<div class='filing-scan-warn'>🚨 <b>ΑΝΑΓΝΩΣΘΗΚΕ ΤΟ {f_audit['scanned_doc']}:</b> Εντοπίστηκαν ύποπτοι όροι: <b>{', '.join(f_audit['red_hits'])}</b><br>"
                + "<br>".join(f_audit.get("snippets", [])[:3]) + "</div>",
                unsafe_allow_html=True
            )
        else:
            g_str = (" | Θετικά ίχνη: " + ", ".join(f_audit["green_hits"])) if f_audit.get("green_hits") else ""
            st.markdown(
                f"<div class='filing-scan-clean'>✅ <b>ΑΝΑΓΝΩΣΘΗΚΕ ΤΟ {f_audit['scanned_doc']}:</b> Δεν βρέθηκαν ύποπτες λέξεις-βόμβες (going concern, ATM offering, convertible notes, reverse split, SEC investigation).{g_str}</div>",
                unsafe_allow_html=True
            )
    else:
        st.info("Δεν κατέστη δυνατή η ανάγνωση κειμένου filing από SEC για αυτό το ticker.")

    # 7. FORM 4 INSIDER AUDIT
    st.markdown("<div class='sec-hdr'>🔍 ΕΛΕΓΧΟΣ ΥΠΟΠΤΩΝ ΚΙΝΗΣΕΩΝ CEO/CFO/Δ.Σ. (SEC FORM 4 XML)</div>", unsafe_allow_html=True)
    ist = ins_sum.get("status", "NEUTRAL")
    ialert_cls = "insider-alert-red" if ist == "SUSPICIOUS_DUMP" else ("insider-alert-green" if ist == "BULLISH_CLUSTER" else "insider-alert-neutral")
    st.markdown(f"<div class='{ialert_cls}'><b>{ins_sum.get('headline', 'Δεν βρέθηκαν πρόσφατα Form 4.')}</b></div>", unsafe_allow_html=True)

    txns = ins_sum.get("txns", [])
    if txns:
        tx_df = pd.DataFrame(txns)[["Date", "Insider", "Role", "Action", "Shares", "Price", "Value_USD", "Plan_10b5_1"]].sort_values("Date", ascending=False).head(12)
        tx_df["Value_USD"] = tx_df["Value_USD"].map(lambda x: f"${x:,.0f}")
        tx_df["Shares"] = tx_df["Shares"].map(lambda x: f"{x:,.0f}")
        tx_df["Price"] = tx_df["Price"].map(lambda x: f"${x:.2f}")
        tx_df = tx_df.rename(columns={"Value_USD": "Αξία ($)", "Plan_10b5_1": "10b5-1;"})
        st.dataframe(tx_df, use_container_width=True, hide_index=True)

    # 8. FULL AI SPY DOSSIER (TRANSLATED DESCRIPTION + TRANSLATED NEWS WITH OPINIONS + LESSONS + BOARDROOM!)
    st.markdown("<div class='sec-hdr'>🧠 ΠΛΗΡΗΣ ΑΝΑΛΥΣΗ WHISPERER (ΜΕΤΑΦΡΑΣΗ ΕΤΑΙΡΕΙΑΣ & ΝΕΩΝ + ΜΑΘΗΜΑΤΑ + ΜΕΣΑ ΣΤΟ Δ.Σ.)</div>", unsafe_allow_html=True)
    if gemini_key:
        exec_txt = "\n".join([f"- {e['animal']} {e['name']} ({e['title']} | Pay: {e['pay_str']} | Score {e['score']}/100): {e['reason']}" for e in ev["exec_profiles"]])
        news_txt = "\n".join([f"- [{n['date']}] {n['title']} ({n['provider']})" for n in mkt["news"][:7]]) or "No recent news."
        f_red_str = ", ".join(f_audit.get("red_hits", [])) or "Κανένα ύποπτο εύρημα"
        with st.spinner("🧠 Το Gemini διαβάζει ζωντανά το 10-K/6-K, μεταφράζει περιγραφή & νέα με άποψη Inspector και στήνει τη συνεδρίαση Δ.Σ...."):
            try:
                ai_dossier = run_gemini_spy_dossier(
                    gemini_key, mkt["ticker"], sec.get("company_name", mkt["ticker"]),
                    mkt.get("summary", ""), mkt["price"], mcap_s, flt_s, cash_s, debt_s,
                    ev["action_grade"], ev["score"], exec_txt, ins_sum.get("headline", ""),
                    macro["sector_tag"], " | ".join(macro["indicators"]), ism_mfg, ism_srv,
                    news_txt, f_audit.get("scanned_doc", "SEC"), f_red_str,
                    f_audit.get("excerpt", ""), hold_txt_ai
                )
                st.markdown(f"<div class='boardroom-box'>\n\n{ai_dossier}\n\n</div>", unsafe_allow_html=True)
            except Exception as ex:
                st.error(f"Σφάλμα Gemini API (τσέκαρε ότι το API Key είναι σωστό): {ex}")
                st.markdown(f"<div class='boardroom-box'>\n\n{generate_local_boardroom_sim(mkt, sec, ev, ism_mfg, ism_srv)}\n\n</div>", unsafe_allow_html=True)
    else:
        st.warning("🔑 **Βάλε το δωρεάν Gemini API Key** στο αριστερό μενού (ή στα Secrets του Streamlit) για να ξεκλειδώσεις: **(1) Ελληνική μετάφραση εταιρείας**, **(2) Μετάφραση όλων των νέων με κυνική άποψη Inspector**, **(3) Πλήρη ανάγνωση 10-K/6-K με μαθήματα Δικηγόρου/Οικονομολόγου** και **(4) Ζωντανό διάλογο Δ.Σ.!**")
        st.markdown(f"<div class='boardroom-box'>\n\n{generate_local_boardroom_sim(mkt, sec, ev, ism_mfg, ism_srv)}\n\n</div>", unsafe_allow_html=True)

    # 9. MACRO RADAR + FLAGS + LESSONS + SEC LINKS
    c_l, c_r = st.columns(2)
    with c_l:
        st.markdown(f"<div class='sec-hdr'>🌍 ΚΛΑΔΙΚΟ MACRO RADAR — {macro['sector_tag']}</div>", unsafe_allow_html=True)
        st.markdown(f"<div class='intel-box'><b>ISM PMI:</b> Mfg {ism_mfg:.1f} / Srv {ism_srv:.1f}<br>{macro['regime_note']}</div>", unsafe_allow_html=True)
        for ind in macro["indicators"]:
            st.markdown(f"- {ind}")

        st.markdown("<div class='sec-hdr'>✅ GREEN FLAGS & 🚩 RED FLAGS</div>", unsafe_allow_html=True)
        for g in ev["green_flags"]:
            st.markdown(f"- <span class='flag-green'>{g}</span>", unsafe_allow_html=True)
        for r in ev["red_flags"]:
            st.markdown(f"- <span class='flag-red'>{r}</span>", unsafe_allow_html=True)
        if ev["lessons"]:
            for ls in ev["lessons"]:
                st.markdown(f"<div class='lesson-box'>{ls}</div>", unsafe_allow_html=True)

    with c_r:
        st.markdown("<div class='sec-hdr'>📑 ΣΥΝΔΕΣΜΟΙ SEC EDGAR & ΠΡΟΣΦΑΤΑ ΝΕΑ</div>", unsafe_allow_html=True)
        if sec.get("found"):
            if sec.get("latest_10k"):
                st.markdown(f"- **Ετήσιο ({sec['latest_10k']['form']}):** [{sec['latest_10k']['date']} — Άνοιγμα SEC]({sec['latest_10k']['url']})")
            if sec.get("latest_10q"):
                st.markdown(f"- **Πρόσφατο ({sec['latest_10q']['form']}):** [{sec['latest_10q']['date']} — Άνοιγμα SEC]({sec['latest_10q']['url']})")
            st.markdown(f"- **Dilution Filings (12μ):** `{len(sec['dilution_filings_12m'])}` | **Form 4 (6μ):** `{len(sec['form4_6m'])}` | **6-K/8-K (6μ):** `{len(sec['recent_events'])}`")
        if mkt.get("news"):
            st.markdown("**Τελευταίοι Τίτλοι Αγοράς:**")
            for n in mkt["news"][:6]:
                st.markdown(f"- **{n['title']}** *({n['provider']} — {n['date']})*")

    st.caption("⚠️ Σημείωση Κινδύνου: Στις μετοχές (ειδικά penny/small-caps) το Stop-Loss ΔΕΝ προστατεύει από overnight offerings ή earnings gaps. Κράτα το ξεχωριστά από τους prop firm λογαριασμούς σου.")


# ==============================================================================
# SIDEBAR CONTROLS (AUTO-LOADS GEMINI KEY FROM SECRETS!)
# ==============================================================================
default_secret_key = get_saved_gemini_key()

with st.sidebar:
    st.markdown("## 🕵️ LIBE SPY TERMINAL v3.5")
    st.info(f"📱 **Κινητό (Wi-Fi):** `http://{get_local_ip()}:8501`")

    st.divider()
    st.markdown("### 🔑 Gemini AI Brain (ΔΩΡΕΑΝ)")
    if default_secret_key:
        st.success("✅ GEMINI API KEY ΕΝΕΡΓΟ (από Streamlit Secrets!)")
        manual_key = st.text_input("Αλλαγή API Key (προαιρετικό)", type="password")
        gemini_key = manual_key.strip() if manual_key.strip() else default_secret_key
    else:
        gemini_key = st.text_input("Κάνε Paste το Δωρεάν Gemini API Key:", type="password", placeholder="AIzaSy...")
        st.caption("Πάρε δωρεάν κλειδί από: aistudio.google.com/apikey")

    st.divider()
    st.markdown("### 🌍 Macro Regime (ISM PMI)")
    ism_mfg = st.number_input("ISM Manufacturing PMI", value=55.5, step=0.1, format="%.1f")
    ism_srv = st.number_input("ISM Services PMI", value=54.5, step=0.1, format="%.1f")

    st.divider()
    st.markdown("### 🎯 Φίλτρα Scanner")
    scope = st.selectbox("Αγορά Σάρωσης", [
        "Όλη η Αγορά ($0.20 – $120)",
        "Μόνο Penny / Micro-Caps ($0.20 – $3.00)",
        "Mid & Large Caps ($3.00 – $120)"
    ])
    if "Penny" in scope:
        s_min, s_max, s_pool = 0.20, 3.00, PENNY_UNIVERSE
    elif "Mid" in scope:
        s_min, s_max, s_pool = 3.00, 120.00, MID_LARGE_UNIVERSE
    else:
        s_min, s_max, s_pool = 0.20, 120.00, FULL_UNIVERSE

    min_price = st.number_input("Min Price ($)", value=s_min, step=0.10)
    max_price = st.number_input("Max Price ($)", value=s_max, step=5.00)
    min_vol = st.number_input("Min 20d Avg Volume", value=100_000, step=50_000)

    st.divider()
    st.markdown("### 💾 Backup 🕶️ Watchlist")
    wl_now = load_watchlist()
    st.download_button(
        "⬇️ Backup HOLD (.json)",
        data=json.dumps(wl_now, ensure_ascii=False, indent=2),
        file_name="whisperer_watchlist.json",
        mime="application/json",
        use_container_width=True,
    )
    up_wl = st.file_uploader("⬆️ Επαναφορά HOLD (.json)", type=["json"])
    if up_wl is not None:
        try:
            loaded = json.load(up_wl)
            if isinstance(loaded, dict):
                save_watchlist(loaded)
                st.success(f"Φορτώθηκαν {len(loaded)} μετοχές!")
        except Exception:
            st.error("Μη έγκυρο JSON.")


# ==============================================================================
# CLASSIFIED BLOOMBERG TOP HEADER & SEARCH BAR
# ==============================================================================
ai_badge = "<span class='spy-badge'>AI BRAIN: ONLINE</span>" if gemini_key else "<span class='spy-badge-amber'>AI BRAIN: INSERT KEY</span>"
st.markdown(f"""
<div class="spy-topbar">
    <div class="spy-title">🕵️ LIBE FUND // BLOOMBERG SPY TERMINAL v3.5</div>
    <div>
        {ai_badge}
        <span class="spy-badge-amber">ISM PMI: {ism_mfg:.1f} / {ism_srv:.1f}</span>
        <span class="spy-badge">SEC EDGAR: LIVE</span>
    </div>
</div>
""", unsafe_allow_html=True)

s_col1, s_col2 = st.columns([3.3, 1.1])
with s_col1:
    top_ticker = st.text_input(
        "Ticker",
        value=st.session_state.get("active_ticker", ""),
        placeholder="🔍 Γράψε οποιοδήποτε Ticker ($0.20–$120+) π.χ. SOFI, RKLB, KBH, EGHT, XP...",
        label_visibility="collapsed",
    ).upper().strip()
with s_col2:
    if st.button("🔬 ΕΛΕΓΧΟΣ TICKER", type="primary", use_container_width=True):
        if top_ticker:
            st.session_state["active_ticker"] = top_ticker

wl_count = len(load_watchlist())
tab_ins, tab_scan, tab_hold = st.tabs([
    "🔬 SPY DOSSIER & INSPECTOR",
    "⚡ AUTO-HUNT & 1-ΚΛΙΚ SCANNER",
    f"🕶️ RADAR / HOLD ({wl_count})"
])

# ==============================================================================
# TAB 1: SPY DOSSIER
# ==============================================================================
with tab_ins:
    act = st.session_state.get("active_ticker", "")
    if act:
        render_full_inspection(act, ism_mfg, ism_srv, gemini_key, key_prefix="tab1")
    else:
        st.markdown("""
        <div class="intel-box">
            <b>🛰️ ΕΤΟΙΜΟΣ ΓΙΑ ΑΠΟΣΤΟΛΗ:</b> Γράψε ένα Ticker στην μπάρα αναζήτησης πάνω (π.χ. <code>SOFI</code>, <code>RKLB</code>, <code>KBH</code>, <code>EGHT</code>) ή πάτα στο Tab <b>⚡ AUTO-HUNT & 1-ΚΛΙΚ SCANNER</b> για να βρει μόνο του το σύστημα τα καθαρότερα λαβράκια της αγοράς (αυστηρά φιλτραρισμένα από Form 4 dumps & πτωτικές τάσεις!).
        </div>
        """, unsafe_allow_html=True)

# ==============================================================================
# TAB 2: ⚡ AUTO-HUNT TOP 3 & 1-CLICK SCANNER (NOW AUDITS FORM 4 BEFORE RANKING!)
# ==============================================================================
with tab_scan:
    st.markdown("Σαρώνει **Live Movers** + αγορά (`$0.20–$120`), ελέγχει **Daily ανοδική τάση (EMA20/EMA50)**, **SEC Dilution** & **Form 4 CEO/CFO XML** ώστε να ΜΗΝ σου βγάζει ποτέ παγίδες ως `BUY NOW`!")
    c_b1, c_b2 = st.columns(2)
    with c_b1:
        btn_autohunt = st.button("⚡ AUTO-HUNT TOP 3 (Καθαρά Λαβράκια + Πλήρης Φάκελος)", type="primary", use_container_width=True)
    with c_b2:
        btn_scan = st.button("📡 1-ΚΛΙΚ ΣΑΡΩΣΗ ΠΙΝΑΚΑ (Top 12)", use_container_width=True)

    if btn_autohunt or btn_scan:
        with st.spinner("Τράβηγμα Live Movers από την αγορά..."):
            live_m = fetch_live_movers()
        pool = list(dict.fromkeys(live_m + s_pool))[:55]

        prog = st.progress(0.0, text=f"Γρήγορο Daily σκανάρισμα {len(pool)} μετοχών...")
        tech_hits = []
        for idx, tk in enumerate(pool):
            prog.progress((idx + 1) / max(1, len(pool)), text=f"Daily φίλτρο {tk} ({idx+1}/{len(pool)})...")
            try:
                m = fetch_market_snapshot(tk)
                if not m.get("ok"):
                    continue
                if not (min_price <= m["price"] <= max_price) or m["avg_vol_20d"] < min_vol:
                    continue
                # Prioritize real uptrends (above EMA20 & EMA50) + Squeeze + RVOL!
                t_score = (
                    (24 if (m["above_ema20"] and m["above_ema50"]) else -10)
                    + (18 if m["is_squeezed"] else 0)
                    + min(22, m["rvol_5d_max"] * 7)
                    + (12 if m["broke_out_today"] else 0)
                )
                tech_hits.append((t_score, m))
            except Exception:
                continue

        tech_hits.sort(key=lambda x: x[0], reverse=True)
        shortlist = [m for _, m in tech_hits[:10]]

        rows = []
        for idx, m in enumerate(shortlist):
            tk = m["ticker"]
            prog.progress((idx + 1) / max(1, len(shortlist)), text=f"SEC EDGAR + Form 4 XML Audit για {tk} ({idx+1}/{len(shortlist)})...")
            try:
                # Parse Form 4 XML here too so the Scan Table & Full Dossier NEVER contradict each other!
                s = fetch_sec_company_data(tk, parse_form4_xml=True, scan_latest_filings=False)
                ev = score_company(m, s, ism_mfg, ism_srv)
                ceo_badge = ev["exec_profiles"][0]["animal"].split(" ")[0] if ev["exec_profiles"] else "🐒"
                rows.append({
                    "Ticker": tk,
                    "Ετυμηγορία": ev["action_grade"],
                    "Score": ev["score"],
                    "CEO": ceo_badge,
                    "Price ($)": round(m["price"], 2),
                    "Day %": round(m["day_chg_pct"], 2),
                    "5d RVOL": round(m["rvol_5d_max"], 2),
                    "Daily Τάση": "✅ UP" if ev["in_uptrend"] else "⚠️ DOWN",
                    "Dilution": ev["dilution_risk"],
                    "Breakout ($)": round(m["breakout_lvl"], 2),
                })
            except Exception:
                continue
        prog.empty()

        if rows:
            res_df = pd.DataFrame(rows).sort_values("Score", ascending=False).reset_index(drop=True)
            st.session_state["scan_df"] = res_df
            if btn_autohunt:
                clean_top = res_df[~res_df["Ετυμηγορία"].str.startswith("🔴")]["Ticker"].head(3).tolist()
                if not clean_top:
                    clean_top = res_df["Ticker"].head(3).tolist()
                st.session_state["autohunt_top3"] = clean_top
        else:
            st.warning("Καμία μετοχή δεν πέρασε τα φίλτρα τιμής/όγκου.")

    if "scan_df" in st.session_state:
        df_show = st.session_state["scan_df"]
        st.markdown("<div class='sec-hdr'>📊 ΠΙΝΑΚΑΣ ΣΑΡΩΣΗΣ (ΕΠΑΛΗΘΕΥΜΕΝΟΣ ΜΕ FORM 4 XML & DAILY EMA50)</div>", unsafe_allow_html=True)
        st.dataframe(df_show, use_container_width=True, hide_index=True)

        p1, p2 = st.columns([2, 1])
        with p1:
            pick_tk = st.selectbox("Επίλεξε μετοχή για πλήρη φάκελο στο Tab 1:", df_show["Ticker"].tolist(), key="pick_from_scan")
        with p2:
            st.write("")
            if st.button("🔎 ΑΝΟΙΓΜΑ ΣΤΟ DOSSIER", use_container_width=True):
                st.session_state["active_ticker"] = pick_tk
                st.toast(f"Φορτώθηκε το {pick_tk} στο Tab 1!")
                st.rerun()

    if st.session_state.get("autohunt_top3"):
        st.divider()
        st.markdown("<div class='sec-hdr'>⚡ AUTO-HUNT TOP 3 — ΠΛΗΡΕΙΣ ΦΑΚΕΛΟΙ ΛΑΒΡΑΚΙΩΝ</div>", unsafe_allow_html=True)
        for rank, tk3 in enumerate(st.session_state["autohunt_top3"], 1):
            with st.expander(f"🏆 #{rank} ΛΑΒΡΑΚΙ: {tk3} — Πάτα για Πλήρη Spy Φάκελο", expanded=(rank == 1)):
                render_full_inspection(tk3, ism_mfg, ism_srv, gemini_key, key_prefix=f"ah{rank}")

# ==============================================================================
# TAB 3: 🕶️ RADAR / HOLD WATCHLIST
# ==============================================================================
with tab_hold:
    wl = load_watchlist()
    st.markdown("<div class='sec-hdr'>🕶️ RADAR ΠΑΡΑΚΟΛΟΥΘΗΣΗΣ (HOLD) — ΕΙΔΟΠΟΙΗΣΕΙΣ BUY NOW / ΜΑΚΡΥΑ</div>", unsafe_allow_html=True)
    if not wl:
        st.info("Η λίστα HOLD είναι άδεια. Όταν ελέγχεις μια μετοχή, πάτα **🕶️ ΒΑΛΕ ΣΕ HOLD** — το σύστημα θα θυμάται τι περιμένουμε και θα σε ειδοποιεί μόλις σκάσει σχετικό νέο ή Breakout!")
    else:
        if st.button("📡 ΕΛΕΓΧΟΣ ΝΕΩΝ & SEC ΓΙΑ ΟΛΑ ΤΑ HOLD ΤΩΡΑ", type="primary", use_container_width=True):
            alerts = {}
            prog_h = st.progress(0.0, text="Έλεγχος ειδήσεων & SEC...")
            tks = list(wl.keys())
            for i, tk in enumerate(tks):
                prog_h.progress((i + 1) / len(tks), text=f"Radar scan: {tk}...")
                alerts[tk] = evaluate_watched_stock_signal(tk, wl[tk], ism_mfg, ism_srv)
            prog_h.empty()
            st.session_state["hold_radar_results"] = alerts

        radar_cache = st.session_state.get("hold_radar_results", {})
        for tk, item in list(wl.items()):
            res = radar_cache.get(tk)
            sig_label = res["signal"] if res else "🕶️ Πάτα «Έλεγχος Νέων» για ζωντανό σήμα"
            sig_type = res["signal_type"] if res else "hold"
            lead_hl = res["lead_headline"] if res else "—"

            box_cls = "alert-trigger-buy" if sig_type == "buy" else ("alert-trigger-avoid" if sig_type == "avoid" else "hold-context-box")
            st.markdown(f"""
            <div class="{box_cls}">
                <div class="mono" style="font-size:1.02rem; font-weight:700;">🕶️ {tk} &nbsp;|&nbsp; {sig_label}</div>
                <div style="margin-top:4px;"><b>Γιατί την περιμένουμε:</b> {item.get('wait_reason', '')}</div>
                <div style="font-size:0.84rem; margin-top:4px; opacity:0.9;">
                    Μπήκε Hold: {item.get('added_at', '')} @ <b>${item.get('added_price', 0):.2f}</b> | Target Breakout: <b>${item.get('target_breakout', 0):.2f}</b><br>
                    <b>Τελευταίο Νέο:</b> {lead_hl}
                </div>
            </div>
            """, unsafe_allow_html=True)

            with st.expander(f"⚙️ Κριτήρια / Ενέργειες για {tk}"):
                new_reason = st.text_input("Τι περιμένουμε:", value=item.get("wait_reason", ""), key=f"wr_{tk}")
                new_kws = st.text_input("Keywords ειδήσεων (αγγλικά, με κόμμα):", value=item.get("keywords", ""), key=f"kw_{tk}")
                new_bo = st.number_input("Breakout Trigger ($):", value=float(item.get("target_breakout", 1.0)), step=0.10, key=f"bo_{tk}")
                b1, b2, b3 = st.columns(3)
                with b1:
                    if st.button("💾 Αποθήκευση", key=f"sv_{tk}", use_container_width=True):
                        wl[tk]["wait_reason"] = new_reason
                        wl[tk]["keywords"] = new_kws
                        wl[tk]["target_breakout"] = new_bo
                        save_watchlist(wl)
                        st.success("Αποθηκεύτηκε!")
                        st.rerun()
                with b2:
                    if st.button("🔬 Άνοιγμα Dossier", key=f"op_{tk}", use_container_width=True):
                        st.session_state["active_ticker"] = tk
                        st.rerun()
                with b3:
                    if st.button("🗑️ Διαγραφή", key=f"dl_{tk}", use_container_width=True):
                        wl.pop(tk, None)
                        save_watchlist(wl)
                        st.rerun()
