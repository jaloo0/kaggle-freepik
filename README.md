# kaggle-freepik

Streamlit dashboard that runs a **2 × T4 GPU** Kaggle notebook from Streamlit Community Cloud.

Once `KAGGLE_USERNAME` and `KAGGLE_KEY` are added in Streamlit Secrets, the dashboard authenticates with Kaggle, pushes and starts the notebook with one click, checks its live status, and lets you download the generated outputs.

## Structure

```text
kaggle-freepik/
├── app.py                      # Streamlit Cloud dashboard
├── requirements.txt
└── kernel/
    ├── kernel-metadata.json    # id is rewritten by app.py from KAGGLE_USERNAME
    └── worker.py               # script run on Kaggle (edit from the dashboard)
```

## Deploy

1. On [share.streamlit.io](https://share.streamlit.io), click **New app** and pick this repo with `app.py` as the main file.
2. Open **App settings → Secrets** and paste:

   ```toml
   KAGGLE_USERNAME = "your_kaggle_username"
   KAGGLE_KEY = "your_kaggle_api_key"
   ```

3. Open the deployed app and click **Push & Start** (`NvidiaTeslaT4` = GPU T4 ×2).

Never commit `kaggle.json` or your API key to GitHub; keep them in Streamlit Secrets.
