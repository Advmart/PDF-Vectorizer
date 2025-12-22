"""
Unit tests for PyPDF operations.

Tests for merge, split, and reorder PDF operations.
Following TDD methodology: RED -> GREEN -> REFACTOR
"""

import pytest
from pathlib import Path
from pypdf import PdfReader, PdfWriter
from src.infrastructure.pypdf.operations import merge_pdfs, split_pdf, reorder_pdf


class TestMergePdfs:
    """Tests for merge_pdfs function."""

    def test_merge_two_pdfs_creates_combined_file(self, tmp_path):
        """Test merging two PDFs creates a file with all pages."""
        # Arrange: Create two test PDFs
        pdf1 = tmp_path / "input1.pdf"
        pdf2 = tmp_path / "input2.pdf"
        output = tmp_path / "merged.pdf"

        # Create PDF 1 with 2 pages
        writer1 = PdfWriter()
        writer1.add_blank_page(width=200, height=200)
        writer1.add_blank_page(width=200, height=200)
        with open(pdf1, 'wb') as f:
            writer1.write(f)

        # Create PDF 2 with 1 page
        writer2 = PdfWriter()
        writer2.add_blank_page(width=200, height=200)
        with open(pdf2, 'wb') as f:
            writer2.write(f)

        # Act: Merge PDFs
        merge_pdfs([pdf1, pdf2], output)

        # Assert: Output should have 3 pages total
        assert output.exists()
        reader = PdfReader(output)
        assert len(reader.pages) == 3

    def test_merge_empty_list_raises_value_error(self, tmp_path):
        """Test that merging empty list raises ValueError."""
        output = tmp_path / "merged.pdf"

        with pytest.raises(ValueError, match="At least one input PDF is required"):
            merge_pdfs([], output)

    def test_merge_nonexistent_file_raises_file_not_found(self, tmp_path):
        """Test that merging nonexistent file raises FileNotFoundError."""
        nonexistent = tmp_path / "doesnt_exist.pdf"
        output = tmp_path / "merged.pdf"

        with pytest.raises(FileNotFoundError, match="Input file not found"):
            merge_pdfs([nonexistent], output)

    def test_merge_creates_output_directory(self, tmp_path):
        """Test that merge creates output directory if it doesn't exist."""
        # Arrange
        pdf1 = tmp_path / "input.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        with open(pdf1, 'wb') as f:
            writer.write(f)

        output = tmp_path / "subdir" / "merged.pdf"

        # Act
        merge_pdfs([pdf1], output)

        # Assert
        assert output.exists()
        assert output.parent.exists()


class TestSplitPdf:
    """Tests for split_pdf function."""

    def test_split_pdf_creates_individual_pages(self, tmp_path):
        """Test splitting PDF creates one file per page."""
        # Arrange: Create PDF with 3 pages
        input_pdf = tmp_path / "input.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.add_blank_page(width=200, height=200)
        writer.add_blank_page(width=200, height=200)
        with open(input_pdf, 'wb') as f:
            writer.write(f)

        output_dir = tmp_path / "split"

        # Act: Split PDF
        result_paths = split_pdf(input_pdf, output_dir)

        # Assert: Should create 3 files
        assert len(result_paths) == 3
        assert all(p.exists() for p in result_paths)

        # Each file should have 1 page
        for path in result_paths:
            reader = PdfReader(path)
            assert len(reader.pages) == 1

    def test_split_nonexistent_file_raises_error(self, tmp_path):
        """Test splitting nonexistent file raises FileNotFoundError."""
        nonexistent = tmp_path / "doesnt_exist.pdf"
        output_dir = tmp_path / "split"

        with pytest.raises(FileNotFoundError, match="Input file not found"):
            split_pdf(nonexistent, output_dir)

    def test_split_creates_output_directory(self, tmp_path):
        """Test that split creates output directory."""
        # Arrange
        input_pdf = tmp_path / "input.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        with open(input_pdf, 'wb') as f:
            writer.write(f)

        output_dir = tmp_path / "new_dir" / "split"

        # Act
        split_pdf(input_pdf, output_dir)

        # Assert
        assert output_dir.exists()

    def test_split_generates_correct_filenames(self, tmp_path):
        """Test that split generates properly numbered filenames."""
        # Arrange
        input_pdf = tmp_path / "mydoc.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.add_blank_page(width=200, height=200)
        with open(input_pdf, 'wb') as f:
            writer.write(f)

        output_dir = tmp_path / "split"

        # Act
        result_paths = split_pdf(input_pdf, output_dir)

        # Assert
        assert result_paths[0].name == "mydoc_page_0001.pdf"
        assert result_paths[1].name == "mydoc_page_0002.pdf"


