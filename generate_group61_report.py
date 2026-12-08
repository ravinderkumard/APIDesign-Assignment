from pathlib import Path
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn

ROOT = Path(r"C:\Users\iamva\OneDrive\Documents\projects\api design assignment 1\APIDesign-Assignment")
OUT = ROOT / "Group61.docx"

doc = Document()

# Page setup
for section in doc.sections:
    section.top_margin = Inches(0.65)
    section.bottom_margin = Inches(0.65)
    section.left_margin = Inches(0.75)
    section.right_margin = Inches(0.75)

styles = doc.styles
styles["Normal"].font.name = "Aptos"
styles["Normal"].font.size = Pt(10)
styles["Title"].font.name = "Aptos Display"
styles["Heading 1"].font.name = "Aptos Display"
styles["Heading 1"].font.size = Pt(18)
styles["Heading 1"].font.color.rgb = RGBColor(31, 78, 121)
styles["Heading 2"].font.name = "Aptos Display"
styles["Heading 2"].font.size = Pt(14)
styles["Heading 2"].font.color.rgb = RGBColor(46, 117, 182)


def set_cell_shading(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    shd = OxmlElement("w:shd")
    shd.set(qn("w:fill"), fill)
    tcPr.append(shd)


def set_repeat_table_header(row):
    trPr = row._tr.get_or_add_trPr()
    tblHeader = OxmlElement("w:tblHeader")
    tblHeader.set(qn("w:val"), "true")
    trPr.append(tblHeader)


def add_table(headers, rows, widths=None):
    table = doc.add_table(rows=1, cols=len(headers))
    table.alignment = WD_TABLE_ALIGNMENT.CENTER
    table.style = "Table Grid"
    for i, header in enumerate(headers):
        cell = table.rows[0].cells[i]
        cell.text = str(header)
        set_cell_shading(cell, "1F4E79")
        for run in cell.paragraphs[0].runs:
            run.font.bold = True
            run.font.color.rgb = RGBColor(255, 255, 255)
        cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
    set_repeat_table_header(table.rows[0])
    for row_data in rows:
        row = table.add_row()
        for i, value in enumerate(row_data):
            cell = row.cells[i]
            cell.text = str(value)
            cell.vertical_alignment = WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for p in cell.paragraphs:
                p.paragraph_format.space_after = Pt(1)
    if widths:
        for row in table.rows:
            for i, width in enumerate(widths):
                row.cells[i].width = Inches(width)
    doc.add_paragraph()
    return table


def add_heading(text, level=1):
    return doc.add_heading(text, level=level)


def add_bullet(text, level=0):
    p = doc.add_paragraph(style="List Bullet" if level == 0 else "List Bullet 2")
    p.add_run(text)
    return p


def add_number(text):
    p = doc.add_paragraph(style="List Number")
    p.add_run(text)
    return p


def add_picture(path, caption=None, width=6.2):
    p = doc.add_paragraph()
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    run.add_picture(str(path), width=Inches(width))
    if caption:
        cp = doc.add_paragraph()
        cp.alignment = WD_ALIGN_PARAGRAPH.CENTER
        rr = cp.add_run(caption)
        rr.bold = True
        rr.font.size = Pt(9)
        rr.font.color.rgb = RGBColor(89, 89, 89)


def add_page_break():
    doc.add_page_break()


def add_toc():
    p = doc.add_paragraph()
    run = p.add_run()
    fldChar = OxmlElement("w:fldChar")
    fldChar.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "TOC \\o \"1-3\" \\h \\z \\u"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "separate")
    fldChar3 = OxmlElement("w:fldChar")
    fldChar3.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar)
    run._r.append(instrText)
    run._r.append(fldChar2)
    run._r.append(fldChar3)


# Cover page
p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("BIRLA INSTITUTE OF TECHNOLOGY & SCIENCE, PILANI")
r.bold = True
r.font.size = Pt(15)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("WORK INTEGRATED LEARNING PROGRAMMES")
r.font.size = Pt(12)

for _ in range(3):
    doc.add_paragraph()

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("ASSIGNMENT I")
r.bold = True
r.font.size = Pt(26)
r.font.color.rgb = RGBColor(31, 78, 121)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("API-driven Cloud Native Solutions")
r.bold = True
r.font.size = Pt(18)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Course Code: AIMLCZG549")
r.font.size = Pt(13)

