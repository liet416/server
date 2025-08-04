import json
import os

# Load configuration from config.json
config_file_path = os.path.join(os.path.dirname(__file__), 'config.json')
with open(config_file_path, 'r') as config_file_object:
    config_file = json.load(config_file_object)
