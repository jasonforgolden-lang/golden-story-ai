# 🌟 Golden Story AI

> **AI-powered Creative Storytelling & Narrative Intelligence System**

[![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)](https://python.org)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Multi-AI](https://img.shields.io/badge/AI-Gemini%20%7C%20Claude%20%7C%20GPT-green)](https://github.com)
[![GitHub Actions](https://github.com/YOUR_USERNAME/golden-story-ai/actions/workflows/ci.yml/badge.svg)](https://github.com/YOUR_USERNAME/golden-story-ai/actions)

Golden Story AI is an autonomous multi-AI storytelling agent that generates compelling brand narratives, content scripts, and creative copy — powered by a self-routing intelligence layer that automatically selects the best AI model for each task.

---

## ✨ Features

| Feature | Description |
|---------|-------------|
| 🧠 **Multi-AI Router** | Auto-selects Gemini / Claude / GPT based on task type |
| 📖 **Brand Narrative** | Generates complete brand stories with emotional arcs |
| 🎬 **Script Writing** | YouTube, Reels, and ad scripts with hook optimization |
| 🔄 **System Health** | Real-time self-check and auto-update capabilities |
| 📊 **Analytics** | Story performance scoring and A/B variant generation |
| 🌐 **Multilingual** | Korean / English bilingual output support |

---

## 🚀 Quick Start

### 1. Clone & Install

```bash
git clone https://github.com/YOUR_USERNAME/golden-story-ai.git
cd golden-story-ai
pip install -r requirements.txt
```

### 2. Configure API Keys

```bash
cp .env.example .env
# Edit .env and add your API keys
```

### 3. Run

```bash
# Interactive mode
python main.py

# Generate a brand story
python main.py --skill brand_narrative --topic "AI productivity app"

# Check system health
python main.py --skill check_system

# YouTube script
python main.py --skill script_writing --topic "How to 10x your productivity" --duration 60
```

---

## 📁 Project Structure

```
golden-story-ai/
├── golden_story/
│   ├── core.py              # Main AI engine & router
│   ├── router.py            # Multi-AI provider routing
│   ├── skills/
│   │   ├── brand_narrative.py   # Brand story generation
│   │   ├── script_writing.py    # Video script creation
│   │   ├── copywriting.py       # Ad copy & CTA writing
│   │   ├── check_system.py      # System health check
│   │   └── update_system.py     # Auto-update & optimization
│   └── prompts/
│       └── golden_story.md      # Master persona prompt
├── config/
│   ├── config.example.json      # Configuration template
│   └── models.json              # AI model catalog
├── examples/
│   ├── basic_story.py
│   └── multi_skill_demo.py
├── tests/
│   └── test_core.py
├── docs/
│   └── API.md
├── .github/workflows/ci.yml
├── .env.example
├── requirements.txt
└── main.py
```

---

## ⚙️ Configuration

Edit `.env`:

```env
# AI Provider Keys (at least one required)
GEMINI_API_KEY=your_gemini_key_here
ANTHROPIC_API_KEY=your_claude_key_here
OPENAI_API_KEY=your_openai_key_here

# Optional providers
GROQ_API_KEY=your_groq_key_here
OPENROUTER_API_KEY=your_openrouter_key_here

# Settings
DEFAULT_LANGUAGE=ko          # ko | en
DEFAULT_PROVIDER=auto        # auto | gemini | claude | openai
LOG_LEVEL=INFO
```

---

## 🧠 AI Routing Logic

```
User Request
     │
     ▼
┌─────────────────┐
│  Task Analyzer  │  ← Detects: creative / analytical / code
└────────┬────────┘
         │
    ┌────┴─────┐
    ▼          ▼
 Gemini     Claude        ← Auto-selected by task type
 (creative) (writing)
    │          │
    └────┬─────┘
         ▼
   ┌───────────┐
   │  Groq /   │          ← Fallback if primary fails
   │ OpenRouter│
   └───────────┘
```

---

## 📖 Skills Reference

| Skill | Command | Description |
|-------|---------|-------------|
| `brand_narrative` | `--skill brand_narrative` | Full brand story with emotional arc |
| `script_writing` | `--skill script_writing` | YouTube/Reels/Ad scripts |
| `copywriting` | `--skill copywriting` | Headlines, CTAs, ad copy (A/B/C variants) |
| `check_system` | `--skill check_system` | System health report |
| `update_system` | `--skill update_system` | Optimization recommendations |

---

## 🤝 Contributing

1. Fork the repository
2. Create your feature branch: `git checkout -b feature/amazing-skill`
3. Commit your changes: `git commit -m 'Add amazing skill'`
4. Push to the branch: `git push origin feature/amazing-skill`
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License — see the [LICENSE](LICENSE) file for details.

---

## 🌟 Made with Golden Story AI

> *"Stories are the most powerful force in the universe. They change minds, move hearts, and build brands."*