p = doc.add_paragraph()
p.alignment = WD_ALIGN_PARAGRAPH.CENTER
r = p.add_run("Cloud-based Telco Customer Churn Data Pipeline and Prefect API Access")
r.italic = True
r.font.size = Pt(14)

for _ in range(3):
    doc.add_paragraph()

add_table(
    ["Submission Detail", "Value"],
    [
        ["Group ID", "61"],
        ["Assignment", "Assignment I"],
        ["Academic Programme", "M.Tech / AIML — WILP"],
        ["Submission Date", "9 December 2026"],
        ["Submission Format", "Group submission — one document per group"],
    ],
    widths=[2.0, 4.2],
)

add_page_break()

# Declaration
add_heading("Document Status and Submission Preparation", 1)
doc.add_paragraph(
    "This report documents the implemented technical solution for Group 61. It includes the business problem, "
    "dataset, preprocessing, exploratory data analysis, Prefect workflow, cloud deployment, API access, Postman "
    "testing, application details, screenshots and contribution structure."
)
doc.add_paragraph(
    "Before final portal upload, replace the member placeholders with actual names and student IDs, insert the "
    "Google Drive demo-video link, confirm the screenshots, and export a PDF copy if the portal requires it."
)

add_heading("Team Member and Contribution Details", 2)
add_table(
    ["Member", "Name", "Student ID", "Primary Contribution"],
    [
        ["1", "[Name to be filled]", "[Student ID]", "Business understanding, dataset selection, ingestion, and report planning"],
        ["2", "[Name to be filled]", "[Student ID]", "Preprocessing, missing-value handling, normalization, and EDA implementation"],
        ["3", "[Name to be filled]", "[Student ID]", "Prefect flow, deployment, scheduling, cloud dashboard, and pipeline validation"],
        ["4", "[Name to be filled]", "[Student ID]", "Prefect API access, Postman testing, screenshots, report, and demo video"],
    ],
    widths=[0.7, 1.8, 1.3, 3.1],
)

add_heading("Contents", 1)
add_toc()
doc.add_paragraph("Right-click this table and choose ‘Update Field’ in Microsoft Word if page numbers do not appear.")

add_page_break()

# 1 Executive Summary
add_heading("1. Executive Summary", 1)
doc.add_paragraph(
    "Group 61 implemented a cloud-based data science solution for customer churn in a telecommunications company. "
    "The solution uses the Telco Customer Churn dataset containing 7,043 customers and 21 attributes. The project "
    "loads and cleans the data, performs numerical and categorical association analysis, creates bins and encodings, "
    "measures feature importance and produces univariate and bivariate charts."
)
doc.add_paragraph(
    "The entire analysis was automated using a Prefect flow named churn-data-pipeline. It was deployed to run every "
    "two minutes on Prefect Cloud. The project also used the Prefect REST API to retrieve flow, deployment, run, task "
    "run and log information, and tested success and error cases in Python and Postman."
)
add_heading("1.1 Main Results", 2)
add_table(
    ["Measure", "Result"],
    [
        ["Dataset size", "7,043 rows and 21 columns"],
        ["Overall churn rate", "26.54%: 1,869 Yes; 5,174 No"],
        ["Missing values", "11 blank TotalCharges values, all for tenure = 0"],
        ["Imputation", "All 11 blank TotalCharges values filled with 0"],
        ["Model", "Random forest with permutation feature importance"],
        ["Test ROC AUC", "0.844"],
        ["Pipeline deployment", "churn-pipeline-every-2-min"],
        ["Schedule", "Every 2 minutes"],
        ["Observed pipeline runs", "270 completed API count; 0 failed; 0 crashed"],
        ["API tests", "13 of 13 passed"],
    ],
    widths=[2.3, 4.6],
)

