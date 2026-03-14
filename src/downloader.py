import os
import GEOparse
import pandas as pd

def download_geo_dataset(geo_id: str, destdir: str):
    """
    Downloads and parses a GEO dataset using GEOparse.
    Returns the expression matrix (genes x samples) and patient metadata.
    """
    try:
        # Download the GSE dataset. GEOparse handles caching.
        gse = GEOparse.get_GEO(geo=geo_id, destdir=destdir)
        
        # We need to extract the expression matrix (often in GSM platforms)
        # Assuming the first GPL (platform) for simplicity in this pipeline,
        # or we pivot the data from GSMs.
        
        # Extract phenotypic metadata for samples
        metadata_dict = {}
        for gsm_name, gsm in gse.gsms.items():
            metadata_dict[gsm_name] = gsm.metadata
            
        metadata_df = pd.DataFrame.from_dict(metadata_dict, orient='index')
        
        # Extract expression data
        # Pivot table to get genes x samples. This depends heavily on if standard table exists
        expression_df_list = []
        for gsm_name, gsm in gse.gsms.items():
            if not gsm.table.empty:
                # Typically ID_REF is the probe/gene ID, and VALUE is the expression
                if 'ID_REF' in gsm.table.columns and 'VALUE' in gsm.table.columns:
                    tmp = gsm.table[['ID_REF', 'VALUE']].copy()
                    tmp = tmp.rename(columns={'VALUE': gsm_name})
                    expression_df_list.append(tmp)
        
        if not expression_df_list:
             raise ValueError("No expression data found in the GSM tables.")
            
        # Merge all samples by ID_REF
        expression_df = expression_df_list[0]
        for tmp in expression_df_list[1:]:
            expression_df = pd.merge(expression_df, tmp, on='ID_REF', how='outer')
            
        expression_df = expression_df.set_index('ID_REF')
        
        return expression_df, metadata_df
        
    except Exception as e:
        print(f"GEOparse error for {geo_id}: {e}")
        return None, None
    
