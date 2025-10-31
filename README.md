# API Reverse Engineering Tool

Advanced Python tool for analyzing, fuzzing, and reverse engineering REST APIs and WebSocket connections.

## Features

- 🔍 **API Pattern Analysis**: Detect common API patterns and structures
- 🎯 **Endpoint Fuzzing**: Test for vulnerabilities with various payloads
- 🔌 **WebSocket Interception**: Monitor real-time communications
- 🔐 **Authentication Analysis**: Extract and analyze API keys and tokens
- ⏱️ **Rate Limit Testing**: Analyze API rate limiting mechanisms
- 🚀 **Brute Force Discovery**: Find hidden endpoints
- 📊 **Comprehensive Reporting**: Detailed analysis results

## Installation

```bash
pip install -r requirements.txt
```

## Usage

### Basic API Analysis
```bash
python api_reverser.py analyze --url "https://api.example.com/v1/users"
```

### With Proxy (for Burp Suite integration)
```bash
python api_reverser.py analyze --url "https://api.example.com/v1/users" --proxy "http://127.0.0.1:8080"
```

### WebSocket Interception
```bash
python api_reverser.py websocket --url "wss://api.example.com/ws" --duration 60
```

### Endpoint Fuzzing
```bash
python api_reverser.py fuzz --base-url "https://api.example.com" --endpoint "/v1/users" --params '{"id": "1"}'
```

## Advanced Features

### JWT Token Analysis
Automatically decode and analyze JWT tokens found in responses.

### Signature Generation
Generate HMAC signatures for APIs that require request signing.

### Rate Limiting Analysis
Test API rate limits and identify bypass techniques.

### Vulnerability Detection
- SQL Injection
- XSS
- Path Traversal
- Command Injection
- NoSQL Injection

## Integration

Works seamlessly with:
- Burp Suite (via proxy)
- OWASP ZAP
- Custom automation scripts

## Legal Notice

This tool is for authorized security testing only. Always obtain proper permission before testing APIs.
