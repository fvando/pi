import os
import time

import pandas as pd

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "train")

LABEL_MAP = {
    "The driver is safe driving": "normal",
    "The driver is sleeping": "sonolento",
    "The driver is talking phone": "distraído",
    "The driver is texting phone": "distraído",
    "The driver is drinking": "distraído",
    "The driver is one hand": "distraído",
    "The driver is no hands": "distraído",
    "The driver is turning": None,  # not a clear risk category for this project, skip
}

t0 = time.time()
counts = {"normal": 0, "sonolento": 0, "distraído": 0}

for i in range(5):
    url = f"hf://datasets/Rawzy/driver_behavior_dataset_v1/data/train-0000{i}-of-00005.parquet"
    df = pd.read_parquet(url, columns=["image", "text"])
    for _, row in df.iterrows():
        class_name = LABEL_MAP.get(row["text"])
        if class_name is None:
            continue
        img_bytes = row["image"]["bytes"] if isinstance(row["image"], dict) else row["image"]
        out_path = os.path.join(OUT_DIR, class_name, f"{class_name}_{counts[class_name]:03d}.jpg")
        with open(out_path, "wb") as f:
            f.write(img_bytes)
        counts[class_name] += 1
    print(f"shard {i} done, counts={counts}, {time.time()-t0:.1f}s elapsed")

print("done", counts, f"{time.time()-t0:.1f}s")
