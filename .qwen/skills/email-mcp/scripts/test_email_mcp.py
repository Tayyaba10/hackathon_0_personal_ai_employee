#!/usr/bin/env python3
"""Test Email MCP Server"""

import requests
import json

MCP_URL = "http://localhost:8809"

# Test 1: Health check
print("Test 1: Health Check")
response = requests.get(f"{MCP_URL}/health")
print(f"Status: {response.status_code}")
print(f"Response: {response.json()}")
print()

# Test 2: Send email
print("Test 2: Send Email")
TEST_EMAIL = input("Enter your Gmail address to test: ").strip()

if not TEST_EMAIL:
    print("No email provided. Skipping test.")
    exit(0)

payload = {
    "tool": "email_send",
    "arguments": {
        "to": TEST_EMAIL,
        "subject": "Test from AI Employee MCP",
        "body": "This is a test email from the AI Employee Silver Tier. If you receive this, the MCP server is working correctly!"
    }
}

print(f"Sending test email to: {TEST_EMAIL}")
print(f"Payload: {json.dumps(payload, indent=2)}")

response = requests.post(
    f"{MCP_URL}/call",
    json=payload,
    timeout=30
)

print(f"\nResponse Status: {response.status_code}")
print(f"Response: {json.dumps(response.json(), indent=2)}")

if response.status_code == 200:
    result = response.json()
    if result.get('success'):
        print("\n✓ Email sent successfully!")
        print(f"  Message ID: {result.get('messageId')}")
    else:
        print(f"\n✗ Email failed: {result}")
else:
    print(f"\n✗ HTTP Error: {response.status_code}")
    print(f"Error details: {response.json()}")
