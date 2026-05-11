# Smart Research Assistant

A powerful AI-powered research assistant built with LangChain and Streamlit.

Search comprehensive information about anyone — including Wikipedia profiles, social media links, latest news, and official websites — using a single query.

---

## Features

- **Wikipedia Information**  
  Retrieve biographies, life stories, and background information.

- **Wikipedia URL Finder**  
  Get direct links to Wikipedia pages instantly.

- **Social Media Search**  
  Find Twitter, Instagram, and LinkedIn profiles.

- **Latest News Search**  
  Search for recent updates and developments.

- **Official Website Detection**  
  Discover personal or company official websites.

- **Multi-language Support**  
  Supports both English and Traditional Chinese (繁體中文).

- **Automatic Tool Selection**  
  LangChain agent intelligently selects the appropriate tool.

- **Chat History Support**  
  Save and manage previous conversations.

- **Fast & Stable Execution**  
  Manual control flow prevents infinite agent loops.

---

## Technology Stack

| Component | Technology |
|---|---|
| Frontend | Streamlit |
| AI Framework | LangChain 0.3.0 |
| LLM | OpenAI GPT (`gpt-4o-mini`) |
| Wikipedia Integration | Wikipedia API |
| Web Search Engine | Tavily Search |
| Environment Management | Python-dotenv |

---

## Prerequisites

Before getting started, ensure you have:

- Python 3.8+
- OpenAI API Key
- Tavily API Key
- (Optional) LangSmith API Key for tracing/debugging

---

## Installation

### 1. Clone the Repository

```bash
git clone https://github.com/xhhse/wiki-social-researcher.git
cd smart-research-assistant
```

---

### 2. Create a Virtual Environment (Recommended)

#### macOS / Linux

```bash
python -m venv venv
source venv/bin/activate
```

#### Windows

```bash
python -m venv venv
venv\Scripts\activate
```

---

### 3. Install Dependencies

#### Install from `requirements.txt`

```bash
pip install -r requirements.txt
```

#### Or Install Manually

```bash
pip install streamlit langchain==0.3.0 langchain-core==0.3.0 langchain-openai==0.3.0 wikipedia tavily-python python-dotenv
```

---

## Configuration

### 1. Create `.env` File

Create a `.env` file in the project root directory:

```env
OPENAI_API_KEY=sk-proj-your-openai-key
LANGCHAIN_API_KEY=lsv2_pt-your-langsmith-key
LANGCHAIN_TRACING_V2=true
TAVILY_API_KEY=tvy-your-tavily-key
```

---

### 2. Configure Wikipedia User-Agent

Open `smart_research_assistant.py` and update the User-Agent string with your email:

```python
wikipedia.set_user_agent("SmartResearchAssistant/1.0 (your-email@example.com)")
```

> Important: Wikipedia requires a valid User-Agent with contact information.

---

## Usage

### 1. Start the Application

```bash
streamlit run smart_research_assistant.py
```

---

### 2. Open the Web Interface

Visit:

```text
http://localhost:8501
```

---

### 3. Example Queries

| English Query | 中文查詢 |
|---|---|
| Tell me about Albert Einstein. | 查找愛因斯坦的生平資料。 |
| Get Elon Musk's Wikipedia URL. | 給我馬斯克的維基百科網址。 |
| Find Elon Musk's Twitter link. | 找馬斯克的 Twitter 連結。 |
| What is the latest news about Tesla? | Tesla 的最新新聞是什麼？ |
| Find the official website of Apple Inc. | 找 Apple Inc. 的官方網站。 |

---

## Project Structure

```text
smart-research-assistant/
├── smart_research_assistant.py  # Main application
├── .env                         # Environment variables (DO NOT COMMIT)
├── .gitignore                   # Git ignore rules
├── requirements.txt             # Python dependencies
├── README.md                    # Project documentation
└── venv/                        # Virtual environment (optional)
```

---

## How It Works

```text
┌─────────────────────────────────────────────────────────────┐
│                        User Query                           │
│             "Find Elon Musk's Twitter link"                 │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                  Step 1: Tool Decision                      │
│    LLM analyzes the query and selects the proper tool       │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                 Step 2: Tool Execution                      │
│      Tavily API performs the web search request             │
└────────────────────────────┬────────────────────────────────┘
                             │
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                  Step 3: Final Response                     │
│       LLM formats and returns the final answer              │
└─────────────────────────────────────────────────────────────┘
```

---

## Troubleshooting

### Common Issues

| Issue | Solution |
|---|---|
| `ImportError: No module named 'tavily'` | Run `pip install tavily-python` |
| Wikipedia API returned invalid JSON | Check your internet connection or update User-Agent |
| `TAVILY_API_KEY not found` | Verify `.env` file and API key |
| Agent stopped due to iteration limit | Expected behavior due to manual control flow |
| Streamlit port already in use | Run `streamlit run smart_research_assistant.py --server.port 8502` |

---

## Getting API Keys

- OpenAI → https://platform.openai.com/api-keys
- LangSmith → https://smith.langchain.com
- Tavily → https://tavily.com

---

## API Reference

### Environment Variables

| Variable | Required | Description |
|---|---|---|
| `OPENAI_API_KEY` | Yes | OpenAI API key |
| `LANGCHAIN_API_KEY` | No | LangSmith tracing key |
| `LANGCHAIN_TRACING_V2` | No | Enable LangSmith tracing |
| `TAVILY_API_KEY` | Yes | Tavily Search API key |

---

## License

This project is licensed under the MIT License.

See the `LICENSE` file for more information.

---

## Acknowledgments

- LangChain — AI application framework
- Streamlit — Interactive web framework
- Wikipedia API — Knowledge source
- Tavily — Search engine provider
- OpenAI — Large language model provider

---

## Support

If you encounter issues or have questions:

1. Review the Troubleshooting section
2. Open an issue on GitHub
3. Contact the project maintainer