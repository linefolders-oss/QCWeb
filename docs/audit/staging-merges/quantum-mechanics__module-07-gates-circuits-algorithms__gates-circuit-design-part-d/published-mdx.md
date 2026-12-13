---
title: "Gates Circuit Design Part D"
description: "Coupling maps, SWAP routing, and transpiler concepts."
sidebar:
  order: 2
---

import LessonEmbed from '../../../../components/LessonEmbed.astro';

# Gates & Circuit Design — Part D: Compilation, Placement and Routing

**Course:** Quantum Computing — CEP, IIT Delhi  
**Professor:** Kolin Paul  
**Lecture slides dated:** 28 November 2026  
**Sources:** IIT Delhi *Gates Circuit Design Part D* lecture (26 numbered slides, presented with repeated build frames across 17 deck pages).

> **The whole lecture in one sentence:** We can design a mathematically correct quantum circuit, yet a real chip may not be able to run it directly; a **compiler** rewrites its gates and arranges its qubit interactions to fit the chip's hardware while trying to avoid extra gates and errors.

**How to use this study guide:** Read in order. Use each **Interactive** demonstration on this page (demos work offline). Use **Next**, **Previous**, **Play**, or the selection controls to see each change. **Try the animation** links in the text point to the same demos. Numbers and examples in the tables are the professor's classroom/demo results, not universal hardware guarantees.

---

## 1. Introduction: what are we learning, and why?

In the previous lecture we learned to *write* circuits. For instance, the professor constructed a circuit to add **3 + 4** using Toffoli (CCX) and CNOT (CX) gates. We then broke it into smaller gates. That is similar to writing a cooking recipe: the recipe can be correct even if your kitchen has only certain utensils.

Now suppose the kitchen is a real quantum chip. We face two restrictions:

1. **Native-gate restriction:** the hardware directly supports only certain inexpensive gate operations. If we wrote a different gate, we must express it using the available ones.
2. **Connectivity restriction:** a two-qubit interaction is possible only when the particular physical qubits can interact according to the chip's **coupling map**.

Our desired algorithm is still the same. The compiler has to change *how* it is implemented. This process is called **quantum circuit compilation**, often called **transpilation** when translating from a circuit into a hardware-compatible circuit.

### 1.1 Tiny prerequisite refresher

| Term | What to picture | Example |
|---|---|---|
| Qubit | The unit of quantum information | A qubit in state `|0⟩` or `|1⟩` |
| Logical qubit | A named qubit in our *algorithm* | `q0` in `CX(q0,q2)` |
| Physical qubit | A particular device on the chip | Physical position `2` |
| H (Hadamard) | Makes a basis state into an equal superposition | `H|0⟩ = (|0⟩ + |1⟩)/√2` |
| X | Flips computational basis states | `X|0⟩ = |1⟩` |
| CX / CNOT | Flips the target if control is `1` | `CX|10⟩ = |11⟩` |
| CZ | Adds a minus sign only to `|11⟩` | `CZ|11⟩ = −|11⟩` |
| SWAP | Exchanges **quantum states** of two qubits | `SWAP|01⟩ = |10⟩` |
| Circuit depth | Number of sequential gate layers, after allowing compatible gates in parallel | Lower depth generally means less elapsed gate time |

**Notation:** `CX(a,b)` means control = `a`, target = `b`. This is not symmetric: changing their order changes the operation. The logical circuit tells us *which named qubits* to act on; a physical layout tells us *where those named qubits currently live*.

### Check your understanding

1. Does a mathematically correct circuit automatically run on every quantum processor?
2. Is `q0` necessarily physical chip qubit `0`?
3. Why might inserting an extra gate make the real calculation less reliable?

---

## 2. The previous adder, and why the target machine matters

The professor revisits the **3 + 4 adder**. At a high level, it uses **5 Toffoli gates and 5 CNOT gates**. The decomposition discussed in the course produces **35 CNOT gates and 35 T gates** before considering chip topology. That decomposition is a worked example from this course; the exact breakdown depends on the chosen decomposition and simplification.

A **Toffoli/CCX** has **two controls** and **one target**. The target flips only when both controls are `1`. A typical processor may not have CCX as a directly executable native gate, so a compiler decomposes it into one- and two-qubit gates.

Why did the professor say, *“The answer depends on the machine”*? Because gate counts before hardware mapping do **not** yet include the cost of moving logical qubit states around a chip or converting to the native gate set.

**Example:** Our adder initially needs 35 CNOTs. After inserting 6 SWAPs, if each SWAP costs 3 additional CNOTs, the routing-only total would be:
$$35 + 6\times 3 = 35+18=53\text{ CNOTs}.$$
This increase is called a **routing tax**. We will derive why a SWAP costs three CNOTs and where the six SWAPs come from later.

---

## 3. The professor's dinner-table puzzle: understand routing before quantum physics

**Slides 3; PDF pages 1–2.** Imagine four people seated in a long row. The room is noisy, so someone can talk **only to an immediate neighbour**. They must have these conversations **in this order**:

1. A talks to D.
2. B talks to C.
3. A talks to C.

Initial seating: `A — B — C — D`.

For a conversation to happen, the two named people must occupy **adjacent seats**. People are allowed to **exchange seats only with neighbours**. Such an exchange is a **SWAP**.

### 3.1 A solution with two SWAPs

| Time | Seating, left to right | Meaning |
|---|---|---|
| Start | A B C D | A and D are too far apart |
| SWAP seats 1 and 2 | B A C D | A moves one seat right |
| SWAP seats 2 and 3 | B C A D | A is now adjacent to D |
| Conversation 1 | B C A D | A–D occupy seats 3 and 4 |
| Conversation 2 | B C A D | B–C occupy seats 1 and 2 |
| Conversation 3 | B C A D | A–C occupy seats 3 and 2 |

We have solved **all three conversations using two SWAPs**. Because A and D started three positions apart, at least two neighbour swaps are needed *before they can talk*, so two is optimal from this exact starting arrangement.

### 3.2 A better initial seating: zero SWAPs

Choose `D — A — C — B` instead. Now A–D, B–C, and A–C are **all adjacent** without exchanging seats. Same conversations, same order, **zero SWAPs**.

**Two separate decisions:**

- **Placement/layout:** Choose who sits in which seat *before starting*.
- **Routing:** If the current seating is not suitable, insert exchanges to make the necessary pairs neighbours as the sequence progresses.

This analogy is nearly the entire lecture: **people become logical qubits, seats become physical qubits, conversations become two-qubit gates, and neighbour exchanges become SWAP gates**.

**Try the animation:** [Dinner table: step-by-step placement and routing](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/dinner-table-routing.html). Compare the two seating plans. Watch which seat pairs exchange and why the conversations then become legal.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/dinner-table-routing.html"
  title="Dinner table routing animation"
  minHeight={560}
/>

> **Transcript clarification:** During the spoken demonstration, the professor considers other partial seating and swapping strategies, including a one-SWAP local move. The completed example on the slides states that the starting `A B C D` seating needs **two** SWAPs for the whole ordered conversation sequence; the complete two-SWAP solution is shown above.

### Check your understanding

