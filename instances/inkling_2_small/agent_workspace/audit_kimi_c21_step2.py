import os, json
import numpy as np
import pandas as pd

root = os.path.normpath("../../shared_space/kimi_code/c21_spatial_cue_rescue")

for f in ["slopes_by_noise.csv", "pooled_regression.csv", "regression_summary.csv"]:
    df = pd.read_csv(os.path.join(root, f))
    print("="*100)
    print(f, df.shape)
    print(df.to_string())
    print()
