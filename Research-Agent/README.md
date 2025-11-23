# 🔬 Research Agent with Pydantic-AI

An intelligent, multi-source research agent built with Pydantic-AI that conducts thorough investigations and provides comprehensive, structured insights on any topic.

## 📋 Overview

The Research Agent is designed to investigate topics deeply by leveraging multiple research tools and providing structured, well-sourced findings. It uses AI-powered analysis combined with dedicated research tools to deliver high-quality research outputs with confidence assessments.

### Key Features

- **Multi-Source Research**: Gathers information from academic sources, news, and other authoritative outlets
- **Structured Output**: Returns findings in a standardized format with summary, key findings, sources, analysis, and confidence level
- **Logfire Instrumentation**: Built-in observability for tracking tool calls and errors
- **Async Processing**: Non-blocking async operations for efficient research queries
- **Interactive CLI**: User-friendly command-line interface with formatted output
- **Message History**: Maintains conversation context across multiple queries
- **Error Handling**: Comprehensive error handling with detailed logging

## 🚀 Quick Start

### Prerequisites

- Python 3.8 or higher
- OpenAI API key

### Installation

1. **Clone or download the project**

2. **Install dependencies**
   ```bash
   pip install pydantic-ai logfire python-dotenv httpx openai
   ```

3. **Authenticate with Logfire** (required for observability and logging)
   ```bash
   logfire auth
   ```
   This will open your browser to authenticate and link Logfire to your project.

4. **Create a `.env` file** in the project root:
   ```
   OPENAI_API_KEY=your_openai_api_key_here
   ```

5. **Run the agent**
   ```bash
   python main.py
   ```

## 📖 Usage

### Interactive Mode

Once the agent starts, you'll see a prompt:

```
🔬 Research Agent Initialized
============================================================
Commands: Ask research questions or type 'EXIT' to quit

📝 Your query: 
```

Simply type your research query and press Enter. The agent will process your request and return structured findings.

### Example Queries

```
📝 Your query: What are the latest developments in artificial intelligence?

📝 Your query: How does machine learning improve healthcare outcomes?

📝 Your query: What are the economic impacts of renewable energy?
```

### Exit

Type `EXIT` or `QUIT` to close the agent.

## 🛠️ Configuration

### Model Selection

The agent currently uses `gpt-4o-mini`. To change the model, modify the `model` variable:

```python
model = "gpt-4o-mini"  # Change to gpt-4, gpt-4-turbo, etc.
```

### Retry Logic

Adjust the number of retries for API calls:

```python
agent = Agent[None, ResearchOutput](
    model=model,
    system_prompt=system_prompt,
    retries=2  # Change this value
)
```

### Logfire Configuration

Logfire is automatically configured when the script runs. To view logs:

1. Visit [Logfire Dashboard](https://logfire.pydantic.dev)
2. Look for your project's logs and traces

## 🔧 Available Tools

### 1. `search_academic(query, num_results=5)`

Searches for peer-reviewed research and scholarly articles.

```python
search_academic("quantum computing applications")
```

**Returns**: Academic papers with titles, authors, publication year, URLs, and abstracts.

### 2. `search_news(query, num_results=5)`

Retrieves recent news and current information about a topic.

```python
search_news("latest AI breakthroughs")
```

**Returns**: News articles with headlines, sources, dates, URLs, and snippets.

### 3. `analyze_source(url, focus=None)`

Analyzes the content of a specific source document or webpage.

```python
analyze_source("https://example.com/research-paper", focus="methodology")
```

**Returns**: Detailed analysis with credibility scoring, key sections, and publication details.

### 4. `compare_data(topic, aspects=None)`

Compares and contrasts information across different sources and perspectives.

```python
compare_data("climate change", ["consensus", "recent_data", "expert_opinions"])
```

**Returns**: Comparative matrix showing agreements, differences, and source-specific insights.

## 📊 Output Format

The agent returns structured findings in the following format:

```
════════════════════════════════════════════════════════════
📊 RESEARCH FINDINGS
════════════════════════════════════════════════════════════

📋 Summary:
[Concise overview of research findings]

🎯 Confidence Level: HIGH

🔑 Key Findings:
   1. [Finding 1]
   2. [Finding 2]
   3. [Finding 3]
   4. [Finding 4]
   5. [Finding 5]

📚 Sources (5):
   • Source 1 URL
   • Source 2 URL
   • [...]

💡 Analysis:
[Detailed interpretation and synthesis of data]

════════════════════════════════════════════════════════════
```

### ResearchOutput Schema

```python
class ResearchOutput(BaseModel):
    summary: str              # Clear, actionable overview
    key_findings: List[str]   # 3-5 main discoveries
    sources: List[str]        # All references and URLs
    analysis: str             # Interpretation and synthesis
    confidence: str           # "high", "medium", or "low"
```

## 🧠 Research Methodology

The agent follows a structured research approach:

1. **Multi-Source Validation**: Cross-references information across at least 2 sources
2. **Source Prioritization**: Prioritizes authoritative and recent sources
3. **Query Decomposition**: Breaks complex topics into focused research queries
4. **Credibility Assessment**: Evaluates source credibility and potential bias
5. **Transparent Citation**: Documents all sources and citations explicitly
6. **Nuanced Analysis**: Provides balanced conclusions acknowledging knowledge gaps

## 📝 System Prompt

The agent operates under a comprehensive system prompt that guides its behavior:

- Conducts thorough multi-source research
- Identifies patterns, consensus, and disagreements
- Distinguishes between facts, interpretations, and expert opinions
- Assesses source credibility and freshness
- Provides transparent confidence assessments
- Highlights conflicting information

## 🔍 Logging and Observability

All tool calls are automatically logged via Logfire. You can monitor:

- Tool execution with parameters
- Error tracking
- Performance metrics
- Research flow visualization

Access logs through the Logfire dashboard to track:
- `search_academic` calls
- `search_news` calls
- `analyze_source` calls
- `compare_data` calls
- Error events

## 🐛 Error Handling

The agent includes comprehensive error handling:

- Validates user input
- Gracefully handles tool failures
- Provides informative error messages
- Logs errors for debugging
- Continues operation on non-critical failures

## 📦 Dependencies

| Package | Purpose |
|---------|---------|
| `pydantic-ai` | AI agent framework |
| `pydantic` | Data validation |
| `logfire` | Observability and logging |
| `python-dotenv` | Environment variable management |
| `httpx` | Async HTTP client |
| `openai` | LLM API integration |

## 🔐 Security

- API keys are stored in `.env` file (never commit this file)
- Add `.env` to your `.gitignore`:
  ```
  .env
  .env.local
  *.log
  ```

## 🎯 Best Practices

1. **Be Specific**: Provide detailed, specific queries for better results
2. **Monitor Logs**: Check Logfire for insights into agent behavior
3. **Review Sources**: Always review the sources cited in findings
4. **Cross-Validate**: For critical research, verify findings independently
5. **Handle Errors**: Read error messages carefully and adjust queries as needed

## 🚧 Limitations

- Tool results are currently simulated for demonstration (integrate with real APIs like arXiv, NewsAPI, etc.)
- Confidence levels are based on source type and agreement patterns
- Academic search requires integration with academic APIs in production
- News search requires NewsAPI or similar service integration

## 🔄 Production Deployment

For production use, integrate real data sources:

```python
# Examples of real APIs to integrate:
# - Academic: arXiv API, Semantic Scholar, PubMed
# - News: NewsAPI, GNews
# - Content: Beautiful Soup, Playwright for web scraping
# - LLMs: OpenAI, Claude, or other providers
```

## 📞 Support

For issues or questions:

1. Check the error logs in Logfire dashboard
2. Review the system prompt for agent behavior guidelines
3. Verify API keys are correctly configured
4. Ensure all dependencies are properly installed

## 📄 License

This project is provided as-is for research and educational purposes.

## 🎓 Learn More

- [Pydantic AI Documentation](https://ai.pydantic.dev)
- [Logfire Documentation](https://docs.pydantic.dev/logfire)
- [OpenAI API Reference](https://platform.openai.com/docs/api-reference)