1. What stays unchanged when we change the seating arrangement?
2. In this analogy, what does “routing” mean?
3. Why is a better *initial* placement sometimes more valuable than a clever later SWAP?

---

## 4. Different quantum chips speak different native-gate languages

**Slide 4; PDF page 2.** Just as some processors have specialised machine instructions, quantum hardware supports different **native gates**. A gate being native does **not** mean every instance has identical noise or duration. It means the hardware/compiler exposes a suitable direct physical primitive.

| Hardware discussed in lecture | Typical native entangling interaction | Single-qubit operation style |
|---|---|---|
| IBM Heron superconducting devices | CZ (as used in the classroom example) | `Rz(θ)`, `SX`, `X` |
| Google superconducting devices | CZ or an iSWAP-like interaction | Rotations |
| Trapped-ion systems | XX or ZZ interaction | Rotations |
| Neutral-atom systems | CZ | Rotations |

These are the **lecture's illustrative examples**, not an exhaustive list of every present-day backend and its instruction set. Check the actual target backend for exact hardware-native instructions.

### 4.1 What are `Rz` and `SX`?

- `Rz(θ)` is a rotation by angle `θ` around the Bloch sphere's z-axis. Here **θ is measured in radians**. For example, 90° = `π/2` radians.
- `SX` is **the square-root-of-X gate**, meaning applying it **twice** gives X (up to the gate's standard phase convention): `SX · SX = X`.

In many superconducting gate schemes, a virtual `Rz` can be implemented by **adjusting the phase reference of later microwave pulses**, often with negligible added gate duration and negligible direct physical error. **“Free” is a helpful classroom shorthand, not an unconditional statement about every device and control scheme.**

### 4.2 Step 1 of compilation: gate translation

If our algorithm says `H` or `CNOT`, but the chip offers `Rz`, `SX` and `CZ`, we must write equivalent sequences of these supported operations.

This is why an abstract program can be machine-independent while the resulting hardware sequence is machine-specific.

### Check your understanding

1. Does a processor that lacks native H make H mathematically impossible?
2. What does “native” tell us about the way a gate is implemented?
3. Why might a rotation around z cost less than another operation?

---

## 5. The professor's classical analogy: NAND, FPGA LUTs and majority gates

**Slide 5; PDF pages 2–3.** The professor points out that *technology mapping* is not new. Classical computing also expresses a desired operation using whichever physical primitives are cheap.

In conventional CMOS logic, a two-input **NAND** can be built using **4 transistors** in a standard static CMOS gate. A two-input **AND** can be built using a NAND followed by a NOT (inverter), giving a simple implementation using **6 transistors**.

We can show the conversion:
$$\mathrm{NAND}(a,b)=\neg(a\land b)$$
$$a\land b=\neg\bigl(\mathrm{NAND}(a,b)\bigr).$$
If `a=1` and `b=1`, NAND first gives 0, and NOT flips it to 1. If either input is 0, NAND returns 1, which NOT turns into 0. Thus the compound circuit behaves exactly like AND.

| Technology | Classroom native building block | Teaching point |
|---|---|---|
| CMOS | NAND, NOR and NOT | A “simple” AND can be a compound implementation |
| FPGA | A 6-input lookup table (LUT) | A table stores the output for every 6-bit input combination |
| Quantum-dot cellular automata / nanomagnets | 3-input majority and NOT | AND and OR can be expressed using majority |
| Some memristor/processing-in-memory schemes | IMPLY or NOR | Logic primitives depend on physical medium |

**Majority gate:** `MAJ(a,b,c)` returns 1 when at least **two of the three** inputs are 1. Hence:
$$\mathrm{AND}(a,b)=\mathrm{MAJ}(a,b,0),\qquad \mathrm{OR}(a,b)=\mathrm{MAJ}(a,b,1).$$
For `a=1,b=0`: `MAJ(1,0,0)=0` and `MAJ(1,0,1)=1` — matching AND and OR.

**Connection to quantum:** Our compiler is doing the same conceptual job as the classical technology mapper: **take a desired logical operation and rewrite it in the language offered by the technology**. The underlying quantum operations are, however, reversible unitary transformations, not merely Boolean truth tables.

---

## 6. Translating H and CNOT into the target basis

**Slide 6; PDF page 3.** This is one of the lecture's first mathematical parts. Let us derive the gate identity rather than memorising it.

### 6.1 Understand CNOT and CZ using basis states

A two-qubit computational basis is `|00⟩`, `|01⟩`, `|10⟩`, `|11⟩`. The **first digit is control**, and the second is target, in the examples below.

| Input | CNOT output | CZ output |
|---|---|---|
| `|00⟩` | `|00⟩` | `|00⟩` |
| `|01⟩` | `|01⟩` | `|01⟩` |
| `|10⟩` | `|11⟩` | `|10⟩` |
| `|11⟩` | `|10⟩` | `−|11⟩` |

CNOT flips a **bit**. CZ introduces a **relative phase**. The important identity is:
$$\boxed{CX_{c,t}=(I\otimes H_t)\,CZ_{c,t}\,(I\otimes H_t)}$$
The rightmost operation acts first. In circuit-time order: **H on target → CZ on control and target → H on target**.

### 6.2 Prove the identity with a concrete example `|10⟩`

Start with control `1`, target `0`. Use:
$$H|0\rangle=\frac{|0\rangle+|1\rangle}{\sqrt2},\qquad H|1\rangle=\frac{|0\rangle-|1\rangle}{\sqrt2}.$$
**Step 1: H on the target.**
$$|10\rangle\ \longrightarrow\ |1\rangle\otimes\frac{|0\rangle+|1\rangle}{\sqrt2} =\frac{|10\rangle+|11\rangle}{\sqrt2}.$$
**Step 2: CZ.** Only `|11⟩` gains a minus sign:
$$\frac{|10\rangle+|11\rangle}{\sqrt2} \ \longrightarrow\ \frac{|10\rangle-|11\rangle}{\sqrt2}.$$
**Step 3: Another H on the target.** Because `H((|0⟩−|1⟩)/√2)=|1⟩`, we get:
$$|1\rangle\otimes |1\rangle=\boxed{|11\rangle}.$$
That is exactly what **CNOT** does to `|10⟩`. Repeat this proof on the other three basis states to establish the two gates are equivalent on **every** two-qubit state by linearity.

### 6.3 Translating H further into single-qubit native gates

The lecture uses a decomposition of H (up to an irrelevant **global phase**):
$$\boxed{H\ \doteq\ R_z(\pi/2)\;SX\;R_z(\pi/2)}.$$
Here `≐` means *equal up to a global phase*. `SX` is the same as `√X`. Since the H-CZ-H construction requires **two H gates**, and each H is represented by **2 Rz + 1 SX**, we obtain:
$$\boxed{1\,CZ+2\,SX+4\,R_z}$$
for this specific CNOT decomposition. The numerical coefficient **4** comes from two H gates × two `Rz` each. The coefficient **2** comes from two H gates × one `SX` each.

**What is a global phase?** Multiplying every amplitude in a pure state by the same complex number `e^{iφ}` does not change measurement probabilities. Thus a gate decomposition can differ by a common phase and still implement the same observable action.

**Try the animation:** [H–CZ–H: how CZ becomes a CNOT](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/cnot-cz-decomposition.html). Select any computational-basis input, then follow the intermediate superpositions and phase change.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/cnot-cz-decomposition.html"
  title="CNOT and CZ decomposition animation"
  minHeight={560}
/>

### 6.4 What the professor's adder numbers tell us

The lecture reports this native-basis result for the adder:

| Metric | Optimisation level 0 | Optimisation level 1 |
|---|---:|---:|
| CZ | 35 | 29 |
| Rz | 195 | 99 |
| SX | 80 | 58 |
| Depth | 118 | 82 |

Why did 35 CZ become 29? Optimisation found redundancies, such as adjacent H gates cancelling because `H·H=I`, as well as equivalent simplifications. This example **has not yet imposed the coupling map**. We will add physical connectivity next.

### Check your understanding

1. Why must the two H gates be on the **target** of the CNOT?
2. What does CZ do to the amplitude of `|11⟩`?
3. Why does decomposing two H gates give four `Rz` and two `SX` gates?

---

## 7. The chip's wiring: coupling maps

**Slide 7; PDF page 4.** A **coupling map** is a graph that says which physical qubit pairs are permitted to perform a supported two-qubit gate.

A graph contains **nodes (vertices)** and **edges**:

- Each **node** = one physical qubit.
- Each **edge** = a permitted physical two-qubit interaction.

A connection does **not** need to mean there is a literal physical wire carrying a quantum state. It represents *allowed interaction*, and hardware may also impose **direction** and **calibration** constraints. Our classroom examples treat edges as bidirectional for simplicity.

### 7.1 Line

`0 — 1 — 2 — 3 — 4`

- Endpoints have one neighbour each.
- Interior qubits have two neighbours each.
- A gate on physical qubits `0` and `1` is allowed.
- A gate directly on physical qubits `0` and `4` is not allowed under the nearest-neighbour model.

### 7.2 Ring

Like a line, but first and last also connect. Every node in a simple ring has two neighbours. A ring might save a SWAP for interactions between the two ends.

### 7.3 Heavy-hex, square grids and all-to-all

The lecture illustrates **IBM heavy-hex** connectivity, where qubits usually have limited degree (often 2 or 3; boundaries may differ), **square grids**, where a node can have up to four orthogonal neighbours, and **trapped-ion all-to-all** connectivity, where a broader range of pairs can interact without intermediate SWAP routing. Greater connectivity is not automatically superior: the platform also has native gate speed, fidelity, crosstalk and engineering tradeoffs.

**Try the animation:** [Explore coupling maps and shortest distances](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/coupling-maps-explorer.html). Select a topology, click two physical qubits, and watch which pairwise connections exist and how graph distance changes.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/coupling-maps-explorer.html"
  title="Interactive coupling map graph explorer"
  minHeight={620}
/>

**Reference diagram:** ![Three sample coupling topologies: line, ring and grid](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/images/coupling-map-reference.svg)

---

## 8. Placement and routing: classical circuits versus quantum circuits

**Slide 8; PDF page 4.** The professor compares three types of hardware:

| Question | Custom classical chip (ASIC) | FPGA | Quantum processor |
|---|---|---|---|
| Placement | Where do the logic cells sit on the die? | Which logic blocks implement which functions? | Which **physical** qubit stores each **logical** qubit? |
| Routing | Route physical metal interconnects | Select paths through configured switching resources | Move **quantum states** through allowed interactions, often using SWAPs |
| Bad routing cost | Area and delay | Delay and congestion | More gates, more time and more opportunities for errors |

### 8.1 The key difference: gates, states and time

In a common classical circuit diagram, an AND gate and OR gate are different physical pieces of hardware, and data moves between them. In a gate-model quantum processor, the *same physical qubit* may receive H at time `t₀`, X at `t₁` and a CNOT at `t₂`. The qubit stores a state while different control operations act on it over time.

The professor connects this to the broader idea of **in-memory/processing-in-memory computing**: a memory element can itself be the site where a logical operation acts, instead of sending every operand through a separate fixed logic network. This is an analogy; it does **not** mean a quantum computer literally performs classical AND and OR in the same manner.

### 8.2 Why not just copy a remote quantum state?

**Unknown quantum states cannot be perfectly cloned** (no-cloning principle). We therefore cannot solve placement with a simple classical-style “copy this qubit elsewhere, use the copy and keep the original” operation. Instead we may exchange states using reversible SWAP operations or use more elaborate hardware-specific approaches.

**A crucial distinction:** `SWAP` exchanges **states**, not necessarily the atoms or transmons themselves. On a circuit diagram it is a gate operation. Some neutral-atom platforms can also physically move atoms, which is a different implementation capability.

---

## 9. The GHZ-4 problem: a beautiful circuit meets a linear chip

**Slides 9–11; PDF pages 5–7.** A four-qubit GHZ state is:
$$\boxed{|GHZ_4\rangle=\frac{|0000\rangle+|1111\rangle}{\sqrt2}}.$$
It means measurement in the Z basis gives `0000` with probability 1/2 or `1111` with probability 1/2. Before measurement, this is an entangled superposition, not merely a classical coin flip.

### 9.1 Build GHZ-4 with H and three CNOTs

Start with four qubits in `|0000⟩`:

1. `H(q0)` creates `( |0000⟩+|1000⟩ )/√2` (with our **q0-leftmost** notation for this derivation).
2. `CX(q0,q1)` produces `( |0000⟩+|1100⟩ )/√2`.
3. `CX(q0,q2)` produces `( |0000⟩+|1110⟩ )/√2`.
4. `CX(q0,q3)` produces `( |0000⟩+|1111⟩ )/√2`.

Each CNOT adds a new qubit to the correlated superposition. The *star* circuit has q0 talking to **q1, q2, q3**.

**Bit-order caution:** Qiskit often displays measurement bitstrings with `q0` on the **right**. Here the derivation explicitly writes `q0` on the **left** only for clarity. The physical result and GHZ probabilities are unaffected by this naming convention; always check which convention a tool is using.

### 9.2 Why the star fails on a four-qubit line

Physical qubits: `0 — 1 — 2 — 3`.

Initial mapping: `q0 q1 q2 q3`.

- `CX(q0,q1)`: distance `|0−1|=1` → **allowed**.
- `CX(q0,q2)`: distance `|0−2|=2` → **not directly allowed**.
- `CX(q0,q3)`: distance `|0−3|=3` → **not directly allowed**.

A drawn line in the logical circuit does **not** override the real processor's coupling map.

### 9.3 SWAP as three CNOTs, derived step by step

Consider two basis bits `(a,b)`. Execute:

1. `CX(a,b)` → `(a, b⊕a)`.
2. `CX(b,a)` → `(a⊕(b⊕a), b⊕a)` = `(b, b⊕a)` because `a⊕a=0`.
3. `CX(a,b)` → `(b, (b⊕a)⊕b)` = `(b,a)` because `b⊕b=0`.

The final result is exactly the input pair **exchanged**. Thus:
$$\boxed{SWAP(a,b)=CX(a,b)\;CX(b,a)\;CX(a,b)}.$$
The expression shows gate sequence left-to-right; if you write matrices in an algebraic product, remember rightmost acts first. The same identity holds for **arbitrary quantum states** by linearity, not just the computational basis.

**Numerical example:** Start `|01⟩`:

- first CX with first control: `|01⟩` (control is 0),
- reverse CX (second controls first): `|11⟩`,
- first controls second: `|10⟩`.

So `|01⟩ → |10⟩`, and **three CNOTs** implement one logical SWAP. Some technologies may have a different native SWAP-like interaction, so **3 CNOTs is the decomposition used in this lecture**, not a law of physics.

### 9.4 Route the GHZ-4 star manually: two SWAPs

| Stage | Physical seats 0,1,2,3 | Gate/action | Why it works |
|---|---|---|---|
| Start | `q0 q1 q2 q3` | `H(q0)` | One-qubit gate has no adjacency issue |
| 1 | `q0 q1 q2 q3` | `CX(q0,q1)` | At positions 0 and 1 |
| 2 | `q1 q0 q2 q3` | SWAP physical 0↔1 | q0 moves next to q2 |
| 3 | `q1 q0 q2 q3` | `CX(q0,q2)` | At positions 1 and 2 |
| 4 | `q1 q2 q0 q3` | SWAP physical 1↔2 | q0 moves next to q3 |
| 5 | `q1 q2 q0 q3` | `CX(q0,q3)` | At positions 2 and 3 |

The **logical** operations still target exactly the same named qubits. Only their **physical locations** changed. The initial circuit had three CNOTs; routing adds `2 SWAPs × 3 CNOTs/SWAP = 6` CNOTs, bringing the unoptimised CNOT-equivalent count to `3+6=9`.

### 9.5 Good initial placement saves one SWAP

Now start with physical seating `q1 q0 q3 q2`.

1. `CX(q0,q1)` works immediately: positions 1 and 0.
2. SWAP the **physical** positions 1 and 2: seating becomes `q1 q3 q0 q2`.
3. `CX(q0,q2)` works: positions 2 and 3.
4. `CX(q0,q3)` works: positions 2 and 1.

Thus **one SWAP** replaces two. The starting layout made a big difference, even though the algorithm did not change.

### 9.6 An extra idea: change the logical circuit where mathematically allowed

Instead of the **star**, a **chain** can prepare exactly the same GHZ state:

`H(q0) → CX(q0,q1) → CX(q1,q2) → CX(q2,q3)`.

On line placement `q0 q1 q2 q3` every pair is already adjacent, so this chain needs **zero routing SWAPs**. Both circuits create the same GHZ state from all-zero inputs; they are different full unitaries on arbitrary inputs, so a compiler cannot casually replace one with the other in an arbitrary larger algorithm without checking equivalence in context.

**Try the animation:** [GHZ-4 star: initial layout and SWAP routing](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/ghz4-swap-routing.html). Switch between the trivial two-SWAP layout, the better one-SWAP layout and the separate GHZ-state chain illustration.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/ghz4-swap-routing.html"
  title="GHZ-4 routing animation"
  minHeight={560}
/>

**Reference figure:** ![GHZ star interactions and physical linear connectivity](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/images/ghz-star-and-line.svg)

### Check your understanding

1. Which of q0–q1, q0–q2 and q0–q3 can run *directly* on line 0–1–2–3 with identical initial numbering?
2. What is the physical seating after swapping positions 0 and 1?
3. Why do two SWAPs add six CNOTs in this decomposition?

---

## 10. Choose a good starting layout: the professor's seating poll

**Slides 12–13; PDF pages 7–8.** The professor changes to this small circuit:

1. `CX(q0,q3)`
2. `CX(q0,q1)`
3. `CX(q1,q2)`

You can think of the **interaction chain** `q3 — q0 — q1 — q2`. The two qubits appearing in any gate must be neighbours *when that gate runs*.

Three initial placements are compared on a **line of four physical qubits**:

| Option | Logical occupants of physical 0,1,2,3 | Fewest SWAPs (lecture example) |
|---|---|---:|
| A | q0, q1, q2, q3 | 3 |
| B | q3, q0, q1, q2 | **0** |
| C | q0, q3, q2, q1 | 2 |

**Why B is perfect:**

- q0 and q3 are neighbours at positions 1 and 0.
- q0 and q1 are neighbours at positions 1 and 2.
- q1 and q2 are neighbours at positions 2 and 3.

No state needs to move at all. This is a strong hint for the compiler: **qubits that interact frequently or soon should be seated close together**. But a large circuit can have conflicting requirements, making the best overall placement difficult.

**Try the animation:** [Layout choices and the zero-SWAP puzzle](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/initial-layout-quiz.html). Select A, B or C, then inspect each required pair and its distance.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/initial-layout-quiz.html"
  title="Initial qubit layout quiz"
  minHeight={680}
/>

---

## 11. Why the compiler uses heuristics: too many possibilities

**Slide 14; PDF pages 8–9.** With four logical qubits and four physical positions, there are:
$$4! = 4\times3\times2\times1=24$$
possible initial one-to-one placements. With 20 qubits:
$$20! =20\times19\times18\times\cdots\times1 =2,432,902,008,176,640,000\approx2.4\times10^{18}.$$
This counts **only the initial seatings**. The compiler must also consider possible **sequences of SWAPs** and the order of legal gates. Finding a minimum-SWAP solution in the general case is computationally hard (**NP-hard**).

A **heuristic** is a rule that finds a good solution without proving it is always the absolute best. A navigation app might choose a good route through a huge road network without exhaustively testing every possible route. Likewise, a quantum transpiler tries to place and route quickly and well.

### 11.1 Circuit dependency graph and front layer

The professor gives an example with gates:

- `CX(q0,q1)` and `CX(q2,q3)` can be in the **front layer** together, because they use disjoint qubits.
- Later gates such as `CX(q1,q2)` or `CX(q3,q0)` must wait for earlier operations involving the same qubits.
- A final `CX(q0,q2)` must respect the dependencies that lead into it.

**Front layer** = gates that have no unfinished prerequisite and can therefore be considered for execution now. This is about **logical dependencies**, not hardware connections. Even a front-layer two-qubit gate might still require routing if its operands are not physically connected.

**Why this matters:** A router should not consider only one line of the circuit; it should also know which other operations are **ready** and which are **coming soon**.

### Check your understanding

1. Why is `20!` much harder to search than `4!`?
2. Does a heuristic always guarantee the fewest possible SWAPs?
3. Can two CNOTs run in parallel if both act on the same qubit?

---

## 12. Greedy routing: good for the current gate, possibly bad for the next

**Slide 15; PDF pages 9–10.** The professor uses five physical qubits in a line:

`0 — 1 — 2 — 3 — 4`, initially occupied by `q0 q1 q2 q3 q4`.

The next two operations are:

1. `CX(q4,q0)` — act on q4 and q0.
2. `CX(q1,q4)` — then act on q1 and q4.

**Graph distance** on the line = number of edges between the two occupied physical positions. If the distance is **1**, the qubits are neighbours. At the start:
$$d(q4,q0)=|4-0|=4,\qquad d(q1,q4)=|1-4|=3.$$
For gate 1, moving `q0` toward `q4` **or** moving `q4` toward `q0` decreases the distance from 4 to 3. A **greedy** router looks only at the current gate and may arbitrarily choose to move q0 right.

### 12.1 Greedy choice: move q0 right

Three SWAPs:

`q0 q1 q2 q3 q4` → `q1 q0 q2 q3 q4` → `q1 q2 q0 q3 q4` → `q1 q2 q3 q0 q4`.

Now `CX(q4,q0)` is legal, but q1 sits at physical position 0 while q4 is at position 4. We need **three more SWAPs** to bring q4 next to q1, giving **six SWAPs total** for the classroom's deliberately bad greedy path.

### 12.2 Better choice: move q4 left

Three SWAPs:

`q0 q1 q2 q3 q4` → `q0 q1 q2 q4 q3` → `q0 q1 q4 q2 q3` → `q0 q4 q1 q2 q3`.

Now **both** `q4–q0` and `q1–q4` are neighbours. Both gates can execute, in their specified order, with only **three SWAPs**. This is the optimum for this fixed five-qubit layout and these two gates.

**Lesson:** An action that is equally good *now* can have very different costs *later*. This is the motivation for **look-ahead routing**.

---

## 13. SABRE idea 1: score candidate SWAPs with look-ahead

**Slides 16–18; PDF pages 10–13.** The professor introduces **SABRE**, a prominent heuristic for qubit placement and routing (Li, Ding and Xie, 2019).

The core classroom procedure is:

1. Run front-layer gates whose two-qubit operands are already neighbours.
2. If some front-layer gate cannot run, list possible adjacent SWAPs relevant to those gate operands.
3. Estimate how each candidate SWAP affects the distance of the current ready gates **and** the next few gates.
4. Apply a promising lowest-score SWAP and repeat until routing is complete.

### 13.1 The simple classroom scoring formula

The lecture uses:
$$\boxed{\mathrm{Score}} = D_{\rm front} + \frac12 D_{\rm future}}$$
where:

