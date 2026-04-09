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
    print("Preparing smoothing spline for Copper...")
    df_cu = pd.read_csv(cu_csv)
    t_cu = df_cu['T(K)'].dropna().values
    c_cu = df_cu['C(pF)'].dropna().values
    idx = np.argsort(t_cu)
    t_cu, c_cu = t_cu[idx], c_cu[idx]
    
    # Generate the smoothing spline
    # Note: s is chosen based on the noise level and data density
    spline_bg = UnivariateSpline(t_cu, c_cu, s=1e-7)

    processed_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']
    all_series = []

    print("Executing background subtraction (Spline method)...")
    for label in processed_labels:
        src = field_files[label]
        dst = src.replace('.xlsx', '_tmp_spline.xlsx')
        subprocess.run(f'powershell -Command "Copy-Item -Path \'{src}\' -Destination \'{dst}\' -Force"', shell=True, capture_output=True)
        
        try:
            df = pd.read_excel(dst, header=None)
            t = pd.to_numeric(df[0], errors='coerce').dropna().values
            c = pd.to_numeric(df[1], errors='coerce').dropna().values
            idx = np.argsort(t)
            t, c = t[idx], c[idx]
            
            # Predict bg at field data points (includes spline extrapolation below 0.4K)
            c_bg = spline_bg(t)
            c_sub = c - c_bg
            
            # Zeroing: align shift so start point is origin
            c_orig_zeroed = c - c[0]
            c_bg_zeroed = c_bg - c_bg[0]
            c_sub_zeroed = c_sub - c_sub[0]
            
            all_series.append({'label': label, 't': t, 'c_orig': c_orig_zeroed, 'c_bg': c_bg_zeroed, 'c_sub': c_sub_zeroed})
            print(f"Loaded {label}")
        except Exception as e:
            print(f"Error {label}: {e}")
        finally:
            if os.path.exists(dst): os.remove(dst)

    print("Generating 3x2 grid comparison...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten()
    
    for i, data in enumerate(all_series):
        ax = axes[i]
        
        ax.plot(data['t'], data['c_orig'], color='#90A4AE', linestyle='--', linewidth=1, label='Original $\Delta C$')
        ax.plot(data['t'], data['c_bg'], color='#FF8F00', linewidth=2, label='Spline-Fitted Background')
        ax.plot(data['t'], data['c_sub'], color='#D32F2F', linewidth=2.5, label='Subtracted Final Result')
        
        ax.set_title(f'Static magnetic field: {data["label"]}', fontsize=14, weight='bold')
        ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
        ax.set_ylabel(r'Capacitance change $\Delta C$ (pF)', fontsize=11)
        ax.grid(True, alpha=0.3, ls='--')
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)
        
        if i == 0:
            ax.legend(loc='best', fontsize=10)

    plt.suptitle('ThCrGeC Final Analysis: Smoothing Spline Background Method\nZeroed origins for all series', fontsize=20, weight='bold', y=0.98)
    plt.tight_layout(rect=[0, 0.03, 1, 0.96])
    
    final_path = os.path.join(output_dir, 'ThCrGeC_Spline_Alignment_Comparison_3x2_Grid.png')
    plt.savefig(final_path, bbox_inches='tight')
    plt.close()

    print(f"Success! Spline Comparison grid saved to {final_path}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
