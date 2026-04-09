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
    print("Preparing data and robust copies...")
    all_data = []
    
    sorted_labels = ['0 T', '1 T', '3 T', '5 T', '7 T', '9 T']
    
    for label in sorted_labels:
        src = files_map[label]
        dst = src.replace('.xlsx', '_safe_copy.xlsx')
        
        # Use PowerShell Copy-Item which is more effective on locked files
        # Note: we use subprocess to avoid shell escape issues
        cmd = f'powershell -Command "Copy-Item -Path \'{src}\' -Destination \'{dst}\' -Force"'
        subprocess.run(cmd, shell=True, capture_output=True)
        
        try:
            # Read from copy
            df = pd.read_excel(dst, header=None)
            
            # Clean data: convert to numeric, drop NaNs (handling '--' or other strings)
            t = pd.to_numeric(df[0], errors='coerce').values
            c = pd.to_numeric(df[1], errors='coerce').values
            
            # Mask NaNs
            mask = ~np.isnan(t) & ~np.isnan(c)
            t = t[mask]
            c = c[mask]
            
            # Sort by T
            idx = np.argsort(t)
            all_data.append({'label': label, 't': t[idx], 'c': c[idx]})
            print(f"Loaded {label}")
        except Exception as e:
            print(f"Error loading {label}: {e}")
        finally:
            if os.path.exists(dst):
                try: os.remove(dst)
                except: pass

    if not all_data:
        print("No data loaded successfully.")
        sys.exit(1)

    print(f"Generating plot for {len(all_data)} series...")
    plt.rcParams['font.family'] = 'serif'
    plt.rcParams['font.serif'] = ['Times New Roman', 'DejaVu Serif']
    
    fig, ax = plt.subplots(figsize=(10, 7), dpi=300)
    
    # Use colormap corresponding to field strength
    # Normalize by original 0-9 values for consistent color across files
    cmap = plt.get_cmap('magma_r')
    
    for data in all_data:
        # Extract numeric field value from label "X T"
        field_val = float(data['label'].split(' ')[0])
        color = cmap(field_val / 9.0 * 0.8 + 0.1) # Scale to avoid white/black extremes
        ax.plot(data['t'], data['c'], label=data['label'], color=color, linewidth=2, alpha=0.9)

    ax.set_xlabel('Temperature $T$ (K)', fontsize=14)
    ax.set_ylabel('Capacitance $C$ (pF)', fontsize=14)
    ax.set_title('Capacitance under Magnetic Fields (ThCrGeC)', fontsize=16, pad=15)
    
    ax.grid(True, linestyle='--', alpha=0.3)
    ax.legend(title='Static Field $H$', loc='best', frameon=True, fontsize=10)
    
    ax.spines['right'].set_visible(False)
    ax.spines['top'].set_visible(False)
    
    out_file = os.path.join(output_dir, 'ThCrGeC_Magnetic_Field_Comparison_Plot.png')
    plt.savefig(out_file, bbox_inches='tight')
    plt.close()
    
    print(f"Success! Final comparison saved to {out_file}")

except Exception as e:
    import traceback
    traceback.print_exc()
    sys.exit(1)
