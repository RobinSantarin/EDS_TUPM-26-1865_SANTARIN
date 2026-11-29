from pathlib import Path
import json

from reportlab.lib import colors
from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import inch
from reportlab.pdfbase.pdfmetrics import stringWidth
from reportlab.platypus import (
    BaseDocTemplate,
    Frame,
    Image,
    PageBreak,
    PageTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle,
)


ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "SANTARIN_TUPM-26-1865_IEEE_Paper.pdf"
DATA = json.loads((ROOT / "outputs" / "tables" / "analysis_results.json").read_text(encoding="utf-8"))

s162 = DATA["analysis"]["statistics"]["Sensor_162"]
s163 = DATA["analysis"]["statistics"]["Sensor_163"]
pass162 = DATA["analysis"]["groups"]["Pass"]["Sensor_162"]
fail162 = DATA["analysis"]["groups"]["Fail"]["Sensor_162"]
pass163 = DATA["analysis"]["groups"]["Pass"]["Sensor_163"]
fail163 = DATA["analysis"]["groups"]["Fail"]["Sensor_163"]


class IEEEDocument(BaseDocTemplate):
    pass


styles = getSampleStyleSheet()
body = ParagraphStyle(
    "IEEEBody",
    parent=styles["BodyText"],
    fontName="Times-Roman",
    fontSize=8.8,
    leading=11,
    alignment=0,
    textColor=colors.black,
    spaceAfter=4,
)
abstract_style = ParagraphStyle(
    "Abstract",
    parent=body,
    fontSize=8.2,
    leading=10,
    leftIndent=10,
    rightIndent=10,
)
title_style = ParagraphStyle(
    "IEEETitle",
    parent=styles["Title"],
    fontName="Times-Bold",
    fontSize=18,
    leading=20,
    alignment=1,
    textColor=colors.black,
    spaceAfter=8,
)
author_style = ParagraphStyle(
    "IEEEAuthor",
    parent=body,
    fontName="Times-Roman",
    fontSize=9.3,
    leading=12,
    alignment=1,
)
section_style = ParagraphStyle(
    "IEEESection",
    parent=body,
    fontName="Times-Bold",
    fontSize=10.5,
    leading=12,
    alignment=0,
    spaceBefore=7,
    spaceAfter=4,
)
subsection_style = ParagraphStyle(
    "IEEESubsection",
    parent=body,
    fontName="Times-Italic",
    fontSize=9.2,
    leading=11,
    spaceBefore=5,
    spaceAfter=3,
)
caption_style = ParagraphStyle(
    "Caption",
    parent=body,
    fontName="Times-Roman",
    fontSize=7.7,
    leading=9,
    alignment=0,
    leftIndent=4,
    rightIndent=4,
)
table_style = ParagraphStyle(
    "TableText",
    parent=body,
    fontName="Times-Roman",
    fontSize=6.7,
    leading=7.8,
)
table_header_style = ParagraphStyle(
    "TableHeader",
    parent=table_style,
    fontName="Times-Bold",
    alignment=1,
)


def P(text, style=body):
    return Paragraph(text, style)


def heading(text):
    return P(text.upper(), section_style)


def subsection(text):
    return P(text, subsection_style)


def paper_header_footer(canvas, doc):
    canvas.saveState()
    width, height = letter
    canvas.setFont("Times-Roman", 7)
    canvas.setStrokeColor(colors.HexColor("#777777"))
    canvas.setLineWidth(0.25)
    canvas.line(0.55 * inch, height - 0.38 * inch, width - 0.55 * inch, height - 0.38 * inch)
    canvas.drawString(0.55 * inch, height - 0.31 * inch, "2026 IEEE")
    canvas.drawRightString(width - 0.55 * inch, height - 0.31 * inch, "COMPUTER PROGRAMMING 1 FINAL PROJECT")
    canvas.line(0.55 * inch, 0.38 * inch, width - 0.55 * inch, 0.38 * inch)
    canvas.drawString(0.55 * inch, 0.25 * inch, "Santarin | IND-04")
    canvas.drawRightString(width - 0.55 * inch, 0.25 * inch, str(doc.page))
    canvas.restoreState()


doc = IEEEDocument(
    str(OUT),
    pagesize=letter,
    leftMargin=0.55 * inch,
    rightMargin=0.55 * inch,
    topMargin=0.48 * inch,
    bottomMargin=0.48 * inch,
)

