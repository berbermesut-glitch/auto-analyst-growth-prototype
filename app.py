
import io
from datetime import datetime

import numpy as np
import pandas as pd
import streamlit as st
import matplotlib.pyplot as plt
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib import colors
from pptx import Presentation
from pptx.util import Inches, Pt

st.set_page_config(
    page_title="Careem Food Growth Auto-Analyst",
    page_icon="🍽️",
    layout="wide",
)

st.markdown("""
<style>
.block-container {padding-top: 1rem; padding-bottom: 2rem;}
h1, h2, h3 {letter-spacing: -0.02em;}
[data-testid="stMetric"] {
    background: white;
    border: 1px solid #e8e8e8;
    padding: 16px;
    border-radius: 16px;
    box-shadow: 0 3px 14px rgba(0,0,0,0.05);
}
.hero {
    background: linear-gradient(135deg, #0b1f1a 0%, #0f5f45 55%, #21c17a 100%);
    border-radius: 22px;
    padding: 30px;
    color: white;
    margin-bottom: 22px;
}
.hero h1 {color:white; margin:0 0 .25rem 0;}
.hero p {color:#eafff3; font-size:1.05rem;}
.card {
    background:#fff;
    border:1px solid #ececec;
    border-radius:16px;
    padding:18px;
    margin-bottom:12px;
}
.small-note {color:#6b7280; font-size:.9rem;}
div.stButton > button:first-child {
    border-radius:12px;
    font-weight:700;
    padding:.7rem 1.2rem;
}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="hero">
  <h1>Careem Food Growth Auto-Analyst</h1>
  <p>AI-assisted performance interpretation for Dubai & UAE growth planning</p>
</div>
""", unsafe_allow_html=True)

def pct_change(current, previous):
    if previous in (0, None) or pd.isna(previous):
        return np.nan
    return (current - previous) / previous * 100

def sentiment(metric, change):
    inverse = {
        "CAC", "Churn", "Delivery Time", "Cancellation Rate",
        "Refund Rate", "Discount Cost per Order"
    }
    if pd.isna(change):
        return "neutral"
    if metric in inverse:
        return "positive" if change < 0 else "negative"
    return "positive" if change > 0 else "negative"

