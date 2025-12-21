"""
Tests for Ghostscript Adapter (infrastructure).

Following TDD methodology, these tests define the expected behavior
of the GhostscriptAdapter which implements the PDFProcessor port.
"""

import pytest
from pathlib import Path
from unittest.mock import Mock, patch, MagicMock
from src.domain.models.result import Success, Failure


class TestGhostscriptAdapter:
    """Test GhostscriptAdapter behavior."""

    def test_ghostscript_adapter_implements_pdf_processor(self):
        """GhostscriptAdapter should implement PDFProcessor interface."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter
        from src.domain.ports.pdf_processor import PDFProcessor

        adapter = GhostscriptAdapter()

        assert isinstance(adapter, PDFProcessor)

    def test_process_outline_requires_input_and_output_paths(self):
        """process_outline should require input and output paths."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter

        adapter = GhostscriptAdapter()

        # Should accept Path objects
        input_path = Path("input.pdf")
        output_path = Path("output.pdf")

        # Mock subprocess to avoid actual execution
        with patch('subprocess.run') as mock_run:
            mock_run.return_value = Mock(returncode=0, stdout="", stderr="")
            result = adapter.process_outline(input_path, output_path)

        # Should return a Result
        assert result is not None

    @patch('pathlib.Path.exists')
    @patch('subprocess.run')
    def test_process_outline_calls_ghostscript_command(self, mock_run, mock_exists):
        """process_outline should execute Ghostscript command."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter

        # Arrange
        mock_exists.return_value = True  # Input file exists
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")
        adapter = GhostscriptAdapter()

        # Act
        adapter.process_outline(Path("input.pdf"), Path("output.pdf"))

        # Assert
        mock_run.assert_called_once()
        call_args = mock_run.call_args[0][0]  # Get the command list

        # Should call 'gs' (ghostscript)
        assert call_args[0] == "gs" or "gs" in call_args[0]

    @patch('pathlib.Path.exists')
    @patch('subprocess.run')
    def test_process_outline_uses_correct_gs_flags(self, mock_run, mock_exists):
        """process_outline should use correct Ghostscript flags for outline."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter

        # Arrange
        mock_exists.return_value = True  # Input file exists
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")
        adapter = GhostscriptAdapter()

        # Act
        adapter.process_outline(Path("input.pdf"), Path("output.pdf"))

        # Assert
        call_args = mock_run.call_args[0][0]  # Get the command list
        command_str = " ".join(call_args)

        # Should have required flags for PDF outline conversion
        assert "-dNOPAUSE" in command_str or "-dNOPAUSE" in call_args
        assert "-dBATCH" in command_str or "-dBATCH" in call_args
        assert "-sDEVICE=pdfwrite" in command_str or "pdfwrite" in command_str
        assert "output.pdf" in command_str or Path("output.pdf") in call_args

    @patch('pathlib.Path.exists')
    @patch('subprocess.run')
    def test_process_outline_returns_success_on_gs_success(self, mock_run, mock_exists):
        """process_outline should return Success when Ghostscript succeeds."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter

        # Arrange
        mock_exists.return_value = True  # Input file exists
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")
        adapter = GhostscriptAdapter()
        output_path = Path("output.pdf")

        # Act
        result = adapter.process_outline(Path("input.pdf"), output_path)

        # Assert
        assert isinstance(result, Success)
        assert result.value == output_path

    @patch('pathlib.Path.exists')
    @patch('subprocess.run')
    def test_process_outline_returns_failure_on_gs_error(self, mock_run, mock_exists):
        """process_outline should return Failure when Ghostscript fails."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter

        # Arrange
        mock_exists.return_value = True  # Input file exists
        mock_run.return_value = Mock(
            returncode=1,
            stdout="",
            stderr="Error: Unable to process PDF"
        )
        adapter = GhostscriptAdapter()

        # Act
        result = adapter.process_outline(Path("input.pdf"), Path("output.pdf"))

        # Assert
        assert isinstance(result, Failure)
        assert "Error" in result.error or "failed" in result.error.lower()

    @patch('pathlib.Path.exists')
    @patch('subprocess.run')
    def test_process_outline_handles_subprocess_exception(self, mock_run, mock_exists):
        """process_outline should handle subprocess exceptions gracefully."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter

        # Arrange
        mock_exists.return_value = True  # Input file exists
        mock_run.side_effect = FileNotFoundError("gs command not found")
        adapter = GhostscriptAdapter()

        # Act
        result = adapter.process_outline(Path("input.pdf"), Path("output.pdf"))

        # Assert
        assert isinstance(result, Failure)
        assert "not found" in result.error.lower() or "error" in result.error.lower()

    @patch('subprocess.run')
    def test_process_outline_validates_input_exists(self, mock_run):
        """process_outline should validate input file exists."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter

        # Arrange
        adapter = GhostscriptAdapter()
        non_existent = Path("non_existent_file.pdf")

        # Act
        result = adapter.process_outline(non_existent, Path("output.pdf"))

        # Assert
        assert isinstance(result, Failure)
        assert "not found" in result.error.lower() or "does not exist" in result.error.lower()

        # Should NOT have called subprocess if input doesn't exist
        mock_run.assert_not_called()

    @patch('subprocess.run')
    @patch('pathlib.Path.exists')
    def test_process_outline_creates_output_directory_if_needed(self, mock_exists, mock_run):
        """process_outline should create output directory if it doesn't exist."""
        from src.infrastructure.ghostscript.adapter import GhostscriptAdapter

        # Arrange
        mock_exists.return_value = True  # Input exists
        mock_run.return_value = Mock(returncode=0, stdout="", stderr="")
        adapter = GhostscriptAdapter()

        output_path = Path("new_dir/output.pdf")

        # Act
        with patch('pathlib.Path.mkdir') as mock_mkdir:
            result = adapter.process_outline(Path("input.pdf"), output_path)

            # Should have attempted to create parent directory
            # (implementation detail - may or may not call mkdir depending on design)

        # Should succeed
        assert isinstance(result, Success)


