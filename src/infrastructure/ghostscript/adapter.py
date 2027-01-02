"""
Ghostscript Adapter - Infrastructure implementation.

This adapter implements the PDFProcessor port using Ghostscript as the
PDF processing engine. It converts domain operations into Ghostscript commands.
"""

import logging
import subprocess
from pathlib import Path
from src.domain.ports.pdf_processor import PDFProcessor
from src.domain.models.result import Result, success, failure
from src.infrastructure.ghostscript.commands import build_outline_command


logger = logging.getLogger(__name__)

# Subprocess timeout (seconds). Must stay below the gunicorn worker timeout
# (300s, see Dockerfile/Procfile) so that a slow conversion returns a proper
# error instead of being killed by the worker watchdog.
GS_TIMEOUT_SECONDS = 240


class GhostscriptAdapter(PDFProcessor):
    """
    Concrete implementation of PDFProcessor using Ghostscript.

    This adapter translates PDF processing requests into Ghostscript
    command-line operations. It handles command execution, error handling,
    and result mapping.

    Implements Axiom A11: engine(j)=Ghostscript for Outline operations.
    """

    def process_outline(self, input_path: Path, output_path: Path) -> Result[Path, str]:
        """
        Convert text in PDF to vector curves using Ghostscript.

        This method implements the outline conversion by calling Ghostscript
        with appropriate flags to convert embedded fonts to vector paths.

        Args:
            input_path: Path to the input PDF file
            output_path: Path where the output PDF should be saved

        Returns:
            Success[Path] with output path if successful
            Failure[str] with error message if failed
        """
        # Validate input file exists
        if not input_path.exists():
            return failure(f"Input file does not exist: {input_path}")

        # Ensure output directory exists
        try:
            output_path.parent.mkdir(parents=True, exist_ok=True)
        except Exception as e:
            return failure(f"Could not create output directory: {str(e)}")

        # Build Ghostscript command
        command = build_outline_command(input_path, output_path)
        logger.info("Ghostscript command: %s", " ".join(str(part) for part in command))

        # Execute Ghostscript
        try:
            result = subprocess.run(
                command,
                capture_output=True,
                text=True,
                timeout=GS_TIMEOUT_SECONDS,
            )

            # Check result
            if result.returncode == 0:
                # Success
                logger.info(
                    "Ghostscript finished OK (%s -> %s)", input_path, output_path
                )
                return success(output_path)
            else:
                # Ghostscript returned error
                error_msg = result.stderr if result.stderr else "Ghostscript failed"
                logger.error(
                    "Ghostscript exited with %s: %s",
                    result.returncode,
                    error_msg.strip(),
                )
                return failure(f"Ghostscript error: {error_msg}")

        except FileNotFoundError:
            logger.error(
                "Ghostscript executable '%s' not found. Install Ghostscript "
                "(apt-get install ghostscript) - see /healthz.",
                command[0],
            )
            return failure(
                "Ghostscript (gs) not found. Please install Ghostscript."
            )
        except subprocess.TimeoutExpired:
            logger.error(
                "Ghostscript execution timed out after %ss", GS_TIMEOUT_SECONDS
            )
            return failure("Ghostscript execution timed out")
        except Exception as e:
            logger.exception("Unexpected error while running Ghostscript")
            return failure(f"Unexpected error: {str(e)}")