# 2 Assignment mapping
add_heading("2. Assignment Requirement Mapping", 1)
add_table(
    ["Assignment requirement", "Project implementation", "Evidence"],
    [
        ["1.1 Business understanding", "A churn prediction and customer-retention problem was defined.", "Sections 3 and 13"],
        ["1.2 Dataset ingestion", "The public Telco Customer Churn CSV was loaded and validated.", "src/ingest.py"],
        ["1.3 Preprocessing", "Types, summary statistics, missing values, imputation and normalization were implemented.", "src/preprocess.py"],
        ["1.4 EDA", "Correlation, binning, encoding, feature importance and charts were implemented.", "src/correlation.py, src/features.py, src/visualize.py"],
        ["1.5 DataOps", "Five Prefect tasks were automated and deployed every two minutes.", "flow.py, deploy.py"],
        ["3.1 API access", "Prefect APIs were used with bearer-token authentication.", "api_client.py"],
        ["3.2 Display application details", "Five application detail groups were retrieved and displayed.", "api_details.py"],
        ["3.3 API testing and documentation", "Nine success and four error tests were created and documented.", "api_test_cases.py, run_api_tests.py, Postman files"],
        ["Submission document", "This Word report contains the project explanation and screenshots.", "Group61.docx"],
        ["Demo video", "A Google Drive link must be inserted after the demo is uploaded.", "See Section 12"],
    ],
    widths=[2.0, 3.0, 2.2],
)

# 3 Business understanding
add_heading("3. Business Understanding", 1)
add_heading("3.1 Business Problem", 2)
doc.add_paragraph(
    "Telecommunications customers may leave for many reasons, including monthly cost, contract conditions, tenure, "
    "internet service, support packages and payment method. Customer churn lowers recurring revenue and may cost more "
    "than retention because acquiring a replacement customer usually requires additional marketing and sales expense."
)
add_heading("3.2 Objective", 2)
doc.add_paragraph(
    "The objective was to convert the raw Telco Customer Churn dataset into a reliable, repeatable and cloud-monitored "
    "analysis pipeline that identifies customer groups with higher churn risk and exposes the important variables."
)
add_heading("3.3 Success Measures", 2)
for text in [
    "The complete dataset should be loaded and quality checked.",
    "Missing values should be explicitly identified and safely imputed.",
    "Numeric and categorical relationships should be quantified.",
    "The data should be binned, encoded and ranked for importance.",
    "Univariate and bivariate charts should be generated.",
    "Prefect should execute and log all pipeline stages.",
    "Prefect should run the pipeline every two minutes.",
    "The Prefect REST API should return application details and pass success/error tests.",
]:
    add_bullet(text)

# 4 Dataset
add_heading("4. Dataset and Data Ingestion", 1)
doc.add_paragraph(
    "The project uses the Telco Customer Churn dataset, sourced from Kaggle. It contains one row per customer, with "
    "7,043 rows and 21 columns. The target variable is Churn, with Yes or No values."
)
add_heading("4.1 Dataset Storage", 2)
doc.add_paragraph("Raw dataset:")
add_bullet("data/WA_Fn-UseC_-Telco-Customer-Churn.csv")
add_heading("4.2 Ingestion Implementation", 2)
doc.add_paragraph(
    "src/ingest.py contains load_data() and report(). load_data() verifies that the file exists and is not empty. "
    "The report output shows the shape, data types, first records, duplicate counts, null count, churn distribution "
    "and blank TotalCharges values."
)
add_heading("4.3 Key Dataset Checks", 2)
add_table(
    ["Check", "Observed Result"],
    [
        ["Shape", "7,043 rows × 21 columns"],
        ["Churned customers", "1,869 / 7,043 = 26.54%"],
        ["Customers retained", "5,174 / 7,043 = 73.46%"],
        ["Blank TotalCharges strings", "11"],
        ["Duplicate rows", "0"],
        ["Duplicate customer IDs", "0"],
    ],
    widths=[3.0, 3.8],
)

