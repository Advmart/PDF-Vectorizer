# Test Fixtures

This directory should contain sample PDF files for testing.

## Required Files

- `sample_with_fonts.pdf`: A PDF with embedded fonts (e.g., exported from Canva)

## How to Create Test PDFs

### Option 1: Export from Canva
1. Create a design in Canva with custom text
2. Export as PDF
3. Save as `sample_with_fonts.pdf` in this directory

### Option 2: Create with a PDF editor
1. Create a simple PDF with text in any PDF editor
2. Ensure fonts are embedded
3. Save as `sample_with_fonts.pdf`

### Option 3: Use any existing PDF
Any PDF with text content will work for basic testing.

## Note

Acceptance tests will be skipped if sample PDFs are not present.
Unit and integration tests do not require these files.
