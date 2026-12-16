# Rebuilds the Semester 8 synopsis: fills the template (build_synopsis.py), then has Word export the
# PDF (the Semester 7 export script: Word's own PDF export, fonts embedded, text selectable), then
# prints page count and fonts. Run from any folder:  powershell -File build.ps1
$ErrorActionPreference = 'Stop'
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$root = Resolve-Path (Join-Path $here '..\..\..\..')
$py = Join-Path $root 'sem8_major\.venv\Scripts\python.exe'
$docx = Join-Path $root 'sem8_major\submission\source_docx\G148_Sem8_Synopsis.docx'
$pdf = Join-Path $root 'sem8_major\submission\pdf\G148_Sem8_Synopsis.pdf'
& $py (Join-Path $here 'build_synopsis.py')
if ($LASTEXITCODE -ne 0) { throw 'build_synopsis.py failed' }
& (Join-Path $root 'sem7_minor\final_report\build\export_pdf.ps1') -Docx $docx -Pdf $pdf
pdfinfo $pdf | Select-String -Pattern '^(Pages|Page size)'
pdffonts $pdf
