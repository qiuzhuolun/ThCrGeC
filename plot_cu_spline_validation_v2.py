import matplotlib
matplotlib.use('Agg')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.interpolate import UnivariateSpline
import os
import sys

# Config
cu_csv = r'd:\OneDrive\000-Buffer\ThCrGeC\Cu_0.506mm_Extracted_Time_T_C_lt_4K_C_gt_18.536_First5000_Filtered_v2_v3_JumpCorrected.csv'
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Background_Validation'
os.makedirs(output_dir, exist_ok=True)

try:
    print("Loading data for robust smoothing interpolation...")
    df = pd.read_csv(cu_csv)
    t_raw = df['T(K)'].dropna().values
    c_raw = df['C(pF)'].dropna().values
    
    # 1. Deduplicate by averaging C for identical T
    # Group by T and mean C
    data_df = pd.DataFrame({'T': t_raw, 'C': c_raw}).groupby('T').mean().reset_index()
    t_clean = data_df['T'].values
    c_clean = data_df['C'].values
    
    # 2. Shift data for numerical precision (range is very narrow ~0.0003 pF)
    # This helps scipy.interpolate.UnivariateSpline with s factor
    c_shift = np.mean(c_clean)
    c_norm = c_clean - c_shift
    
    print(f"Generating smoothing spline for {len(t_clean)} unique points...")
    # Using a calibrated s factor. Total points ~2400.
    # Noise level is roughly 1e-5 to 1e-6.
    s_val = len(t_clean) * (5e-6)**2 # Calibrated smoothing factor
    spline = UnivariateSpline(t_clean, c_norm, s=s_val)

    # 3. Validation plot range 0.15K - 4K
    t_plot = np.linspace(0.15, 4.0, 2000)
    c_plot_norm = spline(t_plot)
    c_plot = c_plot_norm + c_shift

    print("Generating validation plot...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    
    # Original data scatter
    ax.scatter(t_clean, c_clean, s=2, color='#90A4AE', label='Experimental Data (Cu)', alpha=0.4)
    # Spline line - clearly visible
    ax.plot(t_plot, c_plot, color='#D32F2F', linewidth=2.5, label='Smoothing Spline Fit', zorder=5)
    
    # Indicate data range vs extrapolation
    ax.axvspan(0.15, np.min(t_clean), color='#F5F5F5', alpha=1, label='Extrapolation Region', zorder=0)

    ax.set_xlabel('Temperature $T$ (K)', fontsize=14)
    ax.set_ylabel('Capacitance $C$ (pF)', fontsize=14)
    ax.set_title('Copper Background: Smoothing Spline Validation', fontsize=16, pad=15)
    
    # Range of C is very narrow! Ensure Y limit is tight
    range_c = np.max(c_clean) - np.min(c_clean)
    ax.set_ylim(np.min(c_clean) - 0.2*range_c, np.max(c_clean) + 0.2*range_c)
    
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(fontsize=11, loc='upper left')
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)

    out_file = os.path.join(output_dir, 'Cu_Background_Spline_Interpolation_Evaluation_v2.png')
    plt.savefig(out_file, bbox_inches='tight')
    plt.close()

    print(f"Success! Robust evaluation saved: {out_file}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
