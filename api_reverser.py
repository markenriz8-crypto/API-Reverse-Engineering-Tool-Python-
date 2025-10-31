#!/usr/bin/env python3
"""
API Reverse Engineering Tool
Advanced tool for analyzing and reverse engineering REST APIs
"""

import requests
import httpx
import json
import time
import hashlib
import hmac
import base64
import urllib.parse
from datetime import datetime
from typing import Dict, List, Optional, Any
from dataclasses import dataclass, asdict
from fake_useragent import UserAgent
from rich.console import Console
from rich.table import Table
from rich.progress import track
from rich.panel import Panel
import click
import asyncio
import aiohttp
import websockets
from cryptography.fernet import Fernet
import jwt

console = Console()
ua = UserAgent()

@dataclass
class APIEndpoint:
    url: str
    method: str
    headers: Dict[str, str]
    params: Dict[str, Any]
    body: Optional[str]
    response_code: int
    response_headers: Dict[str, str]
    response_body: str
    timestamp: datetime

class APIReverseEngineer:
    def __init__(self):
        self.session = requests.Session()
        self.endpoints = []
        self.auth_tokens = {}
        self.api_keys = {}
        self.signatures = {}
        
    def set_proxy(self, proxy_url: str):
        """Set proxy for requests"""
        self.session.proxies = {
            'http': proxy_url,
            'https': proxy_url
        }
        console.print(f"[green]✅ Proxy set: {proxy_url}[/green]")
    
    def add_auth_header(self, key: str, value: str):
        """Add authentication header"""
        self.session.headers[key] = value
        self.auth_tokens[key] = value
        console.print(f"[blue]🔐 Auth header added: {key}[/blue]")
    
    def generate_signature(self, method: str, url: str, params: dict, secret: str) -> str:
        """Generate HMAC signature for API requests"""
        # Common signature generation patterns
        query_string = urllib.parse.urlencode(sorted(params.items()))
        string_to_sign = f"{method.upper()}&{urllib.parse.quote(url, safe='')}&{urllib.parse.quote(query_string, safe='')}"
        
        signature = hmac.new(
            secret.encode('utf-8'),
            string_to_sign.encode('utf-8'),
            hashlib.sha256
        ).digest()
        
        return base64.b64encode(signature).decode('utf-8')
    
    def analyze_request_patterns(self, url: str) -> Dict[str, Any]:
        """Analyze common API request patterns"""
        patterns = {
            'has_timestamp': 'timestamp' in url.lower() or 'ts' in url.lower(),
            'has_nonce': 'nonce' in url.lower() or 'random' in url.lower(),
            'has_signature': 'sig' in url.lower() or 'sign' in url.lower(),
            'has_version': '/v' in url or 'version' in url.lower(),
            'is_graphql': 'graphql' in url.lower(),
            'is_rest': '/api/' in url.lower(),
            'has_pagination': 'page' in url.lower() or 'limit' in url.lower() or 'offset' in url.lower()
        }
        return patterns
    
    def extract_api_keys(self, response_text: str) -> List[str]:
        """Extract potential API keys from response"""
        import re
        
        patterns = [
            r'["\']api[_-]?key["\']:\s*["\']([^"\']+)["\']',
            r'["\']access[_-]?token["\']:\s*["\']([^"\']+)["\']',
            r'["\']client[_-]?id["\']:\s*["\']([^"\']+)["\']',
            r'["\']secret["\']:\s*["\']([^"\']+)["\']',
            r'Bearer\s+([A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+\.[A-Za-z0-9\-_]+)',  # JWT tokens
        ]
        
        keys = []
        for pattern in patterns:
            matches = re.findall(pattern, response_text, re.IGNORECASE)
            keys.extend(matches)
        
        return list(set(keys))  # Remove duplicates
    
    def decode_jwt_token(self, token: str) -> Dict[str, Any]:
        """Decode JWT token without verification"""
        try:
            decoded = jwt.decode(token, options={"verify_signature": False})
            return decoded
        except Exception as e:
            return {"error": str(e)}
    
    async def intercept_websocket(self, ws_url: str, duration: int = 30):
        """Intercept WebSocket communications"""
        console.print(f"[yellow]🔌 Connecting to WebSocket: {ws_url}[/yellow]")
        messages = []
        
        try:
            async with websockets.connect(ws_url) as websocket:
                console.print("[green]✅ WebSocket connected[/green]")
                
                # Listen for messages
                end_time = time.time() + duration
                while time.time() < end_time:
                    try:
                        message = await asyncio.wait_for(websocket.recv(), timeout=1.0)
                        messages.append({
                            'timestamp': datetime.now().isoformat(),
                            'message': message,
                            'type': 'received'
                        })
                        console.print(f"[cyan]📨 Received: {message[:100]}...[/cyan]")
                    except asyncio.TimeoutError:
                        continue
                    except websockets.exceptions.ConnectionClosed:
                        break
                        
        except Exception as e:
            console.print(f"[red]❌ WebSocket error: {e}[/red]")
        
        return messages
    
    def fuzz_api_endpoint(self, base_url: str, endpoint: str, params: Dict[str, Any]) -> List[Dict]:
        """Fuzz API endpoint with different parameter values"""
        console.print(f"[yellow]🎯 Fuzzing endpoint: {endpoint}[/yellow]")
        
        fuzz_payloads = [
            # SQL Injection
            "' OR '1'='1",
            "'; DROP TABLE users; --",
            "1' UNION SELECT NULL--",
            
            # XSS
            "<script>alert('xss')</script>",
            "javascript:alert('xss')",
            
            # Path Traversal
            "../../../etc/passwd",
            "..\\..\\..\\windows\\system32\\drivers\\etc\\hosts",
            
            # Command Injection
            "; ls -la",
            "| whoami",
            "&& dir",
            
            # NoSQL Injection
            "{'$ne': null}",
            "{'$gt': ''}",
            
            # Buffer Overflow
            "A" * 1000,
            "A" * 10000,
        ]
        
        results = []
        
        for param_name, original_value in params.items():
            for payload in fuzz_payloads:
                test_params = params.copy()
                test_params[param_name] = payload
                
                try:
                    response = self.session.get(
                        f"{base_url}{endpoint}",
                        params=test_params,
                        timeout=10
                    )
                    
                    result = {
                        'param': param_name,
                        'payload': payload,
                        'status_code': response.status_code,
                        'response_length': len(response.text),
                        'has_error': 'error' in response.text.lower() or 'exception' in response.text.lower()
                    }
                    results.append(result)
                    
                    if response.status_code != 200 or result['has_error']:
                        console.print(f"[red]🚨 Potential vulnerability: {param_name} = {payload[:50]}...[/red]")
                    
                except Exception as e:
                    console.print(f"[red]❌ Fuzz error: {e}[/red]")
        
        return results
    
    def brute_force_endpoints(self, base_url: str, wordlist: List[str]) -> List[str]:
        """Brute force API endpoints"""
        console.print("[yellow]🔍 Brute forcing endpoints...[/yellow]")
        
        found_endpoints = []
        
        for endpoint in track(wordlist, description="Testing endpoints..."):
            test_url = f"{base_url.rstrip('/')}/{endpoint.lstrip('/')}"
            
            try:
                response = self.session.get(test_url, timeout=5)
                if response.status_code in [200, 201, 202, 301, 302, 401, 403]:
                    found_endpoints.append({
                        'url': test_url,
                        'status_code': response.status_code,
                        'content_length': len(response.text)
                    })
                    console.print(f"[green]✅ Found: {test_url} ({response.status_code})[/green]")
                    
            except Exception:
                continue
        
        return found_endpoints
    
    def analyze_rate_limiting(self, url: str, requests_count: int = 100) -> Dict[str, Any]:
        """Analyze API rate limiting"""
        console.print(f"[yellow]⏱️ Analyzing rate limiting for {requests_count} requests...[/yellow]")
        
        response_times = []
        status_codes = []
        rate_limit_headers = []
        
        for i in track(range(requests_count), description="Sending requests..."):
            start_time = time.time()
            
            try:
                response = self.session.get(url)
                end_time = time.time()
                
                response_times.append(end_time - start_time)
                status_codes.append(response.status_code)
                
                # Check for rate limiting headers
                rate_headers = {}
                for header, value in response.headers.items():
                    if any(keyword in header.lower() for keyword in ['rate', 'limit', 'remaining', 'reset']):
                        rate_headers[header] = value
                
                if rate_headers:
                    rate_limit_headers.append(rate_headers)
                
                if response.status_code == 429:
                    console.print(f"[red]🚫 Rate limited at request {i+1}[/red]")
                    break
                    
            except Exception as e:
                console.print(f"[red]❌ Request {i+1} failed: {e}[/red]")
            
            # Small delay to avoid overwhelming the server
            time.sleep(0.1)
        
        return {
            'total_requests': len(response_times),
            'avg_response_time': sum(response_times) / len(response_times) if response_times else 0,
            'status_codes': dict(zip(*zip(*[(code, status_codes.count(code)) for code in set(status_codes)]))),
            'rate_limit_headers': rate_limit_headers,
            'rate_limited': 429 in status_codes
        }
    
    def save_results(self, filename: str = "api_analysis_results.json"):
        """Save analysis results to file"""
        results = {
            'endpoints': [asdict(endpoint) for endpoint in self.endpoints],
            'auth_tokens': self.auth_tokens,
            'api_keys': self.api_keys,
            'signatures': self.signatures,
            'timestamp': datetime.now().isoformat()
        }
        
        with open(filename, 'w') as f:
            json.dump(results, f, indent=2, default=str)
        
        console.print(f"[green]💾 Results saved to {filename}[/green]")

