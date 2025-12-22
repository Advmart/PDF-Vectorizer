"""
Thumbnail View Widget for PDF page management.

Provides a visual interface for viewing, selecting, reordering, and deleting PDF pages.
"""

import tkinter as tk
from tkinter import ttk
from typing import List, Callable, Optional
from pathlib import Path


class PageThumbnailWidget(tk.Frame):
    """Widget representing a single PDF page thumbnail."""

    def __init__(self, parent, page_num: int, thumbnail, on_select: Callable, on_delete: Callable, on_move_up: Callable, on_move_down: Callable):
        """
        Initialize page thumbnail widget.

        Args:
            parent: Parent widget
            page_num: Page number (1-indexed for display)
            thumbnail: PhotoImage thumbnail
            on_select: Callback when selection changes
            on_delete: Callback when delete is clicked
            on_move_up: Callback when move up is clicked
            on_move_down: Callback when move down is clicked
        """
        super().__init__(parent, relief=tk.RAISED, borderwidth=2)
        self.page_num = page_num
        self.thumbnail = thumbnail  # Keep reference to prevent garbage collection
        self.on_select = on_select
        self.on_delete = on_delete
        self.on_move_up = on_move_up
        self.on_move_down = on_move_down
        self.is_selected = tk.BooleanVar(value=True)  # All pages selected by default

        self._setup_ui()

    def _setup_ui(self):
        """Setup the widget UI."""
        # Checkbox for selection
        self.checkbox = ttk.Checkbutton(
            self,
            variable=self.is_selected,
            command=self._on_selection_changed
        )
        self.checkbox.pack(side=tk.TOP, anchor=tk.W)

        # Thumbnail image
        self.img_label = tk.Label(self, image=self.thumbnail)
        self.img_label.pack(side=tk.TOP, padx=5, pady=5)

        # Page number label
        self.page_label = tk.Label(self, text=f"Page {self.page_num}", font=("Arial", 9))
        self.page_label.pack(side=tk.TOP)

        # Move buttons frame
        move_frame = tk.Frame(self)
        move_frame.pack(side=tk.TOP, pady=5)

        ttk.Button(
            move_frame,
            text="↑",
            command=self._on_move_up_clicked,
            width=3
        ).pack(side=tk.LEFT, padx=2)

        ttk.Button(
            move_frame,
            text="↓",
            command=self._on_move_down_clicked,
            width=3
        ).pack(side=tk.LEFT, padx=2)

        # Delete button
        self.delete_btn = ttk.Button(
            self,
            text="✕ Delete",
            command=self._on_delete_clicked,
            width=10
        )
        self.delete_btn.pack(side=tk.TOP, pady=5)

    def _on_selection_changed(self):
        """Handle selection checkbox change."""
        self.on_select(self.page_num, self.is_selected.get())

    def _on_delete_clicked(self):
        """Handle delete button click."""
        self.on_delete(self.page_num)

    def _on_move_up_clicked(self):
        """Handle move up button click."""
        self.on_move_up(self)

    def _on_move_down_clicked(self):
        """Handle move down button click."""
        self.on_move_down(self)

    def get_selected(self) -> bool:
        """Check if page is selected."""
        return self.is_selected.get()

    def set_selected(self, selected: bool):
        """Set selection state."""
        self.is_selected.set(selected)