column_gap = 0.24 * inch
left = 0.55 * inch
top = letter[1] - 0.48 * inch
bottom = 0.48 * inch
usable_width = letter[0] - 1.10 * inch
column_width = (usable_width - column_gap) / 2
height = top - bottom

left_frame = Frame(left, bottom, column_width, height, id="left", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
right_frame = Frame(left + column_width + column_gap, bottom, column_width, height, id="right", leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
template = PageTemplate(id="two-column", frames=[left_frame, right_frame], onPage=paper_header_footer)
doc.addPageTemplates([template])

story = []

# Title and abstract occupy the beginning of the first page.
story.append(Spacer(1, 0.08 * inch))
story.append(P(
    "Statistical Outlier Detection and Comparative Analysis of Industrial Semiconductor Process Data Using Python-Based Analytics",
    title_style,
))
story.append(P(
    "<b>Robin B. Santarin</b><br/>"
    "Department of Electronics Engineering, Technological University of the Philippines–Manila<br/>"
    "TUPM-26-1865 | Computer Programming 1 | Academic Year 2026–2027",
    author_style,
))
story.append(Spacer(1, 0.10 * inch))
story.append(P(
    "<b>Abstract—</b> "
    "Industrial process datasets can contain missing values, high variability, and unusual observations that require transparent statistical screening. "
    "This study implemented a reproducible Flask and Python pipeline for 618 semiconductor process records from the UCI SECOM dataset covering "
    "19 July to 31 August 2008. The analysis selected Sensor_162 and Sensor_163, median-imputed two missing values, removed zero duplicate records, "
    "compared source Pass and Fail labels, and calculated sample descriptive statistics, 1.5×IQR outlier flags, and Pearson correlation. "
    f"Sensor_162 had mean {s162['mean']:.2f}, median {s162['median']:.2f}, sample standard deviation {s162['std_sample']:.2f}, "
    f"and {s162['outliers']['flagged_count']} IQR flags ({s162['outliers']['flagged_percentage']:.2f}%). "
    f"Sensor_163 had mean {s163['mean']:.2f}, median {s163['median']:.2f}, sample standard deviation {s163['std_sample']:.2f}, "
    f"and {s163['outliers']['flagged_count']} IQR flags ({s163['outliers']['flagged_percentage']:.2f}%). "
    f"The Pearson coefficient was r = {DATA['analysis']['correlation']:.4f}. "
    "The application provides protected data views, three static graphs, and two controlled Plotly animations. "
    "The findings describe statistical variability and association, not confirmed defects, equipment failures, or causation.",
    abstract_style,
))
story.append(P(
    "<b>Keywords—</b> Flask, IQR outlier detection, NumPy, Pandas, process analytics, SECOM, statistical comparison",
    abstract_style,
))

story.append(PageBreak())

# I. Introduction
story.append(heading("I. Introduction"))
story.append(P(
    "Modern semiconductor manufacturing produces high-volume multivariate sensor measurements. "
    "Automated analysis can help process engineers summarize variability and identify observations that differ materially from the central distribution [1]. "
    "However, a large or extreme measurement is not automatically evidence of a production fault. "
    "The IND-04 task therefore requires reproducible outlier screening, group comparison, and careful separation of statistical evidence from confirmed engineering events."
))
story.append(P(
    "The UCI SECOM dataset contains 1,567 production entities, 590 sensor channels, source-provided pass/fail quality labels, and test timestamps [1]. "
    "This project restricts the review to 19 July through 31 August 2008 and selects Sensor_162 and Sensor_163 because both are available for this period and provide measured numerical variation. "
    "Physical units and sensor definitions are absent from the provided documentation; consequently, the dashboard and paper consistently label values as reported sensor values and avoid invented units."
))
story.append(subsection("A. Research Problem and Objectives"))
story.append(P(
    "The research question is: how do descriptive distributions and 1.5×IQR outlier flags for two SECOM process sensors differ across source-labeled Pass and Fail observations within the approved period?"
))
story.append(P(
    "The objectives are to (i) preserve source provenance and traceable row counts, (ii) apply a justified cleaning rule, "
    "(iii) calculate sample statistics and IQR flags, (iv) compare groups supported by real labels, "
    "(v) assess the selected-variable association, (vi) export verified figures and animations, and "
    "(vii) present all results through authenticated Flask views."
))
story.append(P(
    "This study does not train a fault model and does not claim that Pass/Fail labels establish causation. "
    "No conclusion is inferred beyond the 618-record observed subset."
))

# II. Literature review
story.append(heading("II. Literature Review"))
story.append(P(
    "The SECOM repository describes sensor-based semiconductor process surveillance, missing values, pass/fail yield labels, and high-dimensional process variables [1]. "
    "These characteristics make preprocessing and transparent screening essential before any fault interpretation."
))
story.append(P(
    "Statistical process control traditionally uses numerical summaries and control limits to identify unusual observations [2]. "
    "Tukey’s IQR rule offers a non-model-based method that does not require normally distributed data [3]. "
    "The rule remains a screening convention rather than a physical defect test."
))
story.append(P(
    "Pandas provides labeled data operations and missing-value handling, while NumPy provides vectorized sample variance and standard-deviation calculations [4], [5]. "
    "Matplotlib and Plotly support exportable static and animated engineering visualizations [6], [7]. "
    "Flask, Flask-WTF, Flask-SQLAlchemy, and Flask-Login provide a maintainable route, form, database, and session architecture for the application [8]–[11]."
))
story.append(P(
    "The literature therefore supports a simple reproducible pipeline: standardized numerical fields, documented missing-value treatment, IQR screening, and labeled visual interpretation "
    "rather than unsupported causal or predictive conclusions."
))

# III. System architecture
story.append(PageBreak())
story.append(heading("III. System Architecture"))
story.append(subsection("A. Flask and Authentication Architecture"))
story.append(P(
    "The application retains the Activity 10 foundation and uses a shared Jinja2 layout, SQLite account storage, Werkzeug password hashing, Flask-WTF CSRF protection, "
    "and Flask-Login route protection. Public routes provide home, registration, login, and sign-out confirmation. "
    "The dashboard, analysis, methodology, output downloads, static graphs, and animation files require authentication."
))
story.append(P(
    "Registration validates email format and password confirmation and rejects duplicate accounts. "
    "Login verifies the stored hash and redirects to the protected dashboard. "
    "Logout is implemented by POST, ends the session, and displays an animated confirmation page."
))
story.append(subsection("B. Processing Architecture"))
story.append(P(
    "The pipeline is modular rather than embedded in route handlers. "
    "It implements loading, numerical and timestamp standardization, period filtering, duplicate and missing-value cleaning, descriptive analysis, IQR assessment, "
    "correlation, group comparison, visualization, presentation, and export stages."
))
story.append(P(
    "Run Analysis invokes the real pipeline and regenerates the cleaned CSV, JSON summaries, three PNG graphs, and two HTML Plotly animations. "
    "The same output files are presented through protected Flask routes."
))

story.append(subsection("C. Mathematical Framework"))
story.append(P(
    "For a selected variable x containing n observations, the sample mean is <i>μ̂ = Σxᵢ/n</i>, "
    "sample variance is <i>s² = Σ(xᵢ−x̄)²/(n−1)</i>, and sample standard deviation is <i>s = √s²</i>. "
    "The NumPy <i>ddof=1</i> convention is used consistently."
))
story.append(P(
    "The distribution description uses median, skewness, range, and interquartile range. "
    "Pandas’ skewness calculation is used for reported skewness. "
    "IQR bounds are Q1 − 1.5×IQR and Q3 + 1.5×IQR. "
    "Pearson correlation is selected to measure linear association between the two numeric variables."
))

# IV. Pipeline
story.append(PageBreak())
story.append(heading("IV. Data Processing Pipeline"))
story.append(subsection("A. Dataset Provenance"))
story.append(P(
    "Table I summarizes the source and its processed subset. "
    "SECOM is released under Creative Commons Attribution 4.0 [1]. "
    "The local raw files are secom.data, secom_labels.data, and secom.names."
))

pipeline_table = [
    [P("Item", table_header_style), P("Value", table_header_style)],
    [P("Provider", table_style), P("UCI Machine Learning Repository", table_style)],
    [P("Dataset", table_style), P("SECOM; DOI 10.24432/C54305", table_style)],
    [P("License", table_style), P("CC BY 4.0", table_style)],
    [P("Original observations", table_style), P(str(DATA["original_rows"]), table_style)],
    [P("Filter", table_style), P("Timestamp 2008-07-19 to 2008-08-31", table_style)],
    [P("Retained/cleaned", table_style), P(f"{DATA['retained_before_cleaning']} / {DATA['cleaning']['final_rows']}", table_style)],
    [P("Quality groups", table_style), P("553 Pass; 65 Fail", table_style)],
]
pt = Table(pipeline_table, colWidths=[1.05 * inch, 2.12 * inch], repeatRows=1)
pt.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE7EC")),
    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#7B8794")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 3),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 3),
]))
story.append(P("TABLE I. Dataset provenance and period filter.", caption_style))
story.append(pt)

