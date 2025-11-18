from typing import Optional
import markdown
from weasyprint import HTML
import io


class PDFGenerator:
    """Generate PDF from markdown"""

    @staticmethod
    def markdown_to_pdf(markdown_text: str, css: Optional[str] = None) -> bytes:
        """
        Convert markdown to PDF

        Args:
            markdown_text: Markdown content
            css: Optional CSS styling

        Returns:
            PDF content as bytes
        """
        # Convert markdown to HTML
        html_content = markdown.markdown(
            markdown_text,
            extensions=['extra', 'nl2br', 'sane_lists']
        )

        # Default CSS for professional CV
        if css is None:
            css = """
            @page {
                size: A4;
                margin: 2cm;
            }
            body {
                font-family: 'Arial', sans-serif;
                font-size: 11pt;
                line-height: 1.6;
                color: #333;
            }
            h1 {
                font-size: 24pt;
                margin-bottom: 0.5em;
                color: #2c3e50;
                border-bottom: 2px solid #3498db;
                padding-bottom: 0.3em;
            }
            h2 {
                font-size: 16pt;
                margin-top: 1em;
                margin-bottom: 0.5em;
                color: #34495e;
            }
            h3 {
                font-size: 13pt;
                margin-top: 0.8em;
                margin-bottom: 0.4em;
                color: #555;
            }
            p {
                margin-bottom: 0.8em;
            }
            ul {
                margin-left: 1.5em;
            }
            li {
                margin-bottom: 0.4em;
            }
            strong {
                color: #2c3e50;
            }
            """

        # Create full HTML document
        full_html = f"""
        <!DOCTYPE html>
        <html>
        <head>
            <meta charset="UTF-8">
            <style>{css}</style>
        </head>
        <body>
            {html_content}
        </body>
        </html>
        """

        # Generate PDF
        pdf_file = io.BytesIO()
        HTML(string=full_html).write_pdf(pdf_file)
        pdf_file.seek(0)

        return pdf_file.read()


# Singleton instance
pdf_generator = PDFGenerator()
