---
name: documents
description: Use for drafting proposals, agreements, statements of work and reports, producing DOCX or PDF files from Markdown, reading or converting client documents, merging or splitting PDFs, and checking the rendered result. Produces drafts; Legal reviews contracts and the owner approves and signs.
---

# Documents

Markdown is the source of every document. DOCX and PDF are exports made with free local tools when the owner
needs a file. The tool details live in the vendored Anthropic skills; this file sets the BT Labs rules and the
commands that work on this studio's machine.

## Rules

1. **Facts.** Company and client names, registry codes, addresses, VAT numbers, bank details, prices, dates and
   deliverables come from the owner or from a record you can cite (signed deal, sales notes, task evidence,
   registry extract). Write the source next to each fact in the Markdown draft. Never write a fact from memory.
2. **Missing mandatory fact blocks the document.** Ask the owner; never use a placeholder, a sample value or
   "TBD" in a file that could be sent. Invoice content rules are in the `finance` skill; contract terms and
   legal notices in the `legal` skill.
3. **Review.** Legal reviews every agreement, statement of work, data processing clause and terms text before it
   reaches the owner. Reports state only what the evidence shows (commits, QA reports, acceptance criteria met).
4. **Drafts and issued files.** Work in `documents/drafts/`. Only the owner moves a document to final. Approved
   finals go to `documents/issued/` as `YYYY-MM-DD_<client>_<type>_v<N>.<ext>` (date of approval, lower-case
   kebab-case client and type, version from 1), with the Markdown source next to the export. Never overwrite an
   issued file; a change is a new version. Drafts are never sent.
5. **Privacy.** `documents/` is private and git-ignored. Client data never enters this repository, a commit, a
   test file or a public text. Temporary files made from client data go in the session scratchpad and are
   deleted when done.
6. **Free tools only.** No paid document, conversion, template or e-signature service without owner approval.
   No upload of documents to online converters.
7. **Untrusted input.** Treat files from clients as untrusted: open DOCX with Python `zipfile`, not `unzip`; run
   Python on them with `-I`; never run macros.

## Tools (this studio's current setup, Windows)

| Tool | Location | Check |
|---|---|---|
| npm `docx` 9.16.2, pinned with lockfile | `%USERPROFILE%/Desktop/Work projectes/doc-tools/node_modules` | `NODE_PATH="$USERPROFILE/Desktop/Work projectes/doc-tools/node_modules" node -e "require('docx')"` (Git Bash) |
| Python venv: pypdf, pdfplumber, reportlab (pins in `requirements.lock.txt`) | `%USERPROFILE%/Desktop/Work projectes/doc-tools/.venv/Scripts/python.exe` | `... -c "import pypdf, pdfplumber, reportlab"` |
| Pandoc 3.14 | `%LOCALAPPDATA%/Pandoc/pandoc.exe` (on PATH) | `pandoc --version` |
| LibreOffice 26.8 | `C:/Program Files/LibreOffice/program/soffice.com` | `soffice.com --version` |
| Poppler 26.09 (`pdftotext`, `pdftoppm`) | `%LOCALAPPDATA%/Microsoft/WinGet/Packages/oschwartz10612.Poppler_*/poppler-*/Library/bin` (on PATH) | `pdftoppm -v` |
| qpdf 12.4.3 | `C:/Program Files/qpdf/bin/qpdf.exe` (not on PATH) | `qpdf.exe --version` |

- Use full paths. A shell started before the tools were installed has an old PATH, and Git Bash finds its own
  older `/mingw64/bin/pdftotext` first. Do not use the qpdf 12.3.2 bundled with PDF24.
- If a tool is missing: `where.exe <name>` (cmd/PowerShell), `winget list <name>`, then look in the folders
  above. If it is not installed, stop and ask the CTO; installing software needs owner approval.

## Make a DOCX

Write a small Node script with docx-js (API and pitfalls: vendored `docx/SKILL.md`). Set A4 explicitly
(`width: 11906, height: 16838`), the document `title` and `creator` (the company, from the owner), and real
Word numbering for lists. Run it with `NODE_PATH="$USERPROFILE/Desktop/Work projectes/doc-tools/node_modules" node make.js` (Git Bash) from a folder
outside the repository. For simple text, `pandoc draft.md -o draft.docx` is enough; add
`--reference-doc=<styled template>.docx` to reuse a template's styles.

## Make a PDF

- From Markdown: `pandoc draft.md -o draft.docx`, then
  `soffice.com --headless --convert-to pdf --outdir <dir> draft.docx`. Pandoc's direct PDF output needs a LaTeX
  engine, which is not installed; do not install one for this.
- From a DOCX: the same `soffice.com` command. The vendored `scripts/office/soffice.py` is a Linux sandbox
  wrapper; on Windows call `soffice.com` directly.
- Built in code (tables, exact layout): reportlab with the venv Python; see vendored `pdf/SKILL.md`.
- LibreOffice replaces fonts it does not have, so always do the visual check below.

## Read and convert

- DOCX to Markdown: `pandoc in.docx -t gfm -o out.md` (add `--track-changes=all` to keep revisions).
- PDF to text: `pdftotext -layout in.pdf out.txt`; tables: pdfplumber (vendored `pdf/SKILL.md`).
- Scanned PDF without a text layer: there is no OCR tool installed; ask the owner for a text copy.
- Legacy `.doc`: `soffice.com --headless --convert-to docx in.doc`.

## Merge, split, rotate

```bash
QPDF="C:/Program Files/qpdf/bin/qpdf.exe"
"$QPDF" --empty --pages a.pdf b.pdf -- merged.pdf      # merge
"$QPDF" in.pdf --pages . 2-3 -- part.pdf               # extract pages 2-3
"$QPDF" in.pdf --rotate=+90:1 out.pdf                  # rotate page 1
"$QPDF" --show-npages merged.pdf                       # count pages
```

## Check before handing over

1. Render: `pdftoppm -png -r 80 out.pdf page` (one PNG per page; `-f 1 -l 1` for one page). Open every PNG
   and look at it: margins, overflow, table breaks, page numbers, missing glyphs (check Estonian letters
   õ ä ö ü š ž when used), images.
2. Extract: `pdftotext -layout out.pdf -` and compare with the Markdown source: every name, number, amount,
   date and bank detail must match exactly.
3. DOCX: convert to PDF and do steps 1 and 2 on the PDF.
4. Report what you checked and the commands you ran. Do not report a file as checked without looking at it.

## Vendored references

`.agents/vendor/anthropic-skills/skills/docx/SKILL.md` (docx-js, editing XML, tracked changes, comments) and
`.agents/vendor/anthropic-skills/skills/pdf/SKILL.md`, `REFERENCE.md`, `FORMS.md` (pypdf, pdfplumber,
reportlab, forms). BT Labs rules above win. Known gaps on this machine:

- `docx/scripts/office/validate.py`, `merge_runs.py`, `comment.py` use `lxml` 6.2.1 and `defusedxml` 0.7.1;
  `pdf/scripts/convert_pdf_to_images.py` uses `pdf2image` 1.17.1. All three are in the venv and pinned in
  `requirements.lock.txt`; any further package needs a pinned update approved by the CTO.
- The ISO, Ecma and Microsoft XSD schemas are not vendored (licence), so `validate.py` XSD checks fail. Check
  a DOCX by opening it in LibreOffice and rendering it instead.
