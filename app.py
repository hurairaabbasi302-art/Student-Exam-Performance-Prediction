import streamlit as st
import pandas as pd
import pickle
import plotly.graph_objects as go

# ---------------------------------------------------------------
# Page setup
# ---------------------------------------------------------------
st.set_page_config(page_title="Student Performance Prediction",
                   page_icon="🎓", layout="wide")

# ---------------------------------------------------------------
# Load model, scaler, data
# ---------------------------------------------------------------
@st.cache_resource
def load_model():
    model = pickle.load(open("knnmodel.pkl", "rb"))
    sc = pickle.load(open("scaler.pkl", "rb"))
    return model, sc

@st.cache_data
def load_data():
    return pd.read_csv("student_exam_data.csv")

model, sc = load_model()
df = load_data()
FEATURES = ["Study Hours", "Previous Exam Score"]


def category_from_prob(p):
    """Pass hone ki probability se performance category"""
    if p >= 0.8:
        return "Excellent", "#16a34a", "The student is likely to perform very well in the exam!"
    elif p >= 0.6:
        return "Good", "#2563eb", "The student is likely to pass the exam."
    elif p >= 0.4:
        return "Average", "#f59e0b", "The student may pass, but needs more effort."
    else:
        return "Needs Improvement", "#dc2626", "The student is at risk of failing. More study is needed."


# Previous marks ke hisaab se category (pie chart ke liye)
df["Category"] = pd.cut(df["Previous Exam Score"], bins=[0, 55, 70, 85, 101], right=False,
                        labels=["Needs Improvement", "Average", "Good", "Excellent"]).astype(str)

# ---------------------------------------------------------------
# CSS
# ---------------------------------------------------------------
st.markdown("""
<style>
.stApp { background: #eef3fb; }
.block-container { padding-top: 1.2rem; padding-bottom: 0; }

/* Sidebar */
[data-testid="stSidebar"] { background: linear-gradient(180deg, #0b1f4d 0%, #0f2a66 100%); }
[data-testid="stSidebar"] * { color: #ffffff !important; }
[data-testid="stSidebar"] .stRadio label { font-size: 18px; padding: 10px 6px; }
.side-logo { text-align:center; font-size:70px; margin-bottom:-10px; }
.side-title { text-align:center; font-size:28px; font-weight:800; }
.side-sub { text-align:center; font-size:17px; margin-bottom:25px; }
.side-quote { font-style:italic; font-size:24px; margin-top:60px; font-family: cursive; }
.side-dev { text-align:center; margin-top:40px; font-size:15px; }

/* Header */
.header { display:flex; align-items:center; justify-content:space-between;
          background:#ffffff; padding:12px 25px; border-radius:14px; margin-bottom:18px; }
.header h1 { margin:0; color:#0b1f4d; font-size:40px; font-weight:900; }
.header p { margin:0; color:#0b1f4d; font-size:18px; text-align:center; }
.date-btn { background:#2563eb; color:#fff; padding:10px 22px; border-radius:30px;
            font-weight:600; font-size:16px; }

/* Stat cards */
.card { border-radius:14px; padding:20px; display:flex; align-items:center; gap:18px; height:110px; }
.card .icon { font-size:46px; }
.card .num { font-size:32px; font-weight:800; color:#0b1f4d; line-height:1.1; }
.card .lbl { font-size:17px; color:#0b1f4d; }

/* Panels */
.panel-head { color:#ffffff; padding:14px 20px; border-radius:14px 14px 0 0;
              font-size:22px; font-weight:700; }
.panel-body { background:#ffffff; padding:18px 20px; border-radius:0 0 14px 14px;
              box-shadow:0 3px 10px rgba(11,31,77,0.08); }
.result-box { background:#dcf5e3; border-radius:12px; padding:15px; text-align:center; margin:10px 0; }
.result-box .t { font-size:20px; font-weight:700; color:#0b1f4d; }
.result-box .c { font-size:42px; font-weight:900; }
.insight { font-size:16px; color:#0b1f4d; margin:12px 0; }

/* Button */
.stButton > button { width:100%; background:#1d63f0; color:#fff; font-size:20px;
                     font-weight:700; border-radius:10px; padding:12px; border:none; }
.stButton > button:hover { background:#0b4fd6; color:#fff; }

/* Footer */
.footer { background:#0b1f4d; color:#fff; text-align:center; padding:16px;
          font-size:22px; border-radius:12px; margin-top:20px; }
</style>
""", unsafe_allow_html=True)

