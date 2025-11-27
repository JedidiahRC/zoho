import json
import os
import yaml

def compile_yaml_directory_to_json(yaml_dir, output_json):
    compiled = []
    for filename in os.listdir(yaml_dir):
        if filename.endswith(".yml") or filename.endswith(".yaml"):
            with open(os.path.join(yaml_dir, filename), "r", encoding="utf-8") as f:
                try:
                    data = yaml.safe_load(f)
                    if isinstance(data, list):
                        compiled.extend(data)
                    elif isinstance(data, dict):
                        compiled.append(data)
                except yaml.YAMLError as e:
                    print(f"Erreur YAML dans {filename}: {e}")
    with open(output_json, "w", encoding="utf-8") as f:
        json.dump(compiled, f, indent=2, ensure_ascii=False,default=str)

compile_yaml_directory_to_json("./yaml_files", "zoho_api_summary.json")