- `D_front` = sum of graph distances for the currently ready two-qubit gates **after** the candidate SWAP.
- `D_future` = sum of distances for a few upcoming gates **after** that SWAP.
- `1/2` says: **current** gates count fully, **future** gates count half as much.

This is a **pedagogical simplification**, not the exact Qiskit implementation of SABRE. Actual implementations may normalise distances, use decay or other penalties, manage candidate sets differently, run several trials and use additional heuristics.

### 13.2 Calculate both candidates by hand

Initial state: `q0 q1 q2 q3 q4`, front gate `(q4,q0)`, future gate `(q1,q4)`.

**Candidate A: SWAP physical positions 0 and 1** (move q0 right):

- New seating: `q1 q0 q2 q3 q4`.
- Front distance: `|4−1| = 3`.
- Future distance: `|0−4| = 4`.
- Score: `3 + (1/2)×4 = 3+2 = 5`.

**Candidate B: SWAP physical positions 3 and 4** (move q4 left):

- New seating: `q0 q1 q2 q4 q3`.
- Front distance: `|3−0| = 3`.
- Future distance: `|1−3| = 2`.
- Score: `3 + (1/2)×2 = 3+1 = 4`.

| Candidate | Front distance | Future distance | Score |
|---|---:|---:|---:|
| Move q0 right | 3 | 4 | **5** |
| Move q4 left | 3 | 2 | **4** |

