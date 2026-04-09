import pandas as pd
import os

files = [
    r'd:\OneDrive\000-Buffer\ThCrGeC\0T.xlsx',
    r'd:\OneDrive\000-Buffer\ThCrGeC\1T.xlsx',
    r'd:\OneDrive\000-Buffer\ThCrGeC\3T.xlsx',
    r'd:\OneDrive\000-Buffer\ThCrGeC\5T.xlsx',
    r'd:\OneDrive\000-Buffer\ThCrGeC\7T.xlsx',
    r'd:\OneDrive\000-Buffer\ThCrGeC\9T.xlsx'
]

results = []
for f in files:
    try:
        pd.read_excel(f)
        results.append(f"{os.path.basename(f)}: OK")
    except Exception as e:
        results.append(f"{os.path.basename(f)}: ERROR ({e})")

print("\n".join(results))
