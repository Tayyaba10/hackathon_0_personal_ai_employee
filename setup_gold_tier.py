"""
Gold Tier Setup Script - Automated setup for AI Employee Gold Tier.

This script:
1. Checks all prerequisites
2. Installs dependencies
3. Creates necessary directories
4. Validates configuration
5. Provides setup instructions

Usage:
    python setup_gold_tier.py
"""

import os
import sys
import subprocess
from pathlib import Path


class GoldTierSetup:
    """Automated setup for Gold Tier."""

    def __init__(self):
        self.project_root = Path(__file__).parent
        self.vault_path = self.project_root / 'AI_Employee_Vault'
        self.watchers_path = self.project_root / 'watchers'
        self.odoo_path = self.project_root / 'odoo'
        self.mcp_path = self.project_root / 'mcp-servers'

        self.errors = []
        self.warnings = []
        self.success = []

    def print_header(self, text: str):
        """Print formatted header."""
        print("\n" + "=" * 60)
        print(f"  {text}")
        print("=" * 60)

    def print_status(self, status: str, message: str):
        """Print status message."""
        icons = {
            'ok': '✓',
            'error': '✗',
            'warning': '⚠',
            'info': 'ℹ'
        }
        icon = icons.get(status.lower(), '•')
        print(f"  {icon} {message}")

    def check_python_version(self) -> bool:
        """Check Python version."""
        self.print_header("Checking Python Version")

        version = sys.version_info
        if version.major >= 3 and version.minor >= 13:
            self.print_status('ok', f'Python {version.major}.{version.minor}.{version.micro} - OK')
            self.success.append('Python version check passed')
            return True
        else:
            error_msg = f'Python 3.13+ required, found {version.major}.{version.minor}'
            self.print_status('error', error_msg)
            self.errors.append(error_msg)
            return False

    def check_docker(self) -> bool:
        """Check Docker installation."""
        self.print_header("Checking Docker")

        try:
            result = subprocess.run(
                ['docker', '--version'],
                capture_output=True,
                text=True,
                timeout=10
            )
            if result.returncode == 0:
                self.print_status('ok', f'Docker installed: {result.stdout.strip()}')
                self.success.append('Docker check passed')

                # Check if Docker is running
                result = subprocess.run(
                    ['docker', 'info'],
                    capture_output=True,
                    text=True,
                    timeout=10
                )
                if result.returncode == 0:
                    self.print_status('ok', 'Docker daemon is running')
                    return True
                else:
                    self.print_status('warning', 'Docker daemon may not be running')
                    self.warnings.append('Docker daemon status unclear')
                    return True
            else:
                error_msg = 'Docker command failed'
                self.print_status('error', error_msg)
                self.errors.append(error_msg)
                return False
        except FileNotFoundError:
            error_msg = 'Docker not found in PATH'
            self.print_status('error', error_msg)
            self.errors.append(error_msg)
            return False
        except Exception as e:
            error_msg = f'Docker check failed: {e}'
            self.print_status('error', error_msg)
            self.errors.append(error_msg)
            return False

    def check_directories(self) -> bool:
        """Check required directories exist."""
        self.print_header("Checking Directories")

        required_dirs = [
            self.vault_path,
            self.vault_path / 'Needs_Action',
            self.vault_path / 'Done',
            self.vault_path / 'Plans',
            self.vault_path / 'Pending_Approval',
            self.vault_path / 'Approved',
            self.vault_path / 'Rejected',
            self.vault_path / 'Logs',
            self.vault_path / 'Logs' / 'Audit',
            self.vault_path / 'Briefings',
            self.vault_path / 'Accounting',
            self.vault_path / 'Social_Media',
            self.watchers_path,
            self.odoo_path,
            self.mcp_path / 'odoo-mcp',
            self.mcp_path / 'facebook-mcp',
        ]

        all_exist = True
        for dir_path in required_dirs:
            if dir_path.exists():
                self.print_status('ok', f'{dir_path.relative_to(self.project_root)}')
            else:
                try:
                    dir_path.mkdir(parents=True, exist_ok=True)
                    self.print_status('ok', f'{dir_path.relative_to(self.project_root)} (created)')
                    self.success.append(f'Created directory: {dir_path}')
                except Exception as e:
                    self.print_status('error', f'{dir_path.relative_to(self.project_root)} - {e}')
                    self.errors.append(f'Failed to create directory: {dir_path}')
                    all_exist = False

        return all_exist

    def install_dependencies(self) -> bool:
        """Install Python dependencies."""
        self.print_header("Installing Dependencies")

        requirements_file = self.watchers_path / 'requirements.txt'

        if not requirements_file.exists():
            error_msg = f'requirements.txt not found at {requirements_file}'
            self.print_status('error', error_msg)
            self.errors.append(error_msg)
            return False

        try:
            self.print_status('info', 'Installing Python packages...')
            result = subprocess.run(
                [sys.executable, '-m', 'pip', 'install', '-r', str(requirements_file)],
                capture_output=True,
                text=True,
                timeout=300
            )

            if result.returncode == 0:
                self.print_status('ok', 'Dependencies installed successfully')
                self.success.append('Dependencies installed')
                return True
            else:
                error_msg = f'pip install failed: {result.stderr[:200]}'
                self.print_status('error', error_msg)
                self.errors.append(error_msg)
                return False
        except subprocess.TimeoutExpired:
            error_msg = 'pip install timed out'
            self.print_status('error', error_msg)
            self.errors.append(error_msg)
            return False
        except Exception as e:
            error_msg = f'Dependency installation failed: {e}'
            self.print_status('error', error_msg)
            self.errors.append(error_msg)
            return False

    def check_environment_variables(self) -> bool:
        """Check environment variables."""
        self.print_header("Checking Environment Variables")

        required_vars = {
            'AI_EMPLOYEE_VAULT': 'Path to Obsidian vault',
        }

        optional_vars = {
            'ODOO_URL': 'Odoo server URL (default: http://localhost:8069)',
            'ODOO_DB': 'Odoo database name (default: odoo)',
            'ODOO_USERNAME': 'Odoo username (default: admin)',
            'ODOO_PASSWORD': 'Odoo password (default: admin)',
            'ODOO_MCP_URL': 'Odoo MCP server URL (default: http://localhost:8810)',
            'FACEBOOK_ACCESS_TOKEN': 'Facebook Page Access Token',
            'FACEBOOK_PAGE_ID': 'Facebook Page ID',
            'FACEBOOK_MCP_URL': 'Facebook MCP server URL (default: http://localhost:8811)',
            'INSTAGRAM_BUSINESS_ACCOUNT_ID': 'Instagram Business Account ID',
        }

        all_set = True

        for var, description in required_vars.items():
            value = os.getenv(var)
            if value:
                self.print_status('ok', f'{var} is set')
            else:
                self.print_status('warning', f'{var} not set ({description})')
                self.warnings.append(f'{var} not set')
                # Not critical, will use defaults

        for var, description in optional_vars.items():
            value = os.getenv(var)
            if value:
                # Mask sensitive values
                if 'TOKEN' in var or 'PASSWORD' in var:
                    masked = value[:4] + '...' + value[-4:] if len(value) > 8 else '***'
                else:
                    masked = value
                self.print_status('ok', f'{var} is set: {masked}')
            else:
                self.print_status('info', f'{var} not set (optional - {description})')

        return all_set

    def validate_gold_tier_files(self) -> bool:
        """Validate Gold Tier files exist."""
        self.print_header("Validating Gold Tier Files")

        required_files = [
            'README_GOLD.md',
            'GOLD_TIER_SUMMARY.md',
            'GOLD_TIER_TESTING_GUIDE.md',
            'odoo/docker-compose.yml',
            'odoo/README.md',
            'mcp-servers/odoo-mcp/odoo_mcp_server.py',
            'mcp-servers/odoo-mcp/start-server.bat',
            'mcp-servers/facebook-mcp/facebook_mcp_server.py',
            'mcp-servers/facebook-mcp/start-server.bat',
            'watchers/facebook_watcher.py',
            'watchers/orchestrator_gold.py',
            'watchers/ceo_briefing_generator.py',
            'watchers/audit_logger.py',
            'watchers/retry_handler.py',
        ]

        all_exist = True
        for file_path in required_files:
            full_path = self.project_root / file_path
            if full_path.exists():
                self.print_status('ok', file_path)
            else:
                self.print_status('error', f'{file_path} - MISSING')
                self.errors.append(f'Missing file: {file_path}')
                all_exist = False

        return all_exist

    def print_summary(self):
        """Print setup summary."""
        self.print_header("Setup Summary")

        if self.success:
            self.print_status('ok', f'Success: {len(self.success)} checks passed')

        if self.warnings:
            self.print_status('warning', f'Warnings: {len(self.warnings)} issues')
            for warning in self.warnings:
                print(f'    • {warning}')

        if self.errors:
            self.print_status('error', f'Errors: {len(self.errors)} issues')
            for error in self.errors:
                print(f'    • {error}')

        print("\n" + "-" * 60)

        if not self.errors:
            print("\n  ✓ Gold Tier setup completed successfully!")
            print("\n  Next Steps:")
            print("  1. Start Odoo: cd odoo && docker-compose up -d")
            print("  2. Set environment variables (see README_GOLD.md)")
            print("  3. Start MCP servers (see testing guide)")
            print("  4. Start watchers and orchestrator")
            print("  5. Run Qwen Code with Ralph Wiggum loop")
        else:
            print("\n  ✗ Setup completed with errors. Please fix the issues above.")
            print("\n  Common fixes:")
            print("  - Install Docker Desktop: https://www.docker.com/products/docker-desktop")
            print("  - Upgrade Python: https://www.python.org/downloads/")
            print("  - Install dependencies: pip install -r watchers/requirements.txt")

        print("\n" + "=" * 60 + "\n")

    def run(self) -> bool:
        """Run complete setup process."""
        print("\n" + "█" * 60)
        print("  AI Employee Gold Tier Setup")
        print("█" * 60)

        # Run all checks
        checks = [
            ('Python Version', self.check_python_version),
            ('Docker', self.check_docker),
            ('Directories', self.check_directories),
            ('Dependencies', self.install_dependencies),
            ('Environment', self.check_environment_variables),
            ('Gold Tier Files', self.validate_gold_tier_files),
        ]

        results = []
        for name, check_func in checks:
            try:
                result = check_func()
                results.append((name, result))
            except Exception as e:
                self.print_status('error', f'{name} check failed: {e}')
                self.errors.append(f'{name} check failed: {e}')
                results.append((name, False))

        # Print summary
        self.print_summary()

        # Return overall success
        return len(self.errors) == 0


def main():
    """Main entry point."""
    setup = GoldTierSetup()
    success = setup.run()

    sys.exit(0 if success else 1)


if __name__ == '__main__':
    main()
