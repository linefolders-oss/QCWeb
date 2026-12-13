---
title: "Gates & Circuit Design (Part E)"
description: "Noise, simulation models, and variational Hamiltonian evolution."
sidebar:
  order: 4
---

import LessonEmbed from '../../../../components/LessonEmbed.astro';

# Gates & Circuit Design (Part E) — From Gate Errors to Simulating a Magnet

**IIT Delhi Quantum Computing CEP | Prof. Kolin Paul | 6 December 2026**

## 1. Introduction

Until now, we have learned what qubits, matrices, gates, entanglement and quantum algorithms are. Today we put those ideas to work. The professor first revisits three topics that students found difficult in the mini-capstone and earlier lectures: errors in gates, superdense coding, and the CHSH game. He then uses familiar gates to simulate a physical system: a chain of tiny magnetic spins.

Think of the main lesson as a bridge between mathematics and application. We do not build a real magnet inside a computer. Instead, we build a mathematical model of how its smallest components behave, translate the rules into a quantum circuit, run the circuit for several simulated time steps, and measure the resulting magnetisation.

**Learning goals:** By the end, you should be able to explain why a phase error can be hidden, calculate a noisy distribution and its fidelity, encode two bits in a Bell pair, calculate the quantum CHSH winning probability, construct an $R_\lbrace ZZ\rbrace $ gate from familiar gates, schedule a spin-chain circuit, and recover magnetisation from counts.

**How to study:** Read Sections 2 and 3 in order. Run the linked HTML files as you encounter them. They are small offline mathematical simulators, not connections to real quantum hardware. You can use the Next Step button before trying Play.

**Source scope.** The transcript is the source for the revision portion and the spoken analogies. The 12-page PDF contains progressive builds of 14 magnet slides, not the revision slides or videos. The visualisations here are original reconstructions of the concepts, not copies of those videos. Page references below refer to the PDF's physical pages; slide numbers refer to the printed slide number. Mathematical clarifications and worked examples added for learning are identified as such where they go beyond the lecture.

## 2. Prerequisite concepts

### 2.1 Bits, qubits, amplitudes and probabilities

A classical bit is either 0 or 1. A pure qubit is described by a vector:
$$|\psi\rangle=\alpha|0\rangle+\beta|1\rangle=\begin{pmatrix}\alpha\\\beta\end{pmatrix}.$$
Here $|0\rangle=(1,0)^T$, $|1\rangle=(0,1)^T$, and $T$ means transpose (write the numbers vertically). The coefficients $\alpha,\beta$ are amplitudes, not probabilities. They can be complex numbers. A complex number has the form $a+ib$ with $i^2=-1$. Its conjugate is $a-ib$, so
$$(a-ib)(a+ib)=a^2-i^2b^2=a^2+b^2=|a+ib|^2.$$
To measure in the computational (Z) basis, square the magnitudes: $P(0)=|\alpha|^2$, $P(1)=|\beta|^2$. Since one outcome must occur, $|\alpha|^2+|\beta|^2=1$.

For example, $|+\rangle=(|0\rangle+|1\rangle)/\sqrt2$ gives $1/2$ for each outcome. $|-\rangle=(|0\rangle-|1\rangle)/\sqrt2$ gives the same probabilities, but it is a different state. The relative minus sign can affect interference. The state $-|+\rangle$ differs only by a global sign, which cannot affect any measurement probability.

### 2.2 Gates and matrix multiplication

A gate is an operation on the state vector. The identity $I$ does nothing. The Pauli matrices and Hadamard are
$$I=\begin{pmatrix}1&0\\0&1\end{pmatrix},\quad X=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad Y=\begin{pmatrix}0&-i\\i&0\end{pmatrix},\quad Z=\begin{pmatrix}1&0\\0&-1\end{pmatrix},\quad H_g=\frac1{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix}.$$
We call the Hadamard $H_g$ in these notes to distinguish it from the Hamiltonian $H$ later. Multiplying a matrix by a column means each row is dotted with the column. For example,
$$X\begin{pmatrix}\alpha\\\beta\end{pmatrix}=\begin{pmatrix}0\alpha+1\beta\\1\alpha+0\beta\end{pmatrix}=\begin{pmatrix}\beta\\\alpha\end{pmatrix}.$$
Similarly, $Z|\psi\rangle=\alpha|0\rangle-\beta|1\rangle$, $Y|\psi\rangle=-i\beta|0\rangle+i\alpha|1\rangle$. Hadamard gives $((\alpha+\beta)/\sqrt2,(\alpha-\beta)/\sqrt2)^T$. Applying Hadamard twice returns the original state because
$$H_g^2=\tfrac12\begin{pmatrix}1+1&1-1\\1-1&1+1\end{pmatrix}=I.$$
All these gates are unitary: they preserve the norm, and their conjugate transpose is their inverse. A gate's being unitary alone does **not** mean two copies cancel; here $H_g$ and CNOT are specifically self-inverse.

### 2.3 Tensor products, CNOT and Bell states

For two qubits, use the ordered basis $|00\rangle,|01\rangle,|10\rangle,|11\rangle$ (first written bit is the first named qubit in mathematical examples). For two separate qubit states,
$$(a|0\rangle+b|1\rangle)\otimes(c|0\rangle+d|1\rangle)=ac|00\rangle+ad|01\rangle+bc|10\rangle+bd|11\rangle.$$
Each coefficient of the first state multiplies each coefficient of the second. For instance $|+\rangle|0\rangle=(|00\rangle+|10\rangle)/\sqrt2$. CNOT maps $|a,b\rangle\mapsto|a,a\oplus b\rangle$ where XOR gives 1 for unequal bits. It sends $00\to00$, $01\to01$, $10\to11$, $11\to10$. Applying CNOT twice cancels because $a\oplus a\oplus b=b$.

Applying Hadamard to the first qubit of $|00\rangle$, then CNOT, yields
$$|00\rangle\to\frac{|00\rangle+|10\rangle}{\sqrt2}\to\frac{|00\rangle+|11\rangle}{\sqrt2}=|\Phi^+\rangle.$$
This is entangled: no two single-qubit state vectors can multiply to give it. To see this, $ac=bd=1/\sqrt2$ require all four factors nonzero, but $ad=bc=0$ would require at least one zero. The two outcomes are individually random but jointly correlated.

### 2.4 Eigenvalues, expectation values and the Bloch vector

An eigenvector is a nonzero vector $v$ such that $Av=\lambda v$. The number $\lambda$ is the eigenvalue. For Pauli $Z$, $Z|0\rangle=+|0\rangle$ and $Z|1\rangle=-|1\rangle$. If we choose to interpret the outcomes as +1 and −1, the average reading of many measurements is
$$\langle Z\rangle= (+1)P(0)+(-1)P(1)=P(0)-P(1).$$
For $\alpha=\sqrt\lbrace 0.8\rbrace $, $\beta=\sqrt\lbrace 0.2\rbrace $, the result is $0.8-0.2=0.6$. This is a number between −1 and 1, not a probability. The same calculation using a bra (conjugate row vector) is
$$\langle\psi|Z|\psi\rangle=(\alpha^*,\beta^*)\begin{pmatrix}\alpha\\-\beta\end{pmatrix}=|\alpha|^2-|\beta|^2.$$
A single-qubit Bloch vector is $(\langle X\rangle,\langle Y\rangle,\langle Z\rangle)$. For a pure qubit its length is 1. A qubit that is entangled with others can have a reduced state with a shorter vector, so the little arrow is a useful visualisation but not literally a classical compass needle. We will use this distinction in the magnet model.

### 2.5 Independent events, shots and statistical averages

A shot is one preparation, evolution and measurement of the circuit. To learn an outcome probability, repeat the same experiment many times. If 256 of 1024 shots produce `00`, its empirical probability is $256/1024=0.25$. Two independent events satisfy $P(A\text\lbrace  and \rbrace B)=P(A)P(B)$; for three independent events multiply all three. Independence is an assumption in the capstone error model, not a universal property of hardware. Measurement outcomes on entangled qubits need not be independent.

**Check Your Understanding:** (1) Why do $|+\rangle$ and $|-\rangle$ have identical Z-basis probabilities? (2) What is $\langle Z\rangle$ for $P(0)=0.3$? (3) How many amplitudes describe three qubits? Answers: signs disappear when squared; −0.4; $2^3=8$.

## 3. Main lecture content

# Part A — Revision: gate errors, superdense coding and CHSH

## 3.1 Why the mini-capstone introduces noise

The professor explains that hearing about a quantum circuit is easier than building one, largely because of the abstraction. The mini-capstone deliberately introduces noise before the full theory of noise. We know how an ideal H, X or CNOT gate should behave. A real gate may not implement that exact operation. We need a simple way to reproduce possible errors in mathematics and software so that we can measure their impact.

Imagine sending a bit down a noisy cable. A 0 could arrive as 1. Quantum information has an additional difficulty: the relative phase can also change, even when direct measurements look correct.

The capstone uses three Pauli errors:

| Error | Action on $\vert \psi\rangle=\alpha\vert 0\rangle+\beta\vert 1\rangle$ | Meaning |
|---|---|---|
| I | $\alpha\vert 0\rangle+\beta\vert 1\rangle$ | no fault |
| X | $\beta\vert 0\rangle+\alpha\vert 1\rangle$ | bit flip |
| Z | $\alpha\vert 0\rangle-\beta\vert 1\rangle$ | relative phase flip |
| Y | $-i\beta\vert 0\rangle+i\alpha\vert 1\rangle$ | combined bit and phase flip, up to global phase |

Because $XZ|\psi\rangle=-\beta|0\rangle+\alpha|1\rangle$, multiplying by $i$ gives $Y=iXZ$. The imaginary unit is not a probability. Y is a 180° Bloch rotation about the Y axis up to global phase, not a general movement on the equator. Z similarly rotates the Bloch vector around its z axis by 180° up to global phase. The professor's visual intuition is that errors move the intended Bloch point to another point; these Pauli faults are a deliberately simple model, not all physical noise processes (for example amplitude damping or correlated errors can behave differently).

### 3.1.1 The probability of each error

