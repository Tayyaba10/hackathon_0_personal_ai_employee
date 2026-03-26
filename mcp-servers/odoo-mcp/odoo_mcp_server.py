"""
Odoo MCP Server - Model Context Protocol server for Odoo Community integration.

This server provides tools for interacting with Odoo Community Edition via JSON-RPC API.
Supports invoicing, accounting, contacts, and CRM operations.

Gold Tier Feature: Full ERP integration for AI Employee
"""

import json
import logging
import os
import sys
from http.server import HTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
from typing import Dict, Any, Optional, List
from datetime import datetime, timedelta
import requests

# Setup logging
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger('OdooMCP')


class OdooClient:
    """Client for Odoo JSON-RPC API."""

    def __init__(self, url: str, db: str, username: str, password: str):
        """
        Initialize Odoo client.

        Args:
            url: Odoo server URL (e.g., http://localhost:8069)
            db: Database name
            username: Odoo username (email)
            password: Odoo password
        """
        self.url = url.rstrip('/')
        self.db = db
        self.username = username
        self.password = password
        self.uid = None
        self.session = requests.Session()

        # Authenticate
        self._authenticate()

    def _authenticate(self):
        """Authenticate with Odoo and get user ID."""
        endpoint = f"{self.url}/jsonrpc"
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "service": "common",
                "method": "authenticate",
                "args": [self.db, self.username, self.password, {}]
            },
            "id": 1
        }

        try:
            response = self.session.post(endpoint, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()

            if 'result' in result and result['result']:
                self.uid = result['result']
                logger.info(f"Authenticated with Odoo as user ID: {self.uid}")
            else:
                logger.error("Odoo authentication failed")
                raise Exception("Odoo authentication failed")
        except Exception as e:
            logger.error(f"Error authenticating with Odoo: {e}")
            raise

    def _execute(self, model: str, method: str, args: List = None, kwargs: Dict = None):
        """
        Execute a method on an Odoo model.

        Args:
            model: Odoo model name (e.g., 'account.move')
            method: Method to call (e.g., 'create', 'search_read')
            args: Positional arguments
            kwargs: Keyword arguments

        Returns:
            Method result
        """
        if args is None:
            args = []
        if kwargs is None:
            kwargs = {}

        endpoint = f"{self.url}/jsonrpc"
        payload = {
            "jsonrpc": "2.0",
            "method": "call",
            "params": {
                "service": "object",
                "method": "execute",
                "args": [self.db, self.uid, self.password, model, method] + args
            },
            "id": 2
        }

        try:
            response = self.session.post(endpoint, json=payload, timeout=30)
            response.raise_for_status()
            result = response.json()

            if 'result' in result:
                return result['result']
            else:
                logger.error(f"Odoo execute error: {result}")
                raise Exception(f"Odoo execute error: {result}")
        except Exception as e:
            logger.error(f"Error executing {method} on {model}: {e}")
            raise

    def create_invoice(self, partner_name: str, partner_email: str,
                       amount: float, description: str) -> Dict[str, Any]:
        """
        Create a customer invoice in Odoo.

        Args:
            partner_name: Customer name
            partner_email: Customer email
            amount: Invoice amount (without tax)
            description: Invoice line description

        Returns:
            Invoice details including ID and number
        """
        logger.info(f"Creating invoice for {partner_name}: ${amount}")

        # Step 1: Find or create partner (contact)
        partner_id = self._find_or_create_partner(partner_name, partner_email)

        # Step 2: Find account for revenue
        account_id = self._get_revenue_account()

        # Step 3: Create invoice
        invoice_data = {
            'move_type': 'out_invoice',
            'partner_id': partner_id,
            'invoice_line_ids': [(0, 0, {
                'name': description,
                'quantity': 1,
                'price_unit': amount,
                'account_id': account_id,
            })]
        }

        invoice_id = self._execute('account.move', 'create', [invoice_data])
        logger.info(f"Created invoice ID: {invoice_id}")

        # Step 4: Get invoice number
        invoice = self._execute('account.move', 'search_read', [
            [('id', '=', invoice_id)],
            ['name', 'invoice_date', 'amount_total', 'state']
        ])

        return {
            'id': invoice_id,
            'number': invoice[0]['name'] if invoice else 'Draft',
            'amount': amount,
            'partner': partner_name,
            'state': invoice[0]['state'] if invoice else 'draft',
            'success': True
        }

    def _find_or_create_partner(self, name: str, email: str) -> int:
        """Find existing partner or create new one."""
        # Search for existing partner by email
        partners = self._execute('res.partner', 'search_read', [
            [('email', '=', email)],
            ['id', 'name']
        ])

        if partners:
            logger.info(f"Found existing partner: {partners[0]['name']}")
            return partners[0]['id']

        # Create new partner
        partner_id = self._execute('res.partner', 'create', [{
            'name': name,
            'email': email,
            'customer_rank': 1,
        }])
        logger.info(f"Created new partner ID: {partner_id}")
        return partner_id

    def _get_revenue_account(self) -> int:
        """Get the default revenue account."""
        accounts = self._execute('account.account', 'search_read', [
            [('account_type', '=', 'income')],
            ['id', 'name']
        ], {'limit': 1})

        if accounts:
            return accounts[0]['id']

        # Fallback: search for account with code starting with 4
        accounts = self._execute('account.account', 'search_read', [
            [('code', '=like', '4%')],
            ['id']
        ], {'limit': 1})

        if accounts:
            return accounts[0]['id']

        raise Exception("No revenue account found. Please configure one in Odoo.")

    def list_invoices(self, days: int = 30) -> List[Dict[str, Any]]:
        """
        List invoices from the last N days.

        Args:
            days: Number of days to look back

        Returns:
            List of invoice details
        """
        date_from = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        invoices = self._execute('account.move', 'search_read', [
            [
                ('move_type', 'in', ['out_invoice', 'in_invoice']),
                ('invoice_date', '>=', date_from)
            ],
            ['name', 'partner_id', 'invoice_date', 'amount_total', 'state', 'payment_state']
        ], {'order': 'invoice_date DESC'})

        result = []
        for inv in invoices:
            partner = self._execute('res.partner', 'read', [inv['partner_id'][0], ['name']])
            result.append({
                'id': inv['id'],
                'number': inv['name'],
                'partner': partner[0]['name'] if partner else 'Unknown',
                'date': inv['invoice_date'],
                'amount': inv['amount_total'],
                'state': inv['state'],
                'payment_state': inv.get('payment_state', 'not_paid')
            })

        return result

    def sync_transactions(self, days: int = 30) -> Dict[str, Any]:
        """
        Sync bank transactions and invoices.

        Args:
            days: Number of days to sync

        Returns:
            Summary of synced data
        """
        date_from = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        # Sync invoices
        invoices = self.list_invoices(days)

        # Sync bank statements
        bank_statements = self._execute('account.bank.statement.line', 'search_read', [
            [('date', '>=', date_from)],
            ['name', 'date', 'amount', 'partner_id', 'ref']
        ], {'order': 'date DESC'})

        # Sync payments
        payments = self._execute('account.payment', 'search_read', [
            [('date', '>=', date_from)],
            ['name', 'date', 'amount', 'partner_id', 'payment_type']
        ], {'order': 'date DESC'})

        return {
            'invoices': invoices,
            'bank_statements': bank_statements,
            'payments': payments,
            'summary': {
                'total_invoices': len(invoices),
                'total_bank_transactions': len(bank_statements),
                'total_payments': len(payments),
                'period_days': days
            }
        }

    def get_financial_summary(self, days: int = 30) -> Dict[str, Any]:
        """
        Get financial summary for CEO briefing.

        Args:
            days: Number of days for summary

        Returns:
            Financial metrics
        """
        date_from = (datetime.now() - timedelta(days=days)).strftime('%Y-%m-%d')

        # Total receivables
        receivables = self._execute('account.move', 'search_read', [
            [
                ('move_type', '=', 'out_invoice'),
                ('payment_state', '!=', 'paid'),
                ('state', '=', 'posted')
            ],
            ['amount_total', 'amount_residual']
        ])

        # Total paid invoices
        paid = self._execute('account.move', 'search_read', [
            [
                ('move_type', '=', 'out_invoice'),
                ('payment_state', '=', 'paid'),
                ('invoice_date', '>=', date_from)
            ],
            ['amount_total']
        ])

        total_receivable = sum(inv.get('amount_residual', 0) for inv in receivables)
        total_revenue = sum(inv.get('amount_total', 0) for inv in paid)

        return {
            'total_revenue': total_revenue,
            'total_receivables': total_receivable,
            'pending_invoices': len(receivables),
            'paid_invoices': len(paid),
            'period_days': days
        }


class OdooMCPServer:
    """HTTP server for Odoo MCP tools."""

    def __init__(self, host: str = 'localhost', port: int = 8810):
        self.host = host
        self.port = port
        self.client: Optional[OdooClient] = None

        # Get configuration from environment
        self.url = os.getenv('ODOO_URL', 'http://localhost:8069')
        self.db = os.getenv('ODOO_DB', 'odoo')
        self.username = os.getenv('ODOO_USERNAME', 'admin')
        self.password = os.getenv('ODOO_PASSWORD', 'admin')

    def initialize_client(self):
        """Initialize Odoo client."""
        try:
            self.client = OdooClient(self.url, self.db, self.username, self.password)
            logger.info("Odoo client initialized")
            return True
        except Exception as e:
            logger.error(f"Failed to initialize Odoo client: {e}")
            return False

    def handle_tool_call(self, tool: str, arguments: Dict) -> Dict[str, Any]:
        """
        Handle MCP tool call.

        Args:
            tool: Tool name
            arguments: Tool arguments

        Returns:
            Tool result
        """
        if not self.client:
            return {'success': False, 'error': 'Odoo client not initialized'}

        try:
            if tool == 'odoo_create_invoice':
                return self.client.create_invoice(
                    arguments.get('partner_name', 'Unknown'),
                    arguments.get('partner_email', ''),
                    arguments.get('amount', 0.0),
                    arguments.get('description', 'Invoice')
                )

            elif tool == 'odoo_list_invoices':
                return {
                    'success': True,
                    'invoices': self.client.list_invoices(
                        arguments.get('days', 30)
                    )
                }

            elif tool == 'odoo_sync_transactions':
                return {
                    'success': True,
                    'data': self.client.sync_transactions(
                        arguments.get('days', 30)
                    )
                }

            elif tool == 'odoo_get_financial_summary':
                return {
                    'success': True,
                    'summary': self.client.get_financial_summary(
                        arguments.get('days', 30)
                    )
                }

            else:
                return {'success': False, 'error': f'Unknown tool: {tool}'}

        except Exception as e:
            logger.error(f"Error executing tool {tool}: {e}")
            return {'success': False, 'error': str(e)}


class MCPRequestHandler(BaseHTTPRequestHandler):
    """HTTP request handler for MCP server."""

    server_instance: OdooMCPServer = None

    def do_POST(self):
        """Handle POST requests (tool calls)."""
        content_length = int(self.headers.get('Content-Length', 0))
        body = self.rfile.read(content_length).decode('utf-8')

        try:
            request = json.loads(body)
            tool = request.get('tool')
            arguments = request.get('arguments', {})

            logger.info(f"Tool call: {tool}")

            result = self.server_instance.handle_tool_call(tool, arguments)

            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps(result).encode('utf-8'))

        except Exception as e:
            logger.error(f"Error handling request: {e}")
            self.send_response(500)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            self.wfile.write(json.dumps({'error': str(e)}).encode('utf-8'))

    def do_GET(self):
        """Handle GET requests (health check)."""
        parsed_path = urlparse(self.path)

        if parsed_path.path == '/health':
            self.send_response(200)
            self.send_header('Content-Type', 'application/json')
            self.end_headers()
            response = {
                'status': 'healthy',
                'odoo_connected': self.server_instance.client is not None
            }
            self.wfile.write(json.dumps(response).encode('utf-8'))
        else:
            self.send_response(404)
            self.end_headers()

    def log_message(self, format, *args):
        """Override to use our logger."""
        logger.info(f"{self.address_string()} - {format % args}")


def main():
    """Start the Odoo MCP server."""
    import argparse

    parser = argparse.ArgumentParser(description='Odoo MCP Server')
    parser.add_argument('--host', default='localhost', help='Host to bind to')
    parser.add_argument('--port', type=int, default=8810, help='Port to listen on')
    args = parser.parse_args()

    server = OdooMCPServer(args.host, args.port)

    # Initialize Odoo client
    if not server.initialize_client():
        logger.error("Failed to initialize Odoo client. Exiting.")
        sys.exit(1)

    # Start HTTP server
    httpd = HTTPServer((args.host, args.port), MCPRequestHandler)
    MCPRequestHandler.server_instance = server

    logger.info(f"Odoo MCP Server started on http://{args.host}:{args.port}")
    logger.info("Available tools:")
    logger.info("  - odoo_create_invoice")
    logger.info("  - odoo_list_invoices")
    logger.info("  - odoo_sync_transactions")
    logger.info("  - odoo_get_financial_summary")

    try:
        httpd.serve_forever()
    except KeyboardInterrupt:
        logger.info("Server stopped by user")
        httpd.shutdown()


if __name__ == '__main__':
    main()
