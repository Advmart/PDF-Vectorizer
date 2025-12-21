"""
Main window for CurvePDF GUI.

Simple tkinter interface for converting PDFs to outlined curves.
"""

import tkinter as tk
from tkinter import filedialog, messagebox
from tkinter import ttk
from pathlib import Path
from src.application.use_cases.outline_pdf import OutlinePDFUseCase
from src.application.dto.outline_request import OutlineRequest
from src.domain.services.outline_service import OutlineService
from src.infrastructure.ghostscript.adapter import GhostscriptAdapter
from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository
from src.presentation.gui.async_runner import AsyncRunner


class MainWindow:
    """Main application window for CurvePDF."""

    def __init__(self, root):
        """
        Initialize the main window.

        Args:
            root: tkinter root window
        """
        self.root = root
        self.root.title("CurvePDF - Convert PDF Fonts to Curves")
        self.root.geometry("600x500")
        self.root.resizable(True, True)

        # Initialize the application layers
        adapter = GhostscriptAdapter()
        service = OutlineService(pdf_processor=adapter)
        repository = InMemoryJobRepository()
        self.use_case = OutlinePDFUseCase(service, repository)

        # Async runner for non-blocking operations
        self.async_runner = AsyncRunner()

        # State
        self.input_file = None
        self.output_file = None

        # Setup UI
        self._setup_ui()

    def _setup_ui(self):
        """Setup the user interface components."""
        # Header
        header_frame = tk.Frame(self.root, bg="#2c3e50", height=60)
        header_frame.pack(fill=tk.X)
        header_frame.pack_propagate(False)

        title_label = tk.Label(
            header_frame,
            text="CurvePDF",
            font=("Arial", 20, "bold"),
            bg="#2c3e50",
            fg="white"
        )
        title_label.pack(pady=15)

        # Main content area
        content_frame = tk.Frame(self.root, padx=20, pady=20)
        content_frame.pack(fill=tk.BOTH, expand=True)

        # Input file selection
        input_frame = tk.LabelFrame(content_frame, text="Input PDF", padx=10, pady=10)
        input_frame.pack(fill=tk.X, pady=(0, 10))

        self.input_label = tk.Label(
            input_frame,
            text="No file selected",
            fg="gray",
            anchor=tk.W
        )
        self.input_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        input_btn = tk.Button(
            input_frame,
            text="Browse...",
            command=self._select_input_file,
            width=12
        )
        input_btn.pack(side=tk.RIGHT)

        # Output file selection
        output_frame = tk.LabelFrame(content_frame, text="Output PDF", padx=10, pady=10)
        output_frame.pack(fill=tk.X, pady=(0, 10))

        self.output_label = tk.Label(
            output_frame,
            text="Auto-generated from input",
            fg="gray",
            anchor=tk.W
        )
        self.output_label.pack(side=tk.LEFT, fill=tk.X, expand=True)

        output_btn = tk.Button(
            output_frame,
            text="Browse...",
            command=self._select_output_file,
            width=12
        )
        output_btn.pack(side=tk.RIGHT)

        # Convert button
        self.convert_btn = tk.Button(
            content_frame,
            text="Convert to Curves",
            command=self._convert_pdf,
            bg="#27ae60",
            fg="white",
            font=("Arial", 12, "bold"),
            height=2,
            state=tk.DISABLED
        )
        self.convert_btn.pack(fill=tk.X, pady=(10, 10))

        # Progress bar
        self.progress = ttk.Progressbar(
            content_frame,
            mode='indeterminate'
        )
        self.progress.pack(fill=tk.X, pady=(0, 10))

        # Log area
        log_frame = tk.LabelFrame(content_frame, text="Log", padx=10, pady=10)
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.log_text = tk.Text(
            log_frame,
            height=10,
            state=tk.DISABLED,
            bg="#f8f9fa",
            wrap=tk.WORD
        )
        self.log_text.pack(fill=tk.BOTH, expand=True)

        # Footer
        footer_frame = tk.Frame(self.root, bg="#ecf0f1", height=30)
        footer_frame.pack(fill=tk.X, side=tk.BOTTOM)
        footer_frame.pack_propagate(False)

        footer_label = tk.Label(
            footer_frame,
            text="Powered by Ghostscript | Built with TDD",
            bg="#ecf0f1",
            fg="#7f8c8d",
            font=("Arial", 8)
        )
        footer_label.pack(pady=5)

        # Initial log message
        self._log("Welcome to CurvePDF! Select a PDF to convert.")

    def _select_input_file(self):
        """Open file dialog to select input PDF."""
        filename = filedialog.askopenfilename(
            title="Select Input PDF",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )

        if filename:
            self.input_file = Path(filename)
            self.input_label.config(text=str(self.input_file), fg="black")
            self._log(f"Selected input: {self.input_file.name}")

            # Auto-generate output filename if not set
            if not self.output_file:
                output_name = self.input_file.stem + "_outlined.pdf"
                self.output_file = self.input_file.parent / output_name
                self.output_label.config(text=str(self.output_file), fg="black")

            # Enable convert button
            self.convert_btn.config(state=tk.NORMAL)

    def _select_output_file(self):
        """Open file dialog to select output PDF location."""
        filename = filedialog.asksaveasfilename(
            title="Save Output PDF As",
            defaultextension=".pdf",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )

        if filename:
            self.output_file = Path(filename)
            self.output_label.config(text=str(self.output_file), fg="black")
            self._log(f"Output will be saved to: {self.output_file.name}")

    def _convert_pdf(self):
        """Execute the PDF conversion."""
        if not self.input_file:
            messagebox.showerror("Error", "Please select an input PDF file")
            return

        # Disable UI during conversion
        self.convert_btn.config(state=tk.DISABLED)
        self.progress.start()
        self._log("Starting conversion...")

        # Create request
        request = OutlineRequest(
            input_path=self.input_file,
            output_path=self.output_file
        )

        # Run conversion asynchronously
        self.async_runner.run_async(
            task=lambda: self.use_case.execute(request),
            on_complete=self._on_conversion_complete,
            on_error=self._on_conversion_error
        )

    def _on_conversion_complete(self, response):
        """
        Handle successful conversion.

        Args:
            response: OutlineResponse from use case
        """
        self.progress.stop()

        if response.success:
            self._log(f"SUCCESS! Converted PDF saved to: {response.output_path}")
            self._log(f"Job ID: {response.job_id}")
            messagebox.showinfo(
                "Success",
                f"PDF successfully converted!\n\nOutput: {response.output_path}"
            )
        else:
            self._log(f"ERROR: {response.error_message}")
            messagebox.showerror(
                "Conversion Failed",
                f"Failed to convert PDF:\n\n{response.error_message}"
            )

        # Re-enable UI
        self.convert_btn.config(state=tk.NORMAL)

    def _on_conversion_error(self, error):
        """
        Handle conversion error.

        Args:
            error: Exception that occurred
        """
        self.progress.stop()
        self._log(f"FATAL ERROR: {str(error)}")
        messagebox.showerror(
            "Error",
            f"An unexpected error occurred:\n\n{str(error)}"
        )
        self.convert_btn.config(state=tk.NORMAL)

    def _log(self, message):
        """
        Add message to log area.

        Args:
            message: Message to log
        """
        self.log_text.config(state=tk.NORMAL)
        self.log_text.insert(tk.END, f"{message}\n")
        self.log_text.see(tk.END)
        self.log_text.config(state=tk.DISABLED)

    def run(self):
        """Start the GUI event loop."""
        self.root.mainloop()


def main():
    """Entry point for the GUI application."""
    root = tk.Tk()
    app = MainWindow(root)
    app.run()


if __name__ == "__main__":
    main()
