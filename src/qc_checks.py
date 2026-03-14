import pandas as pd
import numpy as np
from sklearn.decomposition import PCA
from sklearn.preprocessing import StandardScaler
from sklearn.ensemble import IsolationForest

def check_missing_values(df: pd.DataFrame):
    """
    Calculates missing values per sample and globally.
    """
    total_missing = df.isnull().sum().sum()
    percent_missing = (total_missing / (df.shape[0] * df.shape[1])) * 100
    missing_by_sample = df.isnull().sum(axis=0).to_dict()
    
    return {
        "status": "PASS" if percent_missing < 5 else "WARNING",
        "total_missing": int(total_missing),
        "percent_missing": float(percent_missing),
        "missing_by_sample": missing_by_sample
    }

def check_duplicate_samples(df: pd.DataFrame):
    """
    Identifies completely duplicated sample columns (rare but possible).
    """
    # Transpose to check row duplicates (since samples are columns)
    duplicated_samples = df.T.duplicated().tolist()
    duplicate_names = df.columns[duplicated_samples].tolist()
    
    return {
        "status": "FAIL" if duplicate_names else "PASS",
        "duplicate_count": len(duplicate_names),
        "duplicate_samples": duplicate_names
    }

def filter_low_variance_genes(df: pd.DataFrame, variance_threshold_percentile: float = 10.0):
    """
    Filters out the bottom N% of genes based on variance across samples.
    Returns statistics on what was removed.
    """
    variances = df.var(axis=1)
    threshold = np.percentile(variances, variance_threshold_percentile)
    
    # Keep genes above threshold
    filtered_df = df[variances >= threshold]
    genes_removed = df.shape[0] - filtered_df.shape[0]
    
    return {
        "status": "PASS",
        "variance_threshold_percentile": variance_threshold_percentile,
        "genes_removed": int(genes_removed),
        "genes_retained": int(filtered_df.shape[0])
    }, filtered_df

def detect_outliers_pca(df: pd.DataFrame):
    """
    Performs PCA on samples and uses Isolation Forest to detect outliers.
    """
    # Transpose so samples are rows, genes are columns
    X = df.T.fillna(df.T.mean()) # Fill NaNs with mean for PCA
    
    # Standardize
    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)
    
    # PCA (2 components for visualization)
    pca = PCA(n_components=2)
    principal_components = pca.fit_transform(X_scaled)
    var_explained = pca.explained_variance_ratio_
    
    # Isolation Forest for Outlier Detection
    iso = IsolationForest(contamination=0.05, random_state=42)
    outlier_labels = iso.fit_predict(principal_components) # -1 for outlier, 1 for inlier
    
    outliers = []
    pca_data = []
    
    for i, sample in enumerate(df.columns):
        is_outlier = bool(outlier_labels[i] == -1)
        if is_outlier:
            outliers.append(sample)
        
        pca_data.append({
            "sample": sample,
            "pc1": float(principal_components[i, 0]),
            "pc2": float(principal_components[i, 1]),
            "is_outlier": is_outlier
        })
        
    return {
        "status": "WARNING" if outliers else "PASS",
        "outlier_count": len(outliers),
        "outlier_samples": outliers,
        "pca_data": pca_data,
        "explained_variance_pc1": float(var_explained[0]),
        "explained_variance_pc2": float(var_explained[1])
    }

def run_qc_pipeline(expression_df: pd.DataFrame, metadata_df: pd.DataFrame, outdir: str):
    """
    Runs all QC checks and aggregates results.
    """
    results = {}
    
    results["missing_values"] = check_missing_values(expression_df)
    results["duplicate_samples"] = check_duplicate_samples(expression_df)
    
    # Filter low variance genes
    var_results, filtered_expr = filter_low_variance_genes(expression_df)
    results["low_variance_filtering"] = var_results
    
    # Run PCA on filtered data
    results["pca_outliers"] = detect_outliers_pca(filtered_expr)
    
    return results