# 5 preprocessing
add_heading("5. Data Preprocessing", 1)
add_heading("5.1 Data-type Conversion", 2)
doc.add_paragraph(
    "The TotalCharges column was converted from text to a numeric pandas data type using coercion. Any invalid "
    "nonblank value would be reported and converted to a missing value. SeniorCitizen was mapped from 0/1 to No/Yes "
    "because it is a demographic category rather than a continuous variable."
)
add_heading("5.2 Missing-value Analysis", 2)
doc.add_paragraph(
    "The original CSV contains 11 blank TotalCharges strings. They are not represented as ordinary NaN values until "
    "numeric conversion is performed. Every blank record has tenure = 0. This means that a new customer has not yet "
    "accumulated a bill; assigning 0 is more appropriate than using an average charge."
)
add_heading("5.3 Imputation Logic", 2)
add_number("Convert TotalCharges to numeric with errors coerced to missing.")
add_number("Identify blank records where TotalCharges is missing and tenure is 0.")
add_number("Set TotalCharges to 0 for those 11 records.")
add_number("For any remaining numeric missing value, use the column median.")
add_number("Stop with an explicit error if an unexpected categorical missing value remains.")
add_heading("5.4 Summary Statistics", 2)
doc.add_paragraph(
    "Summary statistics were generated for tenure, MonthlyCharges and TotalCharges. These include count, mean, standard "
    "deviation, minimum, quartiles, maximum, median and skewness. Categorical summaries report the category counts "
    "and frequency levels."
)
add_heading("5.5 Normalization", 2)
doc.add_paragraph(
    "The numeric columns were scaled using min-max normalization to the interval [0,1]. "
    "The cleaned file retained original units and was used for EDA. The normalized file is stored at "
    "data/processed/churn_normalized.csv and can be used in distance-based or gradient-based models."
)
add_heading("5.6 Processed Outputs", 2)
add_table(
    ["Output", "Purpose"],
    [
        ["data/processed/churn_cleaned.csv", "Imputed data with original numeric units"],
        ["data/processed/churn_normalized.csv", "Numeric columns normalized to 0–1"],
        ["data/processed/churn_encoded.csv", "Binned and encoded data for modelling"],
    ],
    widths=[3.1, 3.7],
)

# 6 EDA correlation
add_heading("6. Exploratory Data Analysis — Correlation and Association", 1)
add_heading("6.1 Numeric–Numeric Correlation", 2)
doc.add_paragraph(
    "Pearson correlation measures linear association. Spearman correlation measures monotonic rank association. "
    "The following files and charts were produced:"
)
for text in [
    "outputs/correlation/pearson.csv and pearson_heatmap.png",
    "outputs/correlation/spearman.csv and spearman_heatmap.png",
]:
    add_bullet(text)
add_picture(ROOT / "outputs/correlation/pearson_heatmap.png", "Figure 1 — Pearson correlation heatmap")
add_picture(ROOT / "outputs/correlation/correlation_ratio_heatmap.png", "Figure 2 — Numeric and categorical correlation-ratio heatmap")

add_heading("6.2 Categorical–Categorical Association", 2)
doc.add_paragraph(
    "Cramér’s V was used for pairs of categorical columns. The result is between 0 and 1, where values closer to 1 "
    "indicate a stronger association. A Cramér’s V matrix was saved and visualized as a heatmap."
)
for text in [
    "outputs/correlation/cramers_v.csv",
    "outputs/correlation/cramers_v_heatmap.png",
]:
    add_bullet(text)

add_heading("6.3 Numeric–Categorical Association", 2)
doc.add_paragraph(
    "The correlation ratio, eta, was used to measure whether a numeric feature differs across categories. The mixed "
    "correlation ratio table was saved to outputs/correlation/correlation_ratio.csv and plotted as a heatmap."
)

add_heading("6.4 Relationship with Churn", 2)
add_table(
    ["Measurement", "Purpose", "Output"],
    [
        ["Numeric vs churn", "Point-biserial correlation after coding churn as 0/1", "churn_numeric.csv"],
        ["Categorical vs churn", "Cramér’s V association for every categorical column", "churn_categorical.csv"],
    ],
    widths=[2.0, 3.2, 1.8],
)

# 7 binning encoding
add_heading("7. Binning, Encoding and Feature Importance", 1)
add_heading("7.1 Binning", 2)
doc.add_paragraph(
    "Tenure was divided into fixed periods: 0–12, 13–24, 25–48 and 49+ months. MonthlyCharges and TotalCharges were "
    "divided into quartile levels: Low, Medium, High and Very high."
)
add_table(
    ["Binned Column", "Created Categories", "Output"],
    [
        ["tenure_group", "0-12 months, 13-24 months, 25-48 months, 49+ months", "bin_tenure_group.csv"],
        ["MonthlyCharges_level", "Low, Medium, High, Very high", "bin_MonthlyCharges_level.csv"],
        ["TotalCharges_level", "Low, Medium, High, Very high", "bin_TotalCharges_level.csv"],
    ],
    widths=[2.0, 3.5, 1.5],
)
add_picture(ROOT / "outputs/features/churn_rate_by_bin.png", "Figure 3 — Churn rate by binned feature")

