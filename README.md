# EDS_TUPM-26-1865_SANTARIN

IND-04 Engineering Data Analytics Web Application

**Student:** Robin B. Santarin  
**Student ID:** TUPM-26-1865  
**Institution:** Technological University of the Philippines – Manila  
**Course:** Computer Programming 1 · Academic Year 2026–2027

## Research Title

Statistical Outlier Detection and Comparative Analysis of Industrial Semiconductor Process Data Using Python-Based Analytics

The final IEEE-style research paper is `SANTARIN_TUPM-26-1865_IEEE_Paper.pdf`. It uses a compact six-page, two-column layout and presents the verified SECOM period, cleaning decisions, calculations, tables, figures, and limitations.

## Dataset

- UCI SECOM
- Original URL: https://archive.ics.uci.edu/dataset/179/secom
- License: Creative Commons Attribution 4.0 International
- DOI: 10.24432/C54305
- 1,567 observations and 590 sensor columns
- Selected variables: Sensor_162 and Sensor_163
- The source does not provide physical units for these unnamed sensor columns
- Comparison groups: source quality label -1 = Pass, +1 = Fail
- Unique period filter: 19 July 2008 11:55:00 through 31 August 2008 23:59:59

A detailed verification proposal is in `docs/DATASET_VERIFICATION_PROPOSAL.md`.

## Setup

1. Create a virtual environment:

   Windows PowerShell:
   ```powershell
   py -m venv .venv
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. Configure a secret key outside source control:

   ```powershell
   $env:FLASK_SECRET_KEY = "replace-with-a-long-random-development-value"
   ```

   Optional database override:

   ```powershell
   $env:DATABASE_URL = "sqlite:///edsa_santarin.db"
   ```

3. Start the application:

   ```powershell
   flask --app app run --debug
   ```

4. Open `http://127.0.0.1:5000`.

## Account and Analysis

- Register a new account on `/register`.
- Passwords are hashed; account records are stored in the local SQLite database.
- Sign in redirects to the protected `/dashboard`.
- Use `Run Analysis` or `Refresh Results` to execute the real pipeline.
- A logout action uses POST and redirects to an animated sign-out confirmation.
- Logged-out direct access to protected routes redirects to sign-in.

## Pipeline

The pipeline is in `analysis/pipeline.py` and implements load, standardization, period filtering, cleaning, NumPy/Pandas analysis, Matplotlib graphs, Plotly animations, and export stages.

Median imputation is used for missing selected-sensor values. Genuine duplicates are removed. IQR bounds use Q1 and Q3 at 1.5×IQR. Standard deviation and variance use sample `ddof=1`. Correlation uses Pearson's coefficient.

## Outputs

- Static graphs: `outputs/static/`
- Playable HTML animations: `outputs/animations/`
- Numerical and cleaning JSON: `outputs/tables/`
- Cleaned CSV: `data/processed/`
- Original raw SECOM files: `data/raw/`

## Tests

```powershell
pytest -q
```

## Limitations

SECOM sensor names do not include units or equipment identifiers. IQR flags are statistical observations, not confirmed defects or failures. Pass/fail labels are source-provided quality labels and should not be interpreted as independent causal evidence.
