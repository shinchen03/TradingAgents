"""
Comprehensive Debug Logging Utility for TradingAgents

This module provides structured logging capabilities for debugging the trading agents system.
It includes different log levels, formatted output, and easy-to-use debugging functions.
"""

import logging
import logging.handlers
import json
import os
from datetime import datetime
from pathlib import Path
from typing import Dict, Any, Optional, List
from functools import wraps
import traceback
import sys


class DebugLogger:
    """Enhanced debug logger for TradingAgents system."""
    
    def __init__(self, 
                 log_dir: str = "debug_logs", 
                 log_level: str = "DEBUG",
                 enable_console: bool = True,
                 enable_file: bool = True,
                 max_file_size: int = 10 * 1024 * 1024,  # 10MB
                 backup_count: int = 5):
        """
        Initialize the debug logger.
        
        Args:
            log_dir: Directory to store log files
            log_level: Logging level (DEBUG, INFO, WARNING, ERROR, CRITICAL)
            enable_console: Whether to log to console
            enable_file: Whether to log to file
            max_file_size: Maximum size of log file before rotation
            backup_count: Number of backup files to keep
        """
        self.log_dir = Path(log_dir)
        self.log_dir.mkdir(parents=True, exist_ok=True)
        
        # Create logger
        self.logger = logging.getLogger('TradingAgents')
        self.logger.setLevel(getattr(logging, log_level.upper()))
        
        # Clear existing handlers
        self.logger.handlers.clear()
        
        # Create formatter
        formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(name)s | %(funcName)s:%(lineno)d | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        
        # Console handler
        if enable_console:
            console_handler = logging.StreamHandler(sys.stdout)
            console_handler.setFormatter(formatter)
            self.logger.addHandler(console_handler)
        
        # File handler with rotation
        if enable_file:
            file_handler = logging.handlers.RotatingFileHandler(
                self.log_dir / 'trading_agents_debug.log',
                maxBytes=max_file_size,
                backupCount=backup_count
            )
            file_handler.setFormatter(formatter)
            self.logger.addHandler(file_handler)
        
        # Specialized log files
        self._setup_specialized_loggers()
    
    def _setup_specialized_loggers(self):
        """Setup specialized loggers for different components."""
        # Agent execution logger
        self.agent_logger = logging.getLogger('TradingAgents.Agents')
        self.agent_logger.setLevel(logging.DEBUG)
        
        agent_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / 'agent_execution.log',
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=3
        )
        agent_formatter = logging.Formatter(
            '%(asctime)s | %(levelname)-8s | %(message)s',
            datefmt='%Y-%m-%d %H:%M:%S'
        )
        agent_handler.setFormatter(agent_formatter)
        self.agent_logger.addHandler(agent_handler)
        
        # Tool execution logger
        self.tool_logger = logging.getLogger('TradingAgents.Tools')
        self.tool_logger.setLevel(logging.DEBUG)
        
        tool_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / 'tool_execution.log',
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=3
        )
        tool_handler.setFormatter(agent_formatter)
        self.tool_logger.addHandler(tool_handler)
        
        # State changes logger
        self.state_logger = logging.getLogger('TradingAgents.State')
        self.state_logger.setLevel(logging.DEBUG)
        
        state_handler = logging.handlers.RotatingFileHandler(
            self.log_dir / 'state_changes.log',
            maxBytes=5 * 1024 * 1024,  # 5MB
            backupCount=3
        )
        state_handler.setFormatter(agent_formatter)
        self.state_logger.addHandler(state_handler)
    
    def debug(self, message: str, **kwargs):
        """Log debug message with optional context."""
        self._log_with_context(logging.DEBUG, message, **kwargs)
    
    def info(self, message: str, **kwargs):
        """Log info message with optional context."""
        self._log_with_context(logging.INFO, message, **kwargs)
    
    def warning(self, message: str, **kwargs):
        """Log warning message with optional context."""
        self._log_with_context(logging.WARNING, message, **kwargs)
    
    def error(self, message: str, **kwargs):
        """Log error message with optional context."""
        self._log_with_context(logging.ERROR, message, **kwargs)
    
    def critical(self, message: str, **kwargs):
        """Log critical message with optional context."""
        self._log_with_context(logging.CRITICAL, message, **kwargs)
    
    def _log_with_context(self, level: int, message: str, **kwargs):
        """Log message with additional context."""
        if kwargs:
            context = " | ".join([f"{k}={v}" for k, v in kwargs.items()])
            message = f"{message} | Context: {context}"
        
        self.logger.log(level, message)
    
    def log_agent_start(self, agent_name: str, ticker: str, **kwargs):
        """Log when an agent starts execution."""
        self.agent_logger.info(f"AGENT_START | {agent_name} | Ticker: {ticker} | {self._format_kwargs(kwargs)}")
    
    def log_agent_end(self, agent_name: str, ticker: str, duration: float, **kwargs):
        """Log when an agent completes execution."""
        self.agent_logger.info(f"AGENT_END | {agent_name} | Ticker: {ticker} | Duration: {duration:.2f}s | {self._format_kwargs(kwargs)}")
    
    def log_tool_call(self, tool_name: str, args: Dict[str, Any], result: Any = None, duration: float = None, **kwargs):
        """Log tool execution."""
        log_msg = f"TOOL_CALL | {tool_name} | Args: {json.dumps(args, default=str)}"
        if result is not None:
            log_msg += f" | Result: {str(result)[:200]}..."  # Truncate long results
        if duration is not None:
            log_msg += f" | Duration: {duration:.2f}s"
        log_msg += f" | {self._format_kwargs(kwargs)}"
        
        self.tool_logger.info(log_msg)
    
    def log_state_change(self, state_key: str, old_value: Any, new_value: Any, **kwargs):
        """Log state changes."""
        self.state_logger.info(f"STATE_CHANGE | {state_key} | Old: {str(old_value)[:100]} | New: {str(new_value)[:100]} | {self._format_kwargs(kwargs)}")
    
    def log_exception(self, exception: Exception, context: str = "", **kwargs):
        """Log exceptions with full traceback."""
        tb = traceback.format_exc()
        self.logger.error(f"EXCEPTION | {context} | {str(exception)} | Traceback: {tb} | {self._format_kwargs(kwargs)}")
    
    def log_performance(self, operation: str, duration: float, **kwargs):
        """Log performance metrics."""
        self.logger.info(f"PERFORMANCE | {operation} | Duration: {duration:.2f}s | {self._format_kwargs(kwargs)}")
    
    def log_decision(self, decision_type: str, decision: str, reasoning: str = "", **kwargs):
        """Log trading decisions."""
        self.logger.info(f"DECISION | {decision_type} | Decision: {decision} | Reasoning: {reasoning} | {self._format_kwargs(kwargs)}")
    
    def _format_kwargs(self, kwargs: Dict[str, Any]) -> str:
        """Format keyword arguments for logging."""
        if not kwargs:
            return ""
        return " | ".join([f"{k}={str(v)[:50]}" for k, v in kwargs.items()])
    
    def save_debug_state(self, state: Dict[str, Any], filename: str = None):
        """Save debug state to JSON file."""
        if filename is None:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"debug_state_{timestamp}.json"
        
        filepath = self.log_dir / filename
        with open(filepath, 'w') as f:
            json.dump(state, f, indent=2, default=str)
        
        self.logger.info(f"Debug state saved to {filepath}")
        return filepath


