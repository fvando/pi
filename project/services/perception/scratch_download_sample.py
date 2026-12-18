"""Scratch script: downloads a small balanced sample from the HF mirror
dataset into data/train/<class>/ so train.py can run a quick pipeline
validation (NOT the full State Farm dataset, NOT a production model).
"""
import os
import time

from datasets import load_dataset

OUT_DIR = os.path.join(os.path.dirname(__file__), "..", "..", "data", "train")
PER_CLASS = int(os.getenv("PER_CLASS", "60"))

LABEL_MAP = {0: "sonolento", 1: "normal"}  # dataset: 0=drowsy, 1=not_drowsy

counts = {name: 0 for name in LABEL_MAP.values()}
t0 = time.time()

ds = load_dataset("n7i5x9/driver-drowsiness-dataset", split="train", streaming=True)
ds = ds.shuffle(seed=42, buffer_size=5000)

seen = 0
for ex in ds:
    seen += 1
    label = ex["label"]
    class_name = LABEL_MAP.get(label)
    if class_name is not None and counts[class_name] < PER_CLASS:
        img = ex["image"].convert("RGB")
        out_path = os.path.join(OUT_DIR, class_name, f"{class_name}_{counts[class_name]:03d}.jpg")
        img.save(out_path, "JPEG")
        counts[class_name] += 1
        if sum(counts.values()) % 10 == 0:
            print(f"{sum(counts.values())} images saved (seen={seen}), {time.time()-t0:.1f}s elapsed, counts={counts}")
    if all(c >= PER_CLASS for c in counts.values()):
        break
    if seen > 20000:
        print("gave up after scanning 20000 examples")
        break

print("done", counts, f"{time.time()-t0:.1f}s, scanned {seen}")