def analyze(df):
    work = df.copy()
    work["Change %"] = work.apply(
        lambda r: pct_change(r["Current Period"], r["Previous Period"]), axis=1
    )
    work["Signal"] = work.apply(
        lambda r: sentiment(r["Metric"], r["Change %"]), axis=1
    )
    work["Abs Change"] = work["Change %"].abs()
    ranked = work.sort_values("Abs Change", ascending=False)

    insights, drivers, actions = [], [], []

    for _, r in ranked.iterrows():
        metric = r["Metric"]
        change = r["Change %"]
        if pd.isna(change):
            continue

        verb = "increased" if change > 0 else "declined"
        insight = f"{metric} {verb} by {abs(change):.1f}%."

        if metric in {"Revenue", "GMV"} and change < 0:
            drivers += ["Lower MAU", "Lower OPU", "Lower ARPU/AOV", "Weaker monetisation"]
            actions.append(("High", "Medium", "Build a revenue bridge across MAU, OPU, ARPU/AOV, take rate and promo spend."))
        elif metric == "MAU" and change < 0:
            drivers += ["Acquisition slowdown", "Higher churn", "Seasonality", "Competitive pressure"]
            actions.append(("High", "Medium", "Segment MAU decline by channel, geography, cohort and lifecycle stage."))
        elif metric == "OPU" and change < 0:
            drivers += ["Lower repeat ordering", "Weak habit formation", "Price or delivery friction"]
            actions.append(("High", "Medium", "Launch frequency-building journeys and targeted offers for low-OPU cohorts."))
        elif metric == "ARPU" and change < 0:
            drivers += ["Lower basket value", "Lower order frequency", "Higher promo dependency"]
            actions.append(("High", "Medium", "Test bundles, thresholds, cross-sell and subscription benefits to improve ARPU."))
        elif metric == "Conversion" and change < 0:
            drivers += ["Checkout friction", "Poor offer relevance", "Availability gaps", "Pricing perception"]
            actions.append(("High", "Low", "A/B test landing pages, ranking, checkout, pricing and offer presentation."))
        elif metric == "CAC" and change > 0:
            drivers += ["Media inflation", "Audience fatigue", "Lower channel quality", "Weak incrementality"]
            actions.append(("High", "Medium", "Reallocate acquisition spend using CAC, payback, cohort quality and incrementality."))
        elif metric in {"Repeat Rate", "Retention"} and change < 0:
            drivers += ["Weak lifecycle engagement", "Service issues", "Insufficient value perception"]
            actions.append(("High", "Medium", "Launch CRM journeys for first-order, lapsing and high-potential customers."))
        elif metric == "Delivery Time" and change > 0:
            drivers += ["Supply imbalance", "Operational delays", "Zone-level restaurant availability"]
            actions.append(("High", "High", "Deep-dive delivery time by zone, restaurant, daypart and rider availability."))
        elif metric == "Active Restaurants" and change < 0:
            drivers += ["Restaurant churn", "Low availability", "Commercial gaps"]
            actions.append(("High", "High", "Prioritize restaurant reactivation and supply acquisition in underserved zones."))
        elif metric == "Cancellation Rate" and change > 0:
            drivers += ["Restaurant rejection", "Operational failures", "Customer service friction"]
            actions.append(("High", "Medium", "Identify cancellation drivers by restaurant, zone and reason code."))
        else:
            actions.append(("Medium", "Low", f"Deep-dive {metric} by cohort, zone, channel and customer segment."))

        insights.append(insight)

    negatives = ranked[ranked["Signal"] == "negative"]
    if len(negatives):
        primary = negatives.iloc[0]["Metric"]
        summary = (
            f"The most material growth risk is {primary}. "
            "The recommended response is to isolate the driver by cohort, zone, channel and funnel stage, "
            "then recover performance through targeted experiments and cross-functional execution."
        )
    else:
        summary = (
            "Performance is broadly positive. The next priority is to identify which cohorts, zones and initiatives "
            "created incremental value and scale them without weakening unit economics."
        )

    action_df = pd.DataFrame(
        actions, columns=["Impact", "Effort", "Recommended Action"]
    ).drop_duplicates()

    return work, ranked, summary, insights[:3], list(dict.fromkeys(drivers))[:5], action_df.head(7)

def build_pdf(summary, insights, actions):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=A4)
    styles = getSampleStyleSheet()
    story = [
        Paragraph("Careem Food Growth Auto-Analyst", styles["Title"]),
        Paragraph("Executive Growth Brief — Dubai / UAE", styles["Heading2"]),
        Spacer(1, 8),
        Paragraph(datetime.now().strftime("%d %B %Y"), styles["BodyText"]),
        Spacer(1, 14),
        Paragraph("Executive Summary", styles["Heading2"]),
        Paragraph(summary, styles["BodyText"]),
        Spacer(1, 10),
        Paragraph("Top Insights", styles["Heading2"]),
    ]
    for x in insights:
        story.append(Paragraph("• " + x, styles["BodyText"]))
    story += [Spacer(1, 10), Paragraph("Prioritized Actions", styles["Heading2"])]
    data = [["Impact", "Effort", "Recommendation"]] + actions.values.tolist()
    table = Table(data, colWidths=[55, 55, 390])
    table.setStyle(TableStyle([
        ("BACKGROUND",(0,0),(-1,0),colors.HexColor("#0f5f45")),
        ("TEXTCOLOR",(0,0),(-1,0),colors.white),
        ("FONTNAME",(0,0),(-1,0),"Helvetica-Bold"),
        ("GRID",(0,0),(-1,-1),0.4,colors.grey),
        ("VALIGN",(0,0),(-1,-1),"TOP"),
        ("FONTSIZE",(0,0),(-1,-1),8),
    ]))
    story.append(table)
    doc.build(story)
    buffer.seek(0)
    return buffer

