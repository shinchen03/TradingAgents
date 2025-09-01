from tradingagents.graph.trading_graph import TradingAgentsGraph
from tradingagents.default_config import DEFAULT_CONFIG
import subprocess
import sys


def main():
    """Main entry point that uses the CLI run command."""
    # Example usage of the CLI run command
    cmd = [
        sys.executable, "-m", "cli.main", "run",
        "--ticker-symbol", "NVDA",
        "--analytics-date", "2024-05-10",
        "--analytics-team", "all",
        "--research-depth", "deep",
        "--llm-provider", "google",
        "--debug"
    ]

    try:
        subprocess.run(cmd, check=True)
    except subprocess.CalledProcessError as e:
        print(f"Error running CLI command: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
