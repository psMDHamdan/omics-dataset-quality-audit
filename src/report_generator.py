import os
import json
import matplotlib.pyplot as plt
import seaborn as sns
from jinja2 import Environment, FileSystemLoader

def generate_pca_plot(pca_data, explained_variance_pc1, explained_variance_pc2, outdir):
    """
    Generates and saves the PCA scatter plot.
    """
    import pandas as pd
    df = pd.DataFrame(pca_data)
    
    plt.figure(figsize=(10, 8))
    sns.scatterplot(
        data=df, x="pc1", y="pc2", 
        hue="is_outlier", palette={False: "blue", True: "red"},
        s=100, alpha=0.7
    )
    
    plt.title("PCA identifying Sample Outliers")
    plt.xlabel(f"Principal Component 1 ({explained_variance_pc1:.1%} variance)")
    plt.ylabel(f"Principal Component 2 ({explained_variance_pc2:.1%} variance)")
    
    plot_path = os.path.join(outdir, "pca_plot.png")
    plt.savefig(plot_path, bbox_inches='tight', dpi=300)
    plt.close()
    
    return plot_path

def create_html_report(geo_id, results, pca_plot_path, report_path):
    """
    Creates a simple HTML report manually.
    """
    html_content = f"""
    <html>
    <head>
        <title>Quality Audit Report: {geo_id}</title>
        <style>
            body {{ font-family: Arial, sans-serif; margin: 40px; }}
            h1, h2 {{ color: #2c3e50; }}
            .pass {{ color: green; font-weight: bold; }}
            .warning {{ color: orange; font-weight: bold; }}
            .fail {{ color: red; font-weight: bold; }}
            .card {{ border: 1px solid #ddd; padding: 20px; border-radius: 5px; margin-bottom: 20px; }}
            img {{ max-width: 100%; height: auto; border: 1px solid #ccc; }}
        </style>
    </head>
    <body>
        <h1>Quality Audit Report for {geo_id}</h1>
        
        <div class="card">
            <h2>Missing Values</h2>
            <p>Status: <span class="{results['missing_values']['status'].lower()}">{results['missing_values']['status']}</span></p>
            <ul>
                <li>Total Missing: {results['missing_values']['total_missing']}</li>
                <li>Percent Missing: {results['missing_values']['percent_missing']:.2f}%</li>
            </ul>
        </div>

        <div class="card">
            <h2>Duplicate Samples</h2>
            <p>Status: <span class="{results['duplicate_samples']['status'].lower()}">{results['duplicate_samples']['status']}</span></p>
            <ul>
                <li>Duplicate Count: {results['duplicate_samples']['duplicate_count']}</li>
            </ul>
        </div>
        
        <div class="card">
            <h2>Low Variance Genes Filtering</h2>
            <p>Filtered bottom {results['low_variance_filtering']['variance_threshold_percentile']}%</p>
            <ul>
                <li>Genes Removed: {results['low_variance_filtering']['genes_removed']}</li>
                <li>Genes Retained: {results['low_variance_filtering']['genes_retained']}</li>
            </ul>
        </div>

        <div class="card">
            <h2>Outlier Detection (PCA + Isolation Forest)</h2>
            <p>Status: <span class="{results['pca_outliers']['status'].lower()}">{results['pca_outliers']['status']}</span></p>
            <ul>
                <li>Outlier Count: {results['pca_outliers']['outlier_count']}</li>
            </ul>
            <p><strong>PCA Scatter Plot:</strong></p>
            <img src="pca_plot.png" alt="PCA Plot">
        </div>
        
    </body>
    </html>
    """
    
    with open(report_path, "w") as f:
        f.write(html_content)

def generate_report(geo_id: str, results: dict, outdir: str):
    """
    Coordinates report generation.
    """
    # Create plot
    pca_data = results['pca_outliers']['pca_data']
    plot_path = generate_pca_plot(
        pca_data, 
        results['pca_outliers']['explained_variance_pc1'],
        results['pca_outliers']['explained_variance_pc2'],
        outdir
    )
    
    # Save raw JSON results
    json_path = os.path.join(outdir, "qc_results.json")
    with open(json_path, 'w') as f:
        json.dump(results, f, indent=4)
        
    # Generate HTML
    report_path = os.path.join(outdir, f"{geo_id}_quality_report.html")
    create_html_report(geo_id, results, plot_path, report_path)
    
    return report_path
