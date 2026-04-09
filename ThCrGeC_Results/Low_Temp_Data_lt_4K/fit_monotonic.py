import matplotlib
matplotlib.use('Agg')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
from scipy.optimize import curve_fit
import os
import sys

# Functions
def power_law(T, a, b, n):
    return a - b * (T**n)

def exponential_decay(T, a, b, c):
    return a + b * np.exp(-c * T)

def linear_func(T, a, m):
    return a + m * T

try:
    print("Starting improved monotonic fit script...")
    csv_path = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Low_Temp_Data_lt_4K\Cu_0.506mm_Extracted_Time_T_C_lt_4K_C_gt_18.536_First5000_Filtered_v2_v3_JumpCorrected.csv'
    output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Monotonic_Fits'
    os.makedirs(output_dir, exist_ok=True)

    df = pd.read_csv(csv_path)
    t = df['T(K)'].dropna().values
    c = df['C(pF)'].dropna().values
    idx = np.argsort(t)
    t = t[idx]
    c = c[idx]

    results = []
    
    def calc_r2(y, y_pred):
        return 1 - (np.sum((y - y_pred)**2) / np.sum((y - np.mean(y))**2))

    # Linear
    p_lin, _ = curve_fit(linear_func, t, c)
    y_lin = linear_func(t, *p_lin)
    results.append({'Model': 'Linear', 'R2': calc_r2(c, y_lin), 'Params': p_lin, 'Y': y_lin})

    # Power Law
    try:
        p_pow, _ = curve_fit(power_law, t, c, p0=[max(c), (max(c)-min(c))/max(t), 2.0])
        y_pow = power_law(t, *p_pow)
        results.append({'Model': f'Power ($a-bT^{p_pow[2]:.2f}$)', 'R2': calc_r2(c, y_pow), 'Params': p_pow, 'Y': y_pow})
    except Exception as e:
        print(f"Power fit error: {e}")

    # Cu standard: C0 - a T^2 - b T^4
    def cu_model(T, c0, a, b):
        return c0 - a * (T**2) - b * (T**4)
    
    try:
        p_cu, _ = curve_fit(cu_model, t, c, p0=[max(c), 1e-6, 1e-8])
        y_cu = cu_model(t, *p_cu)
        results.append({'Model': 'Standard Cu ($aT^2+bT^4$)', 'R2': calc_r2(c, y_cu), 'Params': p_cu, 'Y': y_cu})
    except Exception as e:
        print(f"Cu model fit error: {e}")

    # Save results
    filename_base = os.path.basename(csv_path).replace('.csv', '')
    summary_df = pd.DataFrame([{'Model': r['Model'], 'R2': r['R2'], 'Params': str(r['Params'])} for r in results])
    summary_df.to_csv(os.path.join(output_dir, f"{filename_base}_Monotonic_Comparison.csv"), index=False)

    # Plot
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    ax.scatter(t, c, s=2, color='#A0A0A0', label='Data', alpha=0.4)
    
    colors = ['#D32F2F', '#1976D2', '#388E3C']
    for r, col in zip(results, colors):
        ax.plot(t, r['Y'], color=col, linewidth=2, label=f"{r['Model']} ($R^2={r['R2']:.6f}$)")
    
    ax.set_xlabel('Temperature $T$ (K)', fontsize=14)
    ax.set_ylabel('Capacitance $C$ (pF)', fontsize=14)
    ax.set_title('Monotonic Fit Comparison (Cu 0.506mm)', fontsize=16)
    ax.legend()
    ax.grid(True, alpha=0.3)
    
    user_png_path = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Low_Temp_Data_lt_4K\Cu_0.506mm_Extracted_Time_T_C_lt_4K_C_gt_18.536_First5000_Filtered_v2_v3_JumpCorrected_Monotonic_Fits.png'
    plt.savefig(user_png_path, bbox_inches='tight')
    plt.savefig(os.path.join(output_dir, f"{filename_base}_Monotonic_Fits.png"), bbox_inches='tight')
    plt.close()
    print("Success!")
    print(summary_df)

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
