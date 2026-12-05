"""
Sasta Bank - Streamlit banking app
Run with:  streamlit run app.py
Data is stored in data.json (same format as the original console version).
"""
import hmac
import html
import json
import os
import random
import re
import string
from datetime import datetime

import streamlit as st

DB_FILE = "data.json"
BANK_NAME = "Sasta Bank"
TAGLINE = "Bank karo bindaas, kharcha karo kam."
MAX_DEPOSIT = 10000
CURRENCY = "₹"

st.set_page_config(
    page_title=f"{BANK_NAME} | Net Banking",
    page_icon="🏦",
    layout="wide",
    initial_sidebar_state="expanded",
)

# --------------------------------------------------------------------------
# Styling
# --------------------------------------------------------------------------
CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Poppins:wght@400;500;600;700;800&display=swap');

html, body, [class*="css"], .stApp { font-family: 'Poppins', sans-serif; }
#MainMenu, footer { visibility: hidden; height: 0; }

/* Keep the header (it holds the "open sidebar" button), but make it invisible */
header[data-testid="stHeader"] { background: transparent !important; }
[data-testid="stToolbarActions"], [data-testid="stAppDeployButton"],
[data-testid="stMainMenu"], [data-testid="stDecoration"] { display: none !important; }

/* "Open sidebar" button: always visible (selectors cover old and new Streamlit versions) */
[data-testid="stExpandSidebarButton"],
[data-testid="stSidebarCollapsedControl"],
[data-testid="collapsedControl"] {
    visibility: visible !important; opacity: 1 !important;
    background: #4f46e5 !important; border-radius: 10px !important;
}
[data-testid="stExpandSidebarButton"] *,
[data-testid="stSidebarCollapsedControl"] *,
[data-testid="collapsedControl"] * { color: #ffffff !important; fill: #ffffff !important; }
.block-container { padding-top: 1.6rem; padding-bottom: 3rem; max-width: 1150px; }

.stApp {
    background:
        radial-gradient(1100px 500px at 100% -10%, rgba(99,102,241,.14), transparent 60%),
        radial-gradient(900px 500px at -10% 110%, rgba(16,185,129,.12), transparent 60%),
        #f5f7fb;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: linear-gradient(180deg, #0f172a 0%, #1e1b4b 100%);
}
section[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
section[data-testid="stSidebar"] .stRadio label { padding: 6px 4px; font-weight: 500; }
.brand { display:flex; align-items:center; gap:12px; margin: 4px 0 18px 0; }
.brand .logo {
    width:46px; height:46px; border-radius:14px; display:flex; align-items:center; justify-content:center;
    font-size:24px; background: linear-gradient(135deg,#6366f1,#10b981); box-shadow:0 8px 20px rgba(99,102,241,.45);
}
.brand .name { font-weight:800; font-size:20px; line-height:1.1; color:#fff !important; }
.brand .tag { font-size:11px; opacity:.7; }
.side-user {
    background: rgba(255,255,255,.07); border:1px solid rgba(255,255,255,.12);
    border-radius:14px; padding:12px 14px; margin-bottom:12px; font-size:13px;
}

/* Hero */
.hero {
    border-radius: 26px; padding: 44px 42px; color: #fff; position: relative; overflow: hidden;
    background: linear-gradient(120deg,#4338ca 0%,#6366f1 45%,#10b981 120%);
    box-shadow: 0 24px 50px rgba(67,56,202,.30);
}
.hero:after {
    content:""; position:absolute; right:-80px; top:-80px; width:320px; height:320px; border-radius:50%;
    background: rgba(255,255,255,.10);
}
.hero h1 { font-size: 40px; font-weight: 800; margin: 0 0 8px 0; color:#fff; }
.hero p { font-size: 17px; opacity:.92; margin:0; max-width: 560px; }
.pill {
    display:inline-block; padding:5px 14px; border-radius:99px; background:rgba(255,255,255,.18);
    font-size:12px; font-weight:600; margin-bottom:14px; letter-spacing:.4px;
}

/* Metric / feature cards */
.card {
    background:#fff; border-radius:20px; padding:22px; border:1px solid #e8ecf4;
    box-shadow: 0 10px 30px rgba(15,23,42,.06); height:100%;
}
.card h4 { margin:0 0 6px 0; font-weight:700; color:#0f172a; }
.card p { margin:0; color:#64748b; font-size:14px; }
.card .ico { font-size:28px; margin-bottom:8px; }
.stat-label { color:#64748b; font-size:13px; font-weight:500; }
.stat-value { color:#0f172a; font-size:30px; font-weight:800; }

/* Bank card */
.bank-card {
    border-radius:24px; padding:28px 30px; color:#fff; position:relative; overflow:hidden; min-height:210px;
    background: linear-gradient(135deg,#111827 0%,#312e81 55%,#6366f1 120%);
    box-shadow: 0 22px 45px rgba(49,46,129,.40);
}
.bank-card:before {
    content:""; position:absolute; right:-60px; bottom:-90px; width:280px; height:280px; border-radius:50%;
    background: rgba(16,185,129,.28);
}
.bank-card .top { display:flex; justify-content:space-between; align-items:center; font-weight:700; }
.bank-card .chip { width:46px; height:34px; border-radius:8px; background:linear-gradient(135deg,#fde68a,#f59e0b); margin-top:18px; }
.bank-card .lbl { font-size:12px; opacity:.75; margin-top:16px; }
.bank-card .bal { font-size:34px; font-weight:800; letter-spacing:.5px; }
.bank-card .row { display:flex; justify-content:space-between; margin-top:14px; font-size:14px; position:relative; z-index:1; }
.bank-card .acc { font-family: 'Courier New', monospace; letter-spacing:2px; font-size:16px; }

.success-box {
    background: linear-gradient(135deg,#ecfdf5,#d1fae5); border:1px solid #6ee7b7; color:#065f46;
    border-radius:18px; padding:18px 22px; margin: 10px 0 18px 0;
}
.success-box .acc { font-family:'Courier New',monospace; font-size:24px; font-weight:800; letter-spacing:3px; }

/* Widgets */
.stButton > button, .stFormSubmitButton > button {
    border-radius: 12px; font-weight: 600; padding: 0.6rem 1.4rem; border: 0;
    background: linear-gradient(135deg,#4f46e5,#6366f1); color:#fff;
    box-shadow: 0 8px 18px rgba(79,70,229,.30); transition: all .15s ease;
}
.stButton > button:hover, .stFormSubmitButton > button:hover {
    transform: translateY(-2px); box-shadow: 0 12px 24px rgba(79,70,229,.40); color:#fff;
}
.stTextInput input, .stNumberInput input { border-radius: 12px !important; }
button[data-baseweb="tab"] { font-weight:600; font-size:15px; }
h2, h3 { color:#0f172a; font-weight:700; }

/* ---- Readability fix: always dark text on light panels, whatever the browser theme ---- */
.stApp, .stApp p, .stApp label, .stApp span, .stApp li,
[data-testid="stMarkdownContainer"], [data-testid="stCaptionContainer"],
[data-testid="stWidgetLabel"] p, .stApp h1, .stApp h2, .stApp h3, .stApp h4 {
    color: #0f172a;
}
[data-testid="stCaptionContainer"], [data-testid="stCaptionContainer"] p { color: #475569 !important; }

/* Forms become solid white cards (login, sign-up, deposit, update...) */
[data-testid="stForm"] {
    background: #ffffff !important;
    border: 1px solid #e2e8f0 !important;
    border-radius: 20px !important;
    padding: 26px 26px 18px 26px !important;
    box-shadow: 0 14px 36px rgba(15,23,42,.08);
}

/* Inputs: white box, dark text, visible border and placeholder */
.stTextInput input, .stNumberInput input, .stTextArea textarea {
    background: #ffffff !important;
    color: #0f172a !important;
    -webkit-text-fill-color: #0f172a !important;
    border: 1.5px solid #cbd5e1 !important;
}
.stTextInput input::placeholder { color: #94a3b8 !important; -webkit-text-fill-color: #94a3b8 !important; }
.stTextInput input:focus, .stNumberInput input:focus {
    border-color: #6366f1 !important; box-shadow: 0 0 0 3px rgba(99,102,241,.20) !important;
}
[data-baseweb="input"], [data-baseweb="base-input"] { background: #ffffff !important; border-radius: 12px !important; }

/* Keep sidebar and gradient blocks light-on-dark */
section[data-testid="stSidebar"] *, .hero *, .bank-card *, .brand .name { color: #e2e8f0 !important; }
.hero h1, .hero p, .hero .pill { color: #ffffff !important; }
.bank-card, .bank-card * { color: #ffffff !important; }
.success-box, .success-box * { color: #065f46 !important; }
.stButton > button, .stFormSubmitButton > button,
.stButton > button *, .stFormSubmitButton > button * { color: #ffffff !important; }
/* ---- Pop-ups: light background, dark text ---- */
[data-testid="stToast"], [data-baseweb="toast"],
[data-testid="stTooltipContent"],
[data-baseweb="popover"] > div, [data-baseweb="menu"],
div[role="dialog"] {
    background: #ffffff !important;
    color: #0f172a !important;
}
[data-testid="stToast"] {
    border: 1.5px solid #6366f1 !important;
    box-shadow: 0 12px 30px rgba(15,23,42,.18) !important;
}
[data-testid="stToast"] *, [data-testid="stTooltipContent"] *,
[data-baseweb="menu"] *, div[role="dialog"] * { color: #0f172a !important; }

/* ---- Admin panel: formal navy on white, with hover effects ---- */
[data-testid="stMetric"] {
    background:#ffffff; border:1px solid #cbd5e1; border-left:5px solid #1d4ed8;
    border-radius:14px; padding:16px 20px; box-shadow:0 8px 20px rgba(15,23,42,.06);
    transition:all .2s ease;
}
[data-testid="stMetric"]:hover { transform:translateY(-3px); box-shadow:0 14px 28px rgba(29,78,216,.18); }
[data-testid="stMetricLabel"], [data-testid="stMetricLabel"] * { color:#475569 !important; }
[data-testid="stMetricValue"], [data-testid="stMetricValue"] * { color:#0f172a !important; }
[data-testid="stSelectbox"] [data-baseweb="select"] > div {
    background:#ffffff !important; border:1.5px solid #94a3b8 !important; border-radius:12px !important;
}
[data-testid="stSelectbox"] [data-baseweb="select"] * { color:#0f172a !important; }
[data-testid="stSelectbox"] [data-baseweb="select"] > div:hover { border-color:#1d4ed8 !important; }
[role="listbox"], [role="option"] { background:#ffffff !important; color:#0f172a !important; }
[role="option"]:hover, [role="option"][aria-selected="true"] { background:#dbeafe !important; }
[data-testid="stDataFrame"] {
    border:1px solid #cbd5e1; border-radius:12px; overflow:hidden;
    box-shadow:0 8px 20px rgba(15,23,42,.06); transition:box-shadow .2s ease;
}
[data-testid="stDataFrame"]:hover { box-shadow:0 12px 26px rgba(29,78,216,.18); }

/* ---- Master login ---- */
.master-hero {
    text-align:center; padding:30px 24px; border-radius:22px; margin-bottom:18px;
    background:linear-gradient(135deg,#0f172a,#1e3a8a);
    box-shadow:0 18px 40px rgba(30,58,138,.30);
}
.master-hero .ico { font-size:46px; }
.master-hero .title { font-size:28px; font-weight:800; margin:6px 0; }
.master-hero, .master-hero .title { color:#ffffff !important; }
.master-hero .sub { color:#dbeafe !important; font-size:14px; }
[data-testid="stTextInput"] [data-baseweb="input"] button { background:#ffffff !important; }
[data-testid="stTextInput"] [data-baseweb="input"] button svg { color:#1e3a8a !important; }
</style>
"""
st.markdown(CSS, unsafe_allow_html=True)


# --------------------------------------------------------------------------
# Data layer
# --------------------------------------------------------------------------
def load_data():
    if os.path.exists(DB_FILE):
        try:
            with open(DB_FILE, "r") as fs:
                data = json.load(fs)
                return data if isinstance(data, list) else []
        except (json.JSONDecodeError, OSError):
            return []
    return []


def save_data(data):
    tmp = DB_FILE + ".tmp"
    with open(tmp, "w") as fs:
        json.dump(data, fs, indent=2)
    os.replace(tmp, DB_FILE)  # atomic write, avoids corrupting data.json


def generate_account(existing):
    """Same format as the original (3 digits + 2 letters + 1 special), but unique."""
    taken = {u.get("accountNo.") for u in existing}
    while True:
        chars = (
            random.choices(string.digits, k=3)
            + random.choices(string.ascii_letters, k=2)
            + random.choices("!@#$%^&*", k=1)
        )
        random.shuffle(chars)
        acc = "".join(chars)
        if acc not in taken:
            return acc


def find_user(data, account_no, pin):
    account_no = account_no.strip()
    for u in data:
        if u.get("accountNo.") == account_no and str(u.get("pin")).zfill(4) == str(pin).strip():
            return u
    return None


def add_tx(user, kind, amount):
    user.setdefault("transactions", []).append(
        {
            "time": datetime.now().strftime("%d %b %Y, %I:%M %p"),
            "type": kind,
            "amount": amount,
            "balance": user["balance"],
        }
    )


def money(x):
    return f"{CURRENCY} {x:,.0f}"


def valid_email(s):
    return re.fullmatch(r"[^@\s]+@[^@\s]+\.[^@\s]+", s.strip()) is not None


# --------------------------------------------------------------------------
# Session state
# --------------------------------------------------------------------------
st.session_state.setdefault("page", "Home")
st.session_state.setdefault("account_no", None)
st.session_state.setdefault("new_account", None)
st.session_state.setdefault("is_master", False)
st.session_state.setdefault("master_fails", 0)


def current_user(data):
    acc = st.session_state.account_no
    if not acc:
        return None
    for u in data:
        if u.get("accountNo.") == acc:
            return u
    st.session_state.account_no = None
    return None


def go(page):
    st.session_state.page = page
    st.rerun()


# --------------------------------------------------------------------------
# Master (admin) access
# --------------------------------------------------------------------------
def master_setting(key, env_name, default=""):
    """Read from .streamlit/secrets.toml first, then from an environment variable."""
    try:
        if key in st.secrets:
            return str(st.secrets[key])
    except Exception:  # no secrets.toml file
        pass
    return os.environ.get(env_name, default)


def page_master_login():
    _, mid, _ = st.columns([1, 1.6, 1])
    with mid:
        master_login_box()


def master_login_box():
    st.markdown(
        """<div class="master-hero"><div class="ico">🛡️</div>
        <div class="title">Master Login</div>
        <div class="sub">For authorised bank staff only</div></div>""",
        unsafe_allow_html=True,
    )
    real_user = master_setting("master_username", "SASTA_MASTER_USERNAME", "master")
    real_pass = master_setting("master_password", "SASTA_MASTER_PASSWORD")
    if not real_pass:
        st.error("Master access is not set up. Add master_password to .streamlit/secrets.toml and restart the app.")
        return
    if st.session_state.master_fails >= 5:
        st.error("Too many wrong attempts. Master login is locked for this session.")
        return
    with st.form("master_form", clear_on_submit=True):
        username = st.text_input("👤 Master username", placeholder="Enter username")
        password = st.text_input("🔑 Master password", type="password", placeholder="Enter password")
        ok = st.form_submit_button("🔓 Login as master", use_container_width=True)
    if ok:
        user_ok = hmac.compare_digest(username.strip().encode(), real_user.encode())
        pass_ok = hmac.compare_digest(password.encode(), real_pass.encode())
        if user_ok and pass_ok:
            st.session_state.is_master = True
            st.session_state.account_no = None
            st.session_state.master_fails = 0
            go("Admin Panel")
        else:
            st.session_state.master_fails += 1
            st.error("Invalid master username or password.")


def customer_row(u):
    """Customer fields for the table. PIN is added only when the admin asks to see it."""
    return {
        "Name": str(u.get("name", "")),
        "Account no.": str(u.get("accountNo.", "")),
        "Age": u.get("age"),
        "Phone": str(u.get("Phone", "")),
        "Email": str(u.get("email", "")),
        "Balance": u.get("balance", 0),
        "Transactions": len(u.get("transactions", [])),
    }


def page_admin(data):
    if not st.session_state.is_master:  # second check: never show data without master login
        page_master_login()
        return
    st.markdown("## 🛡️ Admin panel")
    c1, c2 = st.columns(2)
    c1.metric("Total customers", len(data))
    c2.metric("Total balance", money(sum(u.get("balance", 0) for u in data)))
    if not data:
        st.info("No customers yet.")
        return

    query = st.text_input("Search by name, account number, phone or email").strip().lower()
    matches = [
        u for u in data
        if any(query in str(u.get(k, "")).lower() for k in ("name", "accountNo.", "Phone", "email"))
    ]
    if not matches:
        st.warning("No customer matches your search.")
        return

    show_pin = st.toggle("👁️ Show PINs", value=False)

    def admin_row(u):
        pin = str(u.get("pin", "")).zfill(4) if show_pin else "••••"
        return {**customer_row(u), "PIN": pin}

    st.markdown("#### 👥 All customers")
    st.dataframe([admin_row(u) for u in matches], use_container_width=True, hide_index=True)

    st.markdown("#### 🔎 Customer details")
    i = st.selectbox(
        "Select a customer",
        range(len(matches)),
        format_func=lambda n: f"{matches[n].get('name')} ({matches[n].get('accountNo.')})",
    )
    chosen = matches[i]
    st.dataframe(
        [{"Field": k, "Value": str(v)} for k, v in admin_row(chosen).items()],
        use_container_width=True, hide_index=True,
    )
    tx = chosen.get("transactions", [])
    if tx:
        st.dataframe(list(reversed(tx)), use_container_width=True, hide_index=True)
    else:
        st.info("This customer has no transactions yet.")


# --------------------------------------------------------------------------
# UI pieces
# --------------------------------------------------------------------------
def bank_card_html(user):
    name = html.escape(str(user["name"]).upper())
    acc = html.escape(user["accountNo."])
    return f"""
    <div class="bank-card">
      <div class="top"><span>🏦 {BANK_NAME}</span><span>PLATINUM</span></div>
      <div class="chip"></div>
      <div class="lbl">Available balance</div>
      <div class="bal">{money(user['balance'])}</div>
      <div class="row"><span class="acc">{acc}</span><span>{name}</span></div>
    </div>
    """


def sidebar(data, user):
    with st.sidebar:
        st.markdown(
            f"""<div class="brand"><div class="logo">🏦</div>
            <div><div class="name">{BANK_NAME}</div><div class="tag">{TAGLINE}</div></div></div>""",
            unsafe_allow_html=True,
        )
        if st.session_state.is_master:
            options = ["Home", "Admin Panel"]
        elif user:
            options = ["Home", "My Account"]
            st.markdown(
                f"""<div class="side-user">👋 Welcome back<br>
                <b style="font-size:15px">{html.escape(str(user['name']))}</b><br>
                <span style="opacity:.75">Balance: {money(user['balance'])}</span></div>""",
                unsafe_allow_html=True,
            )
        else:
            options = ["Home", "Open Account", "Login", "Master Login"]

        if st.session_state.page not in options:
            st.session_state.page = "Home"
        choice = st.radio(
            "Navigation",
            options,
            index=options.index(st.session_state.page),
            label_visibility="collapsed",
        )
        if choice != st.session_state.page:
            st.session_state.page = choice
            st.rerun()

        if user or st.session_state.is_master:
            st.write("")
            if st.button("🚪 Logout", use_container_width=True):
                st.session_state.account_no = None
                st.session_state.is_master = False
                go("Home")
        st.markdown("---")
        st.caption("🔒 Demo app: data is stored locally in data.json.")


def page_home(data, user):
    total_dep = sum(u.get("balance", 0) for u in data)
    st.markdown(
        f"""<div class="hero">
        <div class="pill">✨ NEXT-GEN NET BANKING</div>
        <h1>{BANK_NAME}</h1>
        <p>{TAGLINE} Open an account in 30 seconds, deposit, withdraw and manage everything in one place.</p>
        </div>""",
        unsafe_allow_html=True,
    )
    st.write("")
    c1, c2, c3 = st.columns(3)
    c1.markdown(
        f'<div class="card"><div class="stat-label">Total customers</div><div class="stat-value">{len(data)}</div></div>',
        unsafe_allow_html=True,
    )
    c2.markdown(
        f'<div class="card"><div class="stat-label">Money under management</div><div class="stat-value">{money(total_dep)}</div></div>',
        unsafe_allow_html=True,
    )
    c3.markdown(
        '<div class="card"><div class="stat-label">Zero-fee transactions</div><div class="stat-value">100%</div></div>',
        unsafe_allow_html=True,
    )
    st.write("")
    f1, f2, f3, f4 = st.columns(4)
    feats = [
        ("⚡", "Instant account", "Create an account and get your account number right away."),
        ("💸", "Deposit & withdraw", f"Deposit up to {money(MAX_DEPOSIT)} per transaction. Withdraw anytime."),
        ("🧾", "Mini statement", "See every transaction with date, amount and balance."),
        ("🛡️", "PIN protected", "Every action needs your account number and 4-digit PIN."),
    ]
    for col, (ico, t, d) in zip((f1, f2, f3, f4), feats):
        col.markdown(
            f'<div class="card"><div class="ico">{ico}</div><h4>{t}</h4><p>{d}</p></div>',
            unsafe_allow_html=True,
        )
    st.write("")
    if not user and not st.session_state.is_master:
        a, b, _ = st.columns([1, 1, 3])
        if a.button("Open account", use_container_width=True):
            go("Open Account")
        if b.button("Login", use_container_width=True):
            go("Login")


def page_open_account(data):
    st.markdown("## 📝 Open a new account")
    st.caption("Takes less than a minute. You must be 18+ and choose a 4-digit PIN.")

    if st.session_state.new_account:
        acc = html.escape(st.session_state.new_account)
        st.markdown(
            f"""<div class="success-box">🎉 <b>Account created successfully!</b><br>
            Your account number (save it, you need it to log in):<br>
            <span class="acc">{acc}</span></div>""",
            unsafe_allow_html=True,
        )
        if st.button("Go to Login →"):
            st.session_state.new_account = None
            go("Login")
        return

    with st.form("create_form", clear_on_submit=False):
        c1, c2 = st.columns(2)
        name = c1.text_input("Full name")
        age = c2.number_input("Age", min_value=1, max_value=120, value=18, step=1)
        phone = c1.text_input("Contact number (10 digits)", max_chars=10)
        email = c2.text_input("Email address")
        pin = c1.text_input("Choose 4-digit PIN", type="password", max_chars=4)
        pin2 = c2.text_input("Confirm PIN", type="password", max_chars=4)
        submit = st.form_submit_button("Create my account 🚀")

    if submit:
        errors = []
        if not name.strip():
            errors.append("Name is required.")
        if age < 18:
            errors.append("You must be at least 18 years old.")
        if not (phone.isdigit() and len(phone) == 10):
            errors.append("Contact number must be exactly 10 digits.")
        if not valid_email(email):
            errors.append("Enter a valid email address.")
        if not (pin.isdigit() and len(pin) == 4):
            errors.append("PIN must be exactly 4 digits.")
        elif pin != pin2:
            errors.append("PINs do not match.")

        if errors:
            for e in errors:
                st.error(e)
        else:
            acc = generate_account(data)
            data.append(
                {
                    "name": name.strip(),
                    "age": int(age),
                    "Phone": int(phone),
                    "email": email.strip(),
                    "pin": int(pin),
                    "accountNo.": acc,
                    "balance": 0,
                    "transactions": [],
                }
            )
            save_data(data)
            st.session_state.new_account = acc
            st.balloons()
            st.rerun()


def page_login(data):
    st.markdown("## 🔐 Login")
    st.caption("Use your account number and PIN.")
    left, right = st.columns([1.1, 1])
    with left:
        with st.form("login_form"):
            acc = st.text_input("Account number")
            pin = st.text_input("PIN", type="password", max_chars=4)
            ok = st.form_submit_button("Login →")
        if ok:
            u = find_user(data, acc, pin)
            if u:
                st.session_state.account_no = u["accountNo."]
                st.toast(f"Welcome, {u['name']}!", icon="👋")
                go("My Account")
            else:
                st.error("Invalid account number or PIN.")
    with right:
        st.markdown(
            """<div class="card"><div class="ico">🆕</div><h4>New to Sasta Bank?</h4>
            <p>Open a free account in under a minute. No paperwork, no queues.</p></div>""",
            unsafe_allow_html=True,
        )


def tab_overview(user):
    c1, c2 = st.columns([1.15, 1])
    with c1:
        st.markdown(bank_card_html(user), unsafe_allow_html=True)
    with c2:
        st.markdown("#### 👤 Account details")
        st.markdown(
            f"""
| | |
|---|---|
| **Name** | {user['name']} |
| **Age** | {user['age']} |
| **Phone** | {user.get('Phone', '')} |
| **Email** | {user['email']} |
| **Account no.** | `{user['accountNo.']}` |
""",
        )
    st.markdown("#### 🧾 Recent transactions")
    tx = user.get("transactions", [])
    if not tx:
        st.info("No transactions yet. Make your first deposit!")
    else:
        rows = [
            {
                "Date": t["time"],
                "Type": ("⬆️ " if t["type"] == "Deposit" else "⬇️ ") + t["type"],
                "Amount": money(t["amount"]),
                "Balance": money(t["balance"]),
            }
            for t in reversed(tx[-10:])
        ]
        st.dataframe(rows, use_container_width=True, hide_index=True)


def tab_deposit(data, user):
    st.markdown(f"#### 💰 Deposit money  \n<span style='color:#64748b'>Max {money(MAX_DEPOSIT)} per transaction</span>", unsafe_allow_html=True)
    with st.form("dep_form", clear_on_submit=True):
        amt = st.number_input("Amount", min_value=0, step=100, value=0)
        go_btn = st.form_submit_button("Deposit")
    if go_btn:
        if amt <= 0:
            st.error("Enter an amount greater than 0.")
        elif amt > MAX_DEPOSIT:
            st.error(f"Sorry, the maximum deposit per transaction is {money(MAX_DEPOSIT)}.")
        else:
            user["balance"] += int(amt)
            add_tx(user, "Deposit", int(amt))
            save_data(data)
            st.toast(f"{money(amt)} deposited", icon="✅")
            st.rerun()


def tab_withdraw(data, user):
    st.markdown(f"#### 🏧 Withdraw money  \n<span style='color:#64748b'>Available: {money(user['balance'])}</span>", unsafe_allow_html=True)
    with st.form("wd_form", clear_on_submit=True):
        amt = st.number_input("Amount", min_value=0, step=100, value=0)
        go_btn = st.form_submit_button("Withdraw")
    if go_btn:
        if amt <= 0:
            st.error("Enter an amount greater than 0.")
        elif amt > user["balance"]:
            st.error("Insufficient balance.")
        else:
            user["balance"] -= int(amt)
            add_tx(user, "Withdraw", int(amt))
            save_data(data)
            st.toast(f"{money(amt)} withdrawn", icon="✅")
            st.rerun()


def tab_update(data, user):
    st.markdown("#### ✏️ Update details")
    st.caption("Account number and balance cannot be changed. Leave PIN empty to keep the current one.")
    with st.form("upd_form"):
        c1, c2 = st.columns(2)
        name = c1.text_input("Name", value=str(user["name"]))
        age = c2.number_input("Age", min_value=18, max_value=120, value=max(18, int(user["age"])))
        phone = c1.text_input("Contact number", value=str(user.get("Phone", "")), max_chars=10)
        email = c2.text_input("Email", value=user["email"])
        pin = c1.text_input("New PIN (optional)", type="password", max_chars=4)
        save = st.form_submit_button("Save changes")
    if save:
        errors = []
        if not name.strip():
            errors.append("Name cannot be empty.")
        if not (phone.isdigit() and len(phone) == 10):
            errors.append("Contact number must be exactly 10 digits.")
        if not valid_email(email):
            errors.append("Enter a valid email address.")
        if pin and not (pin.isdigit() and len(pin) == 4):
            errors.append("PIN must be exactly 4 digits.")
        if errors:
            for e in errors:
                st.error(e)
        else:
            user.update({"name": name.strip(), "age": int(age), "Phone": int(phone), "email": email.strip()})
            if pin:
                user["pin"] = int(pin)
            save_data(data)
            st.toast("Details updated", icon="✅")
            st.rerun()


def tab_delete(data, user):
    st.markdown("#### 🗑️ Delete account")
    st.warning("This permanently removes your account and all its data. This cannot be undone.")
    sure = st.checkbox("I understand and want to delete my account")
    pin = st.text_input("Enter PIN to confirm", type="password", max_chars=4, key="del_pin")
    if st.button("Delete my account", disabled=not sure):
        if str(user["pin"]).zfill(4) == pin.strip():
            data.remove(user)
            save_data(data)
            st.session_state.account_no = None
            st.toast("Account deleted", icon="🗑️")
            go("Home")
        else:
            st.error("Incorrect PIN.")


def page_my_account(data, user):
    st.markdown(f"## Hello, {html.escape(str(user['name']).split()[0])} 👋")
    t1, t2, t3, t4, t5 = st.tabs(["📊 Overview", "💰 Deposit", "🏧 Withdraw", "✏️ Update", "🗑️ Delete"])
    with t1:
        tab_overview(user)
    with t2:
        tab_deposit(data, user)
    with t3:
        tab_withdraw(data, user)
    with t4:
        tab_update(data, user)
    with t5:
        tab_delete(data, user)


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def main():
    data = load_data()
    user = current_user(data)
    sidebar(data, user)

    page = st.session_state.page
    if page == "Home":
        page_home(data, user)
    elif page == "Admin Panel":
        page_admin(data)
    elif page == "Master Login":
        page_master_login()
    elif page == "Open Account":
        page_open_account(data)
    elif page == "Login":
        page_login(data)
    elif page == "My Account" and user:
        page_my_account(data, user)
    else:
        page_login(data)


main()