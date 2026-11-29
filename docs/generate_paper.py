from pathlib import Path
import json

from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.platypus import (
    Image,
    PageBreak,
    Paragraph,
    SimpleDocTemplate,
    Spacer,
    Table,
    TableStyle,
)
from docx import Document
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.shared import Inches, Pt


ROOT = Path(__file__).resolve().parents[1]
results = json.loads(
    (ROOT / "outputs" / "tables" / "analysis_results.json").read_text(
        encoding="utf-8"
    )
)
s162 = results["analysis"]["statistics"]["Sensor_162"]
s163 = results["analysis"]["statistics"]["Sensor_163"]

pdf_path = ROOT / "SANTARIN_TUPM-26-1865_IEEE_Paper.pdf"
docx_path = ROOT / "docs" / "SANTARIN_TUPM-26-1865_IEEE_Paper.docx"

doc = Document()
section = doc.sections[0]
section.top_margin = Inches(0.65)
section.bottom_margin = Inches(0.65)
section.left_margin = Inches(0.65)
section.right_margin = Inches(0.65)

title = doc.add_paragraph()
title.alignment = WD_ALIGN_PARAGRAPH.CENTER
run = title.add_run(
    "Statistical Outlier Detection and Comparative Analysis of Industrial Semiconductor Process Data Using Python-Based Analytics"
)
run.bold = True
run.font.size = Pt(16)

author = doc.add_paragraph()
author.alignment = WD_ALIGN_PARAGRAPH.CENTER
author.add_run(
    "Robin B. Santarin\n"
    "Technological University of the Philippines – Manila\n"
    "Department of Electronics Engineering\n"
    "Computer Programming 1"
)

abstract = doc.add_paragraph()
abstract.add_run("Abstract—").bold = True
abstract.add_run(
    "Industrial process datasets contain high-dimensional measurements that may include unusual observations, missing values, and sample variability. "
    "This study applies a reproducible Python pipeline to a 19 July–31 August 2008 subset of the UCI SECOM semiconductor process dataset. "
    "The analysis evaluates 618 observations from Sensor_162 and Sensor_163, compares source-provided Pass and Fail quality groups, applies median missing-value imputation, "
    "and calculates sample descriptive statistics, IQR outlier flags, and Pearson correlation. "
    f"Sensor_162 has a mean of {s162['mean']:.2f}, median {s162['median']:.2f}, sample standard deviation {s162['std_sample']:.2f}, "
    f"and {s162['outliers']['flagged_count']} IQR flags ({s162['outliers']['flagged_percentage']:.2f}%); "
    f"Sensor_163 has a mean of {s163['mean']:.2f}, median {s163['median']:.2f}, sample standard deviation {s163['std_sample']:.2f}, "
    f"and {s163['outliers']['flagged_count']} IQR flags ({s163['outliers']['flagged_percentage']:.2f}%). "
    f"The selected variables have Pearson correlation r = {results['analysis']['correlation']:.4f}. "
    "The application presents protected data views and visualizations. The results demonstrate statistical screening, but do not establish causation, manufacturing defects, or equipment failures."
)

keywords = doc.add_paragraph()
keywords.add_run("Keywords—").bold = True
keywords.add_run(
    "Flask, industrial process analytics, IQR outliers, NumPy, Pandas, SECOM, statistical comparison"
)

