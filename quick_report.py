#!/usr/bin/env python3
"""
NSW Traffic Report - Quick Runner
Simple interface for running traffic reports
"""

import sys
from nsw_traffic_report import TrafficReporter
from rich.console import Console
from rich.panel import Panel

def show_usage():
    """Show usage information."""
    console = Console()
    
    usage_panel = Panel(
        "[bold cyan]NSW Traffic Report - Quick Runner[/bold cyan]\n\n"
        "[white]Available commands:[/white]\n"
        "  [green]uv run quick_report.py[/green]           - Full traffic report\n"
        "  [green]uv run quick_report.py incidents[/green] - Just current incidents\n"
        "  [green]uv run quick_report.py roadworks[/green] - Just current roadworks\n"
        "  [green]uv run quick_report.py events[/green]    - Just major events\n"
        "  [green]uv run quick_report.py help[/green]      - Show this help\n\n"
        "[dim]Examples:[/dim]\n"
        "[dim]uv run quick_report.py                    # Complete report[/dim]\n"
        "[dim]uv run quick_report.py incidents          # Quick incidents check[/dim]",
        title="Traffic Report Quick Runner",
        border_style="blue"
    )
    
    console.print(usage_panel)

def run_specific_report(report_type: str):
    """Run a specific type of report."""
    console = Console()
    reporter = TrafficReporter()
    
    # Simplified header
    console.print(f"[bold blue]🚦 NSW Traffic: {report_type.title()}[/bold blue]\n")
    
    endpoint_map = {
        'incidents': ('current_incidents', 'Current Traffic Incidents'),
        'roadworks': ('current_roadworks', 'Current Roadworks'), 
        'events': ('current_events', 'Current Major Events')
    }
    
    if report_type not in endpoint_map:
        console.print(f"[red]Unknown report type: {report_type}[/red]")
        show_usage()
        return
    
    endpoint_key, title = endpoint_map[report_type]
    
    # Test connection first
    with console.status("[bold green]Connecting to NSW Transport API..."):
        data = reporter.api.fetch_data(endpoint_key)
    
    if data:
        features = reporter.processor.extract_features(data)
        
        if features:
            console.print(f"[green]✅ Found {len(features)} {report_type}[/green]\n")
            reporter.display_features_table(features, title, max_items=10)
        else:
            console.print(f"[yellow]ℹ️  No current {report_type} found[/yellow]")
    else:
        console.print(f"[red]❌ Failed to fetch {report_type} data[/red]")

def main():
    """Main entry point for quick runner."""
    console = Console()
    
    # Parse command line arguments
    if len(sys.argv) > 1:
        command = sys.argv[1].lower()
        
        if command == 'help':
            show_usage()
            return
        elif command in ['incidents', 'roadworks', 'events']:
            run_specific_report(command)
            return
        elif command == 'full':
            # Run full report
            pass
        else:
            console.print(f"[red]Unknown command: {command}[/red]\n")
            show_usage()
            return
    
    # Run full report (default)
    try:
        reporter = TrafficReporter()
        reporter.run_comprehensive_report()
    except Exception as e:
        console.print(f"[red]Error: {e}[/red]")

if __name__ == "__main__":
    main()