import pdfkit

pdfkit_config = pdfkit.configuration(
    wkhtmltopdf=r'C:\Program Files\wkhtmltopdf\bin\wkhtmltopdf.exe'
)

pdfkit.from_file('input.html', 'output.pdf', configuration=pdfkit_config)