Choose the **lower** score: move **q4 left**. The step helps the current gate just as much as the alternative, but also helps the next gate. Repeating this good direction yields three SWAPs rather than the professor's six-SWAP greedy path.

### 13.3 Why the chosen score matters

This is not an arbitrary trick. It balances two objectives:

- **Make progress immediately.** Otherwise we might endlessly delay the gate we actually need to execute.
- **Avoid making the future expensive.** Otherwise an apparently good SWAP causes additional SWAPs later.

A factor like `1/2` prevents the future estimate from dominating the ready gate. The real scoring formulation is more sophisticated and can depend on the implementation.

**Try the animation:** [Greedy versus SABRE: each SWAP and its score](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/greedy-vs-sabre.html). Use **Next Step** to watch the identical first problem become a six-SWAP and a three-SWAP solution. The live distances use the *current physical positions* after every SWAP.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/greedy-vs-sabre.html"
  title="Greedy versus SABRE routing demonstration"
  minHeight={560}
/>

### Check your understanding

1. Why are both candidates equally good for the first gate alone?
2. Which SWAP has the smaller future distance, and what is it?
3. Why does SABRE's classroom score choose 4 over 5?

---

## 14. SABRE idea 2: forward and backward passes to improve the *initial* seating

**Slide 19; PDF page 13.** The first SABRE idea assumes a seating is already given and tries to route it. The second idea asks a harder question: **Can we choose a better seating before the real circuit begins?**

