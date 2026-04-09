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

# 1. Quadratic Fit function
def quadratic_model(T, a, b, c):
    # Standard quadratic form: a*T^2 + b*T + c
    return a * (T**2) + b * T + c

try:
    print("Loading data for quadratic fit...")
    df = pd.read_csv(cu_csv)
    t_data = df['T(K)'].dropna().values
    c_data = df['C(pF)'].dropna().values

    print("Fitting quadratic model...")
    # Using np.polyfit for a simple quadratic is also fine
    p_coeffs = np.polyfit(t_data, c_data, 2)
    a, b, c = p_coeffs
    
    # Calc R-squared
    y_pred = np.polyval(p_coeffs, t_data)
    r2 = 1 - (np.sum((c_data - y_pred)**2) / np.sum((c_data - np.mean(c_data))**2))

    print(f"Generating quadratic fit plot (0.15K - 4K)...")
    t_plot = np.linspace(0.15, 4.0, 500)
    c_plot = np.polyval(p_coeffs, t_plot)

    # Plot
    plt.style.use('bmh')
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    
    # Original scatter
    ax.scatter(t_data, c_data, s=2, color='#A0A0A0', label='Experimental Data (Cu)', alpha=0.4)
    # Fit line
    ax.plot(t_plot, c_plot, color='#1E88E5', linewidth=2.5, label=f'Quadratic Fit: $aT^2 + bT + c$ ($R^2={r2:.6f}$)')
    
    # Shading for extrapolation
    data_min_t = np.min(t_data)
    ax.axvspan(0.15, data_min_t, color='#EEEEEE', alpha=1, label='Extrapolation Region', zorder=0)

    ax.set_xlabel('Temperature $T$ (K)', fontsize=14)
    ax.set_ylabel('Capacitance $C$ (pF)', fontsize=14)
    ax.set_title('Copper Background Fit (Quadratic Model)', fontsize=16, pad=15)
    
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(fontsize=11, loc='best')
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)

    out_file = os.path.join(output_dir, 'Cu_Background_Quadratic_Fit_Evaluation.png')
    plt.savefig(out_file, bbox_inches='tight')
    plt.close()

    print(f"Success! Quadratic evaluation saved to {out_file}")
    print(f"Quadratic coefficients: a={a:.6e}, b={b:.6e}, c={c:.6e}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