def build_ppt(summary, insights, actions):
    prs = Presentation()
    prs.slide_width = Inches(13.33)
    prs.slide_height = Inches(7.5)

    slide = prs.slides.add_slide(prs.slide_layouts[5])
    title = slide.shapes.add_textbox(Inches(.7), Inches(.4), Inches(12), Inches(.7))
    title.text_frame.paragraphs[0].text = "Careem Food Growth Auto-Analyst"
    title.text_frame.paragraphs[0].font.size = Pt(28)
    title.text_frame.paragraphs[0].font.bold = True

    body = slide.shapes.add_textbox(Inches(.8), Inches(1.3), Inches(11.7), Inches(5.5))
    tf = body.text_frame
    tf.paragraphs[0].text = "Executive Summary"
    tf.paragraphs[0].font.size = Pt(23)
    tf.paragraphs[0].font.bold = True
    p = tf.add_paragraph()
    p.text = summary
    p.font.size = Pt(18)
    p = tf.add_paragraph()
    p.text = "Top Insights"
    p.font.size = Pt(21)
    p.font.bold = True
    for item in insights:
        pp = tf.add_paragraph()
        pp.text = "• " + item
        pp.font.size = Pt(17)

    slide2 = prs.slides.add_slide(prs.slide_layouts[5])
    title2 = slide2.shapes.add_textbox(Inches(.7), Inches(.4), Inches(12), Inches(.7))
    title2.text_frame.paragraphs[0].text = "Prioritized Growth Actions"
    title2.text_frame.paragraphs[0].font.size = Pt(28)
    body2 = slide2.shapes.add_textbox(Inches(.8), Inches(1.2), Inches(11.8), Inches(5.6))
    tf2 = body2.text_frame
    for i, (_, row) in enumerate(actions.iterrows()):
        pp = tf2.paragraphs[0] if i == 0 else tf2.add_paragraph()
        pp.text = f"{row['Impact']} impact / {row['Effort']} effort — {row['Recommended Action']}"
        pp.font.size = Pt(17)

    out = io.BytesIO()
    prs.save(out)
    out.seek(0)
    return out

sample = pd.DataFrame({
    "Metric": [
        "GMV", "Revenue", "MAU", "OPU", "ARPU", "Conversion", "CAC",
        "LTV", "Repeat Rate", "Active Restaurants", "Delivery Time",
        "Cancellation Rate"
    ],
    "Previous Period": [
        48.0, 12.4, 210, 1.95, 59.0, 8.1, 28,
        195, 48, 4200, 31, 3.8
    ],
    "Current Period": [
        45.3, 11.6, 205, 1.90, 56.6, 6.9, 35,
        191, 44, 4050, 35, 4.6
    ],
    "Unit": [
        "AED M", "AED M", "000s", "orders", "AED", "%", "AED",
        "AED", "%", "restaurants", "minutes", "%"
    ]
})

with st.sidebar:
    st.header("Data Source")
    mode = st.radio("Choose input", ["Use Careem Food sample", "Upload CSV"])
    st.download_button(
        "Download sample CSV",
        sample.to_csv(index=False),
        file_name="careem_food_sample_kpis.csv",
        mime="text/csv"
    )
    st.divider()
    st.markdown("**Business lens**")
    st.caption("Growth planning, unit economics, lifecycle, supply, operations and commercial execution.")

if mode == "Upload CSV":
    uploaded = st.file_uploader("Upload KPI CSV", type=["csv"])
    data = pd.read_csv(uploaded) if uploaded else sample
else:
    data = sample

tabs = st.tabs(["📥 Input", "📊 Growth Dashboard", "🧠 Executive Insights", "📤 Export"])

with tabs[0]:
    st.subheader("Dubai / UAE Growth Inputs")
    edited = st.data_editor(data, use_container_width=True, num_rows="dynamic")
    st.markdown(
        '<div class="small-note">Edit the sample values or upload your own CSV from the sidebar.</div>',
        unsafe_allow_html=True
    )

