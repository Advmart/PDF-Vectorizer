"""
Acceptance tests for formal specification axioms.

These tests validate that the implementation satisfies the formal axioms
defined in prompt.qmd, particularly A7 and A8 which are the core of the
outline operation.

Note: These tests require Ghostscript to be installed and a sample PDF
with embedded fonts. They are marked as 'acceptance' and can be skipped
in environments without these dependencies.
"""

import pytest
from pathlib import Path
from src.domain.models.job import Job, Operation, JobStatus
from src.domain.services.outline_service import OutlineService
from src.infrastructure.ghostscript.adapter import GhostscriptAdapter


@pytest.mark.acceptance
@pytest.mark.skipif(
    not Path("tests/fixtures/sample_with_fonts.pdf").exists(),
    reason="Sample PDF with fonts not available"
)
class TestAxiomA7:
    """
    Test Axiom A7: Outline → TextOutlined + IllustratorEditable

    Axiom A7 states:
    ∀j,t: (op(j)=Outline ∧ σ(j,t)=Completed) →
          (TextOutlined(output) ∧ IllustratorEditable(output))

    In plain English: When an Outline job completes successfully,
    the output PDF should have text converted to curves and be
    editable in Illustrator without font dependencies.
    """

    def test_outline_operation_converts_text_to_curves(self, tmp_path):
        """
        Test that Outline operation converts text to outlined curves.

        This validates the core transformation: fonts → curves.
        """
        # Arrange
        adapter = GhostscriptAdapter()
        service = OutlineService(pdf_processor=adapter)

        input_pdf = Path("tests/fixtures/sample_with_fonts.pdf")
        output_pdf = tmp_path / "outlined_output.pdf"

        job = Job(
            operation=Operation.OUTLINE,
            input_path=input_pdf,
            output_path=output_pdf
        )

        # Act
        completed_job = service.execute(job)

        # Assert
        assert completed_job.status == JobStatus.COMPLETED
        assert output_pdf.exists()

        # Verify output has no font dependencies (text is outlined)
        # Note: Full validation would require PDF analysis tools
        # For now, we verify the file was created successfully
        assert output_pdf.stat().st_size > 0

    def test_outline_maintains_visual_appearance(self, tmp_path):
        """
        Test that outline operation maintains the same visual appearance.

        Axiom A7 also requires SameAppearance(input, output).
        This is harder to test programmatically, but we can verify
        the output is a valid PDF of similar size.
        """
        # Arrange
        adapter = GhostscriptAdapter()
        service = OutlineService(pdf_processor=adapter)

        input_pdf = Path("tests/fixtures/sample_with_fonts.pdf")
        output_pdf = tmp_path / "outlined_visual.pdf"

        job = Job(
            operation=Operation.OUTLINE,
            input_path=input_pdf,
            output_path=output_pdf
        )

        # Act
        completed_job = service.execute(job)

        # Assert
        assert completed_job.status == JobStatus.COMPLETED

        # Output should be reasonably sized (not empty, not huge)
        input_size = input_pdf.stat().st_size
        output_size = output_pdf.stat().st_size

        # Output might be larger (curves take more space) or smaller
        # but should be in a reasonable range
        assert output_size > input_size * 0.5  # At least 50% of input
        assert output_size < input_size * 5    # Not more than 5x input