Let $p$ denote the probability of an error at a particular eligible gate output. The capstone sweeps $p$ from 0 to 0.05. For simplicity, conditional on an error, assume X, Y and Z are equally likely.
$$P(I)=1-p,\qquad P(X)=P(Y)=P(Z)=p/3.$$
Check the total: $(1-p)+p/3+p/3+p/3=1$. For $p=0.03$, 97% of locations remain untouched, and each type of fault has probability 1%. Equal probabilities are a modelling decision; they are not required by physics. The equivalent single-qubit channel, written using density matrices as an optional preview, is
$$\mathcal E(\rho)=(1-p)\rho+\tfrac p3(X\rho X^\dagger+Y\rho Y^\dagger+Z\rho Z^\dagger).$$
A density matrix $\rho$ is a way to describe pure states and statistical mixtures together. Each term is a possible state weighted by its probability. This formula is included as supplementary context, not required to implement the capstone's random fault injection.

[Open interactive Pauli error and probability explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/pauli-errors.html). Change the input angle, error type and error rate. Observe the original and transformed Bloch vectors and measurement probabilities.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/pauli-errors.html"
  title="Pauli Errors"
  minHeight={560}
/>

### 3.1.2 Why a Z fault can be invisible — and then become visible

Suppose the intended circuit is two Hadamards, starting at $|0\rangle$. Without faults,
$$|0\rangle\xrightarrow{H_g}|+\rangle\xrightarrow{H_g}|0\rangle.$$
**Case A — Z after the second H:** the state is $Z|0\rangle=|0\rangle$. Measurement returns 0. In general a final Z changes a relative sign but not the magnitudes of computational-basis amplitudes. A final Y, in contrast, can change those probabilities by swapping them. Its phase part is invisible to a direct Z measurement; the bit flip need not be invisible.

**Case B — Z between the H gates:**
$$\begin{aligned}|0\rangle&\xrightarrow{H_g}\frac{|0\rangle+|1\rangle}{\sqrt2}\\&\xrightarrow{Z}\frac{|0\rangle-|1\rangle}{\sqrt2}\\&\xrightarrow{H_g}\frac{(|0\rangle+|1\rangle)-(|0\rangle-|1\rangle)}{2}\\&=\frac{2|1\rangle}{2}=|1\rangle.\end{aligned}$$
The same error now causes a completely wrong measured result. The identity behind this is
$$\begin{aligned}H_gZH_g&=\tfrac12\begin{pmatrix}1&1\\1&-1\end{pmatrix}\begin{pmatrix}1&1\\-1&1\end{pmatrix}\\&=\tfrac12\begin{pmatrix}0&2\\2&0\end{pmatrix}=X.\end{aligned}$$
Why? Hadamard converts phase differences into amplitude differences through interference. A relative phase is not a global phase. A Z error applied to $|+\rangle$ creates $|-\rangle$; those two states are orthogonal even though their direct Z probabilities agree. This is exactly the idea behind using an inverse preparation or mirror circuit to expose a hidden error, including in a GHZ capstone.

[Open H–Z–H phase-error animation](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/hidden-phase-error.html). Switch the fault position and advance gate by gate.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/hidden-phase-error.html"
  title="Hidden Phase Error"
  minHeight={560}
/>

### 3.1.3 Where do faults occur? Counting independent locations

The model injects faults **after each eligible gate on each qubit it acts on**. Do not inject additional faults after measurement, reset or delay in this capstone model. A one-qubit H gate has one opportunity. A CNOT has two independent opportunities, one for its control output and one for its target output.

For Bell preparation (H on q0 followed by CNOT q0→q1) there are three fault locations: after H on q0, after CNOT on q0, after CNOT on q1. For each location no-error probability is $1-p$. Hence
$$P(\text{no injected fault})=(1-p)^3.$$
At $p=0.02$, $(0.98)^3=0.941192$. So about 94.12% of runs have no fault, and $1-0.941192=0.058808$ (5.88%) have at least one. This is not necessarily the probability of a wrong measurement, because some faults are invisible and some cancel.

For $L$ independent locations, the formula is $(1-p)^L$. At $p=0.02$ and $L=200$, it is $0.98^\lbrace 200\rbrace \approx0.01759$. Even small individual rates can matter greatly. The lecture's 20 gates × 10 qubits example illustrates many opportunities; the actual number is the sum of the arities of gates, not automatically the number of gates times total qubits.

The number of possible patterns grows rapidly: each location has four alternatives (I, X, Y, Z), hence $4^L$ complete patterns. Exactly $r$ fault locations can be chosen in $\binom Lr$ ways, with $3^r$ Pauli assignments, giving $\binom Lr3^r$ patterns. For three locations there are $4^3=64$ patterns; exactly one fault has $3\times3=9$ patterns. This explains why we sample instead of listing every combination.

### 3.1.4 Building noisy counts by sampling

The capstone asks you to inject faults randomly. For each independently sampled circuit copy:

1. Read the ideal gates in order, and after each eligible gate choose I, X, Y or Z for each acted-on qubit.
2. Insert the selected fault gate(s) at those locations; do not recursively add noise to the inserted fault operators themselves.
3. Execute the noisy copy for a chosen number of shots and record output counts.
4. Repeat for more independent fault patterns, add counts outcome by outcome, and normalise by the total number of shots.

For instance, at 1024 total shots, suppose `00` appears 480 times, `01` 32, `10` 32, `11` 480. Then $q=(480,32,32,480)/1024=(0.46875,0.03125,0.03125,0.46875)$. If each copy has several shots, those shots share the same sampled fault pattern; multiple independent copies are necessary to estimate the noise ensemble. A fresh fault pattern per shot is another valid Monte Carlo implementation. The linked simulator uses that latter version and ideal final measurement.

[Open noisy Bell circuit simulator](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/noisy-bell.html). See where errors are injected, a sample trajectory, and how the counts accumulate. Try 0%, 2% and 5%.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/noisy-bell.html"
  title="Noisy Bell"
  minHeight={560}
/>

**Check Your Understanding:** (1) At $p=0.05$, what is $P(Y)$? (2) Why is $P(\text\lbrace no fault\rbrace )$ different from output fidelity? (3) How many fault locations are in H followed by two CNOTs? Answers: $0.05/3\approx1.667\%$; faults can cancel or not affect counts; five.

## 3.2 Comparing distributions: Hellinger fidelity

We need a quantitative answer to the question “How close is my noisy output to the ideal output?” A single answer is not enough because the circuit produces a probability distribution. For Bell preparation, the ideal result is usually not one deterministic bit string: it is half `00` and half `11`.

A distribution $p=(p_1,\ldots,p_D)$ has nonnegative entries whose sum is 1. (Here $p_i$ are outcome probabilities, different from the gate error rate $p$ above.) Given ideal $p$ and observed $q$, the capstone uses classical Hellinger fidelity:
$$B=\sum_x\sqrt{p_xq_x},\qquad F_H=B^2.$$
$B$ is the Bhattacharyya coefficient. The usual normalised Hellinger distance is $D_H=\frac1\lbrace \sqrt2\rbrace \|\sqrt p-\sqrt q\|_2$. The professor describes this using arrows. To understand why the square root is present, turn each probability into a nonnegative coordinate $u_x=\sqrt\lbrace p_x\rbrace $ and $v_x=\sqrt\lbrace q_x\rbrace $.
$$\|u\|^2=\sum_x(\sqrt{p_x})^2=\sum_xp_x=1,\qquad\|v\|^2=1.$$
So these are unit vectors in an ordinary real vector space. Their dot product is $u\cdot v=\sum_x\sqrt\lbrace p_x\rbrace \sqrt\lbrace q_x\rbrace =B=\cos\theta$, where $\theta$ is their angle. Squaring gives $F_H=\cos^2\theta$. For distance,
$$\begin{aligned}D_H^2&=\tfrac12\sum_x(\sqrt{p_x}-\sqrt{q_x})^2\\&=\tfrac12\left(\sum_xp_x+\sum_xq_x-2\sum_x\sqrt{p_xq_x}\right)\\&=\tfrac12(1+1-2B)=1-B.\end{aligned}$$
Thus $F_H=(1-D_H^2)^2$. Identical distributions give $B=1$, $D_H=0$, $F_H=1$. Disjoint supports give $B=0$, $D_H=1$, $F_H=0$. Fidelity is a similarity, not itself a distance metric.

**Worked Bell example.** Take the noisy counts in Section 3.1.4 and ideal $p=(0.5,0,0,0.5)$:
$$\begin{aligned}B&=\sqrt{0.5\cdot0.46875}+\sqrt{0\cdot0.03125}+\sqrt{0\cdot0.03125}+\sqrt{0.5\cdot0.46875}\\&=2\sqrt{0.234375}\approx0.968246,\\F_H&=4(0.234375)=0.9375.\end{aligned}$$
Use the union of the outcome labels, putting zero for missing outcomes; never align counts by dictionary iteration order alone. Divide by each distribution's own total shots. Even an ideal circuit can give slightly different empirical distributions from finite samples. A high fidelity is not proof of a correct quantum state: $|\Phi^+\rangle$ and $|\Phi^-\rangle$ are orthogonal, but both give the same `00`/`11` counts. Their output distribution fidelity is 1 and their quantum pure-state fidelity $|\langle\Phi^+|\Phi^-\rangle|^2=0$.

[Open Hellinger geometry explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/hellinger-fidelity.html). Adjust two binary distributions to see the unit arrows and their angle, and switch to the Bell example to calculate each term.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/hellinger-fidelity.html"
  title="Hellinger Fidelity"
  minHeight={560}
/>

**Check Your Understanding:** (1) Why use square-root probabilities? (2) If $p=(1,0)$ and $q=(0.8,0.2)$, what is $F_H$? (3) Can identical counts hide a phase error? Answers: unit length; $(\sqrt\lbrace 0.8\rbrace )^2=0.8$; yes.

## 3.3 How faults propagate through CNOT

An error before a two-qubit gate may turn into errors on both outputs. Imagine a switch controlling a light: if the switch is corrupted before it controls the light, the light can also be wrong.

Let $C$ denote CNOT, with first named qubit the control. To move an error $E$ from before to after CNOT, use $CE=(CEC)C$ because $C^2=I$. The propagated error is $CEC$.

| Before CNOT | Equivalent error after CNOT |
|---|---|
| $X_c$ | $X_cX_t$ |
| $X_t$ | $X_t$ |
| $Z_c$ | $Z_c$ |
| $Z_t$ | $Z_cZ_t$ |
| $Y_c$ | $Y_cX_t$ |
| $Y_t$ | $Z_cY_t$ |

Subscripts c and t mean control and target. Let's prove the first and fourth rules, rather than memorising them.

For X on the control, start with $|a,b\rangle$. Flip a, then CNOT:
$$CX_c|a,b\rangle=|a\oplus1,b\oplus a\oplus1\rangle.$$
In the opposite order, first CNOT gives $|a,b\oplus a\rangle$; flipping both produces exactly the same result. Thus $CX_c=X_cX_tC$.

