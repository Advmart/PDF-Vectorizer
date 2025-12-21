"""
Ghostscript command builders.

This module provides functions to build Ghostscript commands for different
PDF operations, particularly the Outline operation for converting fonts to curves.
"""

import os
import sys
import platform
import shutil
from pathlib import Path
from typing import List, Optional


def find_ghostscript() -> Optional[str]:
    """
    Find Ghostscript executable in the system.

    Searches for Ghostscript in this order:
    1. Embedded third_party directory (bundled with app)
    2. Same directory as executable (for PyInstaller)
    3. PATH environment variable
    4. Common installation directories (Windows)

    Returns:
        Path to Ghostscript executable, or None if not found
    """
    system = platform.system()

    # Check if running as PyInstaller bundle
    if getattr(sys, 'frozen', False):
        # Running as compiled executable
        bundle_dir = Path(sys._MEIPASS)  # PyInstaller temp folder

        # Check in PyInstaller bundle
        if system == "Windows":
            for exe_name in ["gswin64c.exe", "gswin32c.exe"]:
                exe_path = bundle_dir / "ghostscript" / "bin" / exe_name
                if exe_path.exists():
                    return str(exe_path)

    # Check embedded third_party directory (for development/source)
    # Get the root directory of the project
    if getattr(sys, 'frozen', False):
        # Frozen (PyInstaller)
        app_dir = Path(sys.executable).parent
    else:
        # Running from source
        app_dir = Path(__file__).parent.parent.parent.parent

    embedded_path = app_dir / "third_party" / "ghostscript" / "bin"
    if embedded_path.exists():
        if system == "Windows":
            for exe_name in ["gswin64c.exe", "gswin32c.exe", "gs.exe"]:
                exe_path = embedded_path / exe_name
                if exe_path.exists():
                    # Set GS_LIB environment variable for Ghostscript resources
                    lib_path = app_dir / "third_party" / "ghostscript" / "lib"
                    if lib_path.exists():
                        os.environ['GS_LIB'] = str(lib_path)
                    return str(exe_path)
        else:
            exe_path = embedded_path / "gs"
            if exe_path.exists():
                lib_path = app_dir / "third_party" / "ghostscript" / "lib"
                if lib_path.exists():
                    os.environ['GS_LIB'] = str(lib_path)
                return str(exe_path)

    # Try to find in PATH
    if system == "Windows":
        for exe_name in ["gswin64c.exe", "gswin32c.exe", "gs.exe"]:
            gs_path = shutil.which(exe_name)
            if gs_path:
                return gs_path
    else:
        gs_path = shutil.which("gs")
        if gs_path:
            return gs_path

    # Check common Windows installation directories
    if system == "Windows":
        common_paths = [
            Path("C:/Program Files/gs"),
            Path("C:/Program Files (x86)/gs"),
        ]

        for base_path in common_paths:
            if base_path.exists():
                # Search for gs*.exe in subdirectories
                for exe in base_path.rglob("gswin64c.exe"):
                    return str(exe)
                for exe in base_path.rglob("gswin32c.exe"):
                    return str(exe)

    # Not found
    return None


def build_outline_command(input_path: Path, output_path: Path) -> List[str]:
    """
    Build Ghostscript command for outline operation (fonts to curves).

    This command converts embedded fonts in a PDF to vector curves/outlines,
    making the PDF editable in Adobe Illustrator without font dependencies.

    Implements the command required for Axioms A7 and A8.

    Args:
        input_path: Path to the input PDF file
        output_path: Path to the output PDF file

    Returns:
        List of command arguments for subprocess execution

    Example command:
        gswin64c -dNOPAUSE -dBATCH -sDEVICE=pdfwrite -dNoOutputFonts \
           -sOutputFile=output.pdf input.pdf
    """
    # Find Ghostscript executable
    gs_exe = find_ghostscript()

    if not gs_exe:
        # Fallback to "gs" and let it fail with proper error
        gs_exe = "gs"

    command = [
        gs_exe,                         # Ghostscript executable
        "-dNOPAUSE",                    # Don't pause between pages
        "-dBATCH",                      # Exit after processing
        "-sDEVICE=pdfwrite",            # PDF output device
        "-dNoOutputFonts",              # CRITICAL: Convert text to curves
        f"-sOutputFile={output_path}",  # Output file path
        str(input_path)                 # Input file path
    ]

    return command


# Constantes de flags útiles
GS_NO_PAUSE = "-dNOPAUSE"
GS_BATCH = "-dBATCH"
GS_DEVICE_PDF = "-sDEVICE=pdfwrite"
GS_NO_OUTPUT_FONTS = "-dNoOutputFonts"  # Key flag for outline conversion
GS_PREPRESS = "-dPDFSETTINGS=/prepress"  # High quality output
