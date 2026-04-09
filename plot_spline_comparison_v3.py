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
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Spline_Subtracted_Smooth'
os.makedirs(output_dir, exist_ok=True)

try:
    print("Preparing Smooth Spline (v3) for Copper background...")
    df_cu = pd.read_csv(cu_csv)
    # Robust deduplication and normalization
    cu_agg = pd.DataFrame({'T': df_cu['T(K)'].dropna().values, 'C': df_cu['C(pF)'].dropna().values}).groupby('T').mean().sort_index().reset_index()
    t_cu = cu_agg['T'].values
    c_cu = cu_agg['C'].values
    c_offset = np.mean(c_cu)
    c_norm = c_cu - c_offset
    
    # Use s=5e-7 as requested (v3)
    spline_bg = UnivariateSpline(t_cu, c_norm, s=5e-7)

    all_series = []
    sorted_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']

    print("Executing subtraction with smooth spline...")
    for label in sorted_labels:
        src = field_files[label]
        dst = src.replace('.xlsx', '_tmp_smooth_spline.xlsx')
        subprocess.run(f'powershell -Command "Copy-Item -Path \'{src}\' -Destination \'{dst}\' -Force"', shell=True, capture_output=True)
        
        try:
            df = pd.read_excel(dst, header=None)
            t = pd.to_numeric(df[0], errors='coerce').dropna().values
            c = pd.to_numeric(df[1], errors='coerce').dropna().values
            idx = np.argsort(t)
            t, c = t[idx], c[idx]
            
            # Predict bg and subtract
            c_bg = spline_bg(t) + c_offset
            c_sub = c - c_bg
            
            # Zeroing: origins start at 0 pF at Tmin
            all_series.append({
                'label': label, 't': t, 
                'c_orig': c - c[0], 'c_bg': c_bg - c_bg[0], 'c_sub': c_sub - c_sub[0]
            })
            print(f"Processed {label}")
        except Exception as e:
            print(f"Error {label}: {e}")
        finally:
            if os.path.exists(dst): os.remove(dst)

    print("Generating 3x2 grid comparison...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten()
    
    # Consistent color map
    colors = plt.cm.magma_r(np.linspace(0.1, 0.9, 6))
    
    for i, data in enumerate(all_series):
        ax = axes[i]
        
        # Plot Original, Background, Result
        ax.plot(data['t'], data['c_orig'], color='#B0BEC5', ls='--', lw=1, label='Original Data')
        ax.plot(data['t'], data['c_bg'], color='#FF8F00', lw=2, label='Smooth Spline Background')
        ax.plot(data['t'], data['c_sub'], color='#D32F2F', lw=2.5, label='Processed (Subtracted)')
        
        ax.set_title(f'Field: {data["label"]}', fontsize=14, weight='bold')
        ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
        ax.set_ylabel(r'Capacitance $\Delta C$ (pF)', fontsize=11)
        ax.grid(True, linestyle='--', alpha=0.3)
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)
        
        if i == 0:
            ax.legend(loc='best', fontsize=10)

    plt.suptitle('ThCrGeC Analysis: Background Subtraction (v3 Smooth Spline)\nBaseline Aligned with Thermal Expansion Principles', fontsize=20, weight='bold', y=0.985)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    
    final_path = os.path.join(output_dir, 'ThCrGeC_Subtracted_Comparison_3x2_Grid_v3.png')
    plt.savefig(final_path, bbox_inches='tight')
    plt.close()

    print(f"Final plot saved: {final_path}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