# ---------------------------------------------------------------
# Sidebar
# ---------------------------------------------------------------
with st.sidebar:
    st.markdown('<div class="side-logo">🎓</div>', unsafe_allow_html=True)
    st.markdown('<div class="side-title">Huraira\'s</div>', unsafe_allow_html=True)
    st.markdown('<div class="side-sub">Student Performance System</div>', unsafe_allow_html=True)
    page = st.radio("Menu", ["🏠 Dashboard", "📊 View Data", "📈 Analytics", "📄 About"],
                    label_visibility="collapsed")
    st.markdown('<div class="side-quote">Dream Big...<br>Study Hard...</div>', unsafe_allow_html=True)
    st.markdown('<div class="side-dev">👑<br>Developed By<br><b>Huraira Abbasi</b></div>',
                unsafe_allow_html=True)

# ---------------------------------------------------------------
# Header
# ---------------------------------------------------------------
today = pd.Timestamp.today().strftime("%B %Y")
st.markdown(f"""
<div class="header">
  <div style="font-size:60px;">🎓</div>
  <div>
    <h1>Student Performance Prediction</h1>
    <p>Analyze · Predict · Achieve</p>
  </div>
  <div class="date-btn">📅 {today}</div>
</div>
""", unsafe_allow_html=True)


def panel(title, color="#0b1f4d"):
    st.markdown(f'<div class="panel-head" style="background:{color};">{title}</div>',
                unsafe_allow_html=True)


# ===============================================================
# DASHBOARD
# ===============================================================
if page == "🏠 Dashboard":

    # ---------- Stat cards ----------
    total = len(df)
    avg_score = df["Previous Exam Score"].mean()
    pass_rate = df["Pass/Fail"].mean() * 100
    top_score = df["Previous Exam Score"].max()

    c1, c2, c3, c4 = st.columns(4)
    cards = [
        (c1, "#d6e6ff", "👥", f"{total:,}", "Total Students"),
        (c2, "#d4f5df", "✅", f"{avg_score:.1f}%", "Average Score"),
        (c3, "#e6e0ff", "📊", f"{pass_rate:.1f}%", "Pass Rate"),
        (c4, "#ffefcc", "🏆", "Top Performer", f"Score: {top_score:.0f}%"),
    ]
    for col, bg, icon, num, lbl in cards:
        size = "24px" if num == "Top Performer" else "32px"
        col.markdown(f"""
        <div class="card" style="background:{bg};">
          <div class="icon">{icon}</div>
          <div><div class="num" style="font-size:{size};">{num}</div>
               <div class="lbl">{lbl}</div></div>
        </div>""", unsafe_allow_html=True)

    st.write("")

    # ---------- Input / Result / Pie ----------
    left, mid, right = st.columns([1, 1, 1.1])

    with left:
        panel("⚙️ Enter Student Details")
        with st.container(border=True):
            hours = st.number_input("📘 Study Hours per Day", 0.0, 24.0, 6.0, 0.5)
            prev = st.number_input("⭐ Previous Marks (%)", 0.0, 100.0, 78.0, 1.0)
            predict = st.button("🚀 Predict Performance")

    if predict or "result" not in st.session_state:
        x = sc.transform(pd.DataFrame([[hours, prev]], columns=FEATURES))
        prob = model.predict_proba(x)[0][1]
        st.session_state["result"] = (model.predict(x)[0], prob)

    pred, prob = st.session_state["result"]
    cat, color, msg = category_from_prob(prob)
    pass_text = "PASS ✅" if pred == 1 else "FAIL ❌"

    with mid:
        panel("✅ Prediction Result", "#15803d")
        st.markdown(f"""
        <div class="panel-body" style="text-align:center;">
          <div style="font-size:80px;">🏆</div>
          <div class="result-box">
            <div class="t">Performance Category:</div>
            <div class="c" style="color:{color};">{cat}</div>
          </div>
          <div style="font-size:18px;font-weight:700;">Prediction: {pass_text}
               &nbsp;|&nbsp; Pass chance: {prob*100:.0f}%</div>
          <div style="font-size:16px;margin-top:8px;">📈 {msg}</div>
        </div>""", unsafe_allow_html=True)

    with right:
        panel("🥧 Performance Distribution")
        counts = df["Category"].value_counts()
        order = [c for c in ["Excellent", "Good", "Average", "Needs Improvement"] if c in counts]
        colors = {"Excellent": "#2f7cf6", "Good": "#22b95b",
                  "Average": "#f8a13c", "Needs Improvement": "#e5484d"}
        fig = go.Figure(go.Pie(labels=order, values=[counts[c] for c in order],
                               marker=dict(colors=[colors[c] for c in order],
                                           line=dict(color="white", width=2)),
                               textinfo="percent", textfont_size=18, sort=False))
        fig.update_layout(height=330, margin=dict(t=10, b=10, l=10, r=10),
                          paper_bgcolor="white", legend=dict(font=dict(size=15)))
        st.plotly_chart(fig, use_container_width=True)

    st.write("")

    # ---------- Trend + Insights ----------
    b1, b2 = st.columns([1.2, 1])

    with b1:
        panel("📊 Pass Rate (%) by Study Hours")
        df["Hours Group"] = df["Study Hours"].round().astype(int)
        trend = (df.groupby("Hours Group")["Pass/Fail"].mean() * 100).round(1)
        fig2 = go.Figure(go.Scatter(x=trend.index, y=trend.values, mode="lines+markers+text",
                                    text=trend.values, textposition="top center",
                                    line=dict(color="#1d63f0", width=3),
                                    marker=dict(size=10), fill="tozeroy",
                                    fillcolor="rgba(29,99,240,0.12)"))
        fig2.update_layout(height=280, margin=dict(t=20, b=10, l=10, r=10),
                           paper_bgcolor="white", plot_bgcolor="white",
                           xaxis_title="Study Hours", yaxis=dict(range=[0, 100]))
        st.plotly_chart(fig2, use_container_width=True)

    with b2:
        panel("💡 Key Insights")
        pass_hours = df[df["Pass/Fail"] == 1]["Study Hours"].mean()
        fail_hours = df[df["Pass/Fail"] == 0]["Study Hours"].mean()
        st.markdown(f"""
        <div class="panel-body" style="height:280px;">
          <div class="insight">✅ Average score is {avg_score:.1f}%.</div>
          <div class="insight">✅ {pass_rate:.1f}% of students passed the exam.</div>
          <div class="insight">✅ Students who passed studied {pass_hours:.1f} hours on average,
               compared with {fail_hours:.1f} hours for those who failed.</div>
          <div class="insight">✅ Students studying less than 5 hours a day rarely pass.</div>
          <div style="text-align:right;font-size:60px;">📚🎓</div>
        </div>""", unsafe_allow_html=True)

