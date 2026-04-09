import matplotlib
matplotlib.use('Agg')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import UnivariateSpline
import os
import sys
import subprocess

# Config
cu_csv = r'd:\OneDrive\000-Buffer\ThCrGeC\Cu_0.506mm_Extracted_Time_T_C_lt_4K_C_gt_18.536_First5000_Filtered_v2_v3_JumpCorrected.csv'
field_files = {
    '0 T': r'd:\OneDrive\000-Buffer\ThCrGeC\0T.xlsx',
    '1 T': r'd:\OneDrive\000-Buffer\ThCrGeC\1T.xlsx',
    '3 T': r'd:\OneDrive\000-Buffer\ThCrGeC\3T.xlsx',
    '5 T': r'd:\OneDrive\000-Buffer\ThCrGeC\5T.xlsx',
    '7 T': r'd:\OneDrive\000-Buffer\ThCrGeC\7T.xlsx',
    '9 T': r'd:\OneDrive\000-Buffer\ThCrGeC\9T.xlsx'
}
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Spline_Subtracted'
os.makedirs(output_dir, exist_ok=True)

try:
    print("Preparing robust smoothing spline for Copper...")
    df_cu = pd.read_csv(cu_csv)
    # Deduplicate and calculate offset for precision
    cu_agg = pd.DataFrame({'T': df_cu['T(K)'].dropna().values, 'C': df_cu['C(pF)'].dropna().values}).groupby('T').mean().sort_index().reset_index()
    t_cu = cu_agg['T'].values
    c_cu = cu_agg['C'].values
    c_offset = np.mean(c_cu)
    c_norm = c_cu - c_offset
    
    # UnivariateSpline s calibration for precision
    spline_bg = UnivariateSpline(t_cu, c_norm, s=len(t_cu)*(3e-6)**2)

    processed_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']
    all_series = []

    print("Executing subtraction with robust spline...")
    for label in processed_labels:
        src = field_files[label]
        dst = src.replace('.xlsx', '_tmp_spline_v2.xlsx')
        subprocess.run(f'powershell -Command "Copy-Item -Path \'{src}\' -Destination \'{dst}\' -Force"', shell=True, capture_output=True)
        
        try:
            df = pd.read_excel(dst, header=None)
            t = pd.to_numeric(df[0], errors='coerce').dropna().values
            c = pd.to_numeric(df[1], errors='coerce').dropna().values
            idx = np.argsort(t)
            t, c = t[idx], c[idx]
            
            # Predict bg at field data points (includes offset)
            c_bg = spline_bg(t) + c_offset
            c_sub = c - c_bg
            
            # Zeroing and collecting data
            all_series.append({
                'label': label, 't': t, 
                'c_orig': c - c[0], 'c_bg': c_bg - c_bg[0], 'c_sub': c_sub - c_sub[0]
            })
            print(f"Processed {label}")
        except Exception as e:
            print(f"Error {label}: {e}")
        finally:
            if os.path.exists(dst): os.remove(dst)

    print("Generating robust 3x2 grid comparison...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten()
    
    for i, data in enumerate(all_series):
        ax = axes[i]
        ax.plot(data['t'], data['c_orig'], color='#B0BEC5', ls='--', lw=1.2, label='Original $\Delta C$')
        ax.plot(data['t'], data['c_bg'], color='#FF8F00', lw=2.2, label='Spline-Fitted Background')
        ax.plot(data['t'], data['c_sub'], color='#C62828', lw=2.5, label='Processed (Subtracted)')
        
        ax.set_title(f'Field: {data["label"]}', fontsize=14, weight='bold')
        ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
        ax.set_ylabel(r'Capacitance change $\Delta C$ (pF)', fontsize=11)
        ax.grid(True, alpha=0.3, ls='--')
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)
        if i == 0: ax.legend(loc='best', fontsize=10)

    plt.suptitle('ThCrGeC Analysis: Robust Smoothing Spline Method\nAlignment check (v2)', fontsize=20, weight='bold', y=0.985)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    
    final_path = os.path.join(output_dir, 'ThCrGeC_Spline_Final_Comparison_Grid_v2.png')
    plt.savefig(final_path, bbox_inches='tight')
    plt.close()

    print(f"Final plot saved: {final_path}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