The professor's conceptual loop is:

1. Start from **any** logical-to-physical mapping.
2. Make a **forward routing pass** through the circuit.
3. Observe the mapping in which logical qubits **ended**.
4. From that ending mapping, route a **reversed circuit** as a compiler-side calculation.
5. The ending mapping of the backward pass can be a better **initial** mapping for the original circuit.
6. Repeat a few times, and finally route the real circuit forward from the improved mapping.

Why might it help? A forward pass tends to place qubits where the **last gates** needed them. Running backwards then nudges them towards where the **first gates** will need them. Alternating passes can improve the starting arrangement.

**Important:** The backward pass is a **classical compilation/search technique**. It does **not** mean the user must execute the quantum algorithm physically forwards and backwards on the processor before obtaining a result.

**Try the animation:** [SABRE forward/backward layout search](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/sabre-forward-backward.html). Observe how the compiler's *candidate mapping*, not the actual measured quantum state, evolves across passes.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/sabre-forward-backward.html"
  title="SABRE forward backward compiler pass demonstration"
  minHeight={560}
/>

### 14.1 Lecture results

The slides give examples of SWAP reductions from trivial seating to SABRE seating:

- GHZ-4 star on a line: **2 → 1**.
- QFT-4 on a line: **7 → 5**.
- Adder on a 19-qubit heavy-hex example: **26 → 6**.

These are **specific transpilation-demo outcomes** and can change with backend, layout, version, seed and compilation choices.

---

## 15. Compare different coupling maps: the same circuit, different routing tax

**Slides 20–22; PDF pages 14–15.** The professor shows example counts for three logical circuits on different target graphs. **Trivial** means the simple identity/order-based starting layout; **SABRE** means a searched starting layout plus routing.

| Circuit | Line: trivial → SABRE | Ring: trivial → SABRE | Heavy-hex: trivial → SABRE |
|---|---:|---:|---:|
| GHZ-4 star | 2 → **1** | 1 → **1** | 6 → **1** |
| GHZ-4 chain | 0 → **0** | 0 → **0** | 6 → **0** |
| QFT-4 | 7 → **5** | 4 → **4** | 12 → **5** |

**Why can heavy-hex have six SWAPs for the simple GHZ chain?** The example's first four physical qubit labels, `0,1,2,3`, are **not necessarily connected in a consecutive path** in Qiskit's heavy-hex numbering. The phrase “trivial seating” only means “use simple numbering”; it does not mean “choose adjacent nodes”.

### 15.1 The adder's routing tax

