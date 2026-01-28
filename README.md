# LLM Comparison & Verification Tool

A professional-grade benchmarking platform to compare multiple Large Language Models (LLMs) simultaneously. Featuring a secondary "Judge" LLM to synthesize responses, identify hallucinations, and reach a consensus.

---

## Overview

The LLM Comparison & Verification Tool is a platform designed for AI researchers and power users to interact with multiple LLMs (OpenAI, Anthropic, Ollama, etc.) simultaneously. It focuses on comparative analysis and cross-verification through an automated Judge mechanism.

---

## Project Vision & Purpose

This project was developed as a technical showcase to demonstrate advanced full-stack development skills and the practical orchestration of Large Language Models. 

The core objectives are:
- **Architecture Showcase**: Demonstrating how to build a high-performance, asynchronous backend (FastAPI) integrated with a state-of-the-art frontend (Next.js 15).
- **Logical Foundation**: Exhibiting the logic behind parallel LLM execution and the "LLM-as-a-Judge" pattern for automated verification.
- **Extensibility**: Serving as a robust, production-ready base that can be further developed with features like RAG, custom agents, or deeper benchmarking metrics.
- **Full-Stack Proficiency**: Showcasing modern development workflows, containerization with Docker, and clean, minimalist UI/UX design.

---

## Technology Stack & Rationale

This project utilizes a modern, high-performance stack chosen for specific architectural benefits:

### Backend: FastAPI & Python 3.11
- Asynchronous Processing: Uses Python's `asyncio` and `httpx` to query multiple LLM providers in parallel.
- Pydantic Validation: Ensures strict data integrity for model configurations and API responses.

### Frontend: Next.js 15 & TypeScript
- App Router Architecture: Leverages the latest Next.js features for efficient routing.
- Client-Side Persistence: Uses `localStorage` to store model configurations and chat history safely in the browser.

### Deployment: Docker & Docker Compose
- Containerization: Ensures identical behavior across environments.
- Host Networking: Specifically configured to allow communication with local services (e.g., Ollama) via `host.docker.internal`.

---

## Key Features

- Parallel Execution: Query multiple LLMs at once and compare results in real-time.
- Automated Judge Analysis: High-level synthesis including Consensus and Contradiction detection.
- GitHub-Inspired UI: A clean, 3-column architecture (History | Chat/Results | Config).
- Flexible Model Management: Add, Edit, and Update custom endpoints or local instances.

---

## Quick Start

### 1. Launch
```powershell
docker-compose up --build
```
Access at:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000

### 2. Setting up Local Models (Ollama)
To use Ollama running on your Windows/Mac host:
1. Go to Settings in the UI.
2. Add a new model with provider `ollama` or `custom`.
3. Set the Endpoint URL to: `http://host.docker.internal:11434`

---

## Configuration & Security

### API Keys
Create a `.env` file in the `backend/` directory:
```env
OPENAI_API_KEY=your_key_here
ANTHROPIC_API_KEY=your_key_here
```

### Security Warning
- **Environment Variables**: Never commit your `.env` file to version control. A `.gitignore` has been included to prevent this.
- **CORS**: The current backend is configured with `allow_origins=["*"]` for development ease. For production deployment, restrict this to your specific domain.
- **Local Storage**: Model configurations and chat history are stored in your browser's local storage. Avoid using this on shared/public computers.

---

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## Author

**Yalçın Yaman**
- GitHub: [ylcnymn](https://github.com/ylcnymn)
- LinkedIn: [Yalçın Yaman](https://www.linkedin.com/in/yalcin-yaman/)

---
Built for the next generation of AI research.