For Z on the target, recall $Z|b\rangle=(-1)^b|b\rangle$. Before CNOT the phase is $(-1)^b$. After CNOT, applying Z to both qubits gives
$$(-1)^a(-1)^{a\oplus b}=(-1)^{a+(a\oplus b)}=(-1)^b$$
because the exponents have the same parity. Thus $CZ_t=Z_cZ_tC$. Z on the control is unchanged because CNOT preserves a; X on the target commutes with CNOT because XOR can be applied in either order. The Y rules follow by $Y=iXZ$.

**Two-CNOT mirror.** On $|00\rangle$, CNOT alone does nothing. Insert X on control, then the second CNOT: $|00\rangle\to|00\rangle\to|10\rangle\to|11\rangle$. Instead of returning 00, both bits are wrong. In general a single Pauli may propagate into a multi-qubit Pauli. This is why placement matters. A three-qubit gate also has multiple fault opportunities, but its propagation rules depend on the particular gate; not every gate maps a Pauli to a Pauli.

[Open CNOT error propagation](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/cnot-propagation.html). Select X, Y or Z on the control or target and observe the two equivalent circuits on a basis input.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/cnot-propagation.html"
  title="Cnot Propagation"
  minHeight={560}
/>

### 3.3.1 How to interpret the capstone's error-rate sweep

The professor's suggested 0–5% sweep is intended to show that reliability can degrade quickly as the circuit grows. A useful plot has error rate on the horizontal axis and measured fidelity on the vertical axis. Keep the ideal circuit, shot budget and sampling approach consistent, and rerun with different seeds if you want to distinguish noise trends from Monte Carlo variation. There is no universal acceptable 1%, 2% or 5% threshold; this depends on circuit, observable, hardware and mitigation/error correction. The lecture mentioned a deadline extension and invited questions via the course LMS; no new deadline is inferred here.

**Check Your Understanding:** (1) Which X fault spreads through CNOT? (2) Which Z fault spreads? (3) If a CNOT mirror contains an X on the target only, what is the final bit string starting from 00? Answers: control; target; 01.

## 3.4 Superdense coding: two classical bits using one transmitted qubit

Normally a single transmitted classical bit carries one bit of information. Superdense coding uses pre-shared entanglement to transmit two classical bits with one additional qubit. The cost is not free: the parties must first establish a Bell pair.

Imagine Alice and Bob have two parts of a special joint system. Before the message is chosen, they share $|\Phi^+\rangle=(|00\rangle+|11\rangle)/\sqrt2$. Alice holds the first qubit A and Bob holds the second B. Alice chooses two classical bits $b_1b_0$. The convention used here is $Z^\lbrace b_1\rbrace X^\lbrace b_0\rbrace $ on A (X first, then Z; reversing changes only a global sign in the 11 case). Alice never operates on Bob's qubit.

### 3.4.1 Encoding all four messages

| Message | Alice's operation | Joint state (up to global phase) |
|---|---|---|
| 00 | I | $\vert \Phi^+\rangle=(\vert 00\rangle+\vert 11\rangle)/\sqrt2$ |
| 01 | X | $\vert \Psi^+\rangle=(\vert 01\rangle+\vert 10\rangle)/\sqrt2$ |
| 10 | Z | $\vert \Phi^-\rangle=(\vert 00\rangle-\vert 11\rangle)/\sqrt2$ |
| 11 | ZX | $\vert \Psi^-\rangle=(\vert 01\rangle-\vert 10\rangle)/\sqrt2$ |

Let's derive them. For 01, X on A transforms 00→10 and 11→01, yielding $(|10\rangle+|01\rangle)/\sqrt2$. For 10, Z on A multiplies the 11 term by −1, leaving the 00 term unchanged. For 11, take the 01 encoding and apply Z to A: $(-|10\rangle+|01\rangle)/\sqrt2$. All four states have norm one. They are mutually orthogonal: different parity states have disjoint basis terms; for the two even states, $(1-1)/2=0$, and similarly for the odd states. These are four distinct directions in a four-dimensional joint Hilbert space, not four points on one single-qubit Bloch sphere.

### 3.4.2 Decoding all four messages

Alice sends only A to Bob. Bob now holds both qubits. He applies CNOT A→B and then H to A, and measures both. This is inverse Bell preparation.

For message 10:
$$\begin{aligned}\frac{|00\rangle-|11\rangle}{\sqrt2}&\xrightarrow{CNOT}\frac{|00\rangle-|10\rangle}{\sqrt2}\\&=| -\rangle_A|0\rangle_B\\&\xrightarrow{H_g\otimes I}|1\rangle_A|0\rangle_B=|10\rangle.\end{aligned}$$
For 01, CNOT maps 01→01 and 10→11, so $|+\rangle_A|1\rangle_B$ becomes 01. For 11, CNOT gives $(|01\rangle-|11\rangle)/\sqrt2=|-\rangle_A|1\rangle_B$, and H gives 11. For 00, the inverse of Bell preparation returns 00. The output is deterministic in an ideal circuit because each Bell state is mapped to a different computational basis vector.

### 3.4.3 Why this does not communicate faster than light

Before Alice sends her qubit, Bob's local outcome distribution is always half 0 and half 1. Indeed for any of the four Bell states, his reduced density matrix is $I/2$. The local state has no dependence on her message. Even the qubit in transit alone carries no information about which Bell state was chosen, assuming a trusted ideal Bell pair. Bob can decode only after receiving it. This by itself is not a complete secure communication protocol; authentication, trusted entanglement and a threat model are needed. Quantum key distribution is a related but separate subject.

For $N$ classical bits (even N), prepare $N/2$ shared Bell pairs, then send $N/2$ message qubits today. If each pair was shared by sending Bob's half yesterday, another $N/2$ qubits were sent earlier. Total transmitted qubits under this accounting: $N$. For odd N, use $\lceil N/2\rceil$ pairs with padding, or a separate ordinary bit for the leftover. This is what the professor's post-break poll was highlighting.

[Open superdense coding circuit](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/superdense-coding.html). Choose a message, track Bell preparation, encoding, transmission and decoding; inspect the state at each stage.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/superdense-coding.html"
  title="Superdense Coding"
  minHeight={560}
/>

**Check Your Understanding:** (1) What operation encodes 10? (2) Why can't Bob decode before receiving A? (3) For 12 bits, how many qubits must Alice send today? Answers: Z on A; Bob's reduced state is identical for all four messages; 6, with 6 pre-shared pairs.

## 3.5 CHSH game: why entanglement beats classical strategies

CHSH is named after Clauser, Horne, Shimony and Holt. The professor calls it a game. It does not allow faster-than-light communication. It demonstrates a correlation that shared classical randomness cannot reproduce.

### 3.5.1 Rules

A referee chooses independent uniform bits x and y, sends x to Alice and y to Bob. They agree on a strategy beforehand but cannot communicate after receiving their questions. Alice replies a; Bob replies b. They win if
$$a\oplus b=x\land y=xy.$$
| x | y | Required parity | Winning relationship |
|---:|---:|---:|---|
| 0 | 0 | 0 | same answers |
| 0 | 1 | 0 | same answers |
| 1 | 0 | 0 | same answers |
| 1 | 1 | 1 | different answers |

### 3.5.2 Classical maximum: 75%

A deterministic strategy is a function from one bit to one bit: constant 0, constant 1, identity, or NOT. There are four per player, 16 pairs. Let Alice's replies be $a_0,a_1$ and Bob's be $b_0,b_1$. Winning all four requires
$$a_0\oplus b_0=0,\quad a_0\oplus b_1=0,\quad a_1\oplus b_0=0,\quad a_1\oplus b_1=1.$$
XOR the four equations. Every variable appears twice and cancels, giving 0 on the left; the right is 1. Contradiction. So at most 3 of 4 conditions can hold. Constant-zero replies win the first three and lose the last. Average = $3/4=0.75$. Shared randomness mixes deterministic strategies and cannot exceed the same bound.

### 3.5.3 How to measure along a chosen direction

We use the real two-dimensional basis in the professor's explanation. An axis at state-vector angle $\phi$ has two perpendicular vectors:
$$|v_0(\phi)\rangle=\cos\phi|0\rangle+\sin\phi|1\rangle,\quad |v_1(\phi)\rangle=-\sin\phi|0\rangle+\cos\phi|1\rangle.$$
Their inner product is $-\cos\phi\sin\phi+\sin\phi\cos\phi=0$. The chip measures only 0 or 1 by default. Rotate the desired basis onto 0 and 1 using $R_Y(-2\phi)$. Why the factor of two? The standard gate is
$$R_Y(\theta)=\begin{pmatrix}\cos(\theta/2)&-\sin(\theta/2)\\\sin(\theta/2)&\cos(\theta/2)\end{pmatrix}.$$
Inserting $\theta=-2\phi$ gives rows $(\cos\phi,\sin\phi)$ and $(-\sin\phi,\cos\phi)$. Applying this to $|v_0\rangle$ gives $(\cos^2\phi+\sin^2\phi,-\sin\phi\cos\phi+\cos\phi\sin\phi)^T=(1,0)^T$. Applying to $|v_1\rangle$ gives $(0,1)^T$. For example $\phi=\pi/4$ is the $|+\rangle$ direction and $R_Y(-\pi/2)$ sends it to $|0\rangle$. State-vector angles are half the corresponding Bloch rotation angles.

### 3.5.4 The quantum strategy

Start with shared $|\Phi^+\rangle$. Alice chooses state-vector angle $\alpha=0$ if x=0 and $\alpha=\pi/4$ if x=1. Bob chooses $\beta=\pi/8$ if y=0 and $\beta=-\pi/8$ if y=1. Each applies $R_Y(-2\alpha)$ or $R_Y(-2\beta)$ and measures their own qubit. No communication occurs. There are four combinations, hence four circuits if simulated separately.