story.append(subsection("B. Standardization and Filter"))
story.append(P(
    f"The filter retained {DATA['retained_before_cleaning']} records before cleaning. "
    "It is an exact timestamp interval, not a row rename or reorder. "
    "Sensor_162, Sensor_163, and the quality label were converted to numeric fields with conversion-failure counts recorded."
))
story.append(subsection("C. Cleaning Decisions"))
story.append(P(
    f"No genuine duplicate records were found in the period. "
    f"Sensor_162 and Sensor_163 each contained one missing value. "
    "Missing values were replaced with the corresponding column median; no infinite values or numeric conversion failures were found."
))
story.append(P(
    "Median imputation preserves row count and is explicit, but it is not an engineering substitution for a confirmed missing sensor measurement. "
    "The original raw data remains in data/raw, and the cleaned subset is exported as secom_filtered_cleaned.csv."
))
story.append(subsection("D. Reproducibility"))
story.append(P(
    f"The pipeline’s measured local elapsed time was {DATA['elapsed_seconds']:.3f} seconds on the test environment. "
    "This value describes only the measured execution scope and is not a general scalability benchmark."
))

# V. Results
story.append(PageBreak())
story.append(heading("V. Results"))
story.append(subsection("A. Descriptive and Distribution Statistics"))

descriptive = [
    [P("Variable", table_header_style), P("N", table_header_style), P("Mean", table_header_style), P("Median", table_header_style),
     P("Std.", table_header_style), P("Variance", table_header_style), P("Skew", table_header_style), P("IQR", table_header_style)],
    [P("Sensor_162", table_style), P(str(s162["count"]), table_style), P(f"{s162['mean']:.2f}", table_style),
     P(f"{s162['median']:.2f}", table_style), P(f"{s162['std_sample']:.2f}", table_style),
     P(f"{s162['variance_sample']:.2f}", table_style), P(f"{s162['skewness']:.3f}", table_style), P(f"{s162['iqr']:.2f}", table_style)],
    [P("Sensor_163", table_style), P(str(s163["count"]), table_style), P(f"{s163['mean']:.2f}", table_style),
     P(f"{s163['median']:.2f}", table_style), P(f"{s163['std_sample']:.2f}", table_style),
     P(f"{s163['variance_sample']:.2f}", table_style), P(f"{s163['skewness']:.3f}", table_style), P(f"{s163['iqr']:.2f}", table_style)],
]
dt = Table(descriptive, colWidths=[0.68 * inch, 0.30 * inch, 0.43 * inch, 0.43 * inch, 0.43 * inch, 0.60 * inch, 0.38 * inch, 0.43 * inch])
dt.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE7EC")),
    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#7B8794")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 2),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
]))
story.append(P("TABLE II. Descriptive statistics using sample ddof=1.", caption_style))
story.append(dt)