# CLI Interface
@click.group()
def cli():
    """API Reverse Engineering Tool"""
    pass

@cli.command()
@click.option('--url', required=True, help='Target API URL')
@click.option('--proxy', help='Proxy URL (e.g., http://127.0.0.1:8080)')
@click.option('--auth-header', help='Authentication header (format: key:value)')
def analyze(url, proxy, auth_header):
    """Analyze API endpoint"""
    reverser = APIReverseEngineer()
    
    if proxy:
        reverser.set_proxy(proxy)
    
    if auth_header and ':' in auth_header:
        key, value = auth_header.split(':', 1)
        reverser.add_auth_header(key, value)
    
    # Analyze patterns
    patterns = reverser.analyze_request_patterns(url)
    
    console.print(Panel.fit("🔍 API Analysis Results", style="bold blue"))
    
    table = Table(show_header=True, header_style="bold magenta")
    table.add_column("Pattern", style="cyan")
    table.add_column("Detected", style="green")
    
    for pattern, detected in patterns.items():
        table.add_row(pattern.replace('_', ' ').title(), "✅" if detected else "❌")
    
    console.print(table)

@cli.command()
@click.option('--url', required=True, help='Target WebSocket URL')
@click.option('--duration', default=30, help='Duration to listen (seconds)')
def websocket(url, duration):
    """Intercept WebSocket communications"""
    reverser = APIReverseEngineer()
    messages = asyncio.run(reverser.intercept_websocket(url, duration))
    
    console.print(f"[green]📨 Captured {len(messages)} messages[/green]")
    for msg in messages[:10]:  # Show first 10 messages
        console.print(f"[cyan]{msg['timestamp']}: {msg['message'][:100]}...[/cyan]")

@cli.command()
@click.option('--base-url', required=True, help='Base API URL')
@click.option('--endpoint', required=True, help='Endpoint to fuzz')
@click.option('--params', help='Parameters in JSON format')
def fuzz(base_url, endpoint, params):
    """Fuzz API endpoint for vulnerabilities"""
    reverser = APIReverseEngineer()
    
    if params:
        params_dict = json.loads(params)
    else:
        params_dict = {'id': '1', 'user': 'test'}
    
    results = reverser.fuzz_api_endpoint(base_url, endpoint, params_dict)
    console.print(f"[green]🎯 Fuzz testing completed. Found {len(results)} test cases[/green]")

if __name__ == '__main__':
    cli()
