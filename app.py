import json
import os
import subprocess
from pathlib import Path
import streamlit as st

st.set_page_config(page_title="Kaggle 2×T4 Cloud Runner", layout="centered")
st.title("🚀 Kaggle 2×T4 Cloud Dashboard")

KERNEL_DIR = Path("kernel")
META_PATH = KERNEL_DIR / "kernel-metadata.json"
OUT_DIR = Path("outputs")


def setup_kaggle_auth():
    if "KAGGLE_USERNAME" not in st.secrets or "KAGGLE_KEY" not in st.secrets:
        st.error(
            "Missing secrets. Add `KAGGLE_USERNAME` and `KAGGLE_KEY` in "
            "Streamlit Cloud → Settings → Secrets."
        )
        st.stop()

    username = st.secrets["KAGGLE_USERNAME"]
    key = st.secrets["KAGGLE_KEY"]

    # Set env vars and ~/.kaggle/kaggle.json for full CLI compatibility
    os.environ["KAGGLE_USERNAME"] = username
    os.environ["KAGGLE_KEY"] = key

    kaggle_dir = Path.home() / ".kaggle"
    kaggle_dir.mkdir(parents=True, exist_ok=True)
    kaggle_json = kaggle_dir / "kaggle.json"
    kaggle_json.write_text(json.dumps({"username": username, "key": key}))
    kaggle_json.chmod(0o600)
    return username


def run_cmd(cmd):
    result = subprocess.run(cmd, capture_output=True, text=True)
    return result.returncode, result.stdout.strip(), result.stderr.strip()


username = setup_kaggle_auth()
st.success(f"Connected to Kaggle as **{username}**")

slug = st.text_input("Kernel slug (URL name)", value="t4-asset-worker")
accelerator = st.selectbox(
    "Accelerator",
    ["NvidiaTeslaT4", "TpuV5E8"],
    index=0,
    help="NvidiaTeslaT4 = GPU T4 ×2 on Kaggle.",
)
kernel_id = f"{username}/{slug}"

col1, col2, col3 = st.columns(3)

if col1.button("▶️ Push & Start", use_container_width=True):
    # Sync metadata with current username & slug
    meta = json.loads(META_PATH.read_text())
    meta["id"] = kernel_id
    meta["title"] = slug.replace("-", " ").title()
    META_PATH.write_text(json.dumps(meta, indent=2))

    with st.spinner("Pushing to Kaggle and starting run..."):
        code, out, err = run_cmd(
            ["kaggle", "kernels", "push", "-p", str(KERNEL_DIR), "--accelerator", accelerator]
        )
    if code == 0:
        st.success(f"Pushed and started: `https://www.kaggle.com/code/{kernel_id}`")
        if out:
            st.code(out)
    else:
        st.error(err or out)

if col2.button("🔄 Check Status", use_container_width=True):
    code, out, err = run_cmd(["kaggle", "kernels", "status", kernel_id])
    st.info(out if code == 0 else (err or "Failed to fetch status"))

if col3.button("📥 Fetch Outputs", use_container_width=True):
    OUT_DIR.mkdir(exist_ok=True)
    with st.spinner("Downloading kernel outputs..."):
        code, out, err = run_cmd(
            ["kaggle", "kernels", "output", kernel_id, "-p", str(OUT_DIR)]
        )
    if code == 0:
        st.success("Outputs downloaded!")
        st.code(out or "Done.")
        for file in sorted(OUT_DIR.iterdir()):
            if file.is_file():
                st.download_button(
                    label=f"Download {file.name}",
                    data=file.read_bytes(),
                    file_name=file.name,
                )
    else:
        st.error(err or out)

st.divider()
st.subheader("Edit `kernel/worker.py` (pushed on next click)")
worker_path = KERNEL_DIR / "worker.py"
edited_code = st.text_area(
    "Worker Script",
    value=worker_path.read_text(),
    height=260,
)
if st.button("💾 Save Script Locally"):
    worker_path.write_text(edited_code)
    st.success("Saved. Click **Push & Start** to run the updated version on Kaggle.")
