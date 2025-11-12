#!/usr/bin/env python3
"""
Debug Log Viewer for TradingAgents

This utility provides an interactive interface for viewing and analyzing debug logs
from the TradingAgents system. It supports filtering, searching, and real-time monitoring.
"""

import os
import sys
import json
import argparse
import time
from datetime import datetime, timedelta
from pathlib import Path
from typing import List, Dict, Any, Optional
import re
from collections import defaultdict, Counter

try:
    from rich.console import Console
    from rich.table import Table
    from rich.panel import Panel
    from rich.text import Text
    from rich.live import Live
    from rich.layout import Layout
    from rich.columns import Columns
    from rich.align import Align
    from rich import box
    from rich.prompt import Prompt, Confirm
    from rich.progress import Progress, SpinnerColumn, TextColumn
    from rich.syntax import Syntax
    from rich.tree import Tree
    from rich import print as rprint
except ImportError:
    print("Error: rich library not found. Please install it with: pip install rich")
    sys.exit(1)


class DebugLogViewer:
    """Interactive debug log viewer for TradingAgents."""
    
    def __init__(self, log_dir: str = "debug_logs"):
        self.log_dir = Path(log_dir)
        self.console = Console()
        self.log_files = {
            'main': self.log_dir / 'trading_agents_debug.log',
            'agents': self.log_dir / 'agent_execution.log',
            'tools': self.log_dir / 'tool_execution.log',
            'state': self.log_dir / 'state_changes.log',
            'automated': self.log_dir / 'automated_analysis_debug.log'
        }
        
        # Ensure log directory exists
        self.log_dir.mkdir(exist_ok=True)
    
    def get_log_files(self) -> List[Path]:
        """Get all available log files."""
        return [f for f in self.log_files.values() if f.exists()]
    
    def parse_log_line(self, line: str) -> Optional[Dict[str, Any]]:
        """Parse a single log line into structured data."""
        try:
            # Pattern: timestamp | level | name | func:line | message (with flexible spacing)
            pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s*\|\s*([A-Z]+)\s*\|\s*([^|]+)\s*\|\s*([^|]+)\s*\|\s*(.+)'
            match = re.match(pattern, line.strip())
            
            if match:
                timestamp, level, name, func_line, message = match.groups()
                return {
                    'timestamp': datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S'),
                    'level': level,
                    'name': name.strip(),
                    'function': func_line.strip(),
                    'message': message.strip()
                }
            else:
                # Try alternative pattern for different log formats
                # Pattern: timestamp | level | name | message
                alt_pattern = r'(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\s*\|\s*([A-Z]+)\s*\|\s*([^|]+)\s*\|\s*(.+)'
                alt_match = re.match(alt_pattern, line.strip())
                
                if alt_match:
                    timestamp, level, name, message = alt_match.groups()
                    return {
                        'timestamp': datetime.strptime(timestamp, '%Y-%m-%d %H:%M:%S'),
                        'level': level,
                        'name': name.strip(),
                        'function': 'unknown',
                        'message': message.strip()
                    }
        except Exception as e:
            # Debug: print the error for troubleshooting
            pass
        return None
    
    def load_logs(self, file_path: Path, max_lines: int = 1000) -> List[Dict[str, Any]]:
        """Load and parse log entries from a file."""
        logs = []
        
        if not file_path.exists():
            return logs
        
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                lines = f.readlines()
                
            # Get the last max_lines
            recent_lines = lines[-max_lines:] if len(lines) > max_lines else lines
            
            for line in recent_lines:
                parsed = self.parse_log_line(line)
                if parsed:
                    logs.append(parsed)
                    
        except Exception as e:
            self.console.print(f"[red]Error reading {file_path}: {e}[/red]")
        
        return logs
    
    def filter_logs(self, logs: List[Dict[str, Any]], 
                   level: Optional[str] = None,
                   search: Optional[str] = None,
                   time_range: Optional[tuple] = None) -> List[Dict[str, Any]]:
        """Filter logs based on criteria."""
        filtered = logs
        
        if level:
            filtered = [log for log in filtered if log['level'] == level.upper()]
        
        if search:
            search_lower = search.lower()
            filtered = [log for log in filtered 
                       if search_lower in log['message'].lower() or 
                          search_lower in log['function'].lower()]
        
        if time_range:
            start_time, end_time = time_range
            filtered = [log for log in filtered 
                       if start_time <= log['timestamp'] <= end_time]
        
        return filtered
    
    def display_logs(self, logs: List[Dict[str, Any]], title: str = "Debug Logs"):
        """Display logs in a formatted table."""
        if not logs:
            self.console.print("[yellow]No logs found matching criteria[/yellow]")
            return
        
        table = Table(title=title, box=box.ROUNDED)
        table.add_column("Time", style="cyan", width=19)
        table.add_column("Level", style="magenta", width=8)
        table.add_column("Component", style="blue", width=20)
        table.add_column("Function", style="green", width=30)
        table.add_column("Message", style="white", width=60)
        
        for log in logs[-50:]:  # Show last 50 entries
            level_style = {
                'DEBUG': 'dim',
                'INFO': 'green',
                'WARNING': 'yellow',
                'ERROR': 'red',
                'CRITICAL': 'bold red'
            }.get(log['level'], 'white')
            
            table.add_row(
                log['timestamp'].strftime('%H:%M:%S'),
                f"[{level_style}]{log['level']}[/{level_style}]",
                log['name'],
                log['function'],
                log['message'][:60] + "..." if len(log['message']) > 60 else log['message']
            )
        
        self.console.print(table)
    
    def show_statistics(self, logs: List[Dict[str, Any]]):
        """Show log statistics."""
        if not logs:
            self.console.print("[yellow]No logs to analyze[/yellow]")
            return
        
        # Count by level
        level_counts = Counter(log['level'] for log in logs)
        
        # Count by component
        component_counts = Counter(log['name'] for log in logs)
        
        # Time range
        timestamps = [log['timestamp'] for log in logs]
        if timestamps:
            time_range = f"{min(timestamps)} to {max(timestamps)}"
        else:
            time_range = "No data"
        
        # Create statistics panel
        stats_text = f"""
Total Log Entries: {len(logs)}
Time Range: {time_range}

Level Distribution:
{chr(10).join([f"  {level}: {count}" for level, count in level_counts.most_common()])}

Component Distribution:
{chr(10).join([f"  {component}: {count}" for component, count in component_counts.most_common()])}
        """
        
        self.console.print(Panel(stats_text, title="Log Statistics", border_style="blue"))
    
    def show_errors(self, logs: List[Dict[str, Any]]):
        """Show error and warning logs."""
        error_logs = [log for log in logs if log['level'] in ['ERROR', 'CRITICAL', 'WARNING']]
        
        if not error_logs:
            self.console.print("[green]No errors or warnings found[/green]")
            return
        
        self.display_logs(error_logs, "Errors and Warnings")
    
    def show_performance(self, logs: List[Dict[str, Any]]):
        """Show performance-related logs."""
        perf_logs = [log for log in logs if 'PERFORMANCE' in log['message'] or 'Duration:' in log['message']]
        
        if not perf_logs:
            self.console.print("[yellow]No performance logs found[/yellow]")
            return
        
        self.display_logs(perf_logs, "Performance Logs")
    
    def show_decisions(self, logs: List[Dict[str, Any]]):
        """Show trading decision logs."""
        decision_logs = [log for log in logs if 'DECISION' in log['message'] or 'Final Trade Decision' in log['message']]
        
        if not decision_logs:
            self.console.print("[yellow]No decision logs found[/yellow]")
            return
        
        self.display_logs(decision_logs, "Trading Decisions")
    
    def real_time_monitor(self, file_path: Path, refresh_interval: float = 2.0):
        """Monitor logs in real-time."""
        self.console.print(f"[green]Monitoring {file_path} (Press Ctrl+C to stop)[/green]")
        
        try:
            with open(file_path, 'r') as f:
                # Go to end of file
                f.seek(0, 2)
                
                while True:
                    line = f.readline()
                    if line:
                        parsed = self.parse_log_line(line)
                        if parsed:
                            level_style = {
                                'DEBUG': 'dim',
                                'INFO': 'green',
                                'WARNING': 'yellow',
                                'ERROR': 'red',
                                'CRITICAL': 'bold red'
                            }.get(parsed['level'], 'white')
                            
                            self.console.print(
                                f"[{parsed['timestamp'].strftime('%H:%M:%S')}] "
                                f"[{level_style}]{parsed['level']}[/{level_style}] "
                                f"[blue]{parsed['name']}[/blue] "
                                f"{parsed['message']}"
                            )
                    else:
                        time.sleep(refresh_interval)
        except KeyboardInterrupt:
            self.console.print("\n[yellow]Monitoring stopped[/yellow]")
        except Exception as e:
            self.console.print(f"[red]Error monitoring logs: {e}[/red]")
    
    def interactive_menu(self):
        """Show interactive menu."""
        while True:
            self.console.print("\n" + "="*60)
            self.console.print("[bold blue]TradingAgents Debug Log Viewer[/bold blue]")
            self.console.print("="*60)
            
            # Show available log files
            available_files = self.get_log_files()
            if not available_files:
                self.console.print("[red]No log files found in debug_logs directory[/red]")
                return
            
            self.console.print("\n[bold]Available Log Files:[/bold]")
            for i, file_path in enumerate(available_files, 1):
                size = file_path.stat().st_size if file_path.exists() else 0
                self.console.print(f"  {i}. {file_path.name} ({size:,} bytes)")
            
            self.console.print("\n[bold]Options:[/bold]")
            self.console.print("  1. View recent logs")
            self.console.print("  2. Filter by level")
            self.console.print("  3. Search logs")
            self.console.print("  4. Show statistics")
            self.console.print("  5. Show errors/warnings")
            self.console.print("  6. Show performance logs")
            self.console.print("  7. Show trading decisions")
            self.console.print("  8. Real-time monitoring")
            self.console.print("  9. Exit")
            
            choice = Prompt.ask("\nSelect option", choices=["1", "2", "3", "4", "5", "6", "7", "8", "9"])
            
            if choice == "9":
                break
            
            # Get log file selection
            if choice in ["1", "2", "3", "4", "5", "6", "7", "8"]:
                file_choice = Prompt.ask("Select log file", choices=[str(i) for i in range(1, len(available_files) + 1)])
                selected_file = available_files[int(file_choice) - 1]
                
                # Load logs
                logs = self.load_logs(selected_file)
                
                if choice == "1":  # View recent logs
                    self.display_logs(logs, f"Recent Logs from {selected_file.name}")
                
                elif choice == "2":  # Filter by level
                    level = Prompt.ask("Enter level (DEBUG, INFO, WARNING, ERROR, CRITICAL)")
                    filtered = self.filter_logs(logs, level=level)
                    self.display_logs(filtered, f"Logs filtered by level: {level}")
                
                elif choice == "3":  # Search logs
                    search_term = Prompt.ask("Enter search term")
                    filtered = self.filter_logs(logs, search=search_term)
                    self.display_logs(filtered, f"Logs containing: {search_term}")
                
                elif choice == "4":  # Show statistics
                    self.show_statistics(logs)
                
                elif choice == "5":  # Show errors
                    self.show_errors(logs)
                
                elif choice == "6":  # Show performance
                    self.show_performance(logs)
                
                elif choice == "7":  # Show decisions
                    self.show_decisions(logs)
                
                elif choice == "8":  # Real-time monitoring
                    self.real_time_monitor(selected_file)
    
    def command_line_mode(self, args):
        """Run in command line mode."""
        if args.file:
            file_path = Path(args.file)
        else:
            available_files = self.get_log_files()
            if not available_files:
                self.console.print("[red]No log files found[/red]")
                return
            file_path = available_files[0]  # Use first available file
        
        logs = self.load_logs(file_path, max_lines=args.max_lines)
        
        if args.filter:
            logs = self.filter_logs(logs, level=args.filter)
        
        if args.search:
            logs = self.filter_logs(logs, search=args.search)
        
        if args.errors:
            self.show_errors(logs)
        elif args.performance:
            self.show_performance(logs)
        elif args.decisions:
            self.show_decisions(logs)
        elif args.stats:
            self.show_statistics(logs)
        else:
            self.display_logs(logs, f"Logs from {file_path.name}")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description="TradingAgents Debug Log Viewer")
    parser.add_argument("--file", "-f", help="Specific log file to view")
    parser.add_argument("--max-lines", "-n", type=int, default=1000, help="Maximum lines to load")
    parser.add_argument("--filter", "-l", help="Filter by log level (DEBUG, INFO, WARNING, ERROR, CRITICAL)")
    parser.add_argument("--search", "-s", help="Search term")
    parser.add_argument("--errors", "-e", action="store_true", help="Show only errors and warnings")
    parser.add_argument("--performance", "-p", action="store_true", help="Show only performance logs")
    parser.add_argument("--decisions", "-d", action="store_true", help="Show only trading decisions")
    parser.add_argument("--stats", action="store_true", help="Show log statistics")
    parser.add_argument("--interactive", "-i", action="store_true", help="Run in interactive mode")
    
    args = parser.parse_args()
    
    viewer = DebugLogViewer()
    
    if args.interactive or not any([args.filter, args.search, args.errors, args.performance, args.decisions, args.stats]):
        viewer.interactive_menu()
    else:
        viewer.command_line_mode(args)


if __name__ == "__main__":
    main()
