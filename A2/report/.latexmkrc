# Used when compiling from the terminal: `latexmk main.tex` -> build/main.pdf
$pdf_mode = 1;
$out_dir = 'build';
$pdflatex = 'pdflatex -interaction=nonstopmode -synctex=1 -file-line-error %O %S';
$pdf_previewer = 'start "" "C:/Users/oskar/AppData/Local/SumatraPDF/SumatraPDF.exe" -reuse-instance %O %S';
