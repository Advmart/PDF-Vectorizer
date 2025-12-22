"""
PDF Thumbnail Generator for GUI preview.

Provides utilities to generate thumbnail images from PDF pages.
"""

from pathlib import Path
from typing import List, Optional
from PIL import Image, ImageTk
import fitz  # PyMuPDF


class PDFThumbnailGenerator:
    """Generates thumbnail images from PDF pages."""

    def __init__(self, thumbnail_size: tuple = (150, 200)):
        """
        Initialize thumbnail generator.

        Args:
            thumbnail_size: Target size (width, height) for thumbnails
        """
        self.thumbnail_size = thumbnail_size

    def generate_thumbnails(self, pdf_path: Path) -> List[ImageTk.PhotoImage]:
        """
        Generate thumbnails for all pages in a PDF.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            List of PhotoImage objects suitable for tkinter display
        """
        thumbnails = []

        try:
            doc = fitz.open(pdf_path)

            for page_num in range(len(doc)):
                page = doc[page_num]

                # Render page to pixmap (image)
                # zoom factor to get decent quality
                zoom = 1.0
                mat = fitz.Matrix(zoom, zoom)
                pix = page.get_pixmap(matrix=mat)

                # Convert to PIL Image
                img_data = pix.tobytes("ppm")
                img = Image.frombytes("RGB", [pix.width, pix.height], img_data)

                # Resize to thumbnail size
                img.thumbnail(self.thumbnail_size, Image.Resampling.LANCZOS)

                # Convert to PhotoImage for tkinter
                photo = ImageTk.PhotoImage(img)
                thumbnails.append(photo)

            doc.close()

        except Exception as e:
            print(f"Error generating thumbnails: {e}")
            return []

        return thumbnails

    def get_page_count(self, pdf_path: Path) -> int:
        """
        Get the number of pages in a PDF.

        Args:
            pdf_path: Path to the PDF file

        Returns:
            Number of pages, or 0 if error
        """
        try:
            doc = fitz.open(pdf_path)
            count = len(doc)
            doc.close()
            return count
        except Exception:
            return 0