Let $\delta=\alpha-\beta$. We can derive the entire joint distribution. Write $c_a=\cos\alpha$, $s_a=\sin\alpha$, and similarly $c_b,s_b$. The initial 00 term becomes $(c_a|0\rangle-s_a|1\rangle)(c_b|0\rangle-s_b|1\rangle)$; the 11 term becomes $(s_a|0\rangle+c_a|1\rangle)(s_b|0\rangle+c_b|1\rangle)$. Adding and grouping:
$$\begin{aligned}A_{00}&=(c_ac_b+s_as_b)/\sqrt2=\cos\delta/\sqrt2,\\A_{01}&=(-c_as_b+s_ac_b)/\sqrt2=\sin\delta/\sqrt2,\\A_{10}&=(-s_ac_b+c_as_b)/\sqrt2=-\sin\delta/\sqrt2,\\A_{11}&=(s_as_b+c_ac_b)/\sqrt2=\cos\delta/\sqrt2.\end{aligned}$$
Thus $P(00)=P(11)=\cos^2\delta/2$ and $P(01)=P(10)=\sin^2\delta/2$. Add the two same outcomes: $P(\text\lbrace same\rbrace )=\cos^2\delta$. Add the other two: $P(\text\lbrace different\rbrace )=\sin^2\delta$.

For $x=y=0$, $\delta=-\pi/8$. The amplitude magnitudes are $\cos(\pi/8)/\sqrt2\approx0.653281$ and $\sin(\pi/8)/\sqrt2\approx0.270598$. Squaring gives 0.426777 for each equal pair and 0.073223 for each unequal pair. Total winning probability = $0.853553$. For the other cases:

| x,y | $\delta$ | Win formula | Value |
|---|---|---|---:|
| 00 | $-\pi/8$ | $\cos^2(\pi/8)$ | 0.853553 |
| 01 | $\pi/8$ | $\cos^2(\pi/8)$ | 0.853553 |
| 10 | $\pi/8$ | $\cos^2(\pi/8)$ | 0.853553 |
| 11 | $3\pi/8$ | $\sin^2(3\pi/8)$ | 0.853553 |

The last case requires different answers, not same. Since $3\pi/8=\pi/2-\pi/8$, its sine equals $\cos(\pi/8)$. The average is therefore $\cos^2(\pi/8)=(1+\cos(\pi/4))/2=(2+\sqrt2)/4\approx85.36\%$.

### 3.5.5 Why these specific angles? Optimising the win rate

The professor introduces the family $\alpha\in\\lbrace 0,2\theta\\rbrace $, $\beta\in\\lbrace \theta,-\theta\\rbrace $. The first three cases have separation magnitude $\theta$ and the fourth $3\theta$. So
$$W(\theta)=\tfrac14[3\cos^2\theta+\sin^2(3\theta)].$$
A derivative is the slope of a curve. At a smooth interior maximum the slope is zero. Using 
$$\frac{d}{d\theta}\cos^2\theta=-2\cos\theta\sin\theta=-\sin2\theta$$
 and the chain rule 
$$\frac{d}{d\theta}\sin^2(3\theta)=3\sin6\theta$$
,
$$W'(\theta)=\tfrac34(\sin6\theta-\sin2\theta).$$
At $\theta=\pi/8$, $6\theta=3\pi/4$ and $2\theta=\pi/4$ have equal sines. The second derivative is
$$W''(\theta)=\tfrac34(6\cos6\theta-2\cos2\theta),$$
which at $\pi/8$ is $\tfrac34(-6\sqrt2/2-2\sqrt2/2)=-3\sqrt2<0$, confirming a local maximum. To see global optimality in this family, set $c=\cos2\theta$; by $\cos6\theta=4c^3-3c$,
$$W=\tfrac14\left[\tfrac32(1+c)+\tfrac12(1-\cos6\theta)\right]=\tfrac12+\tfrac34c-\tfrac12c^3.$$
For $c\in[-1,1]$, the derivative in c is $3/4-3c^2/2$, zero at $\pm1/\sqrt2$. Comparing these points and the endpoints gives the maximum $1/2+\sqrt2/4$ at $c=1/\sqrt2$. The standard quantum CHSH bound (Tsirelson bound) also establishes this as the maximum over arbitrary quantum strategies; the full proof is beyond this lecture. At $\theta=0$, $W=3/4$. The transcript's mention of $\pi/4$ as the optimum of the displayed W is a slip: $\theta=\pi/8$, while Alice's nonzero angle is $2\theta=\pi/4$.

[Open CHSH game and angle explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/chsh-game.html). Try classical strategies and vary the quantum angle. Inspect the four outcome probabilities, play random rounds and compare the win-rate curve.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/chsh-game.html"
  title="Chsh Game"
  minHeight={560}
/>

**Check Your Understanding:** (1) Why can't a classical deterministic strategy win all four cases? (2) At $\theta=0$, what is W? (3) What does $R_Y(-2\phi)$ do before measurement? Answers: XOR contradiction; 0.75; rotates the chosen basis to the computational basis.

The professor briefly mentions questions about three-qubit fault propagation and ZYZ decomposition. The latter is the representation of a one-qubit unitary (up to a global phase) as $R_Z(\alpha)R_Y(\beta)R_Z(\gamma)$; it is not derived in this lecture. No particular Toffoli fault circuit is supplied, so we do not assume one.

# Part B — Simulating a magnet: a first application of quantum circuits

## 3.6 The physical question and why it is hard

**PDF pp. 1–2 (slides 1–3).** The professor moves from abstract algorithms to simulating a natural system. We begin with a line of tiny magnets (spins) pointing up. Their neighbours tend to agree; a sideways magnetic field perturbs them. We want to know how magnetised the chain is after each tick.

Imagine four compass needles aligned in the same direction. If all four point up, their normalised vertical magnetisation is $(1+1+1+1)/4=1$. If two point down, $(1+1-1-1)/4=0$. If only one points down, $(1+1+1-1)/4=0.5$. If all point down, $m=-1$, a fully magnetised chain pointing the other way. A sideways field can change how the needles are oriented. The stronger the disturbance in the analogy, the larger the rotation angle in the model. The actual quantum evolution is coherent; the compass example is intuition, not a classical equation of motion for the quantum spins.

[Open compass-chain magnetisation](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/compass-chain.html). Click individual needles to flip them or vary the orientation and see the average vertical component. This is explicitly a classical analogy.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/compass-chain.html"
  title="Compass Chain"
  minHeight={560}
/>

Why simulate? Magnets, superconductors, molecules and materials contain many interacting quantum constituents. A classical computer storing a general pure state of n two-level systems needs $2^n$ complex amplitudes (not n amplitudes). For 3 spins there are eight basis configurations; for 4 there are sixteen. Each extra spin doubles the count.

| Spins | Amplitudes | Approximate memory at 16 bytes/complex double |
|---:|---:|---:|
| 8 | 256 | 4 KiB |
| 20 | 1,048,576 | 16 MiB |
| 30 | 1,073,741,824 | 16 GiB |
| 50 | 1,125,899,906,842,624 | 16 PiB |
| 127 | $\approx1.70\times10^\lbrace 38\rbrace $ | $\approx2.72\times10^\lbrace 39\rbrace $ bytes |

These figures are for dense state storage alone; computation needs additional time/memory. The professor invokes Feynman's idea that simulating quantum nature may be more natural with a quantum system. A register of n qubits can represent a state in a $2^n$-dimensional space, but we cannot read out all those amplitudes at once. We only want a particular observable here. Also, not every state requires a dense classical representation; special structure and tensor networks can help. So the exponential dense-state count motivates the approach but does not itself establish a practical speedup.

**Check Your Understanding:** (1) What is m for three up and one down? (2) How many amplitudes for 10 spins? (3) Does zero m imply each spin is unmagnetised? Answers: 0.5; 1024; no, opposite contributions may cancel.

## 3.7 The two rules written with Z and X

**PDF pp. 2–3 (slide 4).** We turn the physical model into familiar matrices. The two rules are different: the neighbour rule couples two spins; the field rotates each spin.

### 3.7.1 Z reads a spin and ZZ reads agreement

The reading is an eigenvalue, +1 for $|0\rangle$ (up), −1 for $|1\rangle$ (down). Do not confuse “reading” with the act of applying a gate. Applying Z to $|1\rangle$ only adds a global minus sign. Measuring Z gives the classical number −1 for that state.

For a pair, $Z\otimes Z$ multiplies the two readings. Construct the matrix using the tensor product of matrices: multiply each entry of the first matrix by the entire second matrix.
$$Z\otimes Z=\begin{pmatrix}1Z&0Z\\0Z&-1Z\end{pmatrix}=\begin{pmatrix}1&0&0&0\\0&-1&0&0\\0&0&-1&0\\0&0&0&1\end{pmatrix}.$$
| State | First Z reading | Second Z reading | Product |
|---|---:|---:|---:|
| 00 | +1 | +1 | +1 (agree) |
| 01 | +1 | −1 | −1 (disagree) |
| 10 | −1 | +1 | −1 (disagree) |
| 11 | −1 | −1 | +1 (agree) |

For a general two-qubit state $a|00\rangle+b|01\rangle+c|10\rangle+d|11\rangle$, applying ZZ multiplies the amplitudes by these signs; measuring ZZ yields the parity reading. The expectation is
$$\langle ZZ\rangle=|a|^2-|b|^2-|c|^2+|d|^2=P(\text{agree})-P(\text{disagree}).$$
Example: Bell $|\Phi^+\rangle$ has $\langle ZZ\rangle=1/2+1/2=1$ but each spin's individual Z average is zero. Agreement does not necessarily mean a preferred overall direction.

### 3.7.2 X is the sideways field: the rotation $R_X(\theta)$

A full X gate flips 0 and 1. But the field may rotate a spin by only a small amount. We need a parameterised rotation about the x-axis. Let $\theta$ denote a Bloch rotation angle in radians. For clarity, $\pi/2=90°$, $\pi/4=45°$, and $\pi/8=22.5°$.
$$R_X(\theta)=e^{-i\theta X/2}=\cos(\theta/2)I-i\sin(\theta/2)X.$$
Where does this come from? Since $X^2=I$, the power series for the exponential splits into even terms, which multiply I, and odd terms, which multiply X:
$$\begin{aligned}e^{-iuX}&=I-iuX+\tfrac{(-iu)^2X^2}{2!}+\tfrac{(-iu)^3X^3}{3!}+\cdots\\&=\left(1-\tfrac{u^2}{2!}+\tfrac{u^4}{4!}-\cdots\right)I-i\left(u-\tfrac{u^3}{3!}+\cdots\right)X\\&=\cos u\,I-i\sin u\,X,\qquad u=\theta/2.\end{aligned}$$
In matrix form, 
$$R_X(\theta)=\begin{pmatrix}\cos(\theta/2)&-i\sin(\theta/2)\\-i\sin(\theta/2)&\cos(\theta/2)\end{pmatrix}$$
. Multiply by $(1,0)^T$:
$$R_X(\theta)|0\rangle=\begin{pmatrix}\cos(\theta/2)\cdot1-i\sin(\theta/2)\cdot0\\-i\sin(\theta/2)\cdot1+\cos(\theta/2)\cdot0\end{pmatrix}=\cos(\theta/2)|0\rangle-i\sin(\theta/2)|1\rangle.$$
The probability of 0 is $\cos^2(\theta/2)$; the probability of 1 is $\sin^2(\theta/2)$. Their difference is $\cos^2(\theta/2)-\sin^2(\theta/2)=\cos\theta$. Notice that the probability is computed using the **half angle**, whereas magnetisation is the cosine of the **full** angle.