Recall the same adder starts with **35 CNOTs** in the example. Converting a SWAP to three CNOTs gives:
$$\boxed{N_{CX}=35+3N_{SWAP}}$$
This simple equation counts the original CNOTs plus the three-CNOT decompositions of routing SWAPs **before any additional cancellations**.

| Chip/coupling map | Initial layout | SWAPs | CNOT-equivalent count |
|---|---|---:|---:|
| No wiring restriction | — | 0 | 35 |
| Line (9) | Trivial | 11 | 68 |
| Line (9) | SABRE | 6 | 53 |
| Ring (9) | Trivial | 11 | 68 |
| Ring (9) | SABRE | 6 | 53 |
| Heavy-hex (19) | Trivial | 26 | **113** |
| Heavy-hex (19) | SABRE | 6 | **53** |

**Work one row:** Heavy-hex trivial placement, 26 SWAPs:
$$35+3(26)=35+78=\boxed{113}.$$
**Work another row:** With SABRE placement, 6 SWAPs:
$$35+3(6)=35+18=\boxed{53}.$$
The professor highlights that 53 is about **51.4% more** than 35: `((53−35)/35)×100 ≈ 51.4%`. And 113 is **over three times** 35: `113/35 ≈ 3.23`.

Each additional entangling gate and extra circuit time introduces further chances for noise and errors. This links directly to the course's **phase-error and bit-flip/noise** discussions: a high-level circuit can be logically correct yet unreliable on a noisy implementation.

**Try the animation:** [Routing tax and optimisation explorer](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/routing-tax-optimizer.html). Change SWAP count and optimisation level; watch the gate-cost arithmetic and slide-based measurements side by side.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/routing-tax-optimizer.html"
  title="Routing tax calculator and optimisation levels"
  minHeight={560}
/>

### 15.2 Connectivity trade-offs across technologies

| Wiring pattern | Typical neighbour count | Relative routing pressure in lecture |
|---|---:|---|
| Line | At most 2 | Highest |
| Ring | 2 | High |
| Heavy-hex | Often 2 or 3 | High, deliberately sparse |
| Square grid | Up to 4 | Medium |
| All-to-all trapped-ion interactions | All | Little/no distance-based SWAP need, but gate speeds differ |

**Why deliberately use sparse connections?** For a superconducting chip, fewer couplings can reduce **crosstalk** and **frequency collisions**. There is a trade-off: sparse layouts can improve local control but force more routing. The professor also mentions **neutral atoms** as a platform that may rearrange atoms to bring them together; movement itself takes time and is not automatically cost-free.

---

## 16. The complete compiler/transpiler pipeline

**Slide 23; PDF pages 15–16.** The professor gives these Qiskit stage names:
$$\boxed{\mathrm{init}}\to\text{layout}\to\text{routing}\to\text{translation}\to\text{optimisation}\to\text{scheduling}}$$
| Stage | Beginner explanation | What may change? |
|---|---|---|
| **Init** | Break unsupported large gates into simpler ones | Toffoli becomes smaller gates |
| **Layout** | Choose which physical qubit holds each logical qubit | Starting logical→physical map |
| **Routing** | Insert interactions/SWAPs where required by coupling graph | Position of quantum states; extra operations |
| **Translation** | Convert gates to the target basis | CX may become H–CZ–H; H may become Rz/SX |
| **Optimisation** | Cancel or merge redundant operations | Gate count and depth may shrink |
| **Scheduling** | Assign timing in accordance with constraints | Actual pulse/gate timings |

The professor stresses that **order matters**. Some simplifications are useful **before routing** because they leave fewer gates to route. Some are useful **after routing** because SWAP insertion may create new gate patterns that can be cancelled or merged. Actual transpiler implementations may apply optimisation passes in multiple stages, not just once.

**Interactive visual guide:** [The complete compilation pipeline](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/transpiler-pipeline.html). Click each stage to see what decision it makes and how it connects to the lecture's earlier examples.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/transpiler-pipeline.html"
  title="Compiler stages interactive animation"
  minHeight={560}
/>

---

## 17. Qiskit optimisation levels 0–3

**Slide 24; PDF page 16.** A transpiler's optimisation level is a **compiler effort setting**. It does not change the mathematical answer the circuit is intended to compute.

| Level | Classroom description for the cited Qiskit 2.3 setup |
|---|---|
| 0 | Basic/trivial starting layout and routing; little/no cleanup |
| 1 | Improved layout search (including SABRE when needed); light cleanup |
| 2 | More layout trials and stronger commutation/two-qubit block optimisations |
| 3 | Even more compiler search effort; retain the best result found |

The lecture reports the following **native-gate** results for an adder on its sample heavy-hex target:

| Optimisation level | CZ gates | Circuit depth | SWAPs in example |
|---|---:|---:|---:|
| 0 | 113 | 178 | 26 |
| 1 | 47 | 110 | 6 |
| 2 | 38 | 85 | 5 |
| 3 | 38 | 85 | 5 |

**Read the numbers, don't just memorise them:**

- Biggest improvement here is **level 0 → 1**, particularly better placement.
- Level 1 → 2 improves both CZ count and depth further.
- Level 2 → 3 yields **no additional improvement in this particular run** even though the compiler may spend more effort.
- A different starting random seed can produce different heuristic results. Fix or report the seed and, in careful experiments, report the range or spread across seeds.

**Caution:** The `35 + 3×SWAP` equation describes routing cost *before later gate optimisations*. The **CZ** column in this table is the result **after specific translation and optimisation**, so you should **not** try to derive its level-2/3 values by substituting just the SWAP counts into that elementary formula.

### 17.1 Understand the Qiskit example, line by line

The lecturer shows a call structurally like:

```python
from qiskit import transpile
from qiskit.transpiler import CouplingMap

compiled = transpile(
    qc,
    coupling_map=CouplingMap.from_line(4),
    layout_method="sabre",
    routing_method="sabre",
    basis_gates=["cx", "swap", "h", "p"],
    optimization_level=0,
)
print(compiled.count_ops().get("swap", 0))
```

- `qc`: your **logical** circuit to be compiled.
- `coupling_map`: the **allowed physical neighbour connections**.
- `CouplingMap.from_line(4)`: a graph for physical qubits 0–1–2–3.
- `layout_method="sabre"`: ask for SABRE-style **initial qubit mapping**.
- `routing_method="sabre"`: ask for SABRE-style insertion of **needed routing operations**.
- `basis_gates`: chosen allowable gate-name set for that **illustrative counting demo**; not necessarily a physical device's exact native instructions.
- `optimization_level=0`: use the specified optimisation-effort preset.
- `count_ops().get("swap",0)`: count the SWAP gates **if** they have been retained in the circuit; if already decomposed, they would not appear as named `swap` operations.

A second lecture snippet uses `basis_gates=["cz", "rz", "sx", "x"]` to illustrate translating to an IBM-style native basis. The variable `heavy` in the professor's notebook meant a **heavy-hex coupling map**, and `level` meant the **integer optimisation level** passed to the function—not a quantum operation.

The professor's transcript deliberately focuses on the hardware concepts rather than teaching a vendor-specific Python API in detail. The code interpretation above is included to help a beginner understand how the lecture's terms correspond to parameters.

