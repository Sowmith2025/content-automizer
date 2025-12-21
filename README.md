# ⚡ GenEZ: Autonomous Gen Z Marketing Agent

GenEZ is an AI-powered marketing assistant that researches trending topics and generates viral content (TikTok scripts, Email Campaigns) tailored to your product and audience.

## 🚀 Features
*   **Real-Time Trend Scouting**: Uses Google Search to find live trends, avoiding hallucinations.
*   **Video Storyboards**: *New!* Generates high-fidelity, scene-by-scene video timelines with visual/audio cues.
*   **Email Marketing**: Generates complete email campaigns with subject lines and CTAs.
*   **GenEZ UI**: A premium, dark-mode "Bento Grid" interface for maximum productivity.
*   **Human-in-the-Loop**: Review and edit trend reports before generating content.
*   **Powered by Gemini 2.5**: Uses the latest Google AI models for maximum speed and quality.

## 🛠️ Setup Guide

### 1. Prerequisites
*   Python 3.9+ installed.
*   A Google Cloud API Key (from [aistudio.google.com](https://aistudio.google.com/)).

### 2. Installation
Clone the repository:
```bash
git clone https://github.com/nidhishkonnoju/GenEZ.git
cd GenEZ
```

Install dependencies:
```bash
pip install -r requirements.txt
```

### 3. Note for New Users (Critical!) 🔑
For security reasons, the API Key is **NOT** included in the code. You must create it yourself.

1.  Create a file named `.env` in the root folder.
2.  Add your API Key inside it like this:
    ```env
    GOOGLE_API_KEY=AIzaSyYourKeyHere...
    ```

### 4. Run the App
Launch the dashboard:
```bash
streamlit run dashboard.py
```

## 🧠 Tech Stack
*   **Frontend**: Streamlit
*   **AI**: Google Gemini 2.5 Flash (via `google-genai` SDK)
*   **Search**: `googlesearch-python`
*   **Memory**: Shared Session State