# Global debug logger instance
debug_logger = DebugLogger()


def debug_logger_decorator(func):
    """Decorator to add debug logging to functions."""
    @wraps(func)
    def wrapper(*args, **kwargs):
        func_name = func.__name__
        debug_logger.debug(f"Entering {func_name}", args=len(args), kwargs=list(kwargs.keys()))
        
        start_time = datetime.now()
        try:
            result = func(*args, **kwargs)
            duration = (datetime.now() - start_time).total_seconds()
            debug_logger.debug(f"Exiting {func_name}", duration=duration, success=True)
            return result
        except Exception as e:
            duration = (datetime.now() - start_time).total_seconds()
            debug_logger.log_exception(e, f"Error in {func_name}", duration=duration)
            raise
    
    return wrapper


def log_agent_execution(agent_name: str):
    """Decorator to log agent execution."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            # Extract ticker from args if available
            ticker = "unknown"
            if args and hasattr(args[0], 'ticker'):
                ticker = args[0].ticker
            elif len(args) > 1:
                ticker = str(args[1])  # Usually the second argument
            
            debug_logger.log_agent_start(agent_name, ticker)
            start_time = datetime.now()
            
            try:
                result = func(*args, **kwargs)
                duration = (datetime.now() - start_time).total_seconds()
                debug_logger.log_agent_end(agent_name, ticker, duration)
                return result
            except Exception as e:
                duration = (datetime.now() - start_time).total_seconds()
                debug_logger.log_exception(e, f"Error in {agent_name}", ticker=ticker, duration=duration)
                raise
        
        return wrapper
    return decorator


def log_tool_execution(tool_name: str):
    """Decorator to log tool execution."""
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            debug_logger.log_tool_call(tool_name, kwargs)
            start_time = datetime.now()
            
            try:
                result = func(*args, **kwargs)
                duration = (datetime.now() - start_time).total_seconds()
                debug_logger.log_tool_call(tool_name, kwargs, result, duration)
                return result
            except Exception as e:
                duration = (datetime.now() - start_time).total_seconds()
                debug_logger.log_exception(e, f"Error in tool {tool_name}", duration=duration)
                raise
        
        return wrapper
    return decorator


class DebugContext:
    """Context manager for debug logging."""
    
    def __init__(self, operation: str, **context):
        self.operation = operation
        self.context = context
        self.start_time = None
    
    def __enter__(self):
        self.start_time = datetime.now()
        debug_logger.debug(f"Starting {self.operation}", **self.context)
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        duration = (datetime.now() - self.start_time).total_seconds()
        if exc_type is None:
            debug_logger.debug(f"Completed {self.operation}", duration=duration, **self.context)
        else:
            debug_logger.log_exception(exc_val, f"Error in {self.operation}", duration=duration, **self.context)


# Convenience functions
def log_debug(message: str, **kwargs):
    """Log debug message."""
    debug_logger.debug(message, **kwargs)


def log_info(message: str, **kwargs):
    """Log info message."""
    debug_logger.info(message, **kwargs)


def log_warning(message: str, **kwargs):
    """Log warning message."""
    debug_logger.warning(message, **kwargs)


def log_error(message: str, **kwargs):
    """Log error message."""
    debug_logger.error(message, **kwargs)


def log_critical(message: str, **kwargs):
    """Log critical message."""
    debug_logger.critical(message, **kwargs)
