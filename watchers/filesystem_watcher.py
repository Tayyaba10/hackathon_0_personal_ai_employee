"""
File System Watcher - Monitors a drop folder for new files.

This watcher monitors a designated "drop folder" for new files. When a file
is added, it creates a corresponding action file in the Needs_Action folder
for Qwen Code to process.

Bronze Tier Deliverable: File system monitoring watcher
"""

import shutil
import hashlib
from pathlib import Path
from datetime import datetime
from typing import Dict, List, Optional

from base_watcher import BaseWatcher, get_vault_path


class FilesystemWatcher(BaseWatcher):
    """
    Watches a drop folder for new files and creates action files.
    
    Usage:
        watcher = FilesystemWatcher(vault_path='/path/to/vault')
        watcher.run()
    """
    
    def __init__(self, vault_path: str, drop_folder: Optional[str] = None, 
                 check_interval: int = 30):
        """
        Initialize the filesystem watcher.
        
        Args:
            vault_path: Path to the Obsidian vault root directory
            drop_folder: Path to the folder to monitor (defaults to vault/Inbox)
            check_interval: How often to check for new files (in seconds)
        """
        super().__init__(vault_path, check_interval)
        
        self.drop_folder = Path(drop_folder) if drop_folder else self.inbox
        self.drop_folder.mkdir(parents=True, exist_ok=True)
        
        # Track processed files to avoid duplicates
        self.processed_files: Dict[str, str] = {}  # filename -> file hash
        self._load_processed_files()
        
        self.logger.info(f'Monitoring drop folder: {self.drop_folder}')
    
    def _load_processed_files(self):
        """Load the list of already processed files from cache."""
        cache_file = self.logs / 'processed_files.cache'
        if cache_file.exists():
            try:
                content = cache_file.read_text()
                for line in content.strip().split('\n'):
                    if '|' in line:
                        filename, file_hash = line.split('|', 1)
                        self.processed_files[filename] = file_hash
                self.logger.info(f'Loaded {len(self.processed_files)} cached file entries')
            except Exception as e:
                self.logger.warning(f'Could not load cache: {e}')
    
    def _save_processed_files(self):
        """Save the list of processed files to cache."""
        cache_file = self.logs / 'processed_files.cache'
        try:
            content = '\n'.join(f'{k}|{v}' for k, v in self.processed_files.items())
            cache_file.write_text(content)
        except Exception as e:
            self.logger.warning(f'Could not save cache: {e}')
    
    def _get_file_hash(self, file_path: Path) -> str:
        """
        Calculate MD5 hash of a file.
        
        Args:
            file_path: Path to the file
            
        Returns:
            MD5 hash string
        """
        hash_md5 = hashlib.md5()
        with open(file_path, 'rb') as f:
            for chunk in iter(lambda: f.read(4096), b''):
                hash_md5.update(chunk)
        return hash_md5.hexdigest()
    
    def check_for_updates(self) -> List[Path]:
        """
        Check the drop folder for new files.
        
        Returns:
            List of paths to new files
        """
        new_files = []
        
        try:
            for file_path in self.drop_folder.iterdir():
                if file_path.is_file() and not file_path.name.endswith('.md'):
                    # Skip already processed files
                    if file_path.name in self.processed_files:
                        # Check if file has changed
                        current_hash = self._get_file_hash(file_path)
                        if current_hash == self.processed_files[file_path.name]:
                            continue
                    
                    new_files.append(file_path)
        except Exception as e:
            self.logger.error(f'Error scanning drop folder: {e}')
        
        return new_files
    
    def create_action_file(self, file_path: Path) -> Path:
        """
        Create a markdown action file for a dropped file.
        
        Args:
            file_path: Path to the dropped file
            
        Returns:
            Path to the created action file
        """
        # Calculate file hash and mark as processed
        file_hash = self._get_file_hash(file_path)
        self.processed_files[file_path.name] = file_hash
        self._save_processed_files()
        
        # Get file metadata
        stat = file_path.stat()
        file_size = stat.st_size
        created_time = datetime.fromtimestamp(stat.st_ctime).isoformat()
        modified_time = datetime.fromtimestamp(stat.st_mtime).isoformat()
        
        # Copy file to vault
        dest_path = self.needs_action / f'FILE_{file_path.name}'
        try:
            shutil.copy2(file_path, dest_path)
        except Exception as e:
            self.logger.error(f'Error copying file: {e}')
            raise
        
        # Create metadata markdown file
        meta_path = self.needs_action / f'FILE_{file_path.name}.meta.md'
        timestamp = datetime.now().isoformat()
        
        content = f'''---
type: file_drop
original_name: {file_path.name}
size: {file_size}
size_human: {self._human_readable_size(file_size)}
created: {created_time}
modified: {modified_time}
dropped_at: {timestamp}
status: pending
---

# File Dropped for Processing

## File Information
- **Original Name**: {file_path.name}
- **Size**: {self._human_readable_size(file_size)}
- **Dropped At**: {timestamp}

## File Location
- **Copied to**: `{dest_path.name}`
- **Original**: `{file_path}`

## Suggested Actions
- [ ] Review file content
- [ ] Extract relevant information
- [ ] Create follow-up tasks
- [ ] Move to /Done when complete

## Notes
*Add any notes or context about this file here.*

---
*Generated by FilesystemWatcher v0.1 (Bronze Tier)*
'''
        
        meta_path.write_text(content, encoding='utf-8')
        self.logger.info(f'Created action file: {meta_path.name}')
        
        # Remove original from drop folder after processing
        try:
            file_path.unlink()
            self.logger.debug(f'Removed original file from drop folder: {file_path.name}')
        except Exception as e:
            self.logger.warning(f'Could not remove original file: {e}')
        
        return meta_path
    
    def _human_readable_size(self, size_bytes: int) -> str:
        """
        Convert bytes to human-readable size string.
        
        Args:
            size_bytes: Size in bytes
            
        Returns:
            Human-readable size string (e.g., "1.5 MB")
        """
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} PB"


def main():
    """Main entry point for running the filesystem watcher."""
    import os
    
    # Get vault path from environment or use default
    vault_path = os.getenv('AI_EMPLOYEE_VAULT')
    if not vault_path:
        vault_path = get_vault_path()
    
    # Get drop folder from environment or use default
    drop_folder = os.getenv('DROP_FOLDER')
    
    print(f"AI Employee - Filesystem Watcher (Bronze Tier)")
    print(f"Vault: {vault_path}")
    print(f"Drop Folder: {drop_folder or 'vault/Inbox'}")
    print(f"Press Ctrl+C to stop\n")
    
    watcher = FilesystemWatcher(
        vault_path=str(vault_path),
        drop_folder=drop_folder,
        check_interval=30
    )
    watcher.run()


if __name__ == '__main__':
    main()
