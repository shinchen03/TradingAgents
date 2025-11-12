#!/usr/bin/env python3
"""
Test script for the debug logging system.
This script demonstrates the debug logging capabilities.
"""

import sys
import os
from pathlib import Path

# Add the project root to Python path
sys.path.insert(0, str(Path(__file__).parent))

from tradingagents.utils.debug_logger import debug_logger, DebugContext, log_agent_execution, log_tool_execution

def test_basic_logging():
    """Test basic logging functionality."""
    print("Testing basic debug logging...")
    
    debug_logger.info("Starting debug logging test")
    debug_logger.debug("This is a debug message")
    debug_logger.warning("This is a warning message")
    debug_logger.error("This is an error message")
    
    # Test context logging
    debug_logger.info("Testing context logging", 
                     ticker="SPY", 
                     analysis_date="2025-01-13",
                     debug_mode=True)
    
    print("Basic logging test completed")

def test_context_manager():
    """Test debug context manager."""
    print("Testing debug context manager...")
    
    with DebugContext("test_operation", ticker="SPY"):
        debug_logger.info("Inside context manager")
        debug_logger.debug("Processing data")
    
    print("Context manager test completed")

@log_agent_execution("TestAgent")
def test_agent_logging():
    """Test agent execution logging."""
    print("Testing agent execution logging...")
    
    debug_logger.info("Agent is processing", ticker="SPY")
    debug_logger.debug("Agent debug information")
    
    return "Agent completed successfully"

@log_tool_execution("test_tool")
def test_tool_logging():
    """Test tool execution logging."""
    print("Testing tool execution logging...")
    
    debug_logger.info("Tool is executing", tool_name="test_tool")
    debug_logger.debug("Tool debug information")
    
    return "Tool completed successfully"

def test_performance_logging():
    """Test performance logging."""
    print("Testing performance logging...")
    
    import time
    
    start_time = time.time()
    time.sleep(0.1)  # Simulate work
    duration = time.time() - start_time
    
    debug_logger.log_performance("test_operation", duration, 
                                ticker="SPY", 
                                operation_type="simulation")
    
    print("Performance logging test completed")

def test_decision_logging():
    """Test decision logging."""
    print("Testing decision logging...")
    
    debug_logger.log_decision("Test Decision", "BUY", 
                             "Strong bullish indicators detected",
                             ticker="SPY",
                             confidence=0.85)
    
    print("Decision logging test completed")

def test_exception_logging():
    """Test exception logging."""
    print("Testing exception logging...")
    
    try:
        # Simulate an error
        result = 1 / 0
    except Exception as e:
        debug_logger.log_exception(e, "Division by zero test", 
                                 ticker="SPY",
                                 operation="test_division")
    
    print("Exception logging test completed")

def main():
    """Run all debug logging tests."""
    print("="*60)
    print("TradingAgents Debug Logging Test")
    print("="*60)
    
    try:
        test_basic_logging()
        print()
        
        test_context_manager()
        print()
        
        test_agent_logging()
        print()
        
        test_tool_logging()
        print()
        
        test_performance_logging()
        print()
        
        test_decision_logging()
        print()
        
        test_exception_logging()
        print()
        
        print("="*60)
        print("All debug logging tests completed successfully!")
        print("Check the debug_logs/ directory for log files.")
        print("="*60)
        
    except Exception as e:
        print(f"Error during testing: {e}")
        return 1
    
    return 0

if __name__ == "__main__":
    sys.exit(main())