required = {"Metric", "Previous Period", "Current Period", "Unit"}
if not required.issubset(edited.columns):
    st.error(f"Missing required columns: {', '.join(sorted(required - set(edited.columns)))}")
    st.stop()

result, ranked, summary, insights, drivers, actions = analyze(edited)

with tabs[1]:
    st.subheader("Growth Performance Snapshot")
    key_metrics = ["Revenue", "MAU", "OPU", "ARPU", "CAC"]
    cols = st.columns(len(key_metrics))
    for col, metric_name in zip(cols, key_metrics):
        row = result[result["Metric"] == metric_name]
        if len(row):
            r = row.iloc[0]
            delta = None if pd.isna(r["Change %"]) else f"{r['Change %']:.1f}%"
            col.metric(metric_name, f"{r['Current Period']} {r['Unit']}", delta)

    st.subheader("Period-over-Period Change")
    chart_df = result.sort_values("Change %")
    fig, ax = plt.subplots(figsize=(9,5.2))
    ax.barh(chart_df["Metric"], chart_df["Change %"])
    ax.axvline(0, linewidth=1)
    ax.set_xlabel("Change (%)")
    ax.set_ylabel("")
    st.pyplot(fig, use_container_width=True)

    st.subheader("Growth KPI Table")
    display = result[["Metric","Previous Period","Current Period","Unit","Change %","Signal"]].copy()
    display["Change %"] = display["Change %"].map(lambda x: f"{x:.1f}%" if pd.notna(x) else "N/A")
    st.dataframe(display, use_container_width=True, hide_index=True)

with tabs[2]:
    st.subheader("Executive Summary")
    st.success(summary)

    c1, c2, c3 = st.columns(3)
    cards = insights + ["No additional material signal identified."] * (3 - len(insights))
    for col, text in zip([c1, c2, c3], cards):
        col.markdown(
            f'<div class="card"><b>Key takeaway</b><br>{text}</div>',
            unsafe_allow_html=True
        )

    st.subheader("Likely Drivers to Validate")
    for driver in drivers:
        st.markdown(f"- {driver}")

    st.subheader("Prioritized Growth Actions")
    st.dataframe(actions, use_container_width=True, hide_index=True)

    st.subheader("Questions for the Weekly Business Review")
    st.markdown("""
    1. Which customer cohorts, zones, channels or restaurant segments explain most of the variance?
    2. Is the movement caused by acquisition, activation, frequency, monetisation, supply or operations?
    3. Which initiative can recover revenue fastest without weakening unit economics?
    4. What experiment, owner, milestone and success metric should be assigned?
    5. Which corrective actions require Commercial, Product, Operations, Marketing or Engineering support?
    """)

with tabs[3]:
    st.subheader("Download Executive Outputs")
    pdf = build_pdf(summary, insights, actions)
    ppt = build_ppt(summary, insights, actions)

    c1, c2 = st.columns(2)
    c1.download_button(
        "Download PDF brief",
        data=pdf,
        file_name="careem_food_growth_brief.pdf",
        mime="application/pdf"
    )
    c2.download_button(
        "Download PowerPoint brief",
        data=ppt,
        file_name="careem_food_growth_brief.pptx",
        mime="application/vnd.openxmlformats-officedocument.presentationml.presentation"
    )

    st.subheader("Product Roadmap")
    st.markdown("""
    - **Phase 1:** Editable KPI prototype for weekly and monthly business reviews
    - **Phase 2:** LLM-generated narratives and deeper root-cause hypotheses
    - **Phase 3:** BigQuery / SQL / Looker integration
    - **Phase 4:** Slack or Teams alerts for gaps vs. plan
    - **Phase 5:** Forecasting for revenue, churn, OPU and LTV
    """)

st.divider()
st.caption("Prototype built with dummy data only for the optional AI challenge.")
