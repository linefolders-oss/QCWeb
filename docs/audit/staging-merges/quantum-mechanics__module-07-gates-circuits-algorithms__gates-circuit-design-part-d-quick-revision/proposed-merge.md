# Quick Revision: Gates & Circuit Design — Part D

## What changes when we use a real chip?

**Logical circuit:** what the algorithm must do.  
**Physical processor:** supports a limited set of *native gates* and a limited *coupling map* of qubit pairs.

## Five facts to remember

1. **Layout (placement):** initial assignment of logical qubits to physical qubits.
2. **Routing:** insert exchanges such as `SWAP` to make interacting logical states adjacent on the chip.
3. **SWAP = 3 CNOTs** in the decomposition used here.
4. **Greedy:** moves qubits to solve the current gate; **SABRE-style look-ahead:** considers the next gates too.
5. Better mapping means fewer routing operations, often smaller depth and fewer opportunities for noise.

## Main identities

- `H|0⟩ = (|0⟩+|1⟩)/√2`.
- `H|1⟩ = (|0⟩−|1⟩)/√2`.
- `CZ|11⟩ = −|11⟩`.
- `CX(c,t) = H(t) · CZ(c,t) · H(t)` in circuit-time order.
- `H ≐ Rz(π/2) SX Rz(π/2)` (up to a global phase).
- `SWAP(a,b) = CX(a,b), CX(b,a), CX(a,b)`.
- On a **line**, `distance = |physical_position(a)−physical_position(b)|`.
- Classroom SABRE score: `D_front + ½ D_future`.
- Lecture's routing tax: `35 original CNOTs + 3×number_of_SWAPs`.

## Three numerical anchors from the lecture

| Example | Poor plan | Better plan |
|---|---:|---:|
| Dinner guests, ordered conversations | A B C D → 2 SWAPs | D A C B → 0 |
| GHZ-4 star on a line | Trivial layout → 2 SWAPs | Better layout → 1 |
| Five-qubit two-gate example | Greedy path → 6 SWAPs | SABRE path → 3 |

**Adder routing:** 35 CNOTs with no routing; 53 with 6 SWAPs; 113 with 26 SWAPs.

## Compiler pipeline

`init → layout → routing → translation → optimisation → scheduling`.

**Exam-style prompt:** Explain *why* the compiler adds SWAPs, and how SABRE can avoid some of them. You can answer by describing the five-qubit example: q4 and q0 must interact first, then q1 and q4. Moving q4 **left** helps both interactions; moving q0 **right** helps only the first. A look-ahead heuristic chooses the better move.

For exercises and full worked answers, see `../notes/lecture-notes.md`, Sections 22–23.


<!--
RECONCILIATION REQUIRED: Published MDX body differs from converted Linefolders source.
Review published-mdx.md and obsidian-historical.md in this folder before merging.
Do not drop website-only explanations, LessonEmbed blocks, or interactive components.
-->
