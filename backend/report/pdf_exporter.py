"""
PDF Export functionality for heart rate reports
"""

from fpdf import FPDF
from datetime import datetime
from typing import Dict, List
from .config import (
    PDF_TITLE, PDF_FONT_FAMILY, PDF_TITLE_SIZE, PDF_SECTION_SIZE,
    PDF_CONTENT_SIZE, PDF_SMALL_SIZE, PDF_DISCLAIMER_SIZE, DISCLAIMER_TEXT,
    REPORT_SECTIONS
)

class PDFReportExporter:
    """Handles PDF export of generated heart rate reports"""

    def __init__(self):
        """Initialize PDF exporter"""
        self.pdf = None
        self.sections = {}

    def load_sections(self, sections: Dict[str, str]) -> None:
        """Load generated report sections"""
        self.sections = sections

    def initialize_pdf(self) -> None:
        """Initialize PDF document with basic settings"""
        self.pdf = FPDF()
        self.pdf.add_page()
        self.pdf.set_font(PDF_FONT_FAMILY, size=PDF_CONTENT_SIZE)

    def add_title_and_header(self) -> None:
        """Add report title, generation date, and disclaimer"""
        # Title
        self.pdf.set_font(PDF_FONT_FAMILY, "B", size=PDF_TITLE_SIZE)
        self.pdf.cell(0, 10, PDF_TITLE, ln=True, align="C")

        # Generated date
        self.pdf.set_font(PDF_FONT_FAMILY, size=PDF_SMALL_SIZE)
        self.pdf.cell(0, 10, f"Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}", ln=True, align="C")
        self.pdf.ln(5)

        # Disclaimer
        self.pdf.set_font(PDF_FONT_FAMILY, "I", size=PDF_DISCLAIMER_SIZE)
        self.pdf.multi_cell(0, 4, DISCLAIMER_TEXT)
        self.pdf.ln(5)

    def add_section(self, section_name: str, content: str) -> None:
        """Add a single section to the PDF"""
        # Section title
        self.pdf.set_font(PDF_FONT_FAMILY, "B", size=PDF_SECTION_SIZE)
        self.pdf.cell(0, 10, section_name, ln=True)

        # Section content
        self.pdf.set_font(PDF_FONT_FAMILY, size=PDF_CONTENT_SIZE)
        self.pdf.multi_cell(0, 5, content)
        self.pdf.ln(3)

        # Add page break if content is very long (simple heuristic)
        if len(content) > 2000:
            self.pdf.add_page()

    def add_page_footer(self) -> None:
        """Add page numbers and footer"""
        self.pdf.set_y(-15)
        self.pdf.set_font(PDF_FONT_FAMILY, "I", size=PDF_DISCLAIMER_SIZE)
        self.pdf.cell(0, 10, f"Page {self.pdf.page_no()}", align="C")

    def export_to_pdf(self, output_path: str = "heart_rate_report.pdf") -> str:
        """
        Export generated report sections to PDF

        Args:
            output_path: Output file path

        Returns:
            Path to generated PDF
        """
        self.initialize_pdf()
        self.add_title_and_header()

        # Add all sections in order
        for section_name in REPORT_SECTIONS:
            if section_name in self.sections:
                self.add_section(section_name, self.sections[section_name])

        # Add footer
        self.add_page_footer()

        # Save PDF
        self.pdf.output(output_path)
        print(f"PDF report saved to: {output_path}")

        return output_path