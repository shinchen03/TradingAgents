# TradingAgents Debug Logging System

This document describes the comprehensive debug logging system added to TradingAgents to make debugging easier and more efficient.

## Overview

The debug logging system provides:
- **Structured logging** with different log levels and components
- **Real-time monitoring** of system execution
- **Interactive log viewer** with filtering and search capabilities
- **Performance tracking** and decision logging
- **Automated analysis debugging** with enhanced error reporting

## Components

### 1. Debug Logger Module (`tradingagents/utils/debug_logger.py`)

The core logging utility that provides:
- **Structured logging** with timestamps, levels, and context
- **Multiple log files** for different components (agents, tools, state changes)
- **Log rotation** to prevent disk space issues
- **Performance tracking** and decision logging
- **Exception handling** with full traceback logging

#### Key Features:
- **Log Levels**: DEBUG, INFO, WARNING, ERROR, CRITICAL
- **Context Logging**: Additional context information for each log entry
- **Decorators**: Easy-to-use decorators for function and agent logging
- **Performance Metrics**: Automatic timing and performance logging

### 2. Enhanced TradingAgentsGraph (`tradingagents/graph/trading_graph.py`)

Enhanced with comprehensive debug logging:
- **Initialization tracking** with detailed component setup
- **Execution flow logging** with timing information
- **State change tracking** throughout the analysis process
- **Error handling** with detailed error context
- **Performance monitoring** for each phase

### 3. CLI Debug Logging (`cli/main.py`)

Enhanced CLI with debug capabilities:
- **User selection logging** for configuration tracking
- **Analysis progress monitoring** with real-time updates
- **Error tracking** with detailed context
- **Performance metrics** for analysis duration

### 4. Automated Analysis Debugging (`automated_analysis.sh`)

Enhanced shell script with:
- **System status monitoring** (memory, disk, load)
- **Execution timing** and performance tracking
- **Error diagnosis** with common issue detection
- **Debug mode** for detailed logging
- **Environment validation** before execution

### 5. Debug Log Viewer (`debug_log_viewer.py`)

Interactive log analysis tool with:
- **Real-time monitoring** of log files
- **Filtering and search** capabilities
- **Statistical analysis** of log data
- **Error and warning detection**
- **Performance analysis**
- **Trading decision tracking**

## Usage

### 1. Basic Debug Logging

The debug logging is automatically enabled when running the system. Logs are written to the `debug_logs/` directory:

```bash
# View debug logs
./view_debug_logs.sh

# Interactive mode
./view_debug_logs.sh -i

# Show only errors
./view_debug_logs.sh -e

# Search for specific terms
./view_debug_logs.sh -s "SPY"

# Show performance logs
./view_debug_logs.sh -p
```

### 2. Automated Analysis with Debug Mode

Enable debug mode for automated analysis:

```bash
# Set debug mode environment variable
export DEBUG_MODE=true

# Run automated analysis with debug logging
./automated_analysis.sh SPY
```

### 3. Log File Structure

The system creates several specialized log files:

- **`trading_agents_debug.log`**: Main debug log with all system activity
- **`agent_execution.log`**: Agent-specific execution logs
- **`tool_execution.log`**: Tool call and execution logs
- **`state_changes.log`**: State transition logs
- **`automated_analysis_debug.log`**: Automated analysis debug logs

### 4. Log Viewer Features

#### Interactive Mode
```bash
./view_debug_logs.sh
```

Features:
- **File Selection**: Choose which log file to view
- **Filtering**: Filter by log level, search terms, time range
- **Statistics**: View log statistics and distributions
- **Real-time Monitoring**: Watch logs as they're written
- **Error Analysis**: Focus on errors and warnings
- **Performance Analysis**: View performance-related logs
- **Decision Tracking**: Monitor trading decisions

#### Command Line Mode
```bash
# Show errors only
./view_debug_logs.sh -e

# Search for specific content
./view_debug_logs.sh -s "analysis"

# Filter by log level
./view_debug_logs.sh -l ERROR

# Show performance logs
./view_debug_logs.sh -p

# Show statistics
./view_debug_logs.sh --stats
```

## Debug Log Examples

### 1. Agent Execution Log
```
2025-01-13 10:30:15 | INFO     | TradingAgents.Agents | AGENT_START | Market Analyst | Ticker: SPY | Context: analysis_date=2025-01-13
2025-01-13 10:30:16 | DEBUG    | TradingAgents.Agents | AGENT_END | Market Analyst | Ticker: SPY | Duration: 1.23s | Context: success=true
```

### 2. Tool Execution Log
```
2025-01-13 10:30:15 | INFO     | TradingAgents.Tools | TOOL_CALL | get_YFin_data | Args: {"ticker": "SPY"} | Duration: 0.45s | Context: success=true
```

### 3. Performance Log
```
2025-01-13 10:30:20 | INFO     | TradingAgents | PERFORMANCE | Graph propagation | Duration: 45.67s | Context: ticker=SPY, total_chunks=23
```

### 4. Decision Log
```
2025-01-13 10:30:25 | INFO     | TradingAgents | DECISION | Final Trade Decision | Decision: SELL | Reasoning: Bearish indicators | Context: ticker=SPY
```

## Troubleshooting

### Common Issues

1. **No Log Files Found**
   - Ensure the `debug_logs/` directory exists
   - Check file permissions
   - Verify the system is running with debug mode enabled

2. **Log Viewer Not Working**
   - Install the `rich` library: `pip install rich`
   - Check Python path and permissions
   - Ensure log files are readable

3. **Performance Issues**
   - Log rotation is enabled by default (10MB max file size)
   - Use `--max-lines` parameter to limit log loading
   - Monitor disk space usage

### Debug Mode Environment Variables

```bash
# Enable debug mode for automated analysis
export DEBUG_MODE=true

# Set log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
export LOG_LEVEL=DEBUG

# Set log directory
export LOG_DIR=/path/to/logs
```

## Best Practices

### 1. Log Analysis
- **Start with errors**: Use `-e` flag to focus on errors first
- **Use search**: Search for specific tickers or operations
- **Monitor performance**: Use `-p` flag to track performance issues
- **Check decisions**: Use `-d` flag to review trading decisions

### 2. Debug Mode Usage
- **Enable for troubleshooting**: Use debug mode when investigating issues
- **Monitor system resources**: Watch memory and disk usage
- **Review logs regularly**: Check logs after each analysis run

### 3. Log Maintenance
- **Log rotation**: Automatic rotation prevents disk space issues
- **Archive old logs**: Move old logs to archive storage
- **Monitor disk usage**: Keep an eye on log directory size

## Integration with Existing System

The debug logging system is designed to be:
- **Non-intrusive**: Minimal impact on system performance
- **Configurable**: Can be enabled/disabled as needed
- **Comprehensive**: Covers all major system components
- **User-friendly**: Easy to use tools for log analysis

The system automatically integrates with:
- **CLI interface**: Enhanced with debug logging
- **Automated analysis**: Debug mode for troubleshooting
- **Graph execution**: Detailed execution tracking
- **Agent interactions**: Complete agent communication logging

## Future Enhancements

Potential improvements:
- **Log aggregation**: Centralized log collection
- **Alerting**: Automatic error notifications
- **Metrics dashboard**: Real-time system monitoring
- **Log correlation**: Cross-component log analysis
- **Machine learning**: Automated issue detection

## Support

For issues with the debug logging system:
1. Check the log files in `debug_logs/` directory
2. Use the log viewer to analyze issues
3. Enable debug mode for detailed logging
4. Review system resources and permissions





