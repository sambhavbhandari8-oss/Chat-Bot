# sambhav.ai

A chatbot made with Python, Streamlit and Google Gemini.

## Step 1: Install Python
Download Python 3.10 or newer from https://www.python.org/downloads/
On Windows, tick **"Add python.exe to PATH"** during installation.

## Step 2: Unzip the project
Right-click `sambhav-ai.zip` > **Extract All**. Open the `sambhav-ai` folder
(the one that contains `app.py`).

## Step 3: Get a free Gemini API key
1. Go to https://aistudio.google.com/apikey
2. Sign in with Google and click **Create API key**.
3. Copy the key. Keep it private.

## Step 4: Open a terminal in the folder
- Windows: click the folder's address bar, type `cmd`, press Enter.
- Mac: right-click the folder > **New Terminal at Folder**.

## Step 5: Install and run
Windows:

    python -m venv .venv
    .venv\Scripts\activate
    pip install -r requirements.txt
    streamlit run app.py

Mac / Linux:

    python3 -m venv .venv
    source .venv/bin/activate
    pip install -r requirements.txt
    streamlit run app.py

The app opens at http://localhost:8501. Paste your key in the sidebar.
Press Ctrl+C in the terminal to stop it.

### Optional: save the key so you don't paste it every time
In the `.streamlit` folder, copy `secrets.toml.example`, rename the copy to
`secrets.toml` and put your key inside.

## Step 6: Put it online (free link like the one you shared)
1. Create a repository on https://github.com
2. Upload the project files. `app.py` and `requirements.txt` must be at the top level.
   Upload the `.streamlit/config.toml` file too (it holds the colours).
   **Never upload `secrets.toml`.**
3. Go to https://share.streamlit.io and sign in with GitHub.
4. Click **Create app**, choose your repository, set the main file to `app.py`.
5. Click **Deploy**.

To let visitors chat without their own key, open the app's **Settings > Secrets** and add:

    GEMINI_API_KEY = "your-key"

Note: every visitor then uses your free quota.

## Changing the look or name
- Name, tagline and suggestion buttons: top of `app.py`
- Colours: `.streamlit/config.toml` and the `<style>` block in `app.py`

## Problems?
| Message | Fix |
|---|---|
| `python` is not recognized | Reinstall Python and tick "Add to PATH", or use `py` |
| `streamlit` is not recognized | Activate `.venv` again (Step 5) |
| running scripts is disabled (PowerShell) | Use `cmd` instead |
| API key was rejected | Create a new key and paste it without spaces |
| Free usage limit reached | Wait, then try again |
| Model is not available | Google renames models; edit `MODELS` at the top of `app.py` |
