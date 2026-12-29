# Changelog

Compiled from the GitHub release notes, pull requests and git history. Dates
are those of the GitHub releases.

Bugs that produced wrong results without any visible error are marked
**Wrong results**, with the versions they affected and what to redo. Several
of them looked plausible on screen, so input files written with an affected
version are worth checking.

## 1.0.5 — 2026-12-29

### Fixed

- MoleditPy now knows when a structure has no bond orders, only single bonds from the
  distances: it no longer offers to optimize it with them, and its analysis takes the
  properties from the atoms.

## 1.0.4 — 2026-12-24

- A note appears for combinations that the GAMESS manual does not give: `TDDFT=EXCITE` with ROHF, coupled cluster with UHF, and ROHF coupled cluster other than CCSD and CR-CCL. A radical starts with `SCFTYP=ROHF`, so these were easy to pick. Saving stays possible.

## 1.0.3 — 2026-12-23

- **Wrong results, 1.0.2 and earlier: another basis set in the builder kept `NGAUSS=6 NDFUNC=1` of the default 6-31G(d).** `STO` gave STO-6G and `N21` gave 6-21G instead of STO-3G and 3-21G, and cc-pVDZ or PCseg-1 carried an extra `NDFUNC=1`. The other basis controls now follow the set, and you can still change them. Look at the `$BASIS` group of inputs where you changed only the set, and repeat the jobs with the wrong one.
- **Wrong results, 1.0.2 and earlier: Apply in the builder removed options of a loaded input that you had not touched**, such as `NPRINT=-5`, `VIBANL=.FALSE.` and your own `$ELPOT` and `$PDC` groups. Only the controls you change are written now. Compare such inputs with the file you loaded.
- An input with an empty title card draws its structure again.
- Loading an input asks before it replaces the molecule of a project with unsaved changes, and Undo brings the earlier molecule back.

## 1.0.2 — 2026-12-23

- **Wrong results, 0.1.0 to 1.0.1: a molecule edited, optimized or replaced while the window was open was saved as it had been before.** The window read the molecule only when one of its own controls changed, so Save, Ctrl+S and Submit to Cluster could write the old coordinates, atoms and charge. They now read the molecule first, and the preview follows when you come back to the window or choose **GAMESS Input...** again. Redo any input that was saved or submitted after such an edit; compare its `$DATA` with the molecule. Text that you edited by hand or loaded from a file is still kept as it is.
- When the atoms changed after `$HESS`, `$VEC` or other Extra Groups, or options with atom numbers, were written, the window asks you to check them.
- Ctrl+S no longer writes an error message over the saved input when no input can be generated, and Submit to Cluster no longer sends the earlier file when you cancel the save dialog.

## 1.0.1 — 2026-12-14

- Added `CITATION.cff` naming Hiromichi Yokoyama as the sole author, so the Zenodo record for this release carries correct creator metadata. Metadata only; no functional changes.

## 1.0.0 — 2026-11-14

- Version 1.0.0: the first release carried as stable rather than as a pre-release. No change to the generated input or to the window.

## 0.2.0 — 2026-11-12

- The "under development" label was dropped from the plugin description and the README. No functional changes.

## 0.1.2 — 2026-11-12

- Loading an input whose `$DATA` card carries trailing spaces or a `! comment` lost its title and drew no structure. GAMESS ignores whatever follows `$DATA` on its card and reads the title from the next one; the loader took the rest of the `$DATA` card as the title and the title as the symmetry card. The title and atoms are now read as GAMESS reads them, and Z-matrix variables after such a card are detected again.

## 0.1.1 — 2026-11-08

- **Wrong results, 0.1.0: a repeated option group could override an edit made in the group builder.** When a loaded input repeated a group (two `$CONTRL` groups, say), changing a keyword updated only the first copy, and the stale value left in the later copy is the one GAMESS would have used — an input saved after such an edit could run with the old charge or another old keyword while the window showed the new one. Later copies of an updated option are now removed, and unrelated keywords in them are preserved. Check any input that was loaded, edited in the builder and saved with 0.1.0 while its text repeated a group.
- The LGPL license is now stated in the README and declared in the plugin itself.

## 0.1.0 — 2026-11-08

- First release. A plugin for MoleditPy that writes GAMESS (US) input files from the molecule on screen, and reads them back.
- Group builder with tabs for method, basis, job and properties. It reads the groups already in the input, changes only what is picked, and keeps every keyword it has no control for.
- Run types `ENERGY`, `GRADIENT`, `OPTIMIZE`, `HESSIAN`, `SADPOINT`, `NMR` and `RAMAN`. Methods: RHF, UHF and ROHF; 27 DFT functionals with D3 or D3(BJ) dispersion; MP2; coupled cluster from LCCD to CR-CC(Q); TD-DFT.
- 34 built-in basis sets; `ISPHER=1` is added automatically for the sets that need it (correlation-consistent, PCseg, Sapporo, KTZV). Solvent: PCM with 17 named solvents, and SMD.
- Coordinates: Cartesian under C1, Z-matrix, or Z-matrix with variables, in Angstrom or with `UNITS=BOHR`. Memory is set as `MWORDS` and `MEMDDI`, with the size in GB beside them. `$HESS`, `$DIPDR` and `$VEC` groups from a punch file go in as written, so Raman, a read Hessian and `MOREAD` all work.
- The window warns before anything is written about inputs GAMESS would refuse, such as `SCFTYP=RHF` with `MULT` above 1, a charge and multiplicity the electron count cannot have, or a saddle point with no Hessian.
- Live preview that can be edited as text; Recover Conditions from Text brings an edited or loaded input back into the controls. Inputs load through File > Import, File > Open or a drop, and a dropped `.inp` is checked first because ORCA uses the same extension. Presets, an automatic file-name suffix by run type, session persistence, and Submit to Cluster when the Job Manager plugin is installed.
- Verified against GAMESS 2024 R2 Patch 1: the test fixtures record 39 jobs GAMESS ran successfully, 14 it refused for the reasons the window warns about, and 87 option sweeps.
