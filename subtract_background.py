import matplotlib
matplotlib.use('Agg')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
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
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Background_Subtracted'
os.makedirs(output_dir, exist_ok=True)

# 1. Fit Cu background
def cu_model(T, c0, a, b):
    # Standard physical model for background (often T^2 and T^4)
    # Note: we use minus because capacitance decreases with T in this data
    return c0 - a * (T**2) - b * (T**4)

try:
    print("Fitting Copper background...")
    df_cu = pd.read_csv(cu_csv)
    t_cu = df_cu['T(K)'].dropna().values
    c_cu = df_cu['C(pF)'].dropna().values
    
    p_cu, _ = curve_fit(cu_model, t_cu, c_cu, p0=[max(c_cu), 1e-6, 1e-8])
    print(f"Cu fit parameters: C0={p_cu[0]:.6e}, a={p_cu[1]:.6e}, b={p_cu[2]:.6e}")

    # 2. Process field data
    print("Subtracting background from field data...")
    subtracted_data = []
    
    for label, path in field_files.items():
        dst = path.replace('.xlsx', '_tmp_sub.xlsx')
        # Robust copy for locked files
        cmd = f'powershell -Command "Copy-Item -Path \'{path}\' -Destination \'{dst}\' -Force"'
        subprocess.run(cmd, shell=True, capture_output=True)
        
        try:
            df = pd.read_excel(dst, header=None)
            t_raw = pd.to_numeric(df[0], errors='coerce').values
            c_raw = pd.to_numeric(df[1], errors='coerce').values
            
            mask = ~np.isnan(t_raw) & ~np.isnan(c_raw)
            t = t_raw[mask]
            c = c_raw[mask]
            
            # Predict background at these temperatures (handles extrapolation automatically)
            c_bg = cu_model(t, *p_cu)
            
            # Subtraction
            c_sub = c - c_bg
            
            # Sort by T
            idx = np.argsort(t)
            subtracted_data.append({'label': label, 't': t[idx], 'c_delta': c_sub[idx]})
            print(f"Processed {label}")
        except Exception as e:
            print(f"Error processing {label}: {e}")
        finally:
            if os.path.exists(dst): os.remove(dst)

    # 3. Plot Combined
    print("Generating combined plot...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    cmap = plt.get_cmap('magma_r')
    
    for data in subtracted_data:
        field_val = float(data['label'].split(' ')[0])
        color = cmap(field_val / 9.0 * 0.8 + 0.1)
        ax.plot(data['t'], data['c_delta'], label=data['label'], color=color, linewidth=2, alpha=0.9)

    ax.set_xlabel('Temperature $T$ (K)', fontsize=14)
    ax.set_ylabel(r'$\Delta C = C_{meas} - C_{Cu}$ (pF)', fontsize=14)
    ax.set_title('Background-Subtracted Capacitance (ThCrGeC)', fontsize=16, pad=15)
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(title='Field $H$', loc='best', frameon=True)
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
    
    combined_path = os.path.join(output_dir, 'ThCrGeC_Subtracted_Combined.png')
    plt.savefig(combined_path, bbox_inches='tight')
    plt.close()

    # 4. Plot 3x2 Grid
    print("Generating 3x2 grid plot...")
    fig_grid, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten()
    
    for i, data in enumerate(subtracted_data):
        ax = axes[i]
        field_val = float(data['label'].split(' ')[0])
        color = cmap(field_val / 9.0 * 0.8 + 0.1)
        ax.plot(data['t'], data['c_delta'], color=color, linewidth=2, label=data['label'])
        ax.set_title(f'Field: {data["label"]}', fontsize=14, weight='bold')
        ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
        ax.set_ylabel(r'$\Delta C$ (pF)', fontsize=11)
        ax.grid(True, linestyle='--', alpha=0.3)
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)
    
    plt.suptitle('ThCrGeC Subtracted Capacitance ($C_{meas} - C_{bg}$)', fontsize=20, weight='bold', y=0.99)
    plt.tight_layout(rect=[0, 0.03, 1, 0.97])
    
    grid_path = os.path.join(output_dir, 'ThCrGeC_Subtracted_3x2_Grid.png')
    plt.savefig(grid_path, bbox_inches='tight')
    plt.close()

    print(f"Success! Results saved to {output_dir}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