# ===============================================================
# VIEW DATA
# ===============================================================
elif page == "📊 View Data":
    panel("📊 Student Dataset")
    st.dataframe(df[FEATURES + ["Pass/Fail", "Category"]], use_container_width=True, height=500)

# ===============================================================
# ANALYTICS
# ===============================================================
elif page == "📈 Analytics":
    panel("📈 Study Hours vs Previous Marks")
    fig3 = go.Figure()
    for val, name, col in [(1, "Pass", "#22b95b"), (0, "Fail", "#e5484d")]:
        part = df[df["Pass/Fail"] == val]
        fig3.add_trace(go.Scatter(x=part["Study Hours"], y=part["Previous Exam Score"],
                                  mode="markers", name=name, marker=dict(color=col, size=8)))
    fig3.update_layout(height=500, xaxis_title="Study Hours",
                       yaxis_title="Previous Exam Score", paper_bgcolor="white")
    st.plotly_chart(fig3, use_container_width=True)

# ===============================================================
# ABOUT
# ===============================================================
else:
    panel("📄 About")
    st.markdown("""
    <div class="panel-body" style="font-size:18px;">
      <p>This system predicts whether a student will <b>pass or fail</b> the exam
         using a <b>K-Nearest Neighbors (KNN)</b> model.</p>
      <p><b>Inputs:</b> Study Hours per Day and Previous Exam Score.</p>
      <p><b>Model accuracy:</b> 96% on test data.</p>
      <p><b>Libraries:</b> pandas, scikit-learn, Streamlit, Plotly.</p>
    </div>""", unsafe_allow_html=True)

# ---------------------------------------------------------------
# Footer
# ---------------------------------------------------------------
st.markdown('<div class="footer">👑 Developed By Huraira Abbasi</div>', unsafe_allow_html=True)
