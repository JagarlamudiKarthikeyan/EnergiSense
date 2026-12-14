#!/usr/bin/env python3
"""Generate EnergiSense pitch deck from the project brief."""

from pathlib import Path

from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR

DARK = RGBColor(0x14, 0x27, 0x37)
GREEN = RGBColor(0x22, 0xC5, 0x5E)
ACCENT = RGBColor(0x2E, 0xCC, 0x71)
WHITE = RGBColor(0xFF, 0xFF, 0xFF)
GREY = RGBColor(0x6B, 0x7B, 0x8D)
LIGHT = RGBColor(0xF4, 0xF6, 0xF7)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)

BLANK = prs.slide_layouts[6]


def add_rect(slide, x, y, w, h, color, fill=True):
    from pptx.enum.shapes import MSO_SHAPE
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, x, y, w, h)
    shape.fill.solid()
    shape.fill.fore_color.rgb = color
    if not fill:
        shape.fill.background()
    shape.line.fill.background()
    shape.shadow.inherit = False
    return shape


def add_text(slide, x, y, w, h, text, size=18, color=GREY, bold=False, align=PP_ALIGN.LEFT):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    p = tf.paragraphs[0]
    p.text = text
    p.font.size = Pt(size)
    p.font.color.rgb = color
    p.font.bold = bold
    p.alignment = align
    return tb


def add_bullets(slide, x, y, w, h, items, size=18, color=DARK, line_spacing=1.15):
    tb = slide.shapes.add_textbox(x, y, w, h)
    tf = tb.text_frame
    tf.word_wrap = True
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.text = item
        p.font.size = Pt(size)
        p.font.color.rgb = color
        p.space_after = Pt(8)
        p.line_spacing = line_spacing
    return tb


def title_slide(title, subtitle):
    s = prs.slides.add_slide(BLANK)
    add_rect(s, 0, 0, prs.slide_width, prs.slide_height, DARK)
    add_rect(s, 0, Inches(5.2), prs.slide_width, Inches(0.06), GREEN)
    add_text(s, Inches(0.9), Inches(1.8), Inches(11.5), Inches(1.6), title, 40, WHITE, True)
    add_text(s, Inches(0.9), Inches(3.5), Inches(11.5), Inches(1.2), subtitle, 22, LIGHT)
    add_text(s, Inches(0.9), Inches(6.6), Inches(11.5), Inches(0.4), "AI for sustainable campus energy management", 14, GREY)
    return s


def section_slide(num, title):
    s = prs.slides.add_slide(BLANK)
    add_rect(s, 0, 0, prs.slide_width, prs.slide_height, WHITE)
    add_rect(s, 0, 0, Inches(0.18), prs.slide_height, GREEN)
    add_text(s, Inches(0.7), Inches(0.5), Inches(11), Inches(0.5), f"0{num}",
             20, ACCENT, True)
    add_text(s, Inches(0.7), Inches(1.0), Inches(11.5), Inches(0.9), title, 30, DARK, True)
    add_rect(s, Inches(0.75), Inches(1.9), Inches(2.2), Inches(0.05), ACCENT)
    return s


title_slide(
    "EnergiSense",
    "AI-Based Energy Demand Prediction, Wastage Detection and Renewable\nEnergy Optimization Platform for Educational Campuses",
)

s = section_slide(1, "The Problem")
add_bullets(s, Inches(0.9), Inches(2.5), Inches(11.5), Inches(4.5), [
    "Lights and fans keep running in empty rooms.",
    "Electricity demand varies sharply through the day.",
    "Solar generation changes with sunlight and weather.",
    "Management cannot see where energy is actually wasted.",
    "Energy data is scattered across meters, buildings and departments.",
    "Result: high bills, wasted renewable energy, no clear action plan.",
], size=22)

s = section_slide(2, "Our Solution")
add_bullets(s, Inches(0.9), Inches(2.5), Inches(11.5), Inches(4.5), [
    "EnergiSense turns scattered energy data into useful decisions.",
    "It predicts demand before it happens.",
    "It flags possible wastage automatically.",
    "It tells you when to use solar vs grid power.",
    "It turns graphs into actionable recommendations.",
    "Core innovation: prediction + anomaly detection + recommendations — not just dashboards.",
], size=22)