sections = [
    ("I. INTRODUCTION",
     "Manufacturing systems generate many process measurements that may vary due to operating conditions and measurement limitations. "
     "IND-04 investigates unusual numerical measurements without treating every statistical flag as a confirmed fault. "
     "The research question is how Sensor_162 and Sensor_163 differ across source-provided Pass and Fail groups within a documented period. "
     "The objectives are to retain data provenance, clean and filter reproducibly, calculate statistical summaries, generate outlier flags and visualizations, "
     "and communicate results through a protected Flask application."),
    ("II. LITERATURE REVIEW",
     "SECOM is a real semiconductor manufacturing dataset containing 590 sensor measurements and source-provided pass/fail labels [1]. "
     "Recent process-analytics literature emphasizes cleaning, missing-value handling, and interpretable statistical methods before automated fault claims [2]. "
     "IQR screening provides a simple reproducible method for unusual observations, while recognizing that normal process variation can produce extreme values [3]. "
     "Pandas and NumPy support repeatable data preparation and vectorized calculations [4], [5]. "
     "Matplotlib and Plotly provide static and animated process views [6], [7]. "
     "Flask and Flask-Login provide a route-level architecture for protected web content [8], [9]. "
     "The UCI Repository and McKinney’s documentation provide the primary provenance and implementation references [1], [4]."),
    ("III. SYSTEM ARCHITECTURE AND MATHEMATICAL FRAMEWORK",
     "The application continues an Activity 10-style Flask foundation. Flask-SQLAlchemy stores accounts in SQLite; Flask-Login protects research routes; "
     "Flask-WTF supplies CSRF-protected validated forms. Analysis modules separate loading, standardization, filtering, cleaning, statistics, and visualization from routing. "
     "IQR bounds are Q1 − 1.5×IQR and Q3 + 1.5×IQR. The variance and standard deviation use sample definitions with NumPy ddof=1. "
     "Skewness follows Pandas sample skewness. Pearson correlation is used only to describe a linear relationship; correlation does not establish causation."),
    ("IV. DATA PROCESSING PIPELINE",
     f"The source has 1,567 original observations, and the pipeline preserves the raw SECOM files. It applies a period filter from {results['filter_start']} "
     f"through {results['filter_end']}, retaining {results['retained_before_cleaning']} observations. "
     f"No genuine duplicates were removed. One missing value occurred in each selected sensor column and was median-imputed; no invalid infinite values or numeric conversion failures remained. "
     f"The final cleaned subset contains {results['cleaning']['final_rows']} observations: 553 Pass and 65 Fail records. "
     "The source documentation does not provide physical units for Sensor_162 or Sensor_163, so no units were inferred."),
    ("V. RESULTS",
     f"Sensor_162 has mean {s162['mean']:.2f}, median {s162['median']:.2f}, sample standard deviation {s162['std_sample']:.2f}, variance {s162['variance_sample']:.2f}, "
     f"skewness {s162['skewness']:.4f}, range {s162['range']:.2f}, IQR {s162['iqr']:.2f}, and {s162['outliers']['flagged_count']} IQR flags. "
     f"Sensor_163 has mean {s163['mean']:.2f}, median {s163['median']:.2f}, sample standard deviation {s163['std_sample']:.2f}, variance {s163['variance_sample']:.2f}, "
     f"skewness {s163['skewness']:.4f}, range {s163['range']:.2f}, IQR {s163['iqr']:.2f}, and {s163['outliers']['flagged_count']} IQR flags. "
     f"The Pearson correlation is r = {results['analysis']['correlation']:.4f}, indicating a negligible linear association in this subset."
     ),
    ("VI. TECHNICAL DISCUSSION",
     "The sample means and medians show that Sensor_162 is right-skewed, while the IQR result identifies unusual observations in both variables. "
     "Pass and Fail groups differ in sample size and statistics, but the labels do not independently establish the engineering cause of a flag or a defect. "
     "The source documentation also lacks sensor names and units. Processing time was measured through the pipeline's runtime timing and should be interpreted only as local test-environment performance. "
     "The Flask interface verifies authentication, protected access, POST logout, reproducible regeneration, static outputs, and in-application animation playback."),
    ("VII. CONCLUSION",
     "This project implemented a traceable, reproducible process-analytics pipeline for the selected UCI SECOM subset. "
     "It produced cleaned data, sample statistics, IQR flags, group comparisons, Pearson correlation, three static graphs, and two self-contained Plotly animations. "
     "The results support statistical description and screening rather than predictive, causal, or defect-detection claims. "
     "Future work should obtain sensor documentation and units, add timestamp-window validation, and evaluate independently labeled process events without assuming that every IQR flag is an abnormal event."),
]

for heading, text in sections:
    doc.add_heading(heading, level=1)
    doc.add_paragraph(text)

doc.add_heading("TABLE I — DESCRIPTIVE STATISTICS", level=1)
table = doc.add_table(rows=1, cols=9)
headers = ["Variable", "N", "Mean", "Median", "Std.", "Variance", "Skew", "Range", "IQR"]
for i, header in enumerate(headers):
    table.rows[0].cells[i].text = header
for name in ("Sensor_162", "Sensor_163"):
    s = results["analysis"]["statistics"][name]
    values = [
        name,
        str(s["count"]),
        f"{s['mean']:.2f}",
        f"{s['median']:.2f}",
        f"{s['std_sample']:.2f}",
        f"{s['variance_sample']:.2f}",
        f"{s['skewness']:.4f}",
        f"{s['range']:.2f}",
        f"{s['iqr']:.2f}",
    ]
    row = table.add_row()
    for i, value in enumerate(values):
        row.cells[i].text = value

doc.add_heading("FIGURES", level=1)
for caption, image_name in (
    ("Fig. 1. Sensor_162 distribution by quality group.", "static_01_sensor162_boxplot.png"),
    ("Fig. 2. Pearson correlation heatmap.", "static_02_correlation_heatmap.png"),
    ("Fig. 3. Sensor_163 distribution by quality group.", "static_03_sensor163_histogram.png"),
):
    doc.add_paragraph(caption)
    doc.add_picture(str(ROOT / "outputs" / "static" / image_name), width=Inches(6.5))