---

## 18. The professor's simulator demonstration and the link to noise

**Transcript-only material after the slides.** The professor also demonstrates a circuit-entry simulator where one can draw or enter a **gate-level circuit**, choose a coupling map, transpile and examine the resulting circuit. His example uses `H`, followed by CNOTs creating entanglement across qubits, and then measurements into classical registers.

The demonstration contrasts:

1. The **unrouted logical circuit**, which ignores physical connectivity.
2. A compiled circuit mapped to a chosen **line, grid or other topology**, which may contain added routing operations and may have greater depth.
3. A simulated circuit with **noise**, whose observed output distribution may be different from the ideal 50%/50% GHZ-type result.

He also mentions lower-level **control pulses**. A gate drawn as a box on a circuit diagram is ultimately translated by hardware control systems into appropriately timed physical signals (for example microwave/RF pulses on relevant technologies).

**Why this matters:** A quantum algorithm has several distinct levels of description: **mathematics → abstract gates → hardware-connected gates → machine-native operations → scheduled physical controls → noisy measured outcomes**.

The lecturer does not provide a usable simulator URL in the uploaded transcript, so this package does not invent one. The standalone exercises supplied here let you explore the core routing and scoring ideas offline.

---

## 19. Important formulas, with a meaning beside each

| Formula | What it says | When to use it |
|---|---|---|
| `H|0⟩=(|0⟩+|1⟩)/√2` | H creates an equal superposition from zero | Understand GHZ preparation |
| `CZ|11⟩=−|11⟩` | CZ adds a sign to the 11 component | Understand H–CZ–H |
| `CX=(I⊗H)CZ(I⊗H)` | CNOT can be built from target H and CZ | Gate translation |
| `H ≐ Rz(π/2) SX Rz(π/2)` | H in the lecture's native basis, up to global phase | Gate translation |
| `SWAP=CX₁₂ CX₂₁ CX₁₂` | Exchange two states using three CNOTs | Routing cost |
| `d(qi,qj)=|pos(qi)−pos(qj)|` | Distance **on a line** | Nearest-neighbour check |
| `d(qi,qj)=shortest graph path length` | General graph distance | Other coupling maps |
| `score = Dfront + ½ Dfuture` | Classroom look-ahead scoring | Choose a candidate SWAP |
| `n! = n×(n−1)×···×1` | Number of permutations for n qubits/seats | Placement search-space size |
| `CNOTtotal=35+3×SWAPs` | Professor's pre-cleanup adder routing count | Routing tax |
| `P(0000)=P(1111)=1/2` | Ideal GHZ-4 Z-basis outputs | Interpret measurement |

**Important distinction:** An absolute difference of physical positions measures distance only on a **line**. On a ring or heavy-hex graph, calculate the **shortest path through actual edges** instead.

---

## 20. Key concepts in one picture

