# 🎙️ Audio to Summary with LLM

Transcribe audio → Summarize → Generate insights using:
- Whisper (speech-to-text)
- BART (summarization)
- Llama 3.2 (text generation)

## 🚀 Quick Start

1. Clone repo:
```bash
git clone https://github.com/AbdelkaderHamdi/audio-to-summary-llm.git
cd audio-to-summary-llm
```

2. Install dependencies:
```bash
pip install -r requirements.txt
```

3. Login to Hugging Face (for gated models):
```python
from huggingface_hub import notebook_login
notebook_login()
```

4. Run `Smart_Meeting_Assistant.ipynb` in Google Colab or Jupyter.

## 📁 Structure
- `audio/` — input audio files
- `output/` — generated text files
- `Smart_Meeting_Assistant.ipynb` — main workflow

