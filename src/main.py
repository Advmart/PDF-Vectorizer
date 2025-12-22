"""
Main entry point for CurvePDF application.

This module provides both GUI and CLI interfaces for the application.
"""

import sys
import tkinter as tk
from pathlib import Path


def run_gui():
    """Launch the GUI application."""
    from src.presentation.gui.main_window_v2 import MainWindowV2
    from src.application.use_cases.outline_pdf import OutlinePDFUseCase
    from src.application.use_cases.merge_pdf import MergePDFUseCase
    from src.application.use_cases.split_pdf import SplitPDFUseCase
    from src.application.use_cases.reorder_pdf import ReorderPDFUseCase
    from src.domain.services.outline_service import OutlineService
    from src.domain.services.merge_service import MergeService
    from src.domain.services.split_service import SplitService
    from src.domain.services.reorder_service import ReorderService
    from src.infrastructure.ghostscript.adapter import GhostscriptAdapter
    from src.infrastructure.pypdf.adapter import (
        PyPDFMergerAdapter,
        PyPDFSplitterAdapter,
        PyPDFReordererAdapter
    )
    from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository

    # Setup repository (shared across all operations)
    repository = InMemoryJobRepository()

    # Setup Outline operation
    outline_adapter = GhostscriptAdapter()
    outline_service = OutlineService(pdf_processor=outline_adapter)
    outline_use_case = OutlinePDFUseCase(outline_service, repository)

    # Setup Merge operation
    merge_adapter = PyPDFMergerAdapter()
    merge_service = MergeService(merge_adapter, repository)
    merge_use_case = MergePDFUseCase(merge_service, repository)

    # Setup Split operation
    split_adapter = PyPDFSplitterAdapter()
    split_service = SplitService(split_adapter, repository)
    split_use_case = SplitPDFUseCase(split_service, repository)

    # Setup Reorder operation
    reorder_adapter = PyPDFReordererAdapter()
    reorder_service = ReorderService(reorder_adapter, repository)
    reorder_use_case = ReorderPDFUseCase(reorder_service, repository)

    # Launch GUI with all use cases
    root = tk.Tk()
    MainWindowV2(root, outline_use_case, merge_use_case, split_use_case, reorder_use_case)
    root.mainloop()


def run_cli(input_path: str, output_path: str = None):
    """
    Run CLI version of the application.

    Args:
        input_path: Path to input PDF
        output_path: Path to output PDF (optional, will be auto-generated)
    """
    from src.application.use_cases.outline_pdf import OutlinePDFUseCase
    from src.application.dto.outline_request import OutlineRequest
    from src.domain.services.outline_service import OutlineService
    from src.infrastructure.ghostscript.adapter import GhostscriptAdapter
    from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository

    # Setup
    adapter = GhostscriptAdapter()
    service = OutlineService(pdf_processor=adapter)
    repository = InMemoryJobRepository()
    use_case = OutlinePDFUseCase(service, repository)

    # Execute
    request = OutlineRequest(
        input_path=input_path,
        output_path=output_path
    )

    print(f"Converting {input_path}...")
    response = use_case.execute(request)

    if response.success:
        print(f"SUCCESS! Output saved to: {response.output_path}")
        print(f"Job ID: {response.job_id}")
        sys.exit(0)
    else:
        print(f"ERROR: {response.error_message}", file=sys.stderr)
        sys.exit(1)


def main():
    """Main entry point - decides between GUI and CLI."""
    if len(sys.argv) == 1:
        # No arguments - launch GUI
        run_gui()
    elif len(sys.argv) >= 2:
        # Arguments provided - use CLI
        input_path = sys.argv[1]
        output_path = sys.argv[2] if len(sys.argv) > 2 else None
        run_cli(input_path, output_path)
    else:
        print("Usage:")
        print("  GUI mode: python -m src.main")
        print("  CLI mode: python -m src.main input.pdf [output.pdf]")
        sys.exit(1)


if __name__ == "__main__":
    main()