| $\theta$ | P(0) | P(1) | $\langle Z\rangle$ |
|---|---:|---:|---:|
| 0 | 1 | 0 | 1 |
| $\pi/8$ | 0.96194 | 0.03806 | 0.92388 |
| $\pi/4$ | 0.85355 | 0.14645 | 0.70711 |
| $\pi/2$ | 0.5 | 0.5 | 0 |
| $\pi$ | 0 | 1 | −1 |

At $\theta=\pi$, $R_X(\pi)=-iX$, physically the same action as X up to global phase. At $\pi/2$ the vector is sideways and the Z reading averages zero; at $\pi$ it points down. The transcript briefly conflates perpendicular and opposite directions; the table gives the mathematical distinction. For an initial $|0\rangle$ the Bloch vector becomes $(0,-\sin\theta,\cos\theta)$.

[Open sideways field / RX rotation](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/rx-field.html). Change the rotation angle, watch the arrow rotate in the yz plane, and check the half-angle probability calculation.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/rx-field.html"
  title="Rx Field"
  minHeight={560}
/>

### 3.7.3 The Hamiltonian: energy written as an operator

A Hamiltonian is an operator that describes energy and generates time evolution. We use $H$ for it and $H_g$ for the Hadamard gate. The slide's model is the transverse-field Ising Hamiltonian:
$$H=-J\sum_{i=0}^{n-2} Z_i Z_{i+1}-h\sum_{i=0}^{n-1} X_i.$$
Here n is the number of spins, i labels a spin, $Z_i$ means Z acts on spin i and I elsewhere, and $X_i$ similarly. J controls the neighbouring interaction; h controls the sideways field. For $J>0$ an agreeing pair contributes $-J(+1)=-J$, and a disagreeing pair $-J(-1)=+J$. Thus agreement lowers the bond energy. The X term favours alignment along the field for positive h. The two preferences compete because X and Z do not commute.

For a four-spin open chain, expand the sums:
$$H=-J(Z_0Z_1+Z_1Z_2+Z_2Z_3)-h(X_0+X_1+X_2+X_3).$$
If $J=1$ and the field is absent, state 0011 has agreeing bonds 0–1 and 2–3, and a disagreeing bond 1–2. Its energy is $-1+1-1=-1$. All-up 0000 has energy −3. The operator is not generally diagonal when the field is present. For example, $ZX|0\rangle=-|1\rangle$ whereas $XZ|0\rangle=|1\rangle$. This noncommutation is the reason the two rules cannot simply be treated as ordinary independent numeric effects.

**Important:** A Hamiltonian is not itself a quantum gate. It generates the unitary $U(\Delta t)=e^\lbrace -iH\Delta t/\hbar\rbrace $, where $\hbar$ is the reduced Planck constant. This transformation preserves probability. The lecture uses a discrete kicked model (one bond evolution followed by one field kick per tick). As supplementary context, splitting small time steps in the continuous Hamiltonian gives a first-order product formula, also called Trotterisation:
$$e^{-i(H_J+H_h)\Delta t/\hbar}\approx e^{-iH_h\Delta t/\hbar}e^{-iH_J\Delta t/\hbar}.$$
For the Hamiltonian signs above, $\theta_J=-2J\Delta t/\hbar$ and $\theta_h=-2h\Delta t/\hbar$ would reproduce the separate terms. The kicked model simply chooses gate angles as parameters; the lecture code uses $\theta_J=-\pi/2$ and positive $\theta_h$ values, so the kick sign corresponds to the chosen field direction. We do not equate positive angles to positive h without this convention. The kicked circuit is exact for its discrete rules, not necessarily exact evolution under a simultaneous continuous Hamiltonian for large angles.

### 3.7.4 Why both interactions are needed

- ZZ evolution alone on the initial all-up basis state only adds a global phase, so m stays 1.
- X rotations alone rotate each spin independently: the state remains a product, and after t equal kicks $m=\cos(t\theta_h)$ for all-up initial state.
- Together, relative phases created by bonds can turn product superpositions into entangled states and alter future probabilities. A local X rotation by itself cannot entangle independent spins. The interaction is what can entangle them.

For example, start with $|++\rangle=(|00\rangle+|01\rangle+|10\rangle+|11\rangle)/2$. An $R_\lbrace ZZ\rbrace (\pi/2)$ multiplies the agreeing amplitudes by $e^\lbrace -i\pi/4\rbrace $ and disagreeing by $e^\lbrace i\pi/4\rbrace $. Factoring out the global $e^\lbrace -i\pi/4\rbrace $ leaves $(|00\rangle+i|01\rangle+i|10\rangle+|11\rangle)/2$. Product states would obey $ad=bc$ for their four amplitudes, but here $ad=1/4$, $bc=i^2/4=-1/4$. The state is entangled. Direct Z-basis probabilities remain 1/4 each at that point; subsequent rotations may reveal the phase changes. This is related to the hidden Z errors earlier.

**Check Your Understanding:** (1) Is ZZ an ordinary measurement operation when used inside a unitary? (2) What is the bond energy for disagreement if J=2? (3) Can independent RX gates entangle a product state? Answers: no; +2; no.

## 3.8 What exactly are we computing? Simulation versus optimisation

**PDF pp. 4–6 (slides 5–6).** Inputs are n spins, all initially up $|0\rangle^\lbrace \otimes n\rbrace $, the bond angle $\theta_J$, the field angle $\theta_h$, and the number of ticks t. At each tick, perform RZZ on all neighbouring pairs, then RX on each spin. The output is a curve of magnetisation versus t. We do not tune the angles to find an optimum, or explicitly minimise the Hamiltonian. The model may represent an energy landscape, but we are watching its evolution, like watching a movie or predicting a weather system from fixed starting conditions.

| Magnet language | Quantum circuit language |
|---|---|
| up/down | $\vert 0\rangle$ / $\vert 1\rangle$ |
| needle direction | Bloch vector |
| neighbour agreement | $Z_iZ_\lbrace i+1\rbrace $ observable |
| bond evolution | $R_\lbrace ZZ\rbrace (\theta_J)$ |
| sideways kick | $R_X(\theta_h)$ |
| tick | one full repeated block of gates |
| magnetisation | average $\langle Z_i\rangle$ |

![Magnet to circuit to measurement](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/images/simulation-roadmap.svg)

A tick is **simulated time**, not the laptop's wall-clock execution time or the hardware gate duration. The professor uses a digital logic analogy: two AND gates A and B feed an OR gate C. For inputs 0011, A produces 0, B produces 1, then C produces 1. A single-core classical simulator might compute them sequentially; the three evaluations belong to one logical simulation step. Next, the next input (or feedback state) advances the model to the next step. Similarly all the gates in the magnet block implement one tick, even if execution takes many microseconds or milliseconds. In our quantum circuit the same qubits are reused and not reset between ticks. To get a curve, prepare a fresh all-up state for each circuit length 0,1,2,...,t; run that many layers and measure at its end. Measuring between ticks would generally disturb the quantum evolution.

## 3.9 Spins, bonds and circuit scheduling

**PDF pp. 6–8 (slides 7–8).** A spin is a site/qubit. A bond is a pair of neighbours; it has no direction of its own. For n spins in an open chain there are n−1 bonds. For a ring with n≥3, connect the last spin to the first, so there are n bonds. For four spins the open bonds are (0,1), (1,2), (2,3).

Two gates acting on separate qubits can execute in parallel in an ideal gate scheduler. Gates sharing a qubit must be in separate rounds. Thus for four spins:

- Round 1: RZZ on (0,1) and (2,3) in parallel.
- Round 2: RZZ on (1,2).
- Kick: RX on all four in parallel.

The middle bond cannot run in round 1 because q1 and q2 are both occupied. All the ZZ bond operators commute, even when they share a qubit, because they are diagonal in the same basis. This makes reordering them safe mathematically, but it does not make simultaneous hardware use of a shared qubit safe. For an open chain with n≥3, alternating even and odd bonds gives two bond rounds. An even ring can also be two-coloured; an odd ring needs three rounds. The PDF's simple bond ordering does not explicitly enforce parallel scheduling for odd rings; that is an extra scheduling consideration.

[Open spin-chain layer scheduling](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/spin-bond-layers.html). Change chain size and topology. Step through the matching of disjoint bonds, then the field kick, and see the logical gate count.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/spin-bond-layers.html"
  title="Spin Bond Layers"
  minHeight={560}
/>

**Hardware connection:** Each bond requires a two-qubit operation. Physical chips have a limited coupling graph, not arbitrary all-to-all gates. A compiler maps logical wires to physical qubits; if the required pair is not adjacent, it may use SWAP routing, then translate gates into the native basis. SABRE is a routing/layout heuristic discussed previously. Extra routing costs gates, depth and noise. The PDF announces compilation onto an IBM chip, but the supplied material does not provide a hardware topology, transpiler output or real-device results for a specific run. The simulator in this package uses ideal logical gates only. No hardware advantage is claimed.

**Check Your Understanding:** (1) How many open bonds for 8 spins? (2) Why can the even bonds be parallel? (3) Does commuting imply sharing a physical qubit is allowed simultaneously? Answers: 7; disjoint pairs; no.

## 3.10 RZZ is not a new primitive: build it from CNOT–RZ–CNOT

**PDF pp. 8–9 (slide 9).** We already know Z, CNOT and rotations. The two-qubit gate RZZ is
$$R_{ZZ}(\theta)=e^{-i\theta(Z\otimes Z)/2}.$$
Because ZZ is diagonal with entries $+1,-1,-1,+1$, exponentiating each eigenvalue gives the diagonal gate
$$R_{ZZ}(\theta)=\operatorname{diag}(e^{-i\theta/2},e^{+i\theta/2},e^{+i\theta/2},e^{-i\theta/2}).$$
Recall $R_Z(\theta)=\operatorname\lbrace diag\rbrace (e^\lbrace -i\theta/2\rbrace ,e^\lbrace +i\theta/2\rbrace )$. The first CNOT computes the parity on the target: $|a,b\rangle\mapsto|a,a\oplus b\rangle$. RZ on target adds phase $e^\lbrace -i\theta/2\rbrace $ if parity is 0, else $e^\lbrace +i\theta/2\rbrace $. The second CNOT uncomputes the parity, restoring b. The phase survives.

