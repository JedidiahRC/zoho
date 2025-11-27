import os
import yaml
import json
from collections import defaultdict

INPUT_FOLDER = "./yaml_files"
OUTPUT_FILE = "zoho_api_summary.json"

def deep_merge(target, source):
    for key, value in source.items():
        if isinstance(value, dict) and isinstance(target.get(key), dict):
            deep_merge(target[key], value)
        else:
            target[key] = value

def compile_yaml_directory_to_json(input_folder, output_file):
    compiled = defaultdict(dict)

    for root, _, files in os.walk(input_folder):
        for filename in files:
            if filename.endswith(".yaml") or filename.endswith(".yml"):
                path = os.path.join(root, filename)
                with open(path, "r", encoding="utf-8") as f:
                    data = yaml.safe_load(f)
                    if data:
                        deep_merge(compiled, data)

    with open(output_file, "w", encoding="utf-8") as f:
        json.dump(compiled, f, indent=2, ensure_ascii=False,default=str)

if __name__ == "__main__":
    compile_yaml_directory_to_json(INPUT_FOLDER, OUTPUT_FILE)
    print(f"✅ Fichier compilé en JSON : {OUTPUT_FILE}")