add_heading("7.2 Encoding", 2)
doc.add_paragraph(
    "The ordered bin columns were ordinal encoded. Binary columns were converted to 0/1. Multi-category columns were "
    "one-hot encoded. customerID was removed because it is an identifier rather than a predictive feature."
)
doc.add_paragraph(
    "The complete encoded dataset was saved to data/processed/churn_encoded.csv. The pipeline log records that 21 "
    "original encoded features expanded to the required model-ready representation."
)

add_heading("7.3 Feature Importance Model", 2)
doc.add_paragraph(
    "A random forest classifier was trained with 300 trees, stratified 80/20 train-test splitting, and random_state = 42. "
    "Categorical variables were one-hot encoded inside a scikit-learn pipeline. Model performance was measured using ROC AUC."
)
add_table(
    ["Model Detail", "Value"],
    [
        ["Algorithm", "RandomForestClassifier"],
        ["Number of trees", "300"],
        ["Minimum leaf size", "10"],
        ["Train/test split", "80% / 20%, stratified"],
        ["Random seed", "42"],
        ["Test ROC AUC", "0.844"],
        ["Importance method", "Permutation importance on held-out test data"],
    ],
    widths=[2.5, 4.2],
)
add_picture(ROOT / "outputs/features/feature_importance.png", "Figure 4 — Permutation feature importance")
doc.add_paragraph(
    "The top features reported by permutation importance were Contract, tenure, TotalCharges, InternetService and "
    "OnlineSecurity. Contract had the largest mean decrease in test ROC AUC."
)

# 8 Visualization
add_heading("8. Univariate and Bivariate Visualizations", 1)
add_heading("8.1 Univariate Analysis", 2)
doc.add_paragraph(
    "Univariate charts analyze one variable at a time. The project generated numeric histograms and box plots, the "
    "overall churn distribution and categorical count grids."
)
add_picture(ROOT / "outputs/eda/univariate_numeric.png", "Figure 5 — Numeric univariate distributions")
add_picture(ROOT / "outputs/eda/univariate_categorical.png", "Figure 6 — Categorical univariate distributions")

add_heading("8.2 Bivariate Analysis", 2)
doc.add_paragraph(
    "Bivariate charts examine churn against another variable. These include numeric distribution and box plots by churn, "
    "categorical churn rates, and numeric scatter plots."
)
add_picture(ROOT / "outputs/eda/bivariate_numeric_churn.png", "Figure 7 — Numeric distributions by churn")
add_picture(ROOT / "outputs/eda/bivariate_categorical_churn.png", "Figure 8 — Churn rate by categorical feature")

add_heading("8.3 Key Bivariate Findings", 2)
for text in [
    "The month-to-month contract category has 42.7% churn, much higher than one-year and two-year contracts.",
    "Senior citizens have 41.7% churn compared with 23.5% for non-senior citizens.",
    "Customers without partners have 33.0% churn compared with 19.7% for customers with partners.",
    "Customers without dependents have 31.3% churn compared with 15.4% for customers with dependents.",
    "Customers using fiber optic internet have 41.9% churn, compared with 19.0% for DSL.",
    "Customers without OnlineSecurity have 41.8% churn, compared with 14.6% for customers who have it.",
    "Electronic-check customers have 45.3% churn, the highest payment-method category.",
]:
    add_bullet(text)

# 9 Prefect DataOps
add_heading("9. Prefect DataOps Workflow", 1)
add_heading("9.1 Flow Definition", 2)
doc.add_paragraph(
    "The flow is implemented in flow.py and named churn-data-pipeline. It contains the following five Prefect tasks:"
)
add_table(
    ["Task", "Operation", "Output"],
    [
        ["ingest-data", "Load the raw CSV and report quality", "pandas DataFrame"],
        ["preprocess-data", "Convert types, impute, normalize and save", "Cleaned DataFrame"],
        ["eda-correlation", "Calculate all correlation and association measures", "Correlation tables and heatmaps"],
        ["eda-features", "Bin, encode and calculate feature importance", "Feature and binning outputs"],
        ["eda-charts", "Generate univariate and bivariate charts", "EDA chart files"],
    ],
    widths=[1.5, 3.0, 2.4],
)

add_heading("9.2 Execution Order", 2)
doc.add_paragraph("ingest-data → preprocess-data → eda-correlation → eda-features → eda-charts")
doc.add_paragraph(
    "The correlation, feature and chart tasks run sequentially because the plot operations use matplotlib and seaborn "
    "and should not overlap while writing into shared output directories."
)