story.append(P(
    f"Sensor_162 is strongly right-skewed, with skewness {s162['skewness']:.3f}. "
    f"Its mean {s162['mean']:.2f} is above its median {s162['median']:.2f}, indicating that high-valued observations raise the mean. "
    f"Sensor_163 is also right-skewed (skewness {s163['skewness']:.3f}); its mean {s163['mean']:.2f} exceeds its median {s163['median']:.2f}. "
    "Both patterns indicate concentration around lower values and a tail of larger observations."
))

story.append(subsection("B. IQR Outlier Assessment"))
story.append(P(
    f"Sensor_162 has Q1 = {s162['outliers']['q1']:.2f}, Q3 = {s162['outliers']['q3']:.2f}, "
    f"bounds [{s162['outliers']['lower']:.2f}, {s162['outliers']['upper']:.2f}], and "
    f"{s162['outliers']['flagged_count']} flags ({s162['outliers']['flagged_percentage']:.2f}%). "
    f"Sensor_163 has Q1 = {s163['outliers']['q1']:.2f}, Q3 = {s163['outliers']['q3']:.2f}, "
    f"bounds [{s163['outliers']['lower']:.2f}, {s163['outliers']['upper']:.2f}], and "
    f"{s163['outliers']['flagged_count']} flags ({s163['outliers']['flagged_percentage']:.2f}%). "
    "These observations are unusual relative to the computed central spread; they are not confirmed process faults."
))

