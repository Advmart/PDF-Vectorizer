"""
Tests for PDF domain model.

Following TDD methodology, these tests define the expected behavior
of the PDF model according to the formal specification (prompt.qmd).
"""

import pytest
from pathlib import Path


class TestPDFProperties:
    """Test PDFProperties dataclass."""

    def test_create_pdf_properties_with_defaults(self):
        """Should create PDFProperties with default values."""
        from src.domain.models.pdf import PDFProperties

        props = PDFProperties()

        assert props.embeds_fonts is False
        assert props.text_outlined is False
        assert props.illustrator_editable is False

    def test_create_pdf_properties_with_custom_values(self):
        """Should create PDFProperties with custom values."""
        from src.domain.models.pdf import PDFProperties

        props = PDFProperties(
            embeds_fonts=True,
            text_outlined=True,
            illustrator_editable=True
        )

        assert props.embeds_fonts is True
        assert props.text_outlined is True
        assert props.illustrator_editable is True

    def test_pdf_properties_immutability(self):
        """PDFProperties should be immutable (frozen dataclass)."""
        from src.domain.models.pdf import PDFProperties

        props = PDFProperties(embeds_fonts=True)

        # Should raise exception when trying to modify
        with pytest.raises(AttributeError):
            props.embeds_fonts = False


class TestPDF:
    """Test PDF domain entity."""

    def test_create_pdf_with_path(self):
        """Should create PDF with a valid path."""
        from src.domain.models.pdf import PDF

        pdf_path = Path("test.pdf")
        pdf = PDF(path=pdf_path)

        assert pdf.path == pdf_path
        assert isinstance(pdf.properties, object)  # Has properties

    def test_create_pdf_with_path_and_properties(self):
        """Should create PDF with path and custom properties."""
        from src.domain.models.pdf import PDF, PDFProperties

        pdf_path = Path("test.pdf")
        props = PDFProperties(embeds_fonts=True)
        pdf = PDF(path=pdf_path, properties=props)

        assert pdf.path == pdf_path
        assert pdf.properties.embeds_fonts is True
        assert pdf.properties.text_outlined is False

    def test_pdf_path_must_be_pathlike(self):
        """PDF path should accept Path or string."""
        from src.domain.models.pdf import PDF

        # Test with Path
        pdf1 = PDF(path=Path("test.pdf"))
        assert pdf1.path == Path("test.pdf")

        # Test with string (should convert to Path)
        pdf2 = PDF(path="test.pdf")
        assert isinstance(pdf2.path, Path)
        assert pdf2.path == Path("test.pdf")

    def test_pdf_has_embeds_fonts_property(self):
        """PDF should have embeds_fonts property from PDFProperties."""
        from src.domain.models.pdf import PDF, PDFProperties

        pdf = PDF(
            path="test.pdf",
            properties=PDFProperties(embeds_fonts=True)
        )

        assert pdf.properties.embeds_fonts is True

    def test_pdf_has_text_outlined_property(self):
        """PDF should have text_outlined property (Axiom A7)."""
        from src.domain.models.pdf import PDF, PDFProperties

        pdf = PDF(
            path="output.pdf",
            properties=PDFProperties(text_outlined=True)
        )

        assert pdf.properties.text_outlined is True

    def test_pdf_has_illustrator_editable_property(self):
        """PDF should have illustrator_editable property (Axiom A7)."""
        from src.domain.models.pdf import PDF, PDFProperties

        pdf = PDF(
            path="output.pdf",
            properties=PDFProperties(illustrator_editable=True)
        )

        assert pdf.properties.illustrator_editable is True

    def test_pdf_string_representation(self):
        """PDF should have a useful string representation."""
        from src.domain.models.pdf import PDF

        pdf = PDF(path="test.pdf")
        repr_str = repr(pdf)

        assert "PDF" in repr_str
        assert "test.pdf" in repr_str


class TestPDFAxiomBridge:
    """
    Test axiom bridges from formal specification.

    Axiom A7: TextOutlined → ¬UsesFonts
    (If text is outlined, PDF doesn't use fonts for rendering)
    """

    def test_axiom_text_outlined_implies_no_font_dependency(self):
        """
        If text_outlined is True, we expect no font dependency.
        This is an intentional, not algorithmic bridge.
        """
        from src.domain.models.pdf import PDFProperties

        # A PDF with text outlined should not rely on fonts
        outlined_props = PDFProperties(
            text_outlined=True,
            embeds_fonts=False  # No font dependency
        )

        assert outlined_props.text_outlined is True
        assert outlined_props.embeds_fonts is False

    def test_pdf_for_illustrator_compatibility(self):
        """
        A PDF ready for Illustrator should have:
        - text_outlined = True
        - illustrator_editable = True
        """
        from src.domain.models.pdf import PDFProperties

        illustrator_ready = PDFProperties(
            text_outlined=True,
            illustrator_editable=True
        )

        assert illustrator_ready.text_outlined is True
        assert illustrator_ready.illustrator_editable is True