add_heading("9.3 Logging and Failure Handling", 2)
doc.add_paragraph(
    "The scripts use named loggers. flow.py registers ingest, preprocess, correlation, features and visualize with "
    "Prefect's logging system. Key log messages include dataset loading, imputation, saved tables, model ROC AUC, "
    "top features and pipeline completion. A failure callback reports the failed task name, exception type and message."
)

add_heading("9.4 Two-minute Deployment", 2)
doc.add_paragraph(
    "deploy.py deploys the flow with pipeline.serve(). The deployment name is churn-pipeline-every-2-min. The schedule "
    "interval is 120 seconds and paused is false. A concurrency limit of one prevents overlapping runs from writing to "
    "the same output files."
)
add_picture(ROOT / "screenshots/Task12-SS1.png", "Figure 9 — Prefect deployment showing the interval schedule and 56 runs", 6.2)
add_picture(ROOT / "screenshots/Task12-SS2.png", "Figure 10 — Prefect Cloud run graph and detailed pipeline logs", 6.2)
add_picture(ROOT / "screenshots/Task12-SS3.png", "Screenshot — Additional Prefect cloud run evidence", 6.2)
add_picture(ROOT / "screenshots/Task12-SS4.png", "Screenshot — Additional Prefect cloud run evidence", 6.2)

# 10 API access
add_heading("10. Prefect Cloud API Access", 1)
add_heading("10.1 Authentication", 2)
doc.add_paragraph(
    "Prefect API access uses the account-and-workspace base URL and a bearer API key. api_client.py reads credentials, "
    "builds an HTTPX client and verifies API endpoints. The key is never printed to report output or screenshots."
)
add_heading("10.2 Retrieved Application Details", 2)
add_table(
    ["Detail", "Retrieved Information", "API behavior"],
    [
        ["1. Flow", "Name: churn-data-pipeline; ID; creation date", "POST /flows/filter"],
        ["2. Deployment", "Name, status, entry point, schedule, tags and paused state", "POST /deployments/filter"],
        ["3. Flow runs", "Counts by state and five latest completed runs", "POST /flow_runs/count and /filter"],
        ["4. Task runs", "Five task runs for the latest completed run", "POST /task_runs/filter"],
        ["5. Logs", "Key messages from the latest completed run", "POST /logs/filter"],
    ],
    widths=[1.4, 3.6, 1.8],
)
doc.add_paragraph(
    "The observed API application-details output reported 270 completed runs, 1 running run, 60 scheduled runs, 0 failed "
    "runs and 0 crashed runs. The latest completed run contained five completed task runs and key pipeline messages."
)

# 11 Postman
add_heading("11. API Testing and Postman Documentation", 1)
add_heading("11.1 Test Structure", 2)
doc.add_paragraph(
    "The test cases are defined once in api_test_cases.py. They are reused by the Python test runner and the Postman "
    "collection builder, preventing the two test sets from diverging."
)
add_heading("11.2 Successful Test Cases", 2)
add_table(
    ["No.", "Request", "Expected and actual status"],
    [
        ["1", "POST /flows/count", "200 / 200"],
        ["2", "POST /flows/filter", "200 / 200"],
        ["3", "POST /deployments/filter", "200 / 200"],
        ["4", "POST /flow_runs/filter", "200 / 200"],
        ["5", "GET /flows/{flow_id}", "200 / 200"],
        ["6", "GET /deployments/{deployment_id}", "200 / 200"],
        ["7", "GET /flow_runs/{flow_run_id}", "200 / 200"],
        ["8", "POST /task_runs/filter", "200 / 200"],
        ["9", "POST /logs/filter", "200 / 200"],
    ],
    widths=[0.5, 4.2, 2.0],
)

add_heading("11.3 Error Test Cases", 2)
add_table(
    ["No.", "Request / condition", "Expected and actual status"],
    [
        ["1", "Wrong API key", "401 / 401"],
        ["2", "No API key", "401 / 401"],
        ["3", "Unknown flow ID", "404 / 404"],
        ["4", "Invalid flow_runs/filter body", "422 / 422"],
    ],
    widths=[0.5, 4.2, 2.0],
)

