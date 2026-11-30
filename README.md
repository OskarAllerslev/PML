# PML

Assignments for PML. Each assignment folder has a `report/` with a LaTeX report (`main.tex`) and
`src/` with the code.

## Getting the LaTeX report to compile (one-time setup)

The editor extension **does not compile LaTeX by itself**. It calls a LaTeX installation on your
computer, so you need to do step 1 first.

### 1. Install LaTeX

**Windows**
1. Install MiKTeX: <https://miktex.org/download> (keep the defaults).
   During installation, set *"Install missing packages on-the-fly"* to **Yes**.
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
```

### Troubleshooting

- **"Recipe terminated with fatal error: spawn latexmk ENOENT"**: the editor can't find LaTeX.
  Check step 1, then fully quit and reopen the editor.
- **Windows: "latexmk: could not find the script engine 'perl'"**: Strawberry Perl is missing,
  or you didn't restart the editor/terminal after installing it.
- **Windows: a MiKTeX window asks to install a package**: click Install (happens the first time
  a package is used).
- **Errors in the log**: click the TeX icon in the left sidebar → *View LaTeX compiler logs*. The first
  error is usually the real one.

## Working together

- `git pull` before you start, commit small and often, `git push` when you're done.
- Write in different sections/files when possible to avoid merge conflicts.
- Don't commit build files. `.gitignore` already handles this.
