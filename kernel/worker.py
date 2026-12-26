import subprocess
from pathlib import Path

print("=== Checking GPUs ===")
print(subprocess.getoutput("nvidia-smi"))

out_file = Path("/kaggle/working/status.txt")
out_file.write_text("Kaggle 2xT4 worker completed successfully.\n")
print(f"Saved {out_file}")