add_picture(ROOT / "screenshots/Task16-SS1.png", "Figure 11 — Postman collection containing success and error cases", 6.2)
add_picture(ROOT / "screenshots/Task16-SS2.png", "Figure 12 — GET flow by ID: HTTP 200 and flow response", 6.2)
add_picture(ROOT / "screenshots/Task16-SS3.png", "Figure 13 — Postman request/result evidence", 6.2)
add_picture(ROOT / "screenshots/Task16-SS4.png", "Figure 14 — Postman request/result evidence", 6.2)
add_picture(ROOT / "screenshots/Task16-SS5.png", "Figure 15 — Postman request/result evidence", 6.2)

add_heading("11.4 Python API Test Result", 2)
doc.add_paragraph("13 of 13 tests passed.")
add_bullet("The saved result is: outputs/api/api_test_results.txt")
add_bullet("The application-detail report is: outputs/api/application_details.txt")

# 12 Video
add_heading("12. Demo Video and Google Drive Submission", 1)
doc.add_paragraph(
    "A full project demo should show the project setup, source dataset, pipeline execution, generated outputs, Prefect "
    "Cloud dashboard, API script, Postman collection and success/error requests."
)
add_heading("12.1 Suggested Video Sequence", 2)
for text in [
    "Introduce Group 61 and explain the customer-churn business problem.",
    "Show the project folder and source dataset.",
    "Run ingest.py and preprocessing.py.",
    "Show processed CSV files and key data-quality findings.",
    "Run correlation, feature and visualization scripts.",
    "Explain the most important EDA charts and feature-importance results.",
    "Run the Prefect flow and open Prefect Cloud.",
    "Show several completed runs and the logs every two minutes.",
    "Run api_details.py and api_test_cases.py.",
    "Run the Postman collection and show success and error status codes.",
    "Conclude with the key findings and submission link.",
]:
    add_number(text)

add_heading("12.2 Google Drive Link", 2)
doc.add_paragraph("[INSERT AND TEST THE GOOGLE DRIVE DEMO-VIDEO LINK BEFORE SUBMISSION]")
doc.add_paragraph(
    "Configure sharing as: Anyone with the link — Viewer. Test the link in an incognito browser before inserting it into "
    "the final PDF or DOCX submission. Do not include any API key in the video or report."
)

# 13 Findings
add_heading("13. Key Findings and Business Interpretation", 1)
for text in [
    "The overall churn rate is 26.54%, so approximately one in four customers left.",
    "Contract type is the strongest single permutation-importance feature.",
    "Short-term and month-to-month customers require more targeted retention actions.",
    "Higher tenure generally represents a more established customer relationship and lower churn risk.",
    "Fiber optic and customers lacking technical or security add-ons show higher churn rates.",
    "Electronic check is the highest-risk payment category.",
    "The random forest achieves 0.844 test ROC AUC, showing useful discriminative performance.",
    "The Prefect pipeline ran in approximately 15–18 seconds and its task sequence completed successfully.",
]:
    add_bullet(text)

# 14 Technical files
add_heading("14. Project Files and Reproducibility", 1)
add_table(
    ["File", "Purpose"],
    [
        ["src/ingest.py", "Load and validate the source CSV"],
        ["src/preprocess.py", "Convert types, check missing values, impute and normalize"],
        ["src/correlation.py", "Calculate numeric and categorical correlations"],
        ["src/features.py", "Create bins, encode data and rank features"],
        ["src/visualize.py", "Create univariate and bivariate charts"],
        ["flow.py", "Define the five-task Prefect flow"],
        ["deploy.py", "Deploy the flow with a two-minute schedule"],
        ["api_client.py", "Configure Prefect API authentication and HTTPX"],
        ["api_details.py", "Retrieve and display application details"],
        ["api_test_cases.py", "Define shared Python and Postman test cases"],
        ["run_api_tests.py", "Execute API tests from Python"],
        ["build_postman_collection.py", "Generate the Postman collection and environment"],
        ["README.md", "Setup, execution and troubleshooting instructions"],
    ],
    widths=[3.0, 3.8],
)

# 15 Conclusion
add_heading("15. Conclusion", 1)
doc.add_paragraph(
    "Group 61 completed the technical work for both sub-objectives of AIMLCZG549 Assignment I. The data-pipeline work "
    "implemented ingestion, preprocessing, statistical analysis, feature engineering, visualization and Prefect DataOps "
    "automation. The API work implemented authentication, retrieved at least four application information categories, "
    "created Python and Postman test cases, and demonstrated success and error HTTP status codes."
)
doc.add_paragraph(
    "The project provides a reproducible and cloud-monitored solution for identifying customer churn factors. Its most "
    "important remaining administrative actions are: fill in team-member names and IDs, insert and test the Google Drive "
    "video link, ensure all screenshots are included, produce the PDF if required, and confirm successful portal upload."
)