class ThumbnailGridView(tk.Frame):
    """Grid view of PDF page thumbnails with selection and deletion."""

    def __init__(self, parent):
        """
        Initialize thumbnail grid view.

        Args:
            parent: Parent widget
        """
        super().__init__(parent)
        self.thumbnails: List[PageThumbnailWidget] = []
        self.page_widgets: List[PageThumbnailWidget] = []
        self._setup_ui()

    def _setup_ui(self):
        """Setup the grid view UI."""
        # Create canvas with scrollbar
        self.canvas = tk.Canvas(self, bg="white")
        self.scrollbar = ttk.Scrollbar(self, orient=tk.VERTICAL, command=self.canvas.yview)
        self.scrollable_frame = tk.Frame(self.canvas, bg="white")

        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        self.canvas.create_window((0, 0), window=self.scrollable_frame, anchor=tk.NW)
        self.canvas.configure(yscrollcommand=self.scrollbar.set)

        self.canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        self.scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Bind mousewheel
        self.canvas.bind_all("<MouseWheel>", self._on_mousewheel)

    def _on_mousewheel(self, event):
        """Handle mousewheel scrolling."""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def load_thumbnails(self, thumbnails: List, on_select: Callable, on_delete: Callable):
        """
        Load thumbnails into the grid.

        Args:
            thumbnails: List of PhotoImage thumbnails
            on_select: Callback when page selection changes
            on_delete: Callback when page is deleted
        """
        # Clear existing thumbnails
        for widget in self.page_widgets:
            widget.destroy()
        self.page_widgets.clear()
        self.thumbnails = thumbnails  # Keep reference

        # Create grid of thumbnails (3 columns)
        cols = 3
        for idx, thumbnail in enumerate(thumbnails):
            page_num = idx + 1
            row = idx // cols
            col = idx % cols

            widget = PageThumbnailWidget(
                self.scrollable_frame,
                page_num,
                thumbnail,
                on_select,
                lambda pn=page_num: on_delete(pn),
                self._move_widget_up,
                self._move_widget_down
            )
            widget.grid(row=row, column=col, padx=10, pady=10, sticky=tk.N)
            self.page_widgets.append(widget)

    def _move_widget_up(self, widget: PageThumbnailWidget):
        """Move widget up in the list (swap with previous)."""
        try:
            idx = self.page_widgets.index(widget)
            if idx > 0:
                # Swap with previous widget
                self.page_widgets[idx], self.page_widgets[idx - 1] = self.page_widgets[idx - 1], self.page_widgets[idx]
                self._reposition_widgets()
        except ValueError:
            pass

    def _move_widget_down(self, widget: PageThumbnailWidget):
        """Move widget down in the list (swap with next)."""
        try:
            idx = self.page_widgets.index(widget)
            if idx < len(self.page_widgets) - 1:
                # Swap with next widget
                self.page_widgets[idx], self.page_widgets[idx + 1] = self.page_widgets[idx + 1], self.page_widgets[idx]
                self._reposition_widgets()
        except ValueError:
            pass

    def get_selected_pages(self) -> List[int]:
        """
        Get list of selected page numbers.

        Returns:
            List of selected page numbers (1-indexed)
        """
        return [w.page_num for w in self.page_widgets if w.get_selected()]

    def get_page_order(self) -> List[int]:
        """
        Get current page order based on widget order.

        Returns:
            List of page numbers in current order (0-indexed for processing)
        """
        return [w.page_num - 1 for w in self.page_widgets if w.get_selected()]

    def remove_page(self, page_num: int):
        """
        Remove a page from the view.

        Args:
            page_num: Page number to remove (1-indexed)
        """
        for widget in self.page_widgets:
            if widget.page_num == page_num:
                widget.destroy()
                self.page_widgets.remove(widget)
                break

        # Reposition remaining widgets
        self._reposition_widgets()

    def _reposition_widgets(self):
        """Reposition widgets after deletion."""
        cols = 3
        for idx, widget in enumerate(self.page_widgets):
            row = idx // cols
            col = idx % cols
            widget.grid(row=row, column=col, padx=10, pady=10, sticky=tk.N)

    def clear(self):
        """Clear all thumbnails."""
        for widget in self.page_widgets:
            widget.destroy()
        self.page_widgets.clear()
        self.thumbnails.clear()

    def select_all(self):
        """Select all pages."""
        for widget in self.page_widgets:
            widget.set_selected(True)

    def deselect_all(self):
        """Deselect all pages."""
        for widget in self.page_widgets:
            widget.set_selected(False)
