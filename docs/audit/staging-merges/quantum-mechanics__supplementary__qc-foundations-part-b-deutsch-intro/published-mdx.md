---
title: "QC Foundations Part B — Deutsch intro (archival)"
description: "Distilled from the legacy Part B corrected transcript — fair-coin puzzle and lecture takeaways; full algorithm on Module 04/05."
sidebar:
  order: 9
---

# QC Foundations Part B — Deutsch intro (archival)

**Supplementary** material from **QC Foundations [2/4]** (Prof. Kolin Paul, IIT Delhi, 24 October 2026 afternoon session). Unlike most IIT lectures, this session has **no separate `notes.md`** in the legacy archive — only `QC_Foundations_Part_B_Corrected_Transcription.md`. The full Deutsch treatment with animations is on the main course:

- [QC Foundations Part C](/quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c/) — constant versus balanced, phase kickback, Deutsch step-by-step  
- [Core Algorithms Part A](/quantum-mechanics/module-05-core-algorithms/core-algorithms-part-a/) — Deutsch and query complexity in the algorithms track  

[Archival sources index](/quantum-mechanics/supplementary/archival-lecture-sources/) · [QC Foundations Part A](/quantum-mechanics/module-03-qc-foundations/qc-foundations-part-a/)

---

## Recap from the morning (Part A)

The afternoon session assumes **gates are unitary matrices**, **$H$ creates superposition** from $\lvert 0\rangle$, **$H^2 = I$** (undoing superposition), **$HZH = X$**, and a first look at **CNOT / entanglement** with Bloch-sphere intuition for one qubit.

## The fair-coin versus trick-coin puzzle

**Setting.** Someone hands you a coin that might be **fair** (heads and tails on opposite faces) or **trick** (both faces the same — always heads or always tails, as in the classic “Sholay” gag). You may **look at one face per trial**, and each look has a cost. Classically you generally need **two looks** to distinguish fair from trick: one look sees only a single face and cannot prove the hidden face differs.

**Black-box formulation.** A function $f : \{0,1\} \to \{0,1\}$ has four possibilities: always $0$, always $1$, copy input, or flip input. The **constant** functions match the trick coin; the **balanced** functions ($f(0) \neq f(1)$) match the fair coin. Classically, one query cannot separate all constant cases from all balanced cases in the worst case.

**Quantum teaser (developed formally later).** With a **reversible quantum oracle** and interference, Deutsch’s construction uses **one query** in the promise setting where $f$ is either constant or balanced. The lecture motivates this before the linear-algebra package catches up the next week.

**Slides versus speech.** The corrected transcript notes that slides use **$HZH = X$**, Deutsch readout **$0 \to$ constant / $1 \to$ balanced**, and classical worst-case **$2^{n-1}+1$** queries for $n$ bits versus **one** quantum query for Deutsch–Jozsa. Occasional spoken slips in the archive are flagged there; the on-site [Part C lesson](/quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c/) follows slide-consistent conventions.

## Quirk versus Qiskit (classroom context)

The professor contrasts **Quirk** (quick drag-and-drop circuits, small scale) with **Qiskit** in **Jupyter** (programmable, repeatable sampling — e.g. running Deutsch thousands of shots to see histograms). Capstone work in the course expects **Python + Qiskit** simulators (`Aer`) for most exercises; hardware time on cloud backends is limited and expensive. This site keeps **offline HTML demos** in lessons; Qiskit appears as **optional reference code** in some modules (e.g. teleportation verification, transpiler examples), not as a runtime requirement for reading.

## Three takeaways from the closing discussion

Preserved from the legacy corrected transcript (educational meaning unchanged):

1. **Reversible implementations.** A quantum algorithm implemented with ancillas must correspond to a **reversible** function on the combined registers — e.g. Deutsch keeps a **helper** and uses **CNOT-style** structure rather than erasing inputs.

2. **Phase kickback and readout.** With the helper in $\lvert -\rangle$, oracle action can appear as a **phase on the control**; a final **$H$** turns that phase into a **computable-basis measurement** outcome.

3. **Interference, not parallel guessing.** Quantum advantage in this setting is **not** “try every answer at once and read them all out.” It is arranging amplitudes so **wrong branches cancel** before measurement — wrong hypotheses interfere away, leaving the right distinction.

For the full circuit, oracle diagram, and GIF walkthrough, continue to [§28 Deutsch's algorithm](/quantum-mechanics/module-04-qc-foundations-continued/qc-foundations-part-c/#28-deutsches-algorithm-line-by-line) in QC Foundations Part C.