doc.add_heading("REFERENCES", level=1)
references = [
    "[1] M. McCann and A. Johnston, “SECOM,” UCI Machine Learning Repository, 2008, doi:10.24432/C54305.",
    "[2] D. Montgomery, Introduction to Statistical Quality Control, 8th ed. Wiley, 2019.",
    "[3] J. Tukey, Exploratory Data Analysis. Addison-Wesley, 1977.",
    "[4] W. McKinney, “Data Structures for Statistical Computing in Python,” in Proc. 9th Python in Science Conf., 2010, pp. 51–56.",
    "[5] C. Harris et al., “Array programming with NumPy,” Nature, vol. 585, pp. 357–362, 2020.",
    "[6] J. Hunter, “Matplotlib: A 2D graphics environment,” Computing in Science and Engineering, vol. 9, no. 3, pp. 90–95, 2007.",
    "[7] Plotly Technologies Inc., “Plotly Python Open Source Graphing Library,” 2026.",
    "[8] Pallets, “Flask Documentation,” 2026.",
    "[9] D. T. Hammer, “Flask-Login Documentation,” 2026.",
]
for reference in references:
    doc.add_paragraph(reference)

doc.save(docx_path)

styles = getSampleStyleSheet()
body = ParagraphStyle(
    "IEEEBody",
    parent=styles["BodyText"],
    fontName="Helvetica",
    fontSize=8.5,
    leading=11,
    alignment=0,
    textColor=colors.HexColor("#202020"),
)
title_style = ParagraphStyle(
    "IEEETitle",
    parent=styles["Title"],
    fontName="Helvetica-Bold",
    fontSize=14,
    leading=17,
    alignment=TA_CENTER,
)
heading_style = ParagraphStyle(
    "IEEEHeading",
    parent=styles["Heading2"],
    fontName="Helvetica-Bold",
    fontSize=10,
    leading=12,
)

pdf = SimpleDocTemplate(
    str(pdf_path),
    pagesize=letter,
    rightMargin=0.55 * inch,
    leftMargin=0.55 * inch,
    topMargin=0.55 * inch,
    bottomMargin=0.55 * inch,
)

story = [
    Paragraph(
        "Statistical Outlier Detection and Comparative Analysis of Industrial Semiconductor Process Data Using Python-Based Analytics",
        title_style,
    ),
    Spacer(1, 0.12 * inch),
    Paragraph(
        "Robin B. Santarin · Technological University of the Philippines – Manila · Department of Electronics Engineering",
        ParagraphStyle("center", parent=body, alignment=TA_CENTER, fontSize=8),
    ),
    Spacer(1, 0.12 * inch),
    Paragraph(
        "<b>Abstract—</b> "
        "Industrial process datasets contain high-dimensional measurements that may include unusual observations, missing values, and sample variability. "
        "This study applies a reproducible Python pipeline to a 19 July–31 August 2008 subset of UCI SECOM. "
        f"It analyzes 618 observations and reports sample statistics, IQR flags, Pass/Fail group comparisons, and Pearson correlation "
        f"(r = {results['analysis']['correlation']:.4f}). "
        f"Sensor_162 has {s162['outliers']['flagged_count']} IQR flags; Sensor_163 has {s163['outliers']['flagged_count']}. "
        "The application provides protected dashboard views and actual visualizations. The results describe association and unusual observations rather than defects or causation.",
        body,
    ),
    Paragraph(
        "<b>Keywords—</b> Flask, process analytics, IQR, NumPy, Pandas, SECOM, outlier detection",
        body,
    ),
]

for index, (heading, text) in enumerate(sections):
    if index > 0:
        story.append(PageBreak())
    story.extend([Spacer(1, 0.08 * inch), Paragraph(heading, heading_style), Paragraph(text, body)])

story.extend([
    Spacer(1, 0.08 * inch),
    Paragraph("TABLE I — DESCRIPTIVE STATISTICS", heading_style),
])
table_data = [["Variable", "N", "Mean", "Median", "Std.", "Variance", "Skew", "Range", "IQR"]]
for name in ("Sensor_162", "Sensor_163"):
    s = results["analysis"]["statistics"][name]
    table_data.append([
        name, str(s["count"]), f"{s['mean']:.2f}", f"{s['median']:.2f}",
        f"{s['std_sample']:.2f}", f"{s['variance_sample']:.2f}",
        f"{s['skewness']:.4f}", f"{s['range']:.2f}", f"{s['iqr']:.2f}",
    ])
table_pdf = Table(table_data, repeatRows=1)
table_pdf.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#dfe9ec")),
    ("GRID", (0, 0), (-1, -1), 0.5, colors.grey),
    ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
    ("FONTSIZE", (0, 0), (-1, -1), 6.8),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
]))
story.extend([table_pdf, Spacer(1, 0.12 * inch)])

for caption, image_name in (
    ("Fig. 1. Sensor_162 distribution by quality group.", "static_01_sensor162_boxplot.png"),
    ("Fig. 2. Pearson correlation heatmap.", "static_02_correlation_heatmap.png"),
    ("Fig. 3. Sensor_163 distribution by quality group.", "static_03_sensor163_histogram.png"),
):
    story.extend([
        Paragraph(caption, body),
        Image(str(ROOT / "outputs" / "static" / image_name), width=6.8 * inch, height=3.8 * inch),
        Spacer(1, 0.12 * inch),
    ])

story.extend([Paragraph("REFERENCES", heading_style)])
for reference in references:
    story.append(Paragraph(reference, body))

pdf.build(story)
print(pdf_path)
print(docx_path)
