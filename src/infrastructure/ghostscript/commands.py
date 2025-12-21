"""
Ghostscript command builders.

This module provides functions to build Ghostscript commands for different
PDF operations, particularly the Outline operation for converting fonts to curves.
"""

from pathlib import Path
from typing import List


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
        gs -dNOPAUSE -dBATCH -sDEVICE=pdfwrite -dNoOutputFonts \\
           -sOutputFile=output.pdf input.pdf
    """
    command = [
        "gs",                           # Ghostscript executable
        "-dNOPAUSE",                    # Don't pause between pages
        "-dBATCH",                      # Exit after processing
        "-sDEVICE=pdfwrite",            # PDF output device
        "-dNoOutputFonts",              # CRITICAL: Convert text to curves
        f"-sOutputFile={output_path}",  # Output file path
        str(input_path)                 # Input file path
    ]

    return command


# Constantesde flags útiles
GS_NO_PAUSE = "-dNOPAUSE"
GS_BATCH = "-dBATCH"
GS_DEVICE_PDF = "-sDEVICE=pdfwrite"
GS_NO_OUTPUT_FONTS = "-dNoOutputFonts"  # Key flag for outline conversion
GS_PREPRESS = "-dPDFSETTINGS=/prepress"  # High quality output
