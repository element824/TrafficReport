#!/usr/bin/env python3
"""
NSW Traffic Report - Complete Implementation
Based on the official NSW Transport Live Traffic Hazard Data API v2.1
"""

import os
import requests
from datetime import datetime
from typing import Dict, List, Optional, Any
from dotenv import load_dotenv
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from rich.layout import Layout
from rich.live import Live
import json
import time

# Load environment variables
load_dotenv()

class NSWTrafficAPI:
    """NSW Transport Live Traffic Hazard Data API client based on official Swagger spec."""
    
    def __init__(self):
        self.api_key = os.getenv('API_KEY')
        if not self.api_key:
            raise ValueError("API_KEY not found in environment variables")
        
        self.console = Console()
        self.base_url = "https://api.transport.nsw.gov.au/v1/live/hazards"
        
        # Authentication as per Swagger spec: "Authorization: apikey [TOKEN]"
        self.headers = {
            'Authorization': f'apikey {self.api_key}',
            'Accept': 'application/json',
            'User-Agent': 'NSW-Traffic-Report/1.0'
        }
        
        # Available endpoints from Swagger spec
        self.endpoints = {
            # Traffic Incidents (most relevant for traffic reports)
            'current_incidents': '/incident/open',
            'all_incidents': '/incident/all',
            'past_incidents': '/incident/closed',
            
            # Roadworks
            'current_roadworks': '/roadwork/open', 
            'all_roadworks': '/roadwork/all',
            'past_roadworks': '/roadwork/closed',
            
            # Major Events
            'current_events': '/majorevent/open',
            'all_events': '/majorevent/all',
            'past_events': '/majorevent/closed',
            
            # Natural Hazards
            'current_floods': '/flood/open',
            'all_floods': '/flood/all',
            'current_fires': '/fire/open',
            'all_fires': '/fire/all',
            'current_alpine': '/alpine/open',
            'all_alpine': '/alpine/all',
            
            # Regional LGA
            'current_regional': '/regional-lga-incident/open',
            'all_regional': '/regional-lga-incident/all'
        }
    
    def fetch_data(self, endpoint_key: str) -> Optional[Dict[str, Any]]:
        """Fetch data from specified endpoint."""
        if endpoint_key not in self.endpoints:
            self.console.print(f"[red]Unknown endpoint: {endpoint_key}[/red]")
            return None
        
        endpoint_path = self.endpoints[endpoint_key]
        url = f"{self.base_url}{endpoint_path}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=15)
            
            if response.status_code == 200:
                # API returns GeoJSON format
                return response.json()
            elif response.status_code == 401:
                self.console.print(f"[red]Authentication failed for {endpoint_key}[/red]")
                return None
            elif response.status_code == 404:
                self.console.print(f"[yellow]Endpoint not found: {endpoint_key}[/yellow]")
                return None
            else:
                self.console.print(f"[red]HTTP {response.status_code} for {endpoint_key}[/red]")
                try:
                    error_data = response.json()
                    if 'ErrorDetails' in error_data:
                        error_msg = error_data['ErrorDetails'].get('Message', 'Unknown error')
                        self.console.print(f"[dim]Error: {error_msg}[/dim]")
                except:
                    pass
                return None
                
        except requests.exceptions.RequestException as e:
            self.console.print(f"[red]Network error for {endpoint_key}: {e}[/red]")
            return None
    
    def test_all_endpoints(self) -> Dict[str, bool]:
        """Test all available endpoints to see which ones work."""
        results = {}
        
        self.console.print("[bold cyan]🧪 Testing all API endpoints...[/bold cyan]\n")
        
        for endpoint_key, endpoint_path in self.endpoints.items():
            with self.console.status(f"Testing {endpoint_key}..."):
                data = self.fetch_data(endpoint_key)
                results[endpoint_key] = data is not None
                
                if data is not None:
                    feature_count = len(data.get('features', []))
                    self.console.print(f"[green]✅ {endpoint_key}: {feature_count} items[/green]")
                else:
                    self.console.print(f"[red]❌ {endpoint_key}: Failed[/red]")
        
        return results