class TestReorderPdf:
    """Tests for reorder_pdf function."""

    def test_reorder_reverses_pages(self, tmp_path):
        """Test reordering PDF reverses page order."""
        # Arrange: Create PDF with 3 distinct pages
        input_pdf = tmp_path / "input.pdf"
        writer = PdfWriter()

        # Add pages with different sizes to distinguish them
        writer.add_blank_page(width=100, height=100)
        writer.add_blank_page(width=200, height=200)
        writer.add_blank_page(width=300, height=300)
        with open(input_pdf, 'wb') as f:
            writer.write(f)

        output_pdf = tmp_path / "reordered.pdf"

        # Act: Reverse page order
        reorder_pdf(input_pdf, output_pdf, [2, 1, 0])

        # Assert: Pages should be in reverse order
        reader = PdfReader(output_pdf)
        assert len(reader.pages) == 3
        # Check page sizes to verify order
        assert reader.pages[0].mediabox.width == 300
        assert reader.pages[1].mediabox.width == 200
        assert reader.pages[2].mediabox.width == 100

    def test_reorder_nonexistent_file_raises_error(self, tmp_path):
        """Test reordering nonexistent file raises FileNotFoundError."""
        nonexistent = tmp_path / "doesnt_exist.pdf"
        output = tmp_path / "output.pdf"

        with pytest.raises(FileNotFoundError, match="Input file not found"):
            reorder_pdf(nonexistent, output, [0, 1])

    def test_reorder_empty_page_order_raises_error(self, tmp_path):
        """Test reordering with empty page_order raises ValueError."""
        input_pdf = tmp_path / "input.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        with open(input_pdf, 'wb') as f:
            writer.write(f)

        output = tmp_path / "output.pdf"

        with pytest.raises(ValueError, match="page_order cannot be empty"):
            reorder_pdf(input_pdf, output, [])

    def test_reorder_wrong_page_count_raises_error(self, tmp_path):
        """Test reordering with wrong page count raises ValueError."""
        input_pdf = tmp_path / "input.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.add_blank_page(width=200, height=200)
        with open(input_pdf, 'wb') as f:
            writer.write(f)

        output = tmp_path / "output.pdf"

        # Try to reorder with only 1 page index when PDF has 2 pages
        with pytest.raises(ValueError, match="must contain exactly 2 pages"):
            reorder_pdf(input_pdf, output, [0])

    def test_reorder_invalid_page_indices_raises_error(self, tmp_path):
        """Test reordering with invalid indices raises ValueError."""
        input_pdf = tmp_path / "input.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        writer.add_blank_page(width=200, height=200)
        with open(input_pdf, 'wb') as f:
            writer.write(f)

        output = tmp_path / "output.pdf"

        # Try to use index 0 twice (missing index 1)
        with pytest.raises(ValueError, match="must contain all page indices"):
            reorder_pdf(input_pdf, output, [0, 0])

    def test_reorder_creates_output_directory(self, tmp_path):
        """Test that reorder creates output directory."""
        input_pdf = tmp_path / "input.pdf"
        writer = PdfWriter()
        writer.add_blank_page(width=200, height=200)
        with open(input_pdf, 'wb') as f:
            writer.write(f)

        output = tmp_path / "subdir" / "output.pdf"

        # Act
        reorder_pdf(input_pdf, output, [0])

        # Assert
        assert output.exists()
        assert output.parent.exists()
