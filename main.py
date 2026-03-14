import argparse
import sys
import os

from src.downloader import download_geo_dataset
from src.qc_checks import run_qc_pipeline
from src.report_generator import generate_report

def main():
    parser = argparse.ArgumentParser(description="Omics Dataset Quality Audit Pipeline")
    parser.add_argument("geo_id", help="GEO Accession ID (e.g., GSE2553)")
    parser.add_argument("--outdir", default="./output", help="Output directory for reports and downloaded data")
    
    args = parser.parse_args()
    geo_id = args.geo_id
    outdir = args.outdir
    
    os.makedirs(outdir, exist_ok=True)
    
    print(f"Starting Quality Audit Pipeline for {geo_id}...")
    
    # 1. Download
    try:
        print("Downloading dataset...")
        expression_df, metadata_df = download_geo_dataset(geo_id, outdir)
    except Exception as e:
        print(f"Error downloading dataset: {e}")
        sys.exit(1)
        
    if expression_df is None or metadata_df is None:
        print("Failed to parse GEO dataset. Dataframes are empty.")
        sys.exit(1)
        
    print(f"Dataset downloaded. Expression data shape: {expression_df.shape}, Metadata shape: {metadata_df.shape}")
    
    # 2. Quality Control
    print("Running Quality Control checks...")
    qc_results = run_qc_pipeline(expression_df, metadata_df, outdir)
    
    # 3. Report Generation
    print("Generating Quality Report...")
    report_path = generate_report(geo_id, qc_results, outdir)
    
    print(f"Pipeline complete! Report generated at: {report_path}")

if __name__ == "__main__":
    main()
