# Quick Fix for NLTK WordNet Error

The backend is failing because NLTK's wordnet resource is missing. Here's how to fix it:

## Solution: Download WordNet Manually

**Run this command in PowerShell (in the faculty-eval-backend directory):**

```powershell
python -m nltk.downloader wordnet punkt stopwords
```

Or use Python interactively:

```powershell
python
>>> import nltk
>>> nltk.download('wordnet')
>>> nltk.download('punkt')
>>> nltk.download('stopwords')
>>> exit()
```

## After Downloading

1. **Restart the backend server:**
   ```powershell
   cd faculty-eval-backend
   uvicorn main:app --reload --port 8000
   ```

2. **Verify it's working:**
   - Open http://127.0.0.1:8000/ in your browser
   - You should see: `{"status": "Backend running", "version": "1.0.0"}`

## Alternative: Use Python Interactive Mode

If the above doesn't work, try:

```powershell
python
```

Then paste this:
```python
import nltk
nltk.download('all', quiet=False)
```

This will download all NLTK data (takes a few minutes but ensures everything works).

