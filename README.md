# 🤖 Agentic Video Intelligence Platform

## 📌 Overview
**Agentic Video Intelligence** is an advanced AI-powered platform designed to transform video content, audio files, and recorded meetings into actionable insights. Leveraging state-of-the-art Agentic workflows, natural language processing (NLP), and Retrieval-Augmented Generation (RAG), this system automates transcription, summarization, and insight extraction, allowing users to intuitively converse with their media via a dynamic chat interface.

This project demonstrates strong capabilities in **Full-Stack AI Development**, **LLM Integration**, **Audio Processing Pipeline Engineering**, and **Retrieval-Augmented Generation (RAG)** architectures.

## 🚀 Key Features
- **Seamless Media Ingestion:** Process YouTube URLs or upload local audio/video files directly.
- **Robust Audio Processing Pipeline:** Automated downloading, WAV conversion, and intelligent chunking for handling large files (utilizing `yt-dlp` and `pydub`).
- **High-Accuracy Transcription:** Integrated with OpenAI's Whisper model and Groq's high-speed inference for lightning-fast, multi-language speech-to-text.
- **Agentic Insights Engine:** Automatically generates executive summaries, extracts key decisions, and outlines actionable items using Mistral AI.
- **Conversational RAG Interface:** A built-in chat engine powered by LangChain that enables users to "chat with their video," accurately querying the transcript for specific details.
- **Modern Web Interface:** A highly responsive, user-friendly frontend built with Streamlit, featuring real-time backend log streaming and dynamic status updates.

## 🛠️ Technology Stack & Keywords
* **Programming Languages:** Python
* **Frontend Framework:** Streamlit
* **AI / Large Language Models (LLMs):** LangChain, Mistral AI, Groq
* **Speech-to-Text (ASR):** OpenAI Whisper
* **Information Retrieval (RAG):** Vector Databases, Embeddings, Contextual Search
* **Audio Engineering:** `ffmpeg`, `yt-dlp`, `pydub`
* **Development Practices:** API Integration, Prompt Engineering, Asynchronous Processing, System Design

## 🏗️ System Architecture
1. **Input Stage:** Handles dynamic ingestion from URLs and local files securely.
2. **Preprocessing:** Audio extraction, channel standardization, and size-based chunking to bypass processing limits.
3. **Transcription:** Scalable text generation from audio chunks into a unified transcript.
4. **NLP Processing:** Context-aware summarization and programmatic insight generation (Action Items, Decisions, Questions).
5. **RAG Vectorization:** Text chunking and embedding generation mapping into a localized Vector Store.
6. **Frontend Presentation:** Real-time visibility into the pipeline, tabbed data presentation, and conversational UI.

## ⚙️ Installation & Setup

### 1. Clone the Repository
```bash
git clone <your-repo-url>
cd "Agentic Automation BackEnd"
```

### 2. Set Up Virtual Environment
```bash
python -m venv .venv
# On Windows
.venv\Scripts\activate
# On Mac/Linux
source .venv/bin/activate
```

### 3. Install Dependencies
```bash
pip install -r requirements.txt
```
*Note: Ensure `ffmpeg` is installed on your system and added to your PATH for core audio processing.*

### 4. Configure Environment Variables
Create a `.env` file in the root directory and add your API keys:
```env
GROQ_API_KEY="your_groq_api_key_here"
MISTRAL_API_KEY="your_mistral_api_key_here"
WHISPER_MODEL="small" # Options: tiny, base, small, medium, large
```

### 5. Run the Application
Launch the modern Streamlit frontend:
```bash
streamlit run app.py
```

## 💼 Why This Project Stands Out (For Hiring Managers)
This project is a strong reflection of production-ready AI engineering. It highlights:
- **System Design:** Architecting a complex, multi-stage pipeline that handles large unstructured data gracefully.
- **Advanced Problem Solving:** Addressing context-window limits in LLMs through audio chunking and RAG implementation.
- **Full-Stack Competency:** Delivering both a robust backend data pipeline and a polished, user-facing frontend.
- **Modern AI Tooling:** Practical, hands-on experience with the latest AI frameworks (LangChain, Whisper, Groq, Mistral) mirroring modern industry standards.

---
*Designed & Developed by [Your Name]*
