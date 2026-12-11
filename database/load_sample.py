"""Run the app once first, then from the source folder: python ../database/load_sample.py"""
import sqlite3
from pathlib import Path
db = sqlite3.connect("shop.db")
db.executescript((Path(__file__).parent / "sample_data.sql").read_text())
db.close()
print("Sample data loaded")
