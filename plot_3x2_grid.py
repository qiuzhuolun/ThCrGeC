import matplotlib
matplotlib.use('Agg')
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import os
import sys
import subprocess

files_map = {
    '0 T': r'd:\OneDrive\000-Buffer\ThCrGeC\0T.xlsx',
    '1 T': r'd:\OneDrive\000-Buffer\ThCrGeC\1T.xlsx',
    '3 T': r'd:\OneDrive\000-Buffer\ThCrGeC\3T.xlsx',
    '5 T': r'd:\OneDrive\000-Buffer\ThCrGeC\5T.xlsx',
    '7 T': r'd:\OneDrive\000-Buffer\ThCrGeC\7T.xlsx',
    '9 T': r'd:\OneDrive\000-Buffer\ThCrGeC\9T.xlsx'
}

output_dir = r'd:\OneDrive\000-Buffer\ThCrGeC\ThCrGeC_Results\Field_Dependence'
os.makedirs(output_dir, exist_ok=True)

try:
    print("Preparing 3x2 grid data...")
    all_data = []
    sorted_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']
    
    for label in sorted_labels:
        src = files_map[label]
        dst = src.replace('.xlsx', '_safe_copy_grid.xlsx')
        
        # Robust copy (bypass Excel locks)
        cmd = f'powershell -Command "Copy-Item -Path \'{src}\' -Destination \'{dst}\' -Force"'
        subprocess.run(cmd, shell=True, capture_output=True)
        
        try:
            df = pd.read_excel(dst, header=None)
            t = pd.to_numeric(df[0], errors='coerce').values
            c = pd.to_numeric(df[1], errors='coerce').values
            mask = ~np.isnan(t) & ~np.isnan(c)
            t = t[mask]
            c = c[mask]
            idx = np.argsort(t)
            all_data.append({'label': label, 't': t[idx], 'c': c[idx]})
        except Exception as e:
            print(f"Error loading {label}: {e}")
        finally:
            if os.path.exists(dst):
                try: os.remove(dst)
                except: pass

    print("Generating 3x2 grid plot...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman']
    
    # 3 rows, 2 columns
    fig, axes = plt.subplots(3, 2, figsize=(12, 16), dpi=300)
    axes = axes.flatten() # Easy iteration
    
    # Global colormap for consistent styling
    cmap = plt.get_cmap('magma_r')
    
    for i, data in enumerate(all_data):
        ax = axes[i]
        field_val = float(data['label'].split(' ')[0])
        color = cmap(field_val / 9.0 * 0.8 + 0.1)
        
        ax.plot(data['t'], data['c'], color=color, linewidth=2, label=data['label'], alpha=0.9)
        
        # Grid and decorations
        ax.set_title(f'Static magnetic field: {data["label"]}', fontsize=14, weight='bold', pad=10)
        ax.set_xlabel('Temperature $T$ (K)', fontsize=11)
        ax.set_ylabel('Capacitance $C$ (pF)', fontsize=11)
        ax.grid(True, linestyle='--', alpha=0.3)
        
        # Spines
        ax.spines['right'].set_visible(False)
        ax.spines['top'].set_visible(False)
        
        # Consistent Y-axis padding for visual comparison if possible?
        # For now let them scale to data features but keep them clean.
        
    plt.suptitle('ThCrGeC Capacitance vs $T$ at Selected Fields', fontsize=20, weight='bold', y=0.98)
    plt.tight_layout(rect=[0, 0.03, 1, 0.96]) # Adjust for suptitle

    out_file = os.path.join(output_dir, 'ThCrGeC_Magnetic_Field_Comparison_3x2_Grid.png')
    plt.savefig(out_file, bbox_inches='tight')
    plt.close()

    print(f"Success! 3x2 Grid plot saved to: {out_file}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