story.append(subsection("C. Group Comparison"))
group_table = [
    [P("Group", table_header_style), P("Variable", table_header_style), P("N", table_header_style), P("Mean", table_header_style),
     P("Median", table_header_style), P("Std.", table_header_style), P("Flags", table_header_style)],
]
for group_name, g162, g163 in (
    ("Pass", pass162, pass163),
    ("Fail", fail162, fail163),
):
    for var_name, g in (("Sensor_162", g162), ("Sensor_163", g163)):
        group_table.append([
            P(group_name, table_style), P(var_name, table_style), P(str(g["count"]), table_style),
            P(f"{g['mean']:.2f}", table_style), P(f"{g['median']:.2f}", table_style),
            P(f"{g['std_sample']:.2f}", table_style), P(str(g["outlier_count"]), table_style),
        ])
gt = Table(group_table, colWidths=[0.55 * inch, 0.80 * inch, 0.30 * inch, 0.50 * inch, 0.50 * inch, 0.50 * inch, 0.42 * inch])
gt.setStyle(TableStyle([
    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#DCE7EC")),
    ("GRID", (0, 0), (-1, -1), 0.35, colors.HexColor("#7B8794")),
    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
    ("TOPPADDING", (0, 0), (-1, -1), 2),
    ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
]))
story.append(P("TABLE III. Pass/Fail group comparison.", caption_style))
story.append(gt)

story.append(P(
    "The Pass group contains 553 observations and the Fail group contains 65. "
    "Sensor_162 mean values are 4253.40 for Pass and 3456.86 for Fail. "
    "Sensor_163 mean values are 3274.01 for Pass and 3162.35 for Fail. "
    "The unequal denominators and observed sample limits prevent broad process-fault conclusions."
))

# Continue VI on next page
story.append(PageBreak())
story.append(heading("VI. Visualizations and Engineering Discussion"))

story.append(subsection("A. Static Graphs"))
story.append(P(
    "Fig. 1 uses boxplots to compare Sensor_162 central tendency and spread across Pass and Fail labels. "
    "Fig. 2 presents a correlation matrix for the two selected numerical sensors. "
    "Fig. 3 compares grouped histograms for Sensor_163."
))
story.append(Image(str(ROOT / "outputs" / "static" / "static_01_sensor162_boxplot.png"), width=3.35 * inch, height=1.95 * inch))
story.append(P("Fig. 1. Sensor_162 distribution by source quality label.", caption_style))
story.append(Spacer(1, 0.06 * inch))

story.append(subsection("B. Correlation"))
story.append(P(
    f"The Pearson coefficient is r = {DATA['analysis']['correlation']:.4f}. "
    "This is effectively no linear association within the selected subset. "
    "Pearson correlation describes association only and may be sensitive to extremes."
))
story.append(Image(str(ROOT / "outputs" / "static" / "static_02_correlation_heatmap.png"), width=3.35 * inch, height=3.05 * inch))
story.append(P("Fig. 2. Pearson correlation heatmap for the selected sensors.", caption_style))

story.append(PageBreak())
story.append(heading("VI. Visualizations and Engineering Discussion (Continued)"))
story.append(Image(str(ROOT / "outputs" / "static" / "static_03_sensor163_histogram.png"), width=3.35 * inch, height=1.95 * inch))
story.append(P("Fig. 3. Sensor_163 distribution by source quality label.", caption_style))

