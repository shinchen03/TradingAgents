#!/usr/bin/env python3
"""
Test script to demonstrate the new CLI run command functionality.
This script shows how the CLI parses arguments without actually running the analysis.
"""

import subprocess
import sys
import json


def test_cli_help():
    """Test the CLI help functionality."""
    print("=== Testing CLI Help ===")

    # Test main help
    print("\n1. Main CLI help:")
    try:
        result = subprocess.run([sys.executable, "-m", "cli.main", "--help"],
                                capture_output=True, text=True, check=True)
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        print(f"Stderr: {e.stderr}")

    # Test run command help
    print("\n2. Run command help:")
    try:
        result = subprocess.run([sys.executable, "-m", "cli.main", "run", "--help"],
                                capture_output=True, text=True, check=True)
        print(result.stdout)
    except subprocess.CalledProcessError as e:
        print(f"Error: {e}")
        print(f"Stderr: {e.stderr}")


def test_argument_parsing():
    """Test argument parsing with various combinations."""
    print("\n=== Testing Argument Parsing ===")

    test_cases = [
        {
            "name": "Basic usage",
            "args": ["--ticker-symbol", "SPY", "--analytics-date", "today"]
        },
        {
            "name": "Full configuration",
            "args": [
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
        },
        {
            "name": "Different LLM providers",
            "args": [
                "--ticker-symbol", "AAPL",
                "--analytics-team", "all",
                "--research-depth", "medium",
                "--llm-provider", "anthropic"
            ]
        },
        {
            "name": "Minimal analysis",
            "args": [
                "--ticker-symbol", "TSLA",
                "--analytics-team", "market",
                "--research-depth", "shallow",
                "--llm-provider", "openai"
            ]
        }
    ]

    for i, test_case in enumerate(test_cases, 1):
        print(f"\n{i}. {test_case['name']}:")
        print(
            f"   Command: python -m cli.main run {' '.join(test_case['args'])}")

        # Try to run the command (it will fail due to missing API key, but we can see argument parsing)
        try:
            result = subprocess.run([sys.executable, "-m", "cli.main", "run"] + test_case['args'],
                                    capture_output=True, text=True, timeout=10)

            if result.returncode == 0:
                print("   ✅ Success!")
            else:
                # Check if it failed due to missing API key (which means argument parsing worked)
                if "api_key" in result.stderr.lower() or "OPENAI_API_KEY" in result.stderr:
                    print(
                        "   ✅ Argument parsing successful (failed as expected due to missing API key)")
                else:
                    print(f"   ❌ Failed: {result.stderr}")

        except subprocess.TimeoutExpired:
            print("   ⏰ Timeout (analysis started but took too long)")
        except Exception as e:
            print(f"   ❌ Error: {e}")


def test_invalid_arguments():
    """Test error handling for invalid arguments."""
    print("\n=== Testing Invalid Arguments ===")

    invalid_cases = [
        {
            "name": "Missing required ticker symbol",
            "args": ["--analytics-date", "today"],
            "expected_error": "Missing argument"
        },
        {
            "name": "Invalid analytics team",
            "args": ["--ticker-symbol", "SPY", "--analytics-team", "invalid_team"],
            "expected_error": "Unknown analytics team"
        },
        {
            "name": "Invalid research depth",
            "args": ["--ticker-symbol", "SPY", "--research-depth", "invalid_depth"],
            "expected_error": "Invalid research depth"
        },
        {
            "name": "Invalid date format",
            "args": ["--ticker-symbol", "SPY", "--analytics-date", "invalid-date"],
            "expected_error": "Invalid date format"
        }
    ]

    for i, test_case in enumerate(invalid_cases, 1):
        print(f"\n{i}. {test_case['name']}:")
        print(
            f"   Command: python -m cli.main run {' '.join(test_case['args'])}")

        try:
            result = subprocess.run([sys.executable, "-m", "cli.main", "run"] + test_case['args'],
                                    capture_output=True, text=True)

            if result.returncode != 0:
                if test_case['expected_error'].lower() in result.stderr.lower():
                    print(
                        f"   ✅ Correctly caught error: {test_case['expected_error']}")
                else:
                    print(f"   ❌ Unexpected error: {result.stderr}")
            else:
                print("   ❌ Should have failed but didn't")

        except Exception as e:
            print(f"   ❌ Error: {e}")


def main():
    """Run all tests."""
    print("TradingAgents CLI Test Suite")
    print("=" * 50)

    test_cli_help()
    test_argument_parsing()
    test_invalid_arguments()

    print("\n" + "=" * 50)
    print("Test completed!")
    print("\nTo run actual analysis, you need to:")
    print("1. Set up API keys (OPENAI_API_KEY, ANTHROPIC_API_KEY, etc.)")
    print("2. Run: python -m cli.main run --ticker-symbol SPY --analytics-date today")


if __name__ == "__main__":
    main()
