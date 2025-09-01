#!/usr/bin/env python3
"""
Example script demonstrating the new CLI run command with various options.
"""

import subprocess
import sys


def run_cli_example():
    """Run an example analysis using the CLI run command."""

    # Example 1: Basic usage with defaults
    print("=== Example 1: Basic usage with defaults ===")
    cmd1 = [
        sys.executable, "-m", "cli.main", "run",
        "--ticker-symbol", "SPY",
        "--analytics-date", "today"
    ]

    # Example 2: Full custom configuration
    print("=== Example 2: Full custom configuration ===")
    cmd2 = [
        sys.executable, "-m", "cli.main", "run",
        "--ticker-symbol", "NVDA",
        "--analytics-date", "2024-05-10",
        "--analytics-team", "market,news,fundamentals",
        "--research-depth", "deep",
        "--llm-provider", "google",
        "--shallow-thinker", "gemini-2.0-flash",
        "--deep-thinker", "gemini-2.0-flash",
        "--debug",
        "--online-tools",
        "--max-debate-rounds", "5",
        "--max-risk-discuss-rounds", "5"
    ]

    # Example 3: Using different LLM providers
    print("=== Example 3: Using Anthropic ===")
    cmd3 = [
        sys.executable, "-m", "cli.main", "run",
        "--ticker-symbol", "AAPL",
        "--analytics-date", "today",
        "--analytics-team", "all",
        "--research-depth", "medium",
        "--llm-provider", "anthropic",
        "--shallow-thinker", "claude-3-5-haiku-latest",
        "--deep-thinker", "claude-3-5-sonnet-latest"
    ]

    # Example 4: Minimal analysis
    print("=== Example 4: Minimal analysis ===")
    cmd4 = [
        sys.executable, "-m", "cli.main", "run",
        "--ticker-symbol", "TSLA",
        "--analytics-date", "today",
        "--analytics-team", "market",
        "--research-depth", "shallow",
        "--llm-provider", "openai"
    ]

    examples = [
        ("Basic usage", cmd1),
        ("Full custom configuration", cmd2),
        ("Using Anthropic", cmd3),
        ("Minimal analysis", cmd4)
    ]

    for name, cmd in examples:
        print(f"\n{name}:")
        print(f"Command: {' '.join(cmd)}")
        print("-" * 50)

        # Uncomment the line below to actually run the command
        # try:
        #     subprocess.run(cmd, check=True)
        # except subprocess.CalledProcessError as e:
        #     print(f"Error running {name}: {e}")
        #     break


if __name__ == "__main__":
    run_cli_example()