![Overview of the compiler's decisions](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/images/compilation-overview.svg)

A correct quantum circuit starts as a description of **what** to compute. A compilation pipeline decides **where** its logical qubits should live, **how** distant pairs can interact, **which** supported operations will implement the abstract gates, and **whether** redundant steps can be removed. Better layout and routing usually mean fewer operations, less time and fewer chances for error.

---

## 21. Glossary: translate the technical words into everyday language

| Term | Simple meaning | Why it matters |
|---|---|---|
| Abstract/logical circuit | A hardware-independent gate recipe | Describes the intended computation |
| Native gate | A gate directly supported by the chosen platform | Sets the machine's vocabulary |
| Basis gates | Gate names allowed in a compiled representation | Controls translation/decomposition |
| Transpilation | Rewriting a circuit into another valid representation | Makes circuit executable on a target |
| Logical qubit | Algorithm's named quantum bit | Must retain its identity through mapping |
| Physical qubit | Actual chip device/position | Restricts possible pair interactions |
| Layout / placement | Assignment of logical qubits to physical qubits | Good placement avoids SWAPs |
| Coupling map | Graph of allowed two-qubit interactions | Determines where gates can run |
| Degree | Number of graph neighbours | Describes connectivity |
| Graph distance | Number of edges in a shortest route | Tells whether a pair is adjacent |
| Routing | Making required interactions physically possible | Inserts SWAPs/other movements |
| SWAP | Gate that exchanges two quantum states | Moves logical state location |
| CX / CNOT | Conditional target X flip | Used in GHZ and SWAP decomposition |
| CZ | Conditional two-qubit phase flip | Example native entangling gate |
| SX | Square-root-of-X rotation | Used for native H decomposition |
| Virtual Rz | Phase-reference update rather than an explicit pulse | Can make z rotations inexpensive |
| GHZ state | Entangled 000…0 + 111…1 superposition | Example circuit for routing |
| QFT | Quantum Fourier Transform | A larger routing benchmark in slides |
| Greedy algorithm | Fix only today's/next gate | Can waste future SWAPs |
| Look-ahead | Consider later gates while acting now | Motivates SABRE |
| SABRE | Heuristic routing and layout method | Improves gate adjacency efficiently |
| Front layer | Gates whose prerequisites are already satisfied | Routing's immediate work |
| Dependency graph | Diagram of which gates must wait for which | Preserves legal execution order |
| NP-hard | General optimisation problem with no known efficient exact algorithm | Explains heuristics |
| Circuit depth | Length of sequential gate layers | Impacts elapsed time and error |
| Crosstalk | Unwanted interference between operations/qubits | Hardware connectivity trade-off |
| Compiler seed | Random starting choice for heuristic exploration | Can change the compiled result |

---

## 22. Practice: solve these before looking at the answer key

### 22.1 Basic concepts

**Q1.** What are the two main restrictions a compiler must respect when taking a logical quantum circuit to a real chip?

**Q2.** Explain “logical qubit” versus “physical qubit” using the guest-and-seat analogy.

**Q3.** Why is a single wire drawn between q0 and q3 on a quantum circuit **not** proof that they can interact directly on a linear device?

**Q4.** What is the difference between **placement** and **routing**?

**Q5.** Why might a real processor deliberately use a sparse coupling map?

### 22.2 Numerical questions

**Q6.** On a five-qubit line `0—1—2—3—4`, what are the initial distances between physical pairs (0,4), (1,2), (1,4)? Which pair is already neighbouring?

**Q7.** If a circuit has 12 original CNOTs and needs 4 SWAPs, how many CNOT-equivalent gates does it have **before** optimisation, using 3 CNOTs per SWAP?

**Q8.** For `q0 q1 q2 q3 q4`, the next two gates are `CX(q4,q0)` and `CX(q1,q4)`. Calculate the scores after SWAP(0,1) and SWAP(3,4) using the lecture's scoring rule.

**Q9.** How many possible initial placements exist for 5 logical qubits on 5 physical positions? Write the multiplication as well as the result.

**Q10.** A 35-CNOT adder gets 26 SWAPs under a poor layout. Reproduce the slide's total 113.

### 22.3 Application and reasoning

**Q11.** A star circuit has CX(q0,q1), CX(q0,q2), CX(q0,q3). Place `q1 q0 q3 q2` on physical 0–1–2–3. Show **one** SWAP that makes the required gates legal in their original order.

**Q12.** Explain why a better initial layout can cost fewer SWAPs even if the logical circuit is identical.

**Q13.** What does it mean if a transpiler uses an optimisation level of 3 rather than 0? Does it mean three times as much quantum accuracy?

**Q14.** In a SABRE forward/backward search, is the backward pass a quantum operation sent to the physical chip? Explain.

### 22.4 Multiple choice

**Q15.** A two-qubit gate can run directly when: (A) the qubits have consecutive logical names; (B) they are adjacent in the current *physical* coupling map; (C) the circuit contains an H gate; (D) the algorithm is reversible.

**Q16.** In the classroom scoring rule `Dfront+½Dfuture`, the smaller score is usually preferred because: (A) distance and upcoming cost are both lower; (B) global phase disappears; (C) CNOT becomes irreversible; (D) the number of measurement shots increases.

**Q17.** According to the professor's example, which adder row uses **113** CNOT-equivalent operations? (A) no topology limit; (B) line with SABRE; (C) heavy-hex with trivial layout; (D) ring with SABRE.

**Q18.** The ideal GHZ-4 superposition is: (A) `|0000⟩` only; (B) `(|0000⟩+|1111⟩)/√2`; (C) `(|0000⟩+|0001⟩)/2`; (D) a classical list of four unconnected bits.

### Interactive practice

Open [10-question interactive quiz with explanations](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/knowledge-check-quiz.html), answer the questions and check the feedback. Your quiz selections stay within the local browser session; no account or network is needed.

---

## 23. Answer key, with explanations

**A1.** Native-gate vocabulary and physical connectivity. A gate must be expressible in supported operations, and each interacting pair must be connected when executed.

**A2.** A logical qubit is the **guest** whose identity matters; a physical qubit is the **seat** on the chip. Routing changes which seat holds the guest's state.

**A3.** Circuit wires are logical lines of quantum state evolution, not permission to bypass chip hardware. Coupling-map edges decide which qubit pairs can execute two-qubit operations.

**A4.** Placement chooses initial seats; routing inserts the necessary legal exchanges/interactions *after placement* as the circuit runs.

**A5.** Limiting neighbours can reduce hardware crosstalk and frequency conflicts. This may make gates cleaner but increases routing needs.

**A6.** `d(0,4)=4`, `d(1,2)=1`, `d(1,4)=3`. Only `(1,2)` is immediately adjacent.

**A7.** `12+4×3=12+12=24` CNOT-equivalent gates.

**A8.** SWAP(0,1): `3 + ½×4 = 5`. SWAP(3,4): `3 + ½×2 = 4`. Thus move q4 left.

**A9.** `5!=5×4×3×2×1=120` placements.

**A10.** `35+26×3=35+78=113`.

**A11.** First run CX(q0,q1) because q0 at seat 1 and q1 at seat 0. Then **SWAP physical seats 1 and 2**, changing `q1 q0 q3 q2` into `q1 q3 q0 q2`. Now q0 at seat 2 can interact with q2 at seat 3 and q3 at seat 1, in the original remaining gate order.

**A12.** A good layout makes required gates naturally adjacent. A poor layout forces states to move, even though the mathematical target is identical.

**A13.** Level 3 usually asks the classical compiler to search/optimise more aggressively. It is not “three times the accuracy”, and it may produce the same gate counts as level 2 for some cases.

**A14.** No. It is a classical search over mappings and a reversed circuit representation during compilation. The final compiled circuit still executes normally forward.

**A15. B.** It is the current **physical** connectivity that matters, not logical numbering.

**A16. A.** The score values how far ready gates and upcoming gates remain from their needed physical adjacency.

**A17. C.** Heavy-hex trivial seating had 26 SWAPs and therefore `35+3×26=113` in the lecture.

**A18. B.** The normalised entangled GHZ-4 state has two equal-amplitude terms, `0000` and `1111`.

---

## 24. Final revision: the ten facts to remember

1. A logical gate circuit is the **algorithm**, not yet the machine program.
2. Real quantum chips restrict **native gates** and **which physical qubits can interact**.
3. **Coupling map** = graph of allowed two-qubit neighbours.
4. **Placement** chooses the initial mapping from logical to physical qubits.
5. **Routing** adds exchanges/interactions to satisfy the coupling map.
6. In our examples, **1 SWAP = 3 CNOTs**; unnecessary SWAPs cost gates and time.
7. GHZ-4 **star** on a line needs routing; GHZ-state **chain** can fit a line with no SWAPs.
8. **Greedy** improves only the current gate; **SABRE** also considers future gates.
9. The lecture's simplified SABRE score is **front distance + ½ future distance**.
10. **SABRE forward/backward search** improves layout; optimising saves gates, depth and potential errors.

**The most important mental picture:** A logical qubit is a person, a physical qubit is a chair, a two-qubit gate is a conversation, and a SWAP is an exchange of neighbouring chairs. The compiler is arranging and rearranging the seating so the conversation plan works on the real chip.

---

## 25. Interactive learning index

| Activity | Open | What to focus on |
|---|---|---|
| Dinner-table puzzle | [Dinner table routing](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/dinner-table-routing.html) | Seating/layout vs exchanges/routing |
| Native translation | [CNOT from H–CZ–H](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/cnot-cz-decomposition.html) | Sign/phase converted into a target flip |
| Coupling map | [Graph explorer](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/coupling-maps-explorer.html) | Physical neighbours and graph distance |
| GHZ | [GHZ routing](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/ghz4-swap-routing.html) | Which SWAP brings q0 next to the next target |
| Layout poll | [Initial-layout quiz](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/initial-layout-quiz.html) | Why one placement needs zero SWAPs |
| SABRE scoring | [Greedy vs SABRE](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/greedy-vs-sabre.html) | Move q0 right vs move q4 left |
| SABRE seating | [Forward/backward passes](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/sabre-forward-backward.html) | Search for a better starting layout |
| Gate cost | [Routing tax](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/routing-tax-optimizer.html) | 35 + 3×SWAPs and levels 0–3 |
| Pipeline | [Transpiler pipeline](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/transpiler-pipeline.html) | Init → layout → routing → translation → optimisation |
| Self-test | [Knowledge-check quiz](/quantum-mechanics/module-07-gates-circuits-algorithms/gates-circuit-design-part-d/animations/knowledge-check-quiz.html) | Apply and recall the concepts |

All linked HTML files include their own styling and JavaScript, open directly from disk, and do not load resources from the internet.

### Sources and scope

- The professor's primary narrative is the spoken *Gates Circuit Design Part D* lecture (consolidated in these notes).
- Diagrams, numbers and tables were cross-checked against the original slide deck, particularly slides 3, 6–7, 9–13, 15–25.
- The supporting reference for SABRE named in the slides is G. Li, Y. Ding and Y. Xie, **“Tackling the qubit mapping problem for NISQ-era quantum devices”** (ASPLOS 2019). The lecture also names work by Cowtan et al. (TQC 2019) and Siraichi et al. (CGO 2018).
- Formula derivations, additional clarifications, worked examples and the offline interactives were prepared to support beginning learners. Reported transpilation counts are *lecture outputs*, not independent benchmarks or promises about current machines.
