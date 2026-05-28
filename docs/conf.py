import os
import sys

# Add project root to sys.path for autodoc or future extensions.
sys.path.insert(0, os.path.abspath(".."))

project = "AmbeRomM"
copyright = "2026, AmbeRomM"
release = "0.1"

extensions = []

templates_path = ["_templates"]
exclude_patterns = ["_build"]

master_doc = "index"

html_theme = "alabaster"
html_static_path = ["_static"]
