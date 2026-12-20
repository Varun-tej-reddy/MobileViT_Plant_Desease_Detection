from html import escape

import streamlit as st

DISPLAY = {
    "grasshoper": "Grasshopper",
    "gumosis": "Gummosis",
    "verticulium wilt": "Verticillium wilt",
}


def label(text):
    return escape(DISPLAY.get(text, text.capitalize()))


def percent(value):
    if 0 < value < 0.0005:
        return "&lt;0.1%"
    if 0.9995 < value < 1:
        return "&gt;99.9%"
    return f"{value:.1%}"


def bars(title, scores):
    rows = []
    for index, score in enumerate(scores):
        value = score["confidence"]
        rows.append(f"""<div class="rank {"winner" if index == 0 else ""}">
        <div><span>{label(score["label"])}</span><span>{percent(value)}</span></div>
        <div class="track"><div style="width:{value * 100:.4f}%"></div></div></div>""")
    return f'<div class="ranks"><h3>{title}</h3>{"".join(rows)}</div>'


def report(result):
    framing = "Full photo" if result["zoom"] == 1 else f"Zoomed to {result['zoom']:g}×"
    crops = result["crop_scores"]
    conditions = [result["prediction"], *result["alternatives"]]
    selected = label(result["crop"])
    top = label(crops[0]["label"])
    condition = label(conditions[0]["label"])
    manual = result["crop_source"] == "user"
    note = f"You selected {selected}. " if manual else ""
    if selected != top:
        note += f"The strongest crop match was {top}. Condition scores use your selection."
    st.html(f"""<div class="report">
      <div class="summary"><div><span>Top crop match</span><b>{top}</b>
        <strong>{percent(crops[0]["confidence"])}</strong></div>
      <div><span>{selected} condition</span><b>{condition}</b>
        <strong>{percent(conditions[0]["confidence"])}</strong></div></div>
      {f'<p class="notice">{note}</p>' if note else ""}
      <div class="charts">{bars("Crop confidence", crops)}{bars("Condition confidence", conditions)}</div>
      <p class="footnote">{framing} · Scores rank the available labels. Even unrelated images can score highly.
      Check the leaf before acting on a result.</p></div>""")
