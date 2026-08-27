"""Convenience wrapper for apps/api/scripts/seed_demo.py."""
import runpy
from pathlib import Path
runpy.run_path(str(Path(__file__).resolve().parents[1] / "apps" / "api" / "scripts" / "seed_demo.py"), run_name="__main__")
