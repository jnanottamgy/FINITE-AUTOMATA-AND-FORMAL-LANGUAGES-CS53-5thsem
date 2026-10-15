# Guide sources

Everything needed to rebuild `CIE-1/FAFL_CIE1_Survival_Guide.pdf`.

- `src/chapters/*.html`: the chapter text (one file per chapter, in reading order)
- `src/figs_*.py`: every automaton diagram, transition table and worked example. Each example is computed by code and checked by brute force against its language, so a wrong table fails the build.
- `src/fa.py`: automata algorithms (subset construction, ε-closure, table filling, partitions) and the SVG diagram renderer
- `src/style.css`: the colour-coded design
- `fonts/`: Plus Jakarta Sans, JetBrains Mono, Caveat and Fraunces (SIL Open Font License, from Google Fonts). Inter is used from the system.

## Build

Requires Python 3 (with `pypdf` and `Pillow`), Node.js and Playwright's Chromium.

```bash
npm install          # installs KaTeX
npm run build        # writes FAFL_CIE1_Survival_Guide.pdf here
```

The build runs twice so that the page numbers in the table of contents are filled in.
