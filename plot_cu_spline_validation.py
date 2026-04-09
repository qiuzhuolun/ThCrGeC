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
    print("Loading data for smoothing interpolation...")
    df = pd.read_csv(cu_csv)
    t_data = df['T(K)'].dropna().values
    c_data = df['C(pF)'].dropna().values
    
    # Sort for spline
    idx = np.argsort(t_data)
    t_data = t_data[idx]
    c_data = c_data[idx]

    print("Generating smoothing spline...")
    # UnivariateSpline: s is the smoothing factor. We want it smooth but following the trend.
    # We use a relatively large s for 2400 points
    spline = UnivariateSpline(t_data, c_data, s=1e-8) # Adjust s based on noise level
    
    # Range for plotting and evaluation
    t_plot = np.linspace(0.15, 4.0, 1000)
    c_plot = spline(t_plot)

    # Note: UnivariateSpline extrapolates using the last/first piece of the spline.
    # At 0.15K, it might diverge. Let's check.

    print("Generating validation plot...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    
    # Original data
    ax.scatter(t_data, c_data, s=2, color='#CFD8DC', label='Experimental Data (Cu)', alpha=0.5)
    
    # Spline line
    ax.plot(t_plot, c_plot, color='#1976D2', linewidth=2, label='Smoothing Spline Interpolation')
    
    # Extrapolation handling (for comparison)
    data_min_t = np.min(t_data)
    ax.axvspan(0.15, data_min_t, color='#F5F5F5', alpha=1, label='Extrapolation (Spline Path)', zorder=0)

    ax.set_xlabel('Temperature $T$ (K)', fontsize=14)
    ax.set_ylabel('Capacitance $C$ (pF)', fontsize=14)
    ax.set_title('Copper Background: Smoothing Spline Performance', fontsize=16, pad=15)
    
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(fontsize=11, loc='best')
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)

    out_file = os.path.join(output_dir, 'Cu_Background_Spline_Interpolation_Evaluation.png')
    plt.savefig(out_file, bbox_inches='tight')
    plt.close()

    print(f"Success! Spline evaluation saved to: {out_file}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
