# 🚀 **Clara AI Automation Pipeline**

A blazing-fast, purely offline **automation pipeline** specifically engineered to process unstructured client conversations (such as demo calls and follow-up onboarding chats) into highly structured AI voice agent configurations.

Engineered for localized execution, this pipeline relies beautifully on a robust, heavily-tuned Python Regular Expression engine. It guarantees deterministic, zero-cost data extraction without requiring external API keys, internet connectivity, or cloud processing.

---

## 📘 Table of Contents

- [Overview](#-overview)
- [Key Features](#-key-features)
- [Architecture Diagram](#-architecture-diagram)
- [Developer Setup Guide](#-developer-setup-guide)
- [Execution Commands](#-execution-commands)
- [Contributor](#-contributor)

---

## 🌐 Overview

The **Clara AI Pipeline** executes extractions across distinct phases sequentially:

- **Pipeline A (Demo Phase):** Parses raw demo call transcripts to build a foundational **Version 1** account and agent specification.
- **Pipeline B (Onboarding Phase):** Integrates separate text chat updates dynamically upon the V1 baseline, establishing a newly tuned **Version 2** specification alongside a precise `changelog.json`.

---

## ✨ Key Features

### 🔧 Rule-Based Extraction Engine

- Highly structured Pydantic schemas enforce robust JSON generation.
- Automatically handles data extraction via tight Regex sequences.
- Accurately identifies complex trade services, phrase-based routing networks, and isolated CRMs locally.

### 🧰 Zero External Dependencies

- Operates 100% offline with zero API calls.
- No API keys, no rate limits, and zero risk of hallucination.

### ⏸ Modularity & Traceability

- Pipeline components can be run explicitly by target `account_id` or auto-incremented dynamically.
- `DeepDiff` engine generates robust precise changelogs highlighting exactly what data was updated between phases.

---

Here is the same section rewritten in **Markdown without Mermaid**, using a clean ASCII diagram that renders correctly in any README.

## 🧩 Architecture Diagram

```text
        +----------------------+
        |  Raw Text / Chat     |
        |        Data          |
        +----------------------+
                   |
                   v
          +----------------+
          | Pipeline A     |
          | Demo           |
          +----------------+
                   |
                   v
          +----------------+
          |   V1 Config    |
          +----------------+
                   |
                   v
          +----------------------+
          | Pipeline B           |
          | Onboarding           |
          +----------------------+
                   |
                   v
          +---------------------------+
          | V2 Config & Changelog     |
          +---------------------------+
```

---

## 🧑‍💻 Developer Setup Guide

### 1️⃣ Clone repo

```bash
git clone https://github.com/aniborra5757/Clara-AI.git
cd Clara-AI
```

### 2️⃣ Backend setup

```bash
# Create and activate virtual environment
python -m venv .venv

# Windows
.venv\Scripts\activate
# Mac/Linux
source .venv/bin/activate

# Install dependencies from requirements.txt:
pip install -r requirements.txt
```

---

## 📡 Execution Commands

### ▶ Pipeline A (Demo Extraction Phase)

**Run to extract the V1 Baseline from raw transcript data:**

```powershell
python scripts/pipeline_a_demo.py --input "data/Demo.json" --account_id "bens_electrical"
```

### ▶ Pipeline B (Onboarding Modification Phase)

**Run to deeply merge an onboarding chat log and output the V2 Config + Changelog:**

```powershell
python scripts/pipeline_b_onboarding.py --input "data/Onboarding.txt" --account_id "bens_electrical"
```

_Note: Files will natively generate within the `outputs/accounts/[account_id]/` structure respectively._

---

## 👤 Contributor

**aniborra5757**

[![GitHub](https://img.shields.io/badge/GitHub-black?logo=github)](https://github.com/aniborra5757)

---