| Input | After first CNOT | Phase applied by RZ | Final state |
|---|---|---|---|
| $\vert 00\rangle$ | $\vert 00\rangle$ | $e^\lbrace -i\theta/2\rbrace $ | $e^\lbrace -i\theta/2\rbrace \vert 00\rangle$ |
| $\vert 01\rangle$ | $\vert 01\rangle$ | $e^\lbrace +i\theta/2\rbrace $ | $e^\lbrace +i\theta/2\rbrace \vert 01\rangle$ |
| $\vert 10\rangle$ | $\vert 11\rangle$ | $e^\lbrace +i\theta/2\rbrace $ | $e^\lbrace +i\theta/2\rbrace \vert 10\rangle$ |
| $\vert 11\rangle$ | $\vert 10\rangle$ | $e^\lbrace -i\theta/2\rbrace $ | $e^\lbrace -i\theta/2\rbrace \vert 11\rangle$ |

So $R_\lbrace ZZ\rbrace (\theta)=C(I\otimes R_Z(\theta))C$. Check on input $|10\rangle$: CNOT maps 10→11; target is 1, so RZ multiplies by $e^\lbrace +i\theta/2\rbrace $; CNOT restores 10. For $\theta=-\pi/2$, agreeing phase is $e^\lbrace i\pi/4\rbrace =(1+i)/\sqrt2$ and disagreeing is $e^\lbrace -i\pi/4\rbrace =(1-i)/\sqrt2$. The bit strings are restored; RZZ does **not** directly count agreements or measure them. Its effect is coherent conditional phase evolution. Later RX gates mix amplitudes and can change measured probabilities.

The identity can also be obtained from CNOT conjugation: $C(I\otimes Z)C=Z\otimes Z$ as in the propagation table. Then applying the exponential series on both sides proves the decomposition. A logical implementation costs 2 CNOTs and 1 RZ per bond. Hardware may compile this differently.

[Open RZZ decomposition](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/rzz-decomposition.html). Select any computational basis state or $|++\rangle$, vary theta, and observe parity computation, phase application and uncomputation. The four-component amplitude vector is updated at each gate.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/rzz-decomposition.html"
  title="Rzz Decomposition"
  minHeight={560}
/>

**Check Your Understanding:** (1) Which states get $e^\lbrace +i\theta/2\rbrace $? (2) What is restored by the second CNOT? (3) Does RZZ change Z probabilities immediately? Answers: 01/10; target's original bit value; no, it only changes phases in this basis.

## 3.11 The whole magnet in a few lines of Qiskit

**PDF p. 9 (slide 10).** Here is the lecture code with imports added and comments to clarify what each line does. This is provided as a learning example; Qiskit must be installed to execute it. The offline HTML simulation does not depend on Qiskit.

```python
from math import pi
from qiskit import QuantumCircuit

def bonds(n, ring=False):
    e = [(i, i+1) for i in range(n-1)]
    if ring and n >= 3:  # avoid duplicate/self-bonds for tiny systems
        e.append((n-1, 0))
    return e[0::2] + e[1::2]  # even-indexed, then odd-indexed

def kicked(n, layers, th_h, th_j=-pi/2, ring=False):
    qc = QuantumCircuit(n)
    for _ in range(layers):
        for a, b in bonds(n, ring):
            qc.rzz(th_j, a, b)
        qc.rx(th_h, range(n))
    return qc
```

`range(n-1)` produces 0 through n−2; each i is connected to i+1. The slices with step 2 order the bonds so nonoverlapping pairs of an open chain are adjacent in the instruction sequence. A compiler decides the actual physical schedule. The original code appends the ring bond unconditionally if ring is True; the guard above clarifies the intended n≥3 ring case. `QuantumCircuit(n)` starts in the all-zero state by default. `layers` controls how many blocks to append to the same circuit. `rzz` adds a two-qubit interaction. `rx` broadcasts a rotation to each wire. Nothing is measured yet. The signed coupling angle is −π/2 in the example and in slide 12's poll; slide 10 describes its magnitude π/2. The three parameters are bond angle, kick angle and duration in layers.

For n=4 and t=2 (open), there are 6 RZZ and 8 RX operations. Decomposing RZZ gives 12 CNOT and 6 RZ in addition to 8 RX. In general, for t layers of an open chain, RZZ count is $t(n-1)$ and RX count is $tn$. If using the simple decomposition, CNOT count is $2t(n-1)$, RZ count $t(n-1)$. These counts do not include routing, measurements or hardware-native translations.

### 3.11.1 Supplementary: small exact simulation and counts in Python

Here is how to calculate the quantity without measuring all amplitudes on a quantum chip. A classical state-vector simulator does store them; it computes probabilities and sums the magnetisation of each configuration.

```python
from qiskit.quantum_info import Statevector

def magnetisation(counts, n):
    total = sum(counts.values())
    if total == 0:
        raise ValueError('No shots')
    weighted = sum(c * (n - 2 * b.count('1'))
                   for b, c in counts.items())
    return weighted / (n * total)

n = 8
qc = kicked(n, layers=3, th_h=pi/4)
sv = Statevector.from_instruction(qc)
probabilities = sv.probabilities_dict()
exact = sum(p * (n - 2 * b.count('1')) / n
            for b, p in probabilities.items())
sv.seed(42)
counts = sv.sample_counts(4000)
print(exact, magnetisation(counts, n))
```

`b.count('1')` counts down spins; n minus that is the count of up spins. In Qiskit, displayed bitstrings generally place q0 on the right. Total magnetisation is unchanged by reversing the string, but site-specific readings and circuit interpretation must respect that convention. This example samples from an ideal simulator; actual hardware adds noise and needs a measured/transpiled circuit. The supplied slides do not include a complete hardware run. The code was not executed with Qiskit here; the independent NumPy/HTML state-vector implementation verifies the same mathematical model.

## 3.12 What we measure: magnetisation and shots

**PDF p. 10 (slide 11).** The measurement yields bit strings, not the full wavefunction. Each string represents a possible spin configuration. We can calculate the observable using the bit counts.

For spin i, $\langle Z_i\rangle=P(q_i=0)-P(q_i=1)$. Average across n spins:
$$m=\frac1n\sum_{i=0}^{n-1}\langle Z_i\rangle.$$
In one shot with bit string b, let $w(b)$ be its Hamming weight (number of 1s). The number of zeros is $n-w(b)$. Hence the per-shot magnetisation is
$$m(b)=\frac{(n-w(b))-w(b)}n=1-\frac{2w(b)}n.$$
For S shots, if $C_b$ is the count of bitstring b,
$$\widehat m=\frac{\sum_b C_b m(b)}S,\qquad S=\sum_b C_b.$$
For a two-spin example with 1000 shots: 00 occurs 500 times, 01 100, 10 200, 11 200. Per-shot m values are respectively 1,0,0,−1. Weighted average = $(500-200)/1000=0.3$. Alternatively q0 (first written bit) has 600 zeros, 400 ones → 0.2; q1 has 700 zeros, 300 ones → 0.4; mean = (0.2+0.4)/2 = 0.3. This makes clear that correlations are not discarded when measuring a whole shot; either averaging method gives the same linear observable.

For a state vector $|\psi\rangle=\sum_b a_b|b\rangle$, the exact value is $m=\sum_b|a_b|^2m(b)$. Every outcome probability contributes; the standard dense computation stores $2^n$ amplitudes. On a chip the estimator needs only repeated outcomes. For independent shots, standard error is $\sigma_\lbrace m(b)\rbrace /\sqrt S$; since $m(b)\in[-1,1]$, $\sigma_\lbrace m(b)\rbrace \le1$. The standard-error bound is $1/\sqrt S$, independent of n. At 4000 shots it is about 0.0158; quadrupling shots halves this bound. Correlated hardware runs or systematic gate/readout errors are not removed simply by more shots. The slide's 8-spin, 3-layer, $\theta_h=\pi/4$ example gives exact m≈0.641 and 4000-shot estimate≈0.647. The exact value from our independent simulation is 0.64082. A fresh 4000-shot sample may differ from the slide's 0.647.

[Open magnetisation from counts](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/magnetisation-counts.html). Sample the exact eight-spin circuit, compare estimates with exact m, and examine how one bit string contributes.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/magnetisation-counts.html"
  title="Magnetisation Counts"
  minHeight={560}
/>

**Check Your Understanding:** (1) What is the per-shot m for `001011`? (2) How many dense amplitudes for 8 spins? (3) If shots increase from 1000 to 4000, what happens to standard error under independence? Answers: 0 (three zeros, three ones); 256; halves.

## 3.13 Three kicks, eight layers: interpreting the result

**PDF pp. 10–12 (slides 12–13).** First predict the curves before looking at them. All eight spins start up, so every curve begins at 1. We set $\theta_J=-\pi/2$, use eight layers, and compare $\theta_h=\pi/8$ (gentle), $\pi/4$ (medium) and $\pi/2$ (hard). An angle of π/2 is a 90° Bloch rotation; it is not a full X bit flip.

The following values are independently computed using the same ideal open-chain gate sequence (rounded). They reproduce the graph on PDF p. 11, including its final values.

| Layer | Gentle $\pi/8$ | Medium $\pi/4$ | Hard $\pi/2$ |
|---:|---:|---:|---:|
| 0 | 1.00000 | 1.00000 | 1.00000 |
| 1 | 0.92388 | 0.70711 | 0.00000 |
| 2 | 0.94730 | 0.68750 | 0.00000 |
| 3 | 0.91871 | 0.64082 | 0.00000 |
| 4 | 0.94784 | 0.60449 | 0.00000 |
| 5 | 0.91784 | 0.58419 | 0.00000 |
| 6 | 0.89866 | 0.57864 | 0.00000 |
| 7 | 0.90152 | 0.55377 | 0.00000 |
| 8 | 0.89417 | 0.54341 | 0.00000 |

Why does the gentle curve sometimes rise? Quantum evolution is coherent and phases can interfere constructively and destructively. The curve is not guaranteed to decrease monotonically. The first bond block on all-up only adds a global phase. Thus layer 1 m is exactly $\cos\theta_h$, as expected from the single-spin derivation. From the second tick onward, the state generally contains superpositions and ZZ creates relative phases. Further RX gates mix those amplitudes, so $m\ne\cos(t\theta_h)$ in general.

