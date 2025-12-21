"""
Deploy script for GitHub Pages.

This script helps deploy the docs/ folder to GitHub Pages.
GitHub Pages will automatically serve from the docs/ folder when configured.
"""

import subprocess
import sys
from pathlib import Path


def deploy_pages():
    """Deploy GitHub Pages documentation."""
    print("Deploying GitHub Pages...")
    print("-" * 50)

    # Check if we're in a git repository
    try:
        subprocess.run(["git", "status"], check=True, capture_output=True)
    except subprocess.CalledProcessError:
        print("ERROR: Not in a git repository")
        return 1

    # Check if docs folder exists
    docs_path = Path("docs")
    if not docs_path.exists():
        print("ERROR: docs/ folder not found")
        return 1

    # Check required files
    required_files = [
        docs_path / "index.html",
        docs_path / "css" / "style.css"
    ]

    for file_path in required_files:
        if not file_path.exists():
            print(f"ERROR: Required file not found: {file_path}")
            return 1

    print("\nAll required files found:")
    for file_path in required_files:
        print(f"  ✓ {file_path}")

    print("\n" + "=" * 50)
    print("GitHub Pages Setup Instructions:")
    print("=" * 50)
    print("\n1. Push this code to GitHub:")
    print("   git add docs/")
    print("   git commit -m 'Add GitHub Pages documentation'")
    print("   git push origin main")
    print("\n2. Enable GitHub Pages in repository settings:")
    print("   - Go to: https://github.com/sergioatanacio/CurvePDF/settings/pages")
    print("   - Source: Deploy from a branch")
    print("   - Branch: main")
    print("   - Folder: /docs")
    print("   - Click 'Save'")
    print("\n3. Wait 1-2 minutes for deployment")
    print("\n4. Visit your site:")
    print("   https://sergioatanacio.github.io/CurvePDF/")
    print("\n" + "=" * 50)
    print("\nNote: GitHub Pages must be enabled manually in repository settings.")
    print("This script verifies files are ready for deployment.")
    print("=" * 50)

    return 0


if __name__ == "__main__":
    sys.exit(deploy_pages())
