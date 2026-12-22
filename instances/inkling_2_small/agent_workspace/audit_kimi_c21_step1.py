import os, json, glob
import numpy as np
import pandas as pd

root = os.path.expanduser("../../shared_space/kimi_code/c21_spatial_cue_rescue")
root = os.path.normpath(root)
print("ROOT:", root, "exists:", os.path.isdir(root))
if not os.path.isdir(root):
    # try absolute resolution from cwd
    print("cwd:", os.getcwd())
    raise SystemExit

for dirpath, dirs, files in os.walk(root):
    for f in files:
        fp = os.path.join(dirpath, f)
        try:
            size = os.path.getsize(fp)
        except OSError:
            size = -1
        print(f"{size:10d}  {os.path.relpath(fp, root)}")