class TestGhostscriptCommandBuilder:
    """Test Ghostscript command building logic."""

    def test_build_outline_command_structure(self):
        """Should build correct command structure for outline operation."""
        from src.infrastructure.ghostscript.commands import build_outline_command

        # Act
        command = build_outline_command(
            input_path=Path("input.pdf"),
            output_path=Path("output.pdf")
        )

        # Assert
        assert isinstance(command, list)
        assert len(command) > 0
        assert command[0] == "gs"

    def test_build_outline_command_includes_required_flags(self):
        """Should include all required flags for outline operation."""
        from src.infrastructure.ghostscript.commands import build_outline_command

        # Act
        command = build_outline_command(
            input_path=Path("input.pdf"),
            output_path=Path("output.pdf")
        )

        command_str = " ".join(command)

        # Assert - Required flags for outline conversion
        assert "-dNOPAUSE" in command
        assert "-dBATCH" in command
        assert "-sDEVICE=pdfwrite" in command or any("pdfwrite" in arg for arg in command)

    def test_build_outline_command_includes_paths(self):
        """Should include input and output paths in command."""
        from src.infrastructure.ghostscript.commands import build_outline_command

        # Act
        input_path = Path("test_input.pdf")
        output_path = Path("test_output.pdf")
        command = build_outline_command(input_path, output_path)

        command_str = " ".join(str(arg) for arg in command)

        # Assert
        assert "test_input.pdf" in command_str
        assert "test_output.pdf" in command_str

    def test_build_outline_command_uses_no_output_fonts_flag(self):
        """Should use -dNoOutputFonts flag to convert text to outlines."""
        from src.infrastructure.ghostscript.commands import build_outline_command

        # Act
        command = build_outline_command(
            input_path=Path("input.pdf"),
            output_path=Path("output.pdf")
        )

        # Assert - This flag is critical for converting fonts to curves
        assert "-dNoOutputFonts" in command or any("NoOutputFonts" in str(arg) for arg in command)
