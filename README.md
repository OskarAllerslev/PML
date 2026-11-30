# PML


## Getting the LaTeX report to compile (one-time setup)

Okay you need a tex compiler on your pc. Download one so the extension in vs code can call it.

### 1. Install LaTeX

**Windows**
1. Install MiKTeX: <https://miktex.org/download> 
2. Install Perl (needed by `latexmk`, which MiKTeX does not include). In a terminal:
   ```
   winget install StrawberryPerl.StrawberryPerl
   ```
3. Open **MiKTeX Console** once and click *Check for updates* → *Update now*.

**Mac**
1. Install MacTeX: <https://tug.org/mactex/> (large download), or with Homebrew:
   ```
   brew install --cask mactex-no-gui
   ```
   This includes everything (`pdflatex`, `latexmk`, Perl).

**Check that it worked.** Open a *new* terminal and run:
```
latexmk -v
pdflatex --version
```
Both should print a version. If you see "command not found", restart the computer and try again.

### 2. Editor (VS Code or Positron)

1. **Restart the editor** after installing LaTeX so it picks up the new programs.
2. Open the **whole `PML` folder** (File → Open Folder), not just the `report` folder. The shared
   settings in `.vscode/` only apply then.
3. Install the extension **LaTeX Workshop** (VS Code asks you to install it automatically.
   Otherwise search for it in the Extensions panel. In Positron it's the same name).

### 3. Compile

Open `A2/report/main.tex` and **save** (Ctrl+S / Cmd+S). It compiles automatically.
Open the PDF with the "View LaTeX PDF" button (top right, magnifying glass icon) or
Ctrl+Alt+V / Cmd+Option+V. The PDF ends up in `A2/report/build/main.pdf` (not committed to git).

From a terminal instead:
```
cd A2/report
latexmk main.tex
# persistent compile on save -- i use this btw and it works here, its what i usually do 
latexmk -pvc -pdf main.tex
```


Otherwise get claude to set it up for you. 

