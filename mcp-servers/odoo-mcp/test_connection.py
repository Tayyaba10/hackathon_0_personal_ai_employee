"""
Test script for Odoo MCP Server.

Usage:
    python test_connection.py  # Test Odoo connection
    python mcp-client.py call -u http://localhost:8810 -t odoo_create_invoice -p '{"partner_name": "Test", "partner_email": "test@example.com", "amount": 100, "description": "Test"}'
"""

import requests
import json
import sys
import os

# Load environment variables
from dotenv import load_dotenv
load_dotenv()


def test_health():
    """Test server health endpoint."""
    try:
        response = requests.get('http://localhost:8810/health', timeout=10)
        print(f"Health check: {response.json()}")
        return response.json().get('status') == 'healthy'
    except Exception as e:
        print(f"Health check failed: {e}")
        return False


def test_create_invoice():
    """Test creating an invoice."""
    payload = {
        'tool': 'odoo_create_invoice',
        'arguments': {
            'partner_name': 'Test Client',
            'partner_email': 'test@example.com',
            'amount': 1500.00,
            'description': 'Test Consulting Services'
        }
    }

    try:
        response = requests.post('http://localhost:8810', json=payload, timeout=30)
        result = response.json()
        print(f"Create invoice result: {json.dumps(result, indent=2)}")
        return result.get('success', False)
    except Exception as e:
        print(f"Create invoice failed: {e}")
        return False


def test_list_invoices():
    """Test listing invoices."""
    payload = {
        'tool': 'odoo_list_invoices',
        'arguments': {
            'days': 30
        }
    }

    try:
        response = requests.post('http://localhost:8810', json=payload, timeout=30)
        result = response.json()
        print(f"List invoices result: {json.dumps(result, indent=2)}")
        return result.get('success', False)
    except Exception as e:
        print(f"List invoices failed: {e}")
        return False


def test_financial_summary():
    """Test financial summary."""
    payload = {
        'tool': 'odoo_get_financial_summary',
        'arguments': {
            'days': 30
        }
    }

    try:
        response = requests.post('http://localhost:8810', json=payload, timeout=30)
        result = response.json()
        print(f"Financial summary: {json.dumps(result, indent=2)}")
        return result.get('success', False)
    except Exception as e:
        print(f"Financial summary failed: {e}")
        return False


def main():
    """Run all tests."""
    print("=" * 50)
    print("Odoo MCP Server Tests")
    print("=" * 50)
    print()

    # Check environment
    print("Environment variables:")
    print(f"  ODOO_URL: {os.getenv('ODOO_URL', 'http://localhost:8069')}")
    print(f"  ODOO_DB: {os.getenv('ODOO_DB', 'odoo')}")
    print(f"  ODOO_USERNAME: {os.getenv('ODOO_USERNAME', 'admin')}")
    print()

    # Test 1: Health check
    print("Test 1: Health Check")
    if test_health():
        print("✓ Health check passed")
    else:
        print("✗ Health check failed")
        print("Make sure Odoo MCP server is running: python odoo_mcp_server.py")
        return
    print()

    # Test 2: Create invoice
    print("Test 2: Create Invoice")
    if test_create_invoice():
        print("✓ Invoice created successfully")
    else:
        print("✗ Invoice creation failed")
    print()

    # Test 3: List invoices
    print("Test 3: List Invoices")
    if test_list_invoices():
        print("✓ Invoices listed successfully")
    else:
        print("✗ Listing invoices failed")
    print()

    # Test 4: Financial summary
    print("Test 4: Financial Summary")
    if test_financial_summary():
        print("✓ Financial summary retrieved successfully")
    else:
        print("✗ Financial summary failed")
    print()

    print("=" * 50)
    print("Tests complete!")


if __name__ == '__main__':
    main()