### 3.13.1 Why individual needle lengths shrink

The lecture graph also reports the middle spin's Bloch length for the medium kick: at layer 0: 1.00; layer 2: 0.79; layer 4: 0.68; layer 8: 0.45. The spin is not physically getting smaller. It is becoming less like an independent pure qubit. Its reduced state can be mixed because it is entangled with other spins, even while the full ideal state remains pure. For a pure overall state, the reduced one-qubit Bloch length r satisfies $r=1$ if that qubit is unentangled from the rest, and $r<1$ if it is entangled with the rest. For noisy mixed global states, r can shrink for other reasons too. Even an entangled qubit can still have a nonzero local direction; zero length means no preferred direction at all.

To calculate the length, use $r_i=\sqrt\lbrace \langle X_i\rangle^2+\langle Y_i\rangle^2+\langle Z_i\rangle^2\rbrace $. Write the full state in pairs of amplitudes $a_\lbrace 0r\rbrace ,a_\lbrace 1r\rbrace $, where r indexes all the other spins. Then
$$\begin{aligned}c_i&=\sum_r a_{0r}^* a_{1r},\\\langle X_i\rangle&=2\operatorname{Re}(c_i),\qquad\langle Y_i\rangle=2\operatorname{Im}(c_i),\\\langle Z_i\rangle&=\sum_r (|a_{0r}|^2-|a_{1r}|^2).\end{aligned}$$
For a Bell state, the only nonzero amplitudes are 00 and 11. Neither pair sharing the other qubit has both components nonzero, so c=0. The Z sum is $1/2-1/2=0$. The length is zero although the whole state has norm 1 and perfect ZZ correlation. In the spin chain, local interactions can spread correlations and entanglement through successive layers like a domino effect; this is a qualitative analogy, not a literal collapse wave or a guarantee of equilibration. A closed finite ideal circuit may oscillate or revive rather than settle to a ground state. It does not dissipate energy like a real damped system.

[Open full kicked Ising simulator](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/kicked-ising.html). The simulator evolves a complex state vector with actual RZZ and RX operations. Try the three lecture angles, inspect all local Bloch components and lengths, compare the full curves, set the bond angle to zero, and test a ring. The interface limits the system to small n for browser performance. This is a classical simulation of an ideal quantum circuit.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/kicked-ising.html"
  title="Kicked Ising"
  minHeight={560}
/>

**Experiment ideas:** (1) Set $\theta_h=0$; verify m remains 1. (2) Set $\theta_J=0$; observe oscillation $\cos(t\theta_h)$ and local lengths 1. (3) Restore the bond coupling; compare lengths and m. (4) Try 4 versus 8 spins or change to a ring. (5) Add Pauli errors as in the mini-capstone (the optional noisy trajectory control models independent faults after each logical RZZ output and RX, not after native decomposed gates). Observe that one random trajectory is not a noise-averaged experiment; repeat many times to estimate an ensemble.

**Check Your Understanding:** (1) What are the expected final m values for the three lecture kicks? (2) Can m=0 coexist with entanglement? (3) Why might m rise in the middle of the curve? Answers: approximately 0.89, 0.54, 0; yes; coherent interference.

## 3.14 Why this application matters, and what is not yet proved

The professor concludes that this is an example of quantum many-body dynamics: many sites, each with a few local states, with local interactions and time evolution. For n sites each having d internal states, a dense pure-state vector needs $d^n$ complex amplitudes; a register encoding each site needs roughly $n\lceil\log_2 d\rceil$ qubits. Our example d=2 is a particularly simple transverse-field Ising chain. A 2D grid or a more complex interaction graph introduces more bonds, scheduling and routing challenges; the same basic idea remains. Related areas include materials, superconductors, chemistry, cold atoms and particle physics. The professor distinguishes this simulation from future optimisation problems such as Max-Cut, where one actually seeks a good partition or low-energy solution.

The lecture is optimistic but cautious about quantum utility. Experiments can demonstrate useful simulation beyond a particular straightforward classical method, without proving that no better classical method exists. Classical tensor networks and other approximations may exploit structure, low entanglement, locality or short evolution times. Quantum hardware suffers from finite fidelity, measurement noise and routing overhead; estimating one local observable is not the same as accessing all amplitudes. The supplied slide reading list explicitly includes both a quantum experiment and later classical simulations of it. We keep that distinction: the lecture motivates a possible advantage, not an independently verified current claim of universal speedup.

### Reading recommended in the supplied PDF (p. 12, slide 14)

- Y. Kim et al., *Evidence for the utility of quantum computing before fault tolerance*, Nature 618, 500–505 (2023).
- J. Tindall et al., *Efficient tensor network simulation of IBM’s Eagle kicked Ising experiment*, PRX Quantum 5, 010308 (2024).
- T. Begušić, J. Gray and G. K.-L. Chan, *Fast and converged classical simulations of evidence for the utility of quantum computing before fault tolerance*, Science Advances 10, eadk4321 (2024).
- Nielsen & Chuang, §4.7, simulation of quantum systems and Trotter methods.
- R. P. Feynman, *Simulating physics with computers*, International Journal of Theoretical Physics 21 (1982).

These references are transcribed from the slides, not independently reviewed in this package. The lecture closes with student questions about topology, simulation, hardware later in the course, and support via the LMS. The essential takeaway is the same: turn a physical model into local quantum operations, compile if needed, measure observables, and compare the result with an appropriate classical baseline.

## 4. Important formulas

| Formula | Meaning / use |
|---|---|
| $P(b)=\vert a_b\vert ^2$ | Convert amplitudes to computational-basis probabilities |
| $P(I)=1-p$, $P(X)=P(Y)=P(Z)=p/3$ | Capstone fault model at each eligible location |
| $(1-p)^L$ | Probability no injected faults in L independent locations |
| $H_gZH_g=X$ | A hidden phase fault can become a visible bit flip |
| $F_H=(\sum_b\sqrt\lbrace p_bq_b\rbrace )^2$ | Compare ideal and observed distributions |
| $D_H^2=1-\sqrt\lbrace F_H\rbrace $ | Normalised Hellinger distance |
| $CX_cC=X_cX_t$, $CZ_tC=Z_cZ_t$ | CNOT propagation identities |
| $a\oplus b=xy$ | CHSH winning condition |
| $R_Y(-2\phi)$ | Rotate real basis at state-vector angle $\phi$ onto Z basis |
| $P(\mathrm\lbrace same\rbrace )=\cos^2(\alpha-\beta)$ | CHSH same-outcome probability on Bell pair |
| $W=(3\cos^2\theta+\sin^2 3\theta)/4$ | Win rate in the angle family |
| $(2+\sqrt2)/4$ | Optimal quantum CHSH winning probability |
| $Z\otimes Z=\operatorname\lbrace diag\rbrace (1,-1,-1,1)$ | Two-spin agreement observable |
| $R_X(\theta)=\cos(\theta/2)I-i\sin(\theta/2)X$ | Field kick about the x axis |
| $\langle Z\rangle=\cos\theta$ | For a single initially up spin after one RX |
| $H=-J\sum_i Z_iZ_\lbrace i+1\rbrace -h\sum_iX_i$ | Transverse-field Ising Hamiltonian |
| $R_\lbrace ZZ\rbrace (\theta)=e^\lbrace -i\theta ZZ/2\rbrace $ | Coherent bond evolution |
| $R_\lbrace ZZ\rbrace =C(I\otimes R_Z)C$ | Decompose using parity, phase, uncomputation |
| $m=\frac1n\sum_i\langle Z_i\rangle$ | Average vertical magnetisation |
| $m(b)=1-2w(b)/n$ | Magnetisation contribution of one bit string |
| $\widehat m=\sum_b C_bm(b)/S$ | Estimate from S shots |
| $r_i=\sqrt\lbrace \langle X_i\rangle^2+\langle Y_i\rangle^2+\langle Z_i\rangle^2\rbrace $ | Local Bloch length |
| $\mathrm\lbrace SE\rbrace =\sigma/\sqrt S\le1/\sqrt S$ | Sampling uncertainty bound for independent magnetisation shots |

## 5. Key concepts summary

This lecture is about using the same mathematics in different settings. Pauli gates describe simple errors, but they also describe desired physical interactions. Hadamard reveals phases; CNOT moves and spreads certain errors, prepares entanglement, and can compute parity. Bell states are useful for communication and for demonstrating nonclassical correlations. A real basis can be measured by rotating it into the computational basis. A magnet is modelled with local Z agreements and sideways X rotations; RZZ applies agreement-dependent phases without measuring. Repeat bond and field gates and estimate the final Z observable using shot counts. Entanglement spreads through interactions and makes an independent-spin description insufficient, but quantum advantage must be evaluated against the best relevant classical method.

## 6. Glossary

| Term | Simple meaning | Why it matters |
|---|---|---|
| Amplitude | Complex coefficient of a basis state | Its squared magnitude gives probability |
| Global phase | Same complex multiplier of magnitude 1 on all amplitudes | No measurement can detect it |
| Relative phase | Phase difference between amplitudes | Changes interference |
| Pauli error | X, Y or Z inserted to model noise | Simple testable model |
| Fault location | Eligible gate output on one acted-on qubit | Determines number of independent chances |
| Shot | One run and measurement | Provides one sample |
| Distribution | Probabilities for possible outcomes | Object compared by fidelity |
| Hellinger fidelity | Squared overlap of square-root probabilities | Quantifies output similarity |
| CNOT | Controlled bit flip | Entanglement, parity, error propagation |
| Bell state | One of four orthogonal maximally entangled two-qubit states | Dense coding and CHSH |
| Superdense coding | Two classical bits per transmitted qubit with shared entanglement | Communication protocol |
| CHSH | Nonlocal correlation game | Classical and quantum predictions differ |
| Eigenvalue | Scaling factor on an eigenvector | ±1 gives the spin readings |
| Spin | Quantum two-level site in this model | Maps to one qubit |
| Bond | Pair of neighbouring spins | Specifies where RZZ acts |
| Transverse field | Field perpendicular to the Z direction | Introduces X rotations |
| Hamiltonian | Energy and time-evolution generator | Specifies physical interactions |
| Kicked model | Alternates interaction and field evolution | Discrete circuit representation |
| Trotterisation | Approximate simultaneous evolution by separate short steps | Connects continuous model to gates |
| Magnetisation | Mean Z component over all spins | Main measured observable |
| Bloch vector | Three local Pauli expectation values | Represents a single-qubit state |
| Reduced state | Local description ignoring other qubits | Can be mixed due to entanglement |
| Routing | Move logical qubits to allowed connected sites | Affects physical circuit costs |
| Tensor network | Structured classical representation of quantum states | Can beat naive dense simulation |

