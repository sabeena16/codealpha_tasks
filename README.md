# 🌐 Language Translation Tool

**CodeAlpha Artificial Intelligence Internship — Task 1**

A clean, beginner-friendly Language Translation web application built with **Python**, **Streamlit**, and **`deep-translator`**.

---

## ✨ Features

- **Clean & Modern UI**: Intuitive Streamlit interface with a styled header, language selector, and clear output card.
- **Multiple Languages**: Supports **English, Tamil, Hindi, French, German, Spanish**, plus Arabic, Chinese (Simplified), Italian, Japanese, Korean, Malayalam, Portuguese, Russian, and Telugu.
- **Auto-Detect Source Language**: Automatically detects the input language or lets you choose one explicitly.
- **Swap Languages (`⇄`)**: Quickly swap source and target languages and reuse the translated output.
- **Copy Translation Button**: One-click **Copy Translation** button copies the translated text directly to your clipboard.
- **Robust Error Handling**: Handles empty inputs, character limits (5,000 characters), unsupported languages, rate limits, and network errors gracefully.

---

## 📁 Project Structure

```text
CodeAlpha_Language_Translation_Tool/
├── app.py                   # Streamlit UI, session state, and Copy button component
├── translator_service.py    # Language definitions, validation, and translation logic
├── tests/
│   ├── test_app.py          # Streamlit UI integration tests
│   └── test_translator.py   # Unit tests for validation, fallback, and error handling
├── requirements.txt         # Project dependencies
├── README.md                # Setup, usage, and testing guide
└── .gitignore               # Ignores virtual environments and Python cache files
```

---

## 🛠️ Installation & Setup

### 1. Prerequisites
- Python 3.9 or higher installed on your system.
- Active internet connection (used by `deep-translator` to fetch translations).

### 2. Create and Activate a Virtual Environment

**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**macOS / Linux:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```

---

## 🚀 Running the Application

Start the Streamlit development server:
```bash
python -m streamlit run app.py
```

Or on Windows without activating `.venv`:
```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Streamlit will open the app automatically in your browser (usually at `http://localhost:8501`).

---

## 🧪 Running Tests

Run the unit test suite using Python's built-in `unittest` module:
```bash
python -m unittest discover -s tests -v
```

---

## 📖 How to Use

1. Select the **Source Language** (or keep **Auto Detect**).
2. Select the **Target Language** (e.g., Tamil, Hindi, French, German, Spanish).
3. Enter or paste your text in the **Enter Text to Translate** box.
4. Click **Translate** to view the translated text.
5. Click **📋 Copy Translation** to copy the result to your clipboard.