s = section_slide(3, "Key Features")
feat = [
    ("Consumption Dashboard", "Building-wise usage, peak hours, estimated cost."),
    ("AI Demand Prediction", "Next-day / next-week usage from history, timetable, occupancy & weather."),
    ("Wastage Detection", "Flags unusual patterns after class hours, on holidays, in vacant rooms."),
    ("Solar vs Grid", "Recommends when to run solar loads and reduce non-essential use."),
    ("Action Planner", "Suggestions like shift water pumps to solar-generation hours."),
    ("Sustainability Report", "Cost, renewables, wastage, estimated emissions avoided."),
]
feat = feat[:3], feat[3:]
for col_x, items in ((Inches(0.9), feat[0]), (Inches(6.9), feat[1])):
    y = Inches(2.4)
    for title_, desc in items:
        add_text(s, col_x, y, Inches(5.6), Inches(0.4), title_, 18, DARK, True)
        add_text(s, col_x, y + Inches(0.42), Inches(5.6), Inches(0.9), desc, 15, GREY)
        y += Inches(1.75)

s = section_slide(4, "MVP Scope — First Build")
add_bullets(s, Inches(0.9), Inches(2.5), Inches(11.5), Inches(4.5), [
    "Upload energy-consumption CSV.",
    "Display building-wise energy usage.",
    "Predict the next day's consumption.",
    "Detect abnormal usage patterns.",
    "Generate energy-saving recommendations.",
    "Simple, honest, demo-ready — no IoT required at the start.",
], size=22)

s = section_slide(5, "System Architecture")
add_bullets(s, Inches(0.9), Inches(2.4), Inches(5.8), Inches(4.5), [
    "Data source: meters / CSV / simulated data",
    "Processing layer: clean, aggregate, feature-engineering",
    "AI layer: prediction + anomaly detection",
    "Optimization engine: rule-based recommendations",
    "Output: dashboard, alerts, reports",
], size=17)
arch = s.shapes.add_shape(
    1, Inches(7.0), Inches(2.6), Inches(5.2), Inches(3.6)
)
for i, label in enumerate(["Meters / CSV", "Processing Layer", "AI Prediction + Anomaly Model", "Optimization Engine", "Dashboard + Reports"]):
    box = add_rect(s, Inches(7.1), Inches(2.6 + i * 0.75), Inches(5.0), Inches(0.62),
                   ACCENT if i % 2 == 0 else GREEN)
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_top = Pt(2)
    p = tf.paragraphs[0]
    p.text = label
    p.font.size = Pt(15)
    p.font.color.rgb = WHITE
    p.font.bold = True
    p.alignment = PP_ALIGN.CENTER

s = section_slide(6, "Technology Stack")
add_bullets(s, Inches(0.9), Inches(2.5), Inches(11.5), Inches(4.5), [
    "Frontend: React + Tailwind CSS + Chart.js / Recharts",
    "Backend: Python + FastAPI / Flask",
    "Database: PostgreSQL / SQLite",
    "AI/ML: Random Forest / XGBoost for prediction",
    "           Isolation Forest for anomaly detection",
    "           Rule-based recommendations for the first prototype",
], size=22)

s = section_slide(7, "Sustainability & Impact")
add_bullets(s, Inches(0.9), Inches(2.5), Inches(11.5), Inches(4.5), [
    "Difficulty: Medium   |   Cost: Low (CSV/simulated data)",
    "Sustainability: Very high",
    "Deployment: Colleges, hostels, offices, hospitals, factories",
    "Interdisciplinary edge: solar & load physics validated with a domain self-check",
    "Main risk: obtaining real energy data + reliable predictions",
    "All savings reported as estimates until validated on real buildings",
], size=22)

s = section_slide(8, "Why EnergiSense")
add_bullets(s, Inches(0.9), Inches(2.5), Inches(11.5), Inches(4.5), [
    "Most apps show numbers. We show what to DO.",
    "Prediction + anomaly detection + recommendations built in.",
    "Affordable, quick MVP that still demonstrates real AI.",
    "Ready for IoT / weather API / mobile alerts later.",
    "Clear, honest demo script with simulated campus data.",
    "A complete renewable-energy story for campus sustainability.",
], size=22)

s = prs.slides.add_slide(BLANK)
add_rect(s, 0, 0, prs.slide_width, prs.slide_height, DARK)
add_rect(s, 0, Inches(3.95), prs.slide_width, Inches(0.06), GREEN)
add_text(s, Inches(0.9), Inches(3.0), Inches(11.5), Inches(1.0),
         "Thank You", 40, WHITE, True, PP_ALIGN.CENTER)
add_text(s, Inches(0.9), Inches(4.3), Inches(11.5), Inches(0.8),
         "EnergiSense  |  Smart Energy for Campuses", 20, LIGHT, True, PP_ALIGN.CENTER)

out = Path(__file__).resolve().parents[1] / "EnergiSense_Pitch_Deck.pptx"
prs.save(out)
print("Saved:", out)