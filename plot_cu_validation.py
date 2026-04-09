import matplotlib
matplotlib.use('Agg')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os
import sys

# Config
cu_csv = r'd:\OneDrive\000-Buffer\ThCrGeC\Cu_0.506mm_Extracted_Time_T_C_lt_4K_C_gt_18.536_First5000_Filtered_v2_v3_JumpCorrected.csv'
output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Background_Validation'
os.makedirs(output_dir, exist_ok=True)

# 1. Fit Cu model
def cu_model(T, c0, a, b):
    # Stabilized model for background: C0 - a*T^2 - b*T^4
    return c0 - a * (T**2) - b * (T**4)

try:
    print("Loading Cu data...")
    df = pd.read_csv(cu_csv)
    t_data = df['T(K)'].dropna().values
    c_data = df['C(pF)'].dropna().values

    print("Fitting model...")
    p_cu, _ = curve_fit(cu_model, t_data, c_data, p0=[max(c_data), 1e-6, 1e-8])
    
    # Calc R-squared on original data range
    y_pred = cu_model(t_data, *p_cu)
    r2 = 1 - (np.sum((c_data - y_pred)**2) / np.sum((c_data - np.mean(c_data))**2))

    print(f"Generating plot for range 0.15K - 4K...")
    # Extrapolation range
    t_plot = np.linspace(0.15, 4.0, 500)
    c_plot = cu_model(t_plot, *p_cu)

    # Plot
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    
    # Original scatter
    ax.scatter(t_data, c_data, s=2, color='#90A4AE', label='Experimental Data', alpha=0.4)
    # Fit line
    ax.plot(t_plot, c_plot, color='#D32F2F', linewidth=2.5, label=f'Fit: $C_0 - AT^2 - BT^4$ ($R^2={r2:.6f}$)')
    
    # Extrapolation indicator (v-line at min of data)
    data_min_t = np.min(t_data)
    ax.axvspan(0.15, data_min_t, color='#F5F5F5', alpha=1, label='Extrapolation Region', zorder=0)

    ax.set_xlabel('Temperature $T$ (K)', fontsize=14)
    ax.set_ylabel('Capacitance $C$ (pF)', fontsize=14)
    ax.set_title('Copper Background Fit & Extrapolation Performance', fontsize=16, pad=15)
    
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(fontsize=11, loc='best')
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)

    out_file = os.path.join(output_dir, 'Cu_Background_Fit_Evaluation_FullRange.png')
    plt.savefig(out_file, bbox_inches='tight')
    plt.close()

    print(f"Success! Model evaluation saved to {out_file}")
    print(f"Fit Parameters: C0={p_cu[0]:.6e}, A={p_cu[1]:.6e}, B={p_cu[2]:.6e}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
