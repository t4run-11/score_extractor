import pandas as pd
import json
import os


class Exporter:

    def __init__(self):
        self.records = []

    def add_record(self, timestamp, data):
        record = {
            "timestamp": round(timestamp, 2),
            "player": data.get("player"),
            "score": data.get("score")
        }
        self.records.append(record)

    def save_csv(self, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        df = pd.DataFrame(self.records)
        df.to_csv(output_path, index=False)

    def save_json(self, output_path):
        os.makedirs(os.path.dirname(output_path), exist_ok=True)
        with open(output_path, "w") as f:
            json.dump(self.records, f, indent=4)