class GeoJSONProcessor:
    """Process GeoJSON data from NSW Transport API."""
    
    @staticmethod
    def extract_features(geojson_data: Dict[str, Any]) -> List[Dict[str, Any]]:
        """Extract and process features from GeoJSON response."""
        if not geojson_data or 'features' not in geojson_data:
            return []
        
        processed_features = []
        
        for feature in geojson_data['features']:
            properties = feature.get('properties', {})
            geometry = feature.get('geometry', {})
            
            # Extract common fields
            processed = {
                'id': feature.get('id', 'Unknown'),
                'type': properties.get('type', 'Unknown'),
                'headline': properties.get('headline', 'No headline'),
                'description': properties.get('description', 'No description'),
                'roads': properties.get('roads', []),
                'location': properties.get('location', 'Unknown location'),
                'suburb': properties.get('suburb', ''),
                'created': properties.get('created', ''),
                'lastUpdated': properties.get('lastUpdated', ''),
                'start': properties.get('start', ''),
                'end': properties.get('end', ''),
                'isCurrent': properties.get('isCurrent', False),
                'geometry_type': geometry.get('type', 'Unknown'),
                'coordinates': geometry.get('coordinates', [])
            }
            
            processed_features.append(processed)
        
        return processed_features

class TrafficReporter:
    """Main traffic report generator."""
    
    def __init__(self):
        self.console = Console()
        self.api = NSWTrafficAPI()
        self.processor = GeoJSONProcessor()
    
    def display_header(self):
        """Display application header."""
        header = Panel.fit(
            "[bold blue]🚦 NSW Sydney Live Traffic Report[/bold blue]\n"
            "[cyan]Real-time Traffic Hazards, Incidents & Roadworks[/cyan]\n\n"
            f"[dim]Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}[/dim]\n"
            f"[dim]Data Source: NSW Transport Live Traffic Hazard Data API v2.1[/dim]",
            border_style="blue"
        )
        self.console.print(header)
    
    def display_features_table(self, features: List[Dict[str, Any]], title: str, max_items: int = 20):
        """Display features in a formatted table."""
        if not features:
            self.console.print(f"[yellow]ℹ️  No {title.lower()} found[/yellow]\n")
            return
        
        # Filter to current items first
        current_features = [f for f in features if f.get('isCurrent', False)]
        display_features = current_features[:max_items] if current_features else features[:max_items]
        
        table = Table(title=f"🚨 {title} ({len(display_features)} showing, {len(features)} total)")
        table.add_column("ID", style="dim", max_width=12)
        table.add_column("Type", style="yellow", max_width=15)
        table.add_column("Headline", style="white", max_width=40)
        table.add_column("Location", style="cyan", max_width=25)
        table.add_column("Roads", style="green", max_width=20)
        table.add_column("Status", style="red", max_width=10)
        
        for feature in display_features:
            # Format roads list - handle both string and dict formats
            roads = feature.get('roads', [])
            if roads:
                roads_list = []
                for road in roads[:2]:
                    if isinstance(road, dict):
                        # Extract road name from dict (common keys: 'name', 'roadName', 'mainStreet')
                        road_name = road.get('name') or road.get('roadName') or road.get('mainStreet') or str(road)
                        roads_list.append(str(road_name))
                    else:
                        roads_list.append(str(road))
                roads_str = ', '.join(roads_list)
                if len(roads) > 2:
                    roads_str += f' +{len(roads)-2} more'
            else:
                roads_str = 'N/A'
            
            # Status
            status = "Current" if feature.get('isCurrent') else "Planned/Past"
            status_style = "green" if feature.get('isCurrent') else "dim"
            
            # Truncate long text
            headline = feature.get('headline', 'N/A')
            if len(headline) > 37:
                headline = headline[:34] + '...'
            
            location = feature.get('location', 'N/A')
            if len(location) > 22:
                location = location[:19] + '...'
            
            table.add_row(
                str(feature.get('id', 'N/A'))[:12],
                feature.get('type', 'N/A')[:15],
                headline,
                location,
                roads_str[:20],
                Text(status, style=status_style)
            )
        
        self.console.print(table)
        self.console.print()
    
    def display_summary_stats(self, data_summary: Dict[str, int]):
        """Display summary statistics."""
        if not data_summary:
            return
        
        stats_table = Table(title="📊 Traffic Data Summary", show_header=True)
        stats_table.add_column("Category", style="cyan", min_width=20)
        stats_table.add_column("Count", style="green", justify="right")
        stats_table.add_column("Status", style="yellow")
        
        for category, count in data_summary.items():
            if count > 0:
                status = "🟢 Active" if count > 0 else "⚪ None"
                stats_table.add_row(
                    category.replace('_', ' ').title(),
                    str(count),
                    status
                )
        
        self.console.print(stats_table)
        self.console.print()
    
    def run_comprehensive_report(self):
        """Run comprehensive traffic report."""
        self.display_header()
        
        # Test endpoints first
        endpoint_status = self.api.test_all_endpoints()
        working_endpoints = [k for k, v in endpoint_status.items() if v]
        
        if not working_endpoints:
            error_panel = Panel(
                "❌ [bold red]No API endpoints are working[/bold red]\n\n"
                "Possible issues:\n"
                "• API key is invalid or expired\n"
                "• API endpoints have changed\n"
                "• Network connectivity issues\n"
                "• API service is temporarily unavailable\n\n"
                "Please check your API key at:\n"
                "[link=https://opendata.transport.nsw.gov.au]https://opendata.transport.nsw.gov.au[/link]",
                title="Connection Failed",
                border_style="red"
            )
            self.console.print(error_panel)
            return
        
        self.console.print(f"[green]✅ Connected! {len(working_endpoints)} endpoints available[/green]\n")
        
        # Fetch and display priority data
        priority_endpoints = [
            ('current_incidents', 'Current Traffic Incidents'),
            ('current_roadworks', 'Current Roadworks'),
            ('current_events', 'Current Major Events'),
            ('current_floods', 'Current Flood Warnings'),
            ('current_fires', 'Current Fire Warnings')
        ]
        
        data_summary = {}
        
        for endpoint_key, title in priority_endpoints:
            if endpoint_key in working_endpoints:
                with self.console.status(f"[bold green]Fetching {title.lower()}..."):
                    data = self.api.fetch_data(endpoint_key)
                
                if data:
                    features = self.processor.extract_features(data)
                    data_summary[endpoint_key] = len(features)
                    
                    if features:
                        self.display_features_table(features, title)
                    else:
                        self.console.print(f"[yellow]ℹ️  No {title.lower()} at this time[/yellow]\n")
                else:
                    data_summary[endpoint_key] = 0
        
        # Display summary
        self.display_summary_stats(data_summary)
        
        # Show API info
        info_panel = Panel(
            f"[bold cyan]Connection Information[/bold cyan]\n\n"
            f"API Base: {self.api.base_url}\n"
            f"Working Endpoints: {len(working_endpoints)}/{len(self.api.endpoints)}\n"
            f"Data Format: GeoJSON\n"
            f"Last Updated: {datetime.now().strftime('%H:%M:%S')}\n\n"
            f"[dim]For real-time updates, run this report periodically.[/dim]",
            title="System Status",
            border_style="blue"
        )
        self.console.print(info_panel)

def main():
    """Main entry point."""
    try:
        reporter = TrafficReporter()
        reporter.run_comprehensive_report()
        
    except KeyboardInterrupt:
        Console().print("\n[yellow]👋 Report cancelled by user[/yellow]")
    except Exception as e:
        Console().print(f"[red]💥 Application error: {e}[/red]")
        import traceback
        Console().print(f"[dim]{traceback.format_exc()}[/dim]")

if __name__ == "__main__":
    main()