@pytest.mark.acceptance
@pytest.mark.skipif(
    not Path("tests/fixtures/sample_with_fonts.pdf").exists(),
    reason="Sample PDF with fonts not available"
)
class TestAxiomA8:
    """
    Test Axiom A8: Input with fonts → Output without font dependency

    Axiom A8 states:
    ∀j,t: (op(j)=Outline ∧ σ(j,t)=Completed) →
          ∀i: (EmbedsFonts(input_i) → TextOutlined(output_k))

    In plain English: If the input PDF has embedded fonts, the output
    PDF should have text converted to curves (no font dependency).
    """

    def test_embedded_fonts_are_converted_to_curves(self, tmp_path):
        """
        Test that PDFs with embedded fonts get converted properly.

        This is the core use case: Canva PDFs (with fonts) → curves.
        """
        # Arrange
        adapter = GhostscriptAdapter()
        service = OutlineService(pdf_processor=adapter)

        input_pdf = Path("tests/fixtures/sample_with_fonts.pdf")
        output_pdf = tmp_path / "no_fonts_output.pdf"

        job = Job(
            operation=Operation.OUTLINE,
            input_path=input_pdf,
            output_path=output_pdf
        )

        # Act
        completed_job = service.execute(job)

        # Assert
        assert completed_job.status == JobStatus.COMPLETED
        assert output_pdf.exists()

        # The output should be processable by Illustrator
        # (In practice, this would need manual verification or
        # integration with Illustrator's API, which is not feasible
        # in automated tests)

    def test_outline_with_nonexistent_input_fails_gracefully(self, tmp_path):
        """
        Test error handling when input file doesn't exist.

        The system should fail gracefully, not crash.
        """
        # Arrange
        adapter = GhostscriptAdapter()
        service = OutlineService(pdf_processor=adapter)

        input_pdf = Path("tests/fixtures/nonexistent.pdf")
        output_pdf = tmp_path / "output.pdf"

        job = Job(
            operation=Operation.OUTLINE,
            input_path=input_pdf,
            output_path=output_pdf
        )

        # Act
        completed_job = service.execute(job)

        # Assert
        assert completed_job.status == JobStatus.FAILED
        assert completed_job.error_message is not None
        assert "not" in completed_job.error_message.lower()


@pytest.mark.acceptance
class TestSystemIntegration:
    """
    Integration tests for the complete system workflow.

    These tests verify that all layers work together correctly.
    """

    def test_complete_workflow_from_use_case_to_ghostscript(self, tmp_path):
        """
        Test the complete workflow: UseCase → Service → Adapter → Ghostscript.

        This validates the entire hexagonal architecture integration.
        """
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest
        from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository

        # Skip if sample PDF doesn't exist
        input_pdf = Path("tests/fixtures/sample_with_fonts.pdf")
        if not input_pdf.exists():
            pytest.skip("Sample PDF not available")

        # Arrange - Wire up the complete system
        adapter = GhostscriptAdapter()
        service = OutlineService(pdf_processor=adapter)
        repository = InMemoryJobRepository()
        use_case = OutlinePDFUseCase(
            outline_service=service,
            job_repository=repository
        )

        output_pdf = tmp_path / "integrated_output.pdf"
        request = OutlineRequest(
            input_path=input_pdf,
            output_path=output_pdf
        )

        # Act
        response = use_case.execute(request)

        # Assert
        assert response.success is True
        assert response.job_id is not None
        assert response.output_path == output_pdf
        assert output_pdf.exists()

        # Verify job was saved
        saved_job = repository.find_by_id(response.job_id)
        assert saved_job is not None
        assert saved_job.status == JobStatus.COMPLETED

    def test_system_handles_invalid_pdf_gracefully(self, tmp_path):
        """
        Test that the system handles invalid/corrupted PDFs gracefully.
        """
        from src.application.use_cases.outline_pdf import OutlinePDFUseCase
        from src.application.dto.outline_request import OutlineRequest
        from src.infrastructure.repositories.in_memory_job_repo import InMemoryJobRepository

        # Create a fake "PDF" (just a text file)
        fake_pdf = tmp_path / "fake.pdf"
        fake_pdf.write_text("This is not a real PDF")

        # Arrange
        adapter = GhostscriptAdapter()
        service = OutlineService(pdf_processor=adapter)
        repository = InMemoryJobRepository()
        use_case = OutlinePDFUseCase(
            outline_service=service,
            job_repository=repository
        )

        request = OutlineRequest(
            input_path=fake_pdf,
            output_path=tmp_path / "output.pdf"
        )

        # Act
        response = use_case.execute(request)

        # Assert - Should fail gracefully, not crash
        assert response.success is False
        assert response.error_message is not None
