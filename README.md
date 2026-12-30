# CivicPulse Phase 1 – Data Foundation and Service Analytics

CivicPulse is a service analytics project for Aravali Estates Facility Services. It helps analyse service requests, completion times, site performance, and penalty exposure.

## Requirements

- Python 3.12
- Git
- The 12 monthly AEFS request CSV files
- The AEFS targets CSV file

## Project Setup

1. Clone the repository:

   ```powershell
   git clone --branch v1.0.0 --single-branch https://github.com/devikadeshmukh-bit/CivicPulse-Phase1.git
   cd CivicPulse-Phase1
   ```

2. Create a virtual environment:

   ```powershell
   py -3.12 -m venv .venv
   ```

3. Install the required packages:

   ```powershell
   .\.venv\Scripts\python.exe -m pip install -r requirements.txt
   ```

4. Place the 12 monthly CSV files and `AEFS_requests_targets.csv` in the project root folder. These source files are provided separately and are not included in the public repository.

## Run the Pipeline

```powershell
.\.venv\Scripts\python.exe run_pipeline.py
```

The pipeline loads the source data, builds the warehouse, and runs final validation.

## Run Tests

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Project Documents

- [Design Document](docs/design.md)
- [Measure Definitions](docs/measures.md)
- [Privacy and Pipeline Check](docs/PRIVACY_AND_PIPELINE_CHECK.md)

## Dashboard

The Streamlit dashboard is available through:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

## Data Privacy

Raw source files may contain personal information. Do not upload raw CSV files, resident names, mobile numbers, or other personal details to the public repository.