story.append(subsection("C. Animated Results"))
story.append(P(
    "Animation 1 reveals chronological Sensor_163 observations in sequence. "
    "The timestamp is the frame variable, and the y-axis remains fixed. "
    "Green and red markers denote Pass and Fail source labels."
))
story.append(P(
    "Animation 2 progresses through the Pass and Fail group representations. "
    "It uses quality group, not elapsed time, as the frame label. "
    "Both HTML exports include Play/Pause controls and are protected when served inside the Flask application."
))
story.append(subsection("D. Technical Discussion"))
story.append(P(
    "The high variability and right-skewed distributions should be interpreted as properties of the observed SECOM subset. "
    "A flagged value may reflect legitimate variation, a missing-data artifact, or an event outside the available documentation. "
    "The source-provided Pass/Fail label is not independent verification of a physical defect."
))
story.append(P(
    "The application allows account creation, sign-in, protected route access, output refresh, static graph viewing, and animation playback. "
    "Authentication tests, pipeline tests, and HTTP route checks provide implementation verification. "
    "Scalability was not benchmarked beyond the reported 618-record local run."
))
story.append(subsection("E. Limitations"))
story.append(P(
    "Limitations include unavailable sensor units and equipment names, median imputation, an undocumented process context, a one-sided period filter, "
    "unequal group sizes, and no independent validation of quality labels. "
    "The analysis should not be used to infer fault diagnosis or manufacturing optimization."
))

# VII. Conclusion
story.append(PageBreak())
story.append(heading("VII. Conclusion"))
story.append(P(
    "This project implemented a traceable SECOM process-analytics application satisfying the IND-04 scope. "
    "The pipeline loaded 1,567 raw records, retained 618 records for the documented period, median-imputed two missing sensor values, "
    "and removed zero duplicate observations."
))
story.append(P(
    f"Within the final subset, Sensor_162 had mean {s162['mean']:.2f}, median {s162['median']:.2f}, sample standard deviation {s162['std_sample']:.2f}, "
    f"and {s162['outliers']['flagged_count']} IQR flags. "
    f"Sensor_163 had mean {s163['mean']:.2f}, median {s163['median']:.2f}, sample standard deviation {s163['std_sample']:.2f}, "
    f"and {s163['outliers']['flagged_count']} IQR flags."
))
story.append(P(
    f"The Pass and Fail groups contained 553 and 65 observations, respectively. "
    f"The Pearson correlation was r = {DATA['analysis']['correlation']:.4f}, indicating negligible linear association. "
    "The application enables transparent regeneration and protected presentation of cleaned data and visual outputs."
))
story.append(P(
    "Future work should obtain sensor descriptions and units, verify equipment or batch identifiers, compare longer periods with suitable denominators, "
    "and independently evaluate any fault or anomaly claims. "
    "Statistical IQR flags should remain labeled as unusual observations until supported by process-ground-truth evidence."
))

story.append(heading("References"))
references = [
    "[1] M. McCann and A. Johnston, “SECOM,” UCI Machine Learning Repository, 2008. doi:10.24432/C54305.",
    "[2] D. C. Montgomery, Introduction to Statistical Quality Control, 8th ed. Hoboken, NJ: Wiley, 2019.",
    "[3] J. W. Tukey, Exploratory Data Analysis. Reading, MA: Addison-Wesley, 1977.",
    "[4] W. McKinney, “Data Structures for Statistical Computing in Python,” Proc. 9th Python in Science Conf., pp. 51–56, 2010.",
    "[5] C. R. Harris et al., “Array programming with NumPy,” Nature, vol. 585, pp. 357–362, 2020.",
    "[6] J. D. Hunter, “Matplotlib: A 2D graphics environment,” Comput. Sci. Eng., vol. 9, no. 3, pp. 90–95, 2007.",
    "[7] Plotly Technologies Inc., “Plotly Python Open Source Graphing Library,” 2026.",
    "[8] Pallets Projects, “Flask Documentation,” 2026.",
    "[9] Pallets Projects, “Flask-WTF Documentation,” 2026.",
    "[10] Pallets Projects, “Flask-SQLAlchemy Documentation,” 2026.",
    "[11] Flask-Login contributors, “Flask-Login Documentation,” 2026.",
]
for reference in references:
    story.append(P(reference, ParagraphStyle(
        "reference",
        parent=body,
        fontSize=7.6,
        leading=9,
        firstLineIndent=-12,
        leftIndent=12,
        spaceAfter=2,
    )))

doc.build(story)
print(OUT)
