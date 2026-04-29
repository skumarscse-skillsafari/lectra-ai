"""Fix NLTK data download - run this before starting the server"""
import nltk.downloader

print("Downloading NLTK resources...")
try:
    nltk.downloader.download('wordnet', quiet=True, halt_on_error=False)
    print("✓ WordNet downloaded")
except Exception as e:
    print(f"Error downloading wordnet: {e}")

try:
    nltk.downloader.download('punkt', quiet=True, halt_on_error=False)
    print("✓ Punkt downloaded")
except Exception as e:
    print(f"Error downloading punkt: {e}")

try:
    nltk.downloader.download('stopwords', quiet=True, halt_on_error=False)
    print("✓ Stopwords downloaded")
except Exception as e:
    print(f"Error downloading stopwords: {e}")

print("\nNLTK data setup complete!")

