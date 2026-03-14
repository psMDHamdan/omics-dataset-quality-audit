# Omics Dataset Quality Audit

An automated pipeline to evaluate the quality of public omics datasets from the Gene Expression Omnibus (GEO) repository. This tool downloads datasets, performs comprehensive quality control (QC) checks, and generates an automated quality report to help researchers quickly assess dataset reliability.

## Features

- **Automated Data Retrieval**: Downloads expression data and metadata directly from GEO using accession IDs.
- **Quality Control Pipeline**:
  - Missing value detection
  - Duplicate sample identification
  - Low-variance gene filtering
  - Outlier detection (e.g., using PCA)
- **Report Generation**: Automatically generates a structured report summarizing the dataset's quality metrics.

## Requirements

The project uses Python. See `requirements.txt` for specific dependencies:

```bash
pip install -r requirements.txt
```

## Usage

Run the pipeline by providing a GEO Accession ID (e.g., `GSE2553`):

```bash
# Basic usage
python main.py GSE2553

# Specify a custom output directory
python main.py GSE2553 --outdir ./my_reports
```

## Project Structure

- `main.py`: Entry point for the pipeline.
- `src/downloader.py`: Handles fetching data from the GEO repository.
- `src/qc_checks.py`: Core quality control logic and outlier detection.
- `src/report_generator.py`: Generates the final dataset quality audit report.
