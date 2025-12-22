"""
Main Window v2 - Enhanced GUI with support for all operations.

Provides tabbed interface for Outline, Merge, Split, and Reorder operations.
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
from pathlib import Path
from typing import List, Optional

# Import use cases
from src.application.use_cases.outline_pdf import OutlinePDFUseCase
from src.application.use_cases.merge_pdf import MergePDFUseCase
from src.application.use_cases.split_pdf import SplitPDFUseCase
from src.application.use_cases.reorder_pdf import ReorderPDFUseCase

# Import DTOs
from src.application.dto.outline_request import OutlineRequest
from src.application.dto.merge_dto import MergeRequest
from src.application.dto.split_dto import SplitRequest
from src.application.dto.reorder_dto import ReorderRequest

from src.presentation.gui.async_runner import AsyncRunner
from src.presentation.gui.pdf_thumbnail import PDFThumbnailGenerator
from src.presentation.gui.thumbnail_view import ThumbnailGridView


class MainWindowV2:
    """
    Enhanced main window with tabbed interface for all PDF operations.

    Features:
    - Outline: Convert fonts to curves
    - Merge: Combine multiple PDFs
    - Split: Separate into individual pages
    - Reorder: Rearrange pages with visual preview
    """

    def __init__(
        self,
        root: tk.Tk,
        outline_use_case: OutlinePDFUseCase,
        merge_use_case: MergePDFUseCase,
        split_use_case: SplitPDFUseCase,
        reorder_use_case: ReorderPDFUseCase
    ):
        """
        Initialize the main window.

        Args:
            root: The root Tk window
            outline_use_case: Use case for outline operation
            merge_use_case: Use case for merge operation
            split_use_case: Use case for split operation
            reorder_use_case: Use case for reorder operation
        """
        self.root = root
        self.outline_use_case = outline_use_case
        self.merge_use_case = merge_use_case
        self.split_use_case = split_use_case
        self.reorder_use_case = reorder_use_case
        self.async_runner = AsyncRunner()

        # State
        self.merge_files: List[Path] = []

        self._setup_ui()

    def _setup_ui(self):
        """Set up the user interface."""
        self.root.title("CurvePDF - PDF Manipulation Tool")
        self.root.geometry("900x700")
        self.root.configure(bg="#f0f0f0")

        # Main container
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.pack(fill=tk.BOTH, expand=True)

        # Title
        title = ttk.Label(
            main_frame,
            text="CurvePDF v2.0",
            font=("Arial", 20, "bold")
        )
        title.pack(pady=(0, 10))

        # Subtitle
        subtitle = ttk.Label(
            main_frame,
            text="Professional PDF Manipulation Tool",
            font=("Arial", 10)
        )
        subtitle.pack(pady=(0, 20))

        # Create notebook (tabs)
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Create tabs
        self._create_outline_tab()
        self._create_merge_tab()
        self._create_split_tab()
        self._create_reorder_tab()

        # Status bar
        self.status_var = tk.StringVar(value="Ready")
        status_bar = ttk.Label(
            main_frame,
            textvariable=self.status_var,
            relief=tk.SUNKEN,
            anchor=tk.W
        )
        status_bar.pack(fill=tk.X, side=tk.BOTTOM)

    def _create_outline_tab(self):
        """Create the Outline tab for font to curves conversion."""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="Outline (Fonts → Curves)")

        # Description
        desc = ttk.Label(
            tab,
            text="Convert embedded fonts to vector curves for Adobe Illustrator compatibility",
            wraplength=800,
            justify=tk.LEFT
        )
        desc.pack(pady=(0, 20))

        # Input file selection
        input_frame = ttk.LabelFrame(tab, text="Input PDF", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))

        self.outline_input_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.outline_input_var, width=70).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(input_frame, text="Browse...", command=self._browse_outline_input).pack(side=tk.LEFT)

        # Convert button
        ttk.Button(
            tab,
            text="Convert to Curves",
            command=self._execute_outline,
            style="Accent.TButton"
        ).pack(pady=20)

        # Progress
        self.outline_progress = ttk.Progressbar(tab, mode='indeterminate')
        self.outline_progress.pack(fill=tk.X, pady=(0, 10))

        # Log
        log_frame = ttk.LabelFrame(tab, text="Log", padding="10")
        log_frame.pack(fill=tk.BOTH, expand=True)

        self.outline_log = tk.Text(log_frame, height=10, wrap=tk.WORD)
        self.outline_log.pack(fill=tk.BOTH, expand=True)

    def _create_merge_tab(self):
        """Create the Merge tab for combining PDFs."""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="Merge PDFs")

        # Description
        desc = ttk.Label(
            tab,
            text="Combine multiple PDF files into a single document",
            wraplength=800,
            justify=tk.LEFT
        )
        desc.pack(pady=(0, 20))

        # File list
        list_frame = ttk.LabelFrame(tab, text="Files to Merge (in order)", padding="10")
        list_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Listbox with scrollbar
        scroll = ttk.Scrollbar(list_frame)
        scroll.pack(side=tk.RIGHT, fill=tk.Y)

        self.merge_listbox = tk.Listbox(list_frame, yscrollcommand=scroll.set, height=10)
        self.merge_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll.config(command=self.merge_listbox.yview)

        # Buttons
        button_frame = ttk.Frame(tab)
        button_frame.pack(fill=tk.X, pady=10)

        ttk.Button(button_frame, text="Add PDF(s)...", command=self._add_merge_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Remove Selected", command=self._remove_merge_file).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Clear All", command=self._clear_merge_files).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Move Up", command=lambda: self._move_merge_file(-1)).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Move Down", command=lambda: self._move_merge_file(1)).pack(side=tk.LEFT, padx=5)

        # Merge button
        ttk.Button(
            tab,
            text="Merge PDFs",
            command=self._execute_merge,
            style="Accent.TButton"
        ).pack(pady=10)

        # Progress
        self.merge_progress = ttk.Progressbar(tab, mode='indeterminate')
        self.merge_progress.pack(fill=tk.X)

    def _create_split_tab(self):
        """Create the Split tab for separating pages."""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="Split PDF")

        # Description
        desc = ttk.Label(
            tab,
            text="Split a PDF into individual pages",
            wraplength=800,
            justify=tk.LEFT
        )
        desc.pack(pady=(0, 20))

        # Input file selection
        input_frame = ttk.LabelFrame(tab, text="PDF to Split", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))

        self.split_input_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.split_input_var, width=70).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(input_frame, text="Browse...", command=self._browse_split_input).pack(side=tk.LEFT)

        # Split button
        ttk.Button(
            tab,
            text="Split into Pages",
            command=self._execute_split,
            style="Accent.TButton"
        ).pack(pady=20)

        # Progress
        self.split_progress = ttk.Progressbar(tab, mode='indeterminate')
        self.split_progress.pack(fill=tk.X, pady=(0, 10))

        # Info label
        self.split_info = ttk.Label(tab, text="", wraplength=800)
        self.split_info.pack(pady=10)

    def _create_reorder_tab(self):
        """Create the Reorder tab for rearranging and deleting pages."""
        tab = ttk.Frame(self.notebook, padding="20")
        self.notebook.add(tab, text="Reorder Pages")

        # Description
        desc = ttk.Label(
            tab,
            text="Reorder pages and delete unwanted pages from your PDF using visual thumbnails",
            wraplength=800,
            justify=tk.LEFT
        )
        desc.pack(pady=(0, 20))

        # Input file selection
        input_frame = ttk.LabelFrame(tab, text="PDF to Reorder/Edit", padding="10")
        input_frame.pack(fill=tk.X, pady=(0, 10))

        self.reorder_input_var = tk.StringVar()
        ttk.Entry(input_frame, textvariable=self.reorder_input_var, width=60).pack(side=tk.LEFT, padx=(0, 10))
        ttk.Button(input_frame, text="Browse & Load...", command=self._browse_reorder_input).pack(side=tk.LEFT)

        # Instructions
        instructions = ttk.Label(
            tab,
            text="• Uncheck pages to exclude them from the output\n• Click 'Delete' to remove pages\n• Selected pages will be saved in the order shown",
            foreground="gray",
            justify=tk.LEFT
        )
        instructions.pack(pady=(10, 0), anchor=tk.W)

        # Thumbnail view (scrollable grid)
        thumbnail_frame = ttk.LabelFrame(tab, text="Page Thumbnails", padding="10")
        thumbnail_frame.pack(fill=tk.BOTH, expand=True, pady=10)

        self.thumbnail_view = ThumbnailGridView(thumbnail_frame)
        self.thumbnail_view.pack(fill=tk.BOTH, expand=True)

        # Initialize thumbnail generator
        self.thumbnail_generator = PDFThumbnailGenerator()
        self.current_pdf_path = None

        # Action buttons
        button_frame = ttk.Frame(tab)
        button_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(button_frame, text="Select All", command=self._select_all_pages).pack(side=tk.LEFT, padx=5)
        ttk.Button(button_frame, text="Deselect All", command=self._deselect_all_pages).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="Save Reordered PDF",
            command=self._execute_reorder,
            style="Accent.TButton"
        ).pack(side=tk.RIGHT, padx=5)

        # Progress
        self.reorder_progress = ttk.Progressbar(tab, mode='indeterminate')
        self.reorder_progress.pack(fill=tk.X, pady=(10, 0))

    # Event handlers for Outline tab
    def _browse_outline_input(self):
        """Browse for input PDF file for outline operation."""
        filename = filedialog.askopenfilename(
            title="Select PDF to convert",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.outline_input_var.set(filename)

    def _execute_outline(self):
        """Execute outline operation."""
        input_path = self.outline_input_var.get()
        if not input_path:
            messagebox.showerror("Error", "Please select an input PDF file")
            return

        self.outline_log.delete(1.0, tk.END)
        self.outline_log.insert(tk.END, f"Converting: {input_path}\n")
        self.outline_progress.start()

        def task():
            request = OutlineRequest(input_path=Path(input_path))
            return self.outline_use_case.execute(request)

        def on_complete(response):
            self.outline_progress.stop()
            if response.error_message:
                self.outline_log.insert(tk.END, f"\nError: {response.error_message}\n")
                messagebox.showerror("Error", response.error_message)
            else:
                self.outline_log.insert(tk.END, f"\nSuccess! Output: {response.output_path}\n")
                messagebox.showinfo("Success", f"PDF converted successfully!\n\nOutput: {response.output_path}")

        def on_error(error):
            self.outline_progress.stop()
            self.outline_log.insert(tk.END, f"\nError: {str(error)}\n")
            messagebox.showerror("Error", str(error))

        self.async_runner.run_async(task, on_complete, on_error)

    # Event handlers for Merge tab
    def _add_merge_files(self):
        """Add PDF files to merge list."""
        filenames = filedialog.askopenfilenames(
            title="Select PDF files to merge",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        for filename in filenames:
            path = Path(filename)
            self.merge_files.append(path)
            self.merge_listbox.insert(tk.END, path.name)

    def _remove_merge_file(self):
        """Remove selected file from merge list."""
        selection = self.merge_listbox.curselection()
        if selection:
            index = selection[0]
            self.merge_listbox.delete(index)
            del self.merge_files[index]

    def _clear_merge_files(self):
        """Clear all files from merge list."""
        self.merge_listbox.delete(0, tk.END)
        self.merge_files.clear()

    def _move_merge_file(self, direction: int):
        """Move selected file up or down in the list."""
        selection = self.merge_listbox.curselection()
        if not selection:
            return

        index = selection[0]
        new_index = index + direction

        if 0 <= new_index < len(self.merge_files):
            # Swap in list
            self.merge_files[index], self.merge_files[new_index] = \
                self.merge_files[new_index], self.merge_files[index]

            # Update listbox
            item = self.merge_listbox.get(index)
            self.merge_listbox.delete(index)
            self.merge_listbox.insert(new_index, item)
            self.merge_listbox.selection_set(new_index)

    def _execute_merge(self):
        """Execute merge operation."""
        if len(self.merge_files) < 2:
            messagebox.showerror("Error", "Please add at least 2 PDF files to merge")
            return

        self.merge_progress.start()
        self.status_var.set("Merging PDFs...")

        def task():
            request = MergeRequest(input_paths=self.merge_files)
            return self.merge_use_case.execute(request)

        def on_complete(response):
            self.merge_progress.stop()
            self.status_var.set("Ready")
            if response.error_message:
                messagebox.showerror("Error", response.error_message)
            else:
                messagebox.showinfo("Success", f"PDFs merged successfully!\n\nOutput: {response.output_path}")

        def on_error(error):
            self.merge_progress.stop()
            self.status_var.set("Ready")
            messagebox.showerror("Error", str(error))

        self.async_runner.run_async(task, on_complete, on_error)

    # Event handlers for Split tab
    def _browse_split_input(self):
        """Browse for PDF file to split."""
        filename = filedialog.askopenfilename(
            title="Select PDF to split",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.split_input_var.set(filename)

    def _execute_split(self):
        """Execute split operation."""
        input_path = self.split_input_var.get()
        if not input_path:
            messagebox.showerror("Error", "Please select a PDF file to split")
            return

        self.split_progress.start()
        self.status_var.set("Splitting PDF...")

        def task():
            request = SplitRequest(input_path=Path(input_path))
            return self.split_use_case.execute(request)

        def on_complete(response):
            self.split_progress.stop()
            self.status_var.set("Ready")
            if response.error_message:
                messagebox.showerror("Error", response.error_message)
            else:
                self.split_info.config(text=f"Success! Pages saved to: {response.output_dir}")
                messagebox.showinfo("Success", f"PDF split successfully!\n\nPages saved to: {response.output_dir}")

        def on_error(error):
            self.split_progress.stop()
            self.status_var.set("Ready")
            messagebox.showerror("Error", str(error))

        self.async_runner.run_async(task, on_complete, on_error)

    # Event handlers for Reorder tab
    def _browse_reorder_input(self):
        """Browse for PDF file to reorder and load thumbnails."""
        filename = filedialog.askopenfilename(
            title="Select PDF to reorder",
            filetypes=[("PDF files", "*.pdf"), ("All files", "*.*")]
        )
        if filename:
            self.reorder_input_var.set(filename)
            self.current_pdf_path = Path(filename)
            self._load_thumbnails()

    def _load_thumbnails(self):
        """Load and display thumbnails for the selected PDF."""
        if not self.current_pdf_path:
            return

        self.status_var.set("Loading thumbnails...")
        self.thumbnail_view.clear()

        try:
            # Generate thumbnails
            thumbnails = self.thumbnail_generator.generate_thumbnails(self.current_pdf_path)

            if not thumbnails:
                messagebox.showerror("Error", "Failed to generate thumbnails")
                self.status_var.set("Ready")
                return

            # Load into view
            self.thumbnail_view.load_thumbnails(
                thumbnails,
                on_select=self._on_page_selected,
                on_delete=self._on_page_deleted
            )

            self.status_var.set(f"Loaded {len(thumbnails)} pages")

        except Exception as e:
            messagebox.showerror("Error", f"Failed to load thumbnails: {str(e)}")
            self.status_var.set("Ready")

    def _on_page_selected(self, page_num: int, selected: bool):
        """Handle page selection change."""
        pass  # Selection is tracked internally by ThumbnailGridView

    def _on_page_deleted(self, page_num: int):
        """Handle page deletion."""
        self.thumbnail_view.remove_page(page_num)
        remaining = len(self.thumbnail_view.page_widgets)
        self.status_var.set(f"{remaining} pages remaining")

    def _select_all_pages(self):
        """Select all pages."""
        self.thumbnail_view.select_all()

    def _deselect_all_pages(self):
        """Deselect all pages."""
        self.thumbnail_view.deselect_all()

    def _execute_reorder(self):
        """Execute reorder operation with selected pages."""
        if not self.current_pdf_path:
            messagebox.showerror("Error", "Please select and load a PDF file first")
            return

        # Get page order from thumbnail view (0-indexed)
        page_order = self.thumbnail_view.get_page_order()

        if not page_order:
            messagebox.showerror("Error", "No pages selected. Please select at least one page.")
            return

        self.reorder_progress.start()
        self.status_var.set("Saving reordered PDF...")

        def task():
            request = ReorderRequest(
                input_path=self.current_pdf_path,
                page_order=page_order
            )
            return self.reorder_use_case.execute(request)

        def on_complete(response):
            self.reorder_progress.stop()
            self.status_var.set("Ready")
            if response.error_message:
                messagebox.showerror("Error", response.error_message)
            else:
                messagebox.showinfo("Success", f"PDF saved successfully!\n\nOutput: {response.output_path}\n\nPages included: {len(page_order)}")

        def on_error(error):
            self.reorder_progress.stop()
            self.status_var.set("Ready")
            messagebox.showerror("Error", str(error))

        self.async_runner.run_async(task, on_complete, on_error)