# 16 Submission checklist
add_heading("16. Final Submission Checklist", 1)
checklist = [
    "Group ID and group name confirmed",
    "Every member’s name and student ID filled",
    "Every member’s contribution described",
    "Business problem and objective included",
    "Dataset source and size included",
    "Preprocessing, missing values and normalization included",
    "Correlation and association analyses included",
    "Binning and encoding included",
    "Feature-importance model and ROC AUC included",
    "Univariate and bivariate charts included",
    "Prefect flow and deployment evidence included",
    "Two-minute schedule screenshot included",
    "Flow and task-run logs included",
    "API application details included",
    "Postman success requests included",
    "Postman 401, 404 and 422 cases included",
    "API key is not visible",
    "Demo video uploaded to Google Drive",
    "Sharing access tested as viewable",
    "Google Drive link inserted and tested",
    "Word document checked for broken images and missing fields",
    "PDF export created if required",
    "File named exactly <groupid>.docx or <groupid>.pdf",
    "One member uploaded the final file and confirmed receipt",
]
for item in checklist:
    p = doc.add_paragraph()
    p.style = "List Bullet"
    p.add_run("☐ " + item)

# References and appendix
add_heading("17. References", 1)
add_bullet("IBM Telco Customer Churn dataset / Kaggle public repository")
add_bullet("Prefect documentation — flows, deployments, schedules and REST API")
add_bullet("Pandas, NumPy, scikit-learn, Matplotlib and Seaborn documentation")
add_bullet("Postman API client documentation")

add_heading("Appendix A — API Sample Status Summary", 1)
add_table(
    ["Result", "Count", "Status"],
    [["Successful cases", "9", "All HTTP 200"], ["Error cases", "4", "401, 401, 404 and 422"], ["Total", "13", "13 of 13 passed"]],
    widths=[3.0, 1.0, 2.8],
)

add_heading("Appendix B — Processed File Inventory", 1)
add_table(
    ["Area", "Files"],
    [
        ["Processed data", "churn_cleaned.csv, churn_normalized.csv, churn_encoded.csv"],
        ["Correlation", "pearson.csv, spearman.csv, cramers_v.csv, correlation_ratio.csv, five heatmap PNG files and target associations"],
        ["Features", "Three bin CSV files, feature_importance.csv, churn_rate_by_bin.png and feature_importance.png"],
        ["EDA", "Two median/churn CSV files and seven chart PNG files"],
        ["API", "application_details.txt and api_test_results.txt"],
        ["Postman", "prefect_cloud_api.postman_collection.json and prefect_cloud.postman_environment.json"],
        ["Screenshots", "Four Task12 screenshots and five Task16 screenshots"],
    ],
    widths=[2.0, 4.8],
)

# Header and footer
for section in doc.sections:
    header = section.header
    hp = header.paragraphs[0]
    hp.text = "AIMLCZG549 — Assignment I — Group 61"
    hp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    hp.runs[0].font.size = Pt(8)
    hp.runs[0].font.color.rgb = RGBColor(100, 100, 100)

    footer = section.footer
    fp = footer.paragraphs[0]
    fp.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = fp.add_run("Group 61 | ")
    run.font.size = Pt(8)
    fldChar1 = OxmlElement("w:fldChar")
    fldChar1.set(qn("w:fldCharType"), "begin")
    instrText = OxmlElement("w:instrText")
    instrText.set(qn("xml:space"), "preserve")
    instrText.text = "PAGE"
    fldChar2 = OxmlElement("w:fldChar")
    fldChar2.set(qn("w:fldCharType"), "end")
    run._r.append(fldChar1)
    run._r.append(instrText)
    run._r.append(fldChar2)

# Core properties
doc.core_properties.title = "AIMLCZG549 Assignment I — Group 61"
doc.core_properties.subject = "API-driven Cloud Native Solutions"
doc.core_properties.author = "Group 61"
doc.core_properties.comments = "Telco Customer Churn data pipeline and Prefect Cloud API assignment report"

doc.save(OUT)
print(OUT)
