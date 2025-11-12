# TradingAgents CLI Usage Guide

## Overview

The TradingAgents CLI provides two main commands for running financial analysis:

1. `analyze` - Interactive mode with prompts for all options
2. `run` - Command-line mode with all options specified as arguments

## Quick Start

### Interactive Mode

```bash
python -m cli.main analyze
```

### Command Line Mode

```bash
python -m cli.main run --ticker-symbol SPY --analytics-date today --analytics-team all --research-depth deep
```

## CLI Run Command Options

### Required Options

- `--ticker-symbol, -t`: Ticker symbol to analyze (e.g., SPY, NVDA, AAPL)

### Optional Options

#### Analysis Configuration

- `--analytics-date, -d`: Analysis date in YYYY-MM-DD format or 'today' (default: "today")
- `--analytics-team, -a`: Analytics team to use (default: "all")
  - Options: `market`, `social`, `news`, `fundamentals`, `all`
  - Multiple teams can be specified with commas: `market,news,fundamentals`
- `--research-depth, -r`: Research depth level (default: "medium")
  - Options: `shallow` (1 round), `medium` (3 rounds), `deep` (5 rounds)

#### LLM Configuration

- `--llm-provider, -p`: LLM provider (default: "openai")
  - Options: `openai`, `anthropic`, `google`, `openrouter`, `ollama`
- `--shallow-thinker, -s`: Quick-thinking LLM model name (auto-selected if not provided)
- `--deep-thinker, -e`: Deep-thinking LLM model name (auto-selected if not provided)

#### Advanced Configuration

- `--debug`: Enable debug mode (default: False)
- `--online-tools`: Enable online tools (default: True)
- `--max-debate-rounds`: Maximum debate rounds (default: based on research depth)
- `--max-risk-discuss-rounds`: Maximum risk discussion rounds (default: based on research depth)

## Examples

### Basic Usage

```bash
# Analyze SPY for today with all defaults
python -m cli.main run --ticker-symbol SPY

# Analyze NVDA for a specific date
python -m cli.main run --ticker-symbol NVDA --analytics-date 2024-05-10
```

### Custom Analytics Team

```bash
# Use only market and news analysts
python -m cli.main run --ticker-symbol AAPL --analytics-team market,news

# Use only fundamentals analyst
python -m cli.main run --ticker-symbol TSLA --analytics-team fundamentals
```

### Different Research Depths

```bash
# Quick analysis
python -m cli.main run --ticker-symbol SPY --research-depth shallow

# Comprehensive analysis
python -m cli.main run --ticker-symbol NVDA --research-depth deep
```

### Different LLM Providers

#### OpenAI

```bash
python -m cli.main run --ticker-symbol SPY --llm-provider openai --shallow-thinker gpt-5-mini-2025-08-07 --deep-thinker gpt-5-2025-08-07
```

#### Anthropic

```bash
python -m cli.main run --ticker-symbol AAPL --llm-provider anthropic --shallow-thinker claude-3-5-haiku-latest --deep-thinker claude-3-5-sonnet-latest
```

#### Google

```bash
python -m cli.main run --ticker-symbol NVDA --llm-provider google --shallow-thinker gemini-2.0-flash --deep-thinker gemini-2.0-flash
```

#### OpenRouter

```bash
python -m cli.main run --ticker-symbol TSLA --llm-provider openrouter --shallow-thinker meta-llama/llama-4-scout:free --deep-thinker deepseek/deepseek-chat-v3-0324:free
```

#### Ollama (Local)

```bash
python -m cli.main run --ticker-symbol SPY --llm-provider ollama --shallow-thinker llama3.1 --deep-thinker llama3.1
```

### Advanced Configuration

```bash
# Full custom configuration
python -m cli.main run \
  --ticker-symbol NVDA \
  --analytics-date 2024-05-10 \
  --analytics-team market,news,fundamentals \
  --research-depth deep \
  --llm-provider google \
  --shallow-thinker gemini-2.0-flash \
  --deep-thinker gemini-2.0-flash \
  --debug \
  --online-tools \
  --max-debate-rounds 5 \
  --max-risk-discuss-rounds 5
```

## Default Model Selections

If you don't specify `--shallow-thinker` or `--deep-thinker`, the CLI will automatically select appropriate models based on your LLM provider:

### OpenAI

- Shallow: `gpt-5-mini-2025-08-07`
- Deep: `gpt-5-2025-08-07`

### Anthropic

- Shallow: `claude-3-5-haiku-latest`
- Deep: `claude-3-5-sonnet-latest`

### Google

- Shallow: `gemini-2.0-flash`
- Deep: `gemini-2.0-flash`

### OpenRouter

- Shallow: `meta-llama/llama-4-scout:free`
- Deep: `deepseek/deepseek-chat-v3-0324:free`

### Ollama

- Shallow: `llama3.1`
- Deep: `llama3.1`

## Output

The CLI provides:

1. Real-time progress display showing agent status
2. Live message and tool call monitoring
3. Current analysis report updates
4. Complete final report with all team decisions
5. Log files saved to `results/{ticker}/{date}/` directory
6. Individual report files for each analysis section

## Error Handling

The CLI includes comprehensive error handling for:

- Invalid ticker symbols
- Invalid date formats
- Unknown analytics teams
- Invalid research depth values
- Missing required options
- LLM provider configuration issues

## Integration

You can easily integrate the CLI into scripts or other applications:

```python
import subprocess
import sys

def run_analysis(ticker, date="today", team="all", depth="medium"):
    cmd = [
        sys.executable, "-m", "cli.main", "run",
        "--ticker-symbol", ticker,
        "--analytics-date", date,
        "--analytics-team", team,
        "--research-depth", depth
    ]

    try:
        subprocess.run(cmd, check=True)
        return True
    except subprocess.CalledProcessError as e:
        print(f"Analysis failed: {e}")
        return False

# Usage
run_analysis("SPY", "2024-05-10", "market,news", "deep")
```