## 7. Practice questions

Try these without looking at the answers. The HTML tools are available for checking your work.

### Questions

1. What is the difference between a Pauli error and a deliberately applied Pauli gate?
2. With error rate 3%, calculate I, X, Y and Z probabilities.
3. What is the probability of no injected fault for 10 independent locations at 2%? Does this equal measured fidelity?
4. Work through H–Z–H on $|0\rangle$ and explain why final Z alone is different.
5. Calculate the Hellinger fidelity between $(0.6,0.4)$ and $(0.6,0.4)$.
6. For ideal Bell counts `(512,0,0,512)` and noisy `(400,100,100,400)`, compute the fidelity.
7. Multiple choice: which error spreads from one qubit to two when pushed through CNOT? (a) X target (b) Z control (c) X control (d) I.
8. Start in 00, apply CNOT, X control, CNOT. What is the result?
9. Encode message 11 with superdense coding. Calculate the state after each decoding gate.
10. For 20 classical bits, how many Bell pairs and message qubits are required? Can Bob read the message before the qubit arrives?
11. Write the four CHSH equations and prove that all cannot hold classically.
12. Compute quantum CHSH probabilities for inputs x=y=1 using the lecture's angles.
13. Show that $W'(\pi/8)=0$ and $W''(\pi/8)<0$ for the displayed angle family.
14. Calculate m for the spin configuration `000101`.
15. How many amplitudes and how much dense complex-double storage for 24 spins?
16. Write the ZZ operator as a 4×4 matrix and calculate its action on $|01\rangle$.
17. Calculate $R_X(\pi/3)|0\rangle$, both probabilities and the expectation of Z.
18. Expand the Hamiltonian of an open three-spin chain. For J=2 and h=0 calculate the energy of 010.
19. Why does the first ZZ block not change magnetisation for the all-up state?
20. Schedule all bonds of an open five-spin chain, then an odd five-spin ring.
21. Decompose $R_\lbrace ZZ\rbrace (\pi/2)$ on $|11\rangle$ step by step.
22. For 8 open spins and 3 ticks, how many logical RZZ, RX and decomposed CNOT gates are needed?
23. Counts from a two-spin experiment are 00: 60, 01: 10, 10: 20, 11: 10. Find the magnetisation by two different methods.
24. If an estimate has standard error at most 0.02 at 2500 shots, what is the same bound at 10000 shots?
25. What is the Bloch length of either spin of $|\Phi^+\rangle$? What does it mean?
26. Set the interaction angle to zero and kick to π/4. Predict m at ticks 0, 1, 2, 3, 4.
27. Multiple choice: when measuring m at each tick, which is best? (a) continuously measure a single circuit after every tick (b) independently prepare a circuit of each length and measure at the end (c) reset every qubit between gates.
28. Explain why the lecture's ideal hard-kick result m=0 does not demonstrate hardware noise or universal quantum advantage.

### Answer key with explanations

1. They are the same mathematical operations, but their role is different. A desired gate belongs to the target model, while an injected fault represents unwanted deviation from it.
2. $P(I)=0.97$, and $0.03/3=0.01$ each for X,Y,Z. Total 1.
3. $0.98^\lbrace 10\rbrace \approx0.817073$. No: some faults do not affect measurement probabilities, and some cancel. Finite shots also affect empirical fidelity.
4. H makes $|+\rangle$, Z makes $|-\rangle$, and H maps that to $|1\rangle$. With Z only after both H gates, the intermediate circuit has already returned to $|0\rangle$ and Z leaves it unchanged.
5. $B=\sqrt\lbrace 0.36\rbrace +\sqrt\lbrace 0.16\rbrace =0.6+0.4=1$, hence $F_H=1$.
6. Normalise: ideal $(0.5,0,0,0.5)$, noisy $(0.4,0.1,0.1,0.4)$. $B=2\sqrt\lbrace 0.2\rbrace $, so $F_H=4(0.2)=0.8$.
7. (c). X on control changes the control condition, causing the target to flip too.
8. $00\to00\to10\to11$.
9. Alice applies X then Z, yielding $(|01\rangle-|10\rangle)/\sqrt2$. Bob applies CNOT, yielding $(|01\rangle-|11\rangle)/\sqrt2=|-\rangle|1\rangle$. H gives $|11\rangle$.
10. Ten Bell pairs and ten newly transmitted qubits. Bob cannot read the bits early; his reduced state is identical for each message.
11. $a_0\oplus b_0=0$, $a_0\oplus b_1=0$, $a_1\oplus b_0=0$, $a_1\oplus b_1=1$. XOR all equations: each variable cancels on the left, leaving 0=1. At most 75% with uniform questions.
12. $\delta=\pi/4-(-\pi/8)=3\pi/8$. Same outcomes each have probability $\cos^2(3\pi/8)/2\approx0.073223$. Different outcomes each have probability $\sin^2(3\pi/8)/2\approx0.426777$. Winning probability is their sum, 0.853553.
13. $W'=3(\sin6\theta-\sin2\theta)/4$; at π/8 both sines are $\sqrt2/2$. $W''=3(6\cos6\theta-2\cos2\theta)/4=-3\sqrt2<0$.
14. Two ones and four zeros: $(4-2)/6=1/3$.
15. $2^\lbrace 24\rbrace =16,777,216$ amplitudes, each 16 bytes: $2^\lbrace 28\rbrace $ bytes = 256 MiB.
16. $Z\otimes Z=\mathrm\lbrace diag\rbrace (1,-1,-1,1)$; the second basis column maps $|01\rangle$ to $-|01\rangle$. The parity eigenvalue is −1.
17. Half angle π/6: 
$$\frac{\sqrt3}{2}|0\rangle-\frac i2|1\rangle$$
. Probabilities 3/4 and 1/4; Z expectation 1/2.
18. $H=-J(Z_0Z_1+Z_1Z_2)-h(X_0+X_1+X_2)$. Both bonds disagree for 010, so energy $+2+2=4$.
19. Every bond is in its +1 eigenstate, so RZZ only gives a common phase to the all-up basis vector. No probabilities change.
20. Open: round 1 (0,1),(2,3); round 2 (1,2),(3,4). Ring: add (4,0) in a third round. Then apply RX to all five sites.
21. $|11\rangle\to|10\rangle\to e^\lbrace -i\pi/4\rbrace |10\rangle\to e^\lbrace -i\pi/4\rbrace |11\rangle$. The first CNOT made parity 0, RZ acted on target 0, the second restored 11.
22. $3(8-1)=21$ RZZ, $3\cdot8=24$ RX, and $2\cdot21=42$ CNOT, plus 21 RZ if decomposed.
23. Per-shot m is +1,0,0,−1 for 00,01,10,11. So $(60-10)/100=0.5$. First written bit: P0=0.7, P1=0.3 → 0.4. Second: P0=0.8, P1=0.2 → 0.6. Average 0.5.
24. $1/\sqrt\lbrace 10000\rbrace =0.01$, half the original bound. This is a sampling bound, not a bound on systematic hardware errors.
25. Zero. The reduced state of either spin is $I/2$ even though their joint state is pure and perfectly correlated in Z.
26. With no coupling, m=cos(tπ/4): 1, $\sqrt2/2$, 0, $-\sqrt2/2$, −1. It oscillates without damping.
27. (b). Intermediate measurements in (a) generally alter the state. Resetting between gates in (c) loses the intended evolution.
28. The hard-kick result comes from coherent ideal dynamics. m=0 does not mean the whole state is random. Demonstrating practical advantage requires a comparison including classical alternatives, cost, accuracy and hardware limitations.

## 8. Final revision notes

- Pauli faults: I with 1−p and X/Y/Z each p/3. Fault count is the sum of gate arities.
- HZH=X: error placement matters. Hellinger compares measured distributions, not full quantum states.
- Dense coding: one transmitted qubit plus one pre-shared Bell pair per two bits.
- CHSH: classical ≤75%; quantum ≈85.36%; angles 0, π/4 and ±π/8 in the real state-vector convention.
- Magnet model: Z gives ±1; ZZ gives agreement; RX rotates spins; RZZ gives parity-dependent phase.
- A tick is RZZ on every bond, followed by RX on every site. The next tick continues from the same state.
- RZZ = CNOT–RZ–CNOT; no direct measurement inside the bond.
- m = mean Z, or weighted average of per-shot (zeros−ones)/n.
- For eight spins and eight layers, the three lecture kick angles give final m≈0.894, 0.543, 0. The medium-kick middle-site Bloch length drops to ≈0.451.
- A general dense state needs exponentially many amplitudes; quantum hardware still has errors, and better classical methods may exploit structure.

## 9. Interactive learning index

All tools work offline. In each, use Previous/Next to inspect intermediate stages; Play advances automatically where relevant, and Reset restarts the current experiment. Inputs are limited to educational sizes.

| Tool | What to explore |
|---|---|
| [Pauli errors](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/pauli-errors.html) | Bloch rotations, error probabilities, bit/phase effects |
| [Hidden phase error](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/hidden-phase-error.html) | Move Z between or after H gates |
| [Noisy Bell](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/noisy-bell.html) | Independent fault locations, sampled counts, fidelity |
| [Hellinger fidelity](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/hellinger-fidelity.html) | Geometry and numerical overlap |
| [CNOT propagation](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/cnot-propagation.html) | Compare equivalent circuits |
| [Superdense coding](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/superdense-coding.html) | Four messages and inverse Bell preparation |
| [CHSH game](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/chsh-game.html) | Classical strategies and quantum angle optimisation |
| [Compass chain](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/compass-chain.html) | Classical intuition for net magnetisation |
| [RX field](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/rx-field.html) | Half-angle amplitudes and full-angle Z expectation |
| [Spin bond layers](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/spin-bond-layers.html) | Parallel scheduling for chains/rings |
| [RZZ decomposition](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/rzz-decomposition.html) | Complex amplitudes through three gates |
| [Magnetisation counts](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/magnetisation-counts.html) | Shot estimates and exact state-vector comparison |
| [Kicked Ising](/quantum-mechanics/module-08-gates-circuits-algorithms/gates-circuit-design-part-e/animations/kicked-ising.html) | Full circuit dynamics, local Bloch vectors, optional fault trajectory |

**Scope:** No external current claims or real-device experiments have been independently verified. The exact numeric examples and curves are independently calculated from the lecture's ideal circuit.
