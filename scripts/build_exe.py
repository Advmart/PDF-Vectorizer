"""
Build script for creating Windows executable with PyInstaller.

This script packages CurvePDF into a standalone .exe file for Windows.
"""

import subprocess
import sys
from pathlib import Path


def build_exe():
    """Build the Windows executable."""
    print("Building CurvePDF.exe...")
    print("-" * 50)

    # PyInstaller command
    cmd = [
        "pyinstaller",
        "--name=CurvePDF",
        "--onefile",  # Single executable file
        "--windowed",  # No console window (GUI mode)
        "--icon=NONE",  # Add icon path here if available
        "--add-data=src;src",  # Include source code
        "--add-data=third_party/ghostscript/bin;ghostscript/bin",  # Include Ghostscript binaries
        "--add-data=third_party/ghostscript/lib;ghostscript/lib",  # Include Ghostscript libraries
        "--hidden-import=tkinter",
        "--hidden-import=src.domain.models.job",
        "--hidden-import=src.domain.models.pdf",
        "--hidden-import=src.domain.services.outline_service",
        "--hidden-import=src.application.use_cases.outline_pdf",
        "--hidden-import=src.infrastructure.ghostscript.adapter",
        "--clean",  # Clean cache
        "src/main.py"
    ]

    try:
        result = subprocess.run(cmd, check=True)

        if result.returncode == 0:
            print("\n" + "=" * 50)
            print("SUCCESS! Executable built.")
            print("=" * 50)
            print("\nExecutable location: dist/CurvePDF.exe")
            print("\nIMPORTANT:")
            print("- Ghostscript must be installed on the target system")
            print("- Ghostscript 'gs' command must be in PATH")
            print("\nTo test: dist\\CurvePDF.exe")

        return 0

    except subprocess.CalledProcessError as e:
        print(f"\nERROR: Build failed with code {e.returncode}")
        print("\nMake sure PyInstaller is installed:")
        print("  pip install pyinstaller")
        return 1
    except FileNotFoundError:
        print("\nERROR: PyInstaller not found")
        print("\nInstall with:")
        print("  pip install pyinstaller")
        return 1


if __name__ == "__main__":
    sys.exit(build_exe())
