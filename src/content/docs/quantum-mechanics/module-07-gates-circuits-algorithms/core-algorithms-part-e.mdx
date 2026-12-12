---
title: "Core Algorithms (Part E)"
description: "Roots of unity, QFT, controlled phases, and phase estimation preview."
sidebar:
  order: 4
---

import LessonEmbed from '../../../../components/LessonEmbed.astro';

# Core Algorithms — Part E: Quantum Fourier Transform and Phase Estimation

**Course:** Quantum Computing — IIT Delhi CEP | **Professor:** Amit Kumar

**Source guide:** The spoken lecture is the teaching sequence; the slide deck contains progressive builds of slides 13–33 of *Quantum Algorithms 3* and handwritten working. Page references below are slide-deck page numbers, not the printed slide numbers. The lecture introduces phase estimation but stops before the full multi-qubit algorithm; a clearly marked preview connects it to the inverse QFT. The companion examples and exercises are teaching additions.

## 1. Introduction — What problem are we trying to solve?

Imagine a very long row of colored tiles. The first four are red, blue, green, yellow; the next four repeat the same colors, and so on. If someone hides the rule, you want to discover the length of the repeating block, not every tile's color. This length is the **period**. The professor's central question is how to find such structure in an exponentially large set of inputs without scanning everything.

In earlier lectures you learned that a Hadamard gate can make a hidden sign observable. Here we generalize from signs $+1,-1$ to complex phases at many different angles. The QFT is the mathematical tool for organizing those phases so interference reveals patterns. Later, phase estimation uses it to reveal an unknown eigenvalue phase; order finding, which is central to Shor's factoring algorithm, uses phase estimation.

![Learning roadmap](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/images/roadmap.svg)

Do not try to memorize the circuit first. Follow the chain: hidden periodicity → roots of unity → Fourier basis → interference → circuit construction → inverse QFT → phase kickback → phase estimation. Each step answers a specific question.

## 2. Prerequisite concepts

### 2.1 Bits, qubits, basis labels, and amplitudes

Lowercase $n$ is the number of qubits; uppercase $N=2^n$ is the number of computational basis states. For $n=3$, $N=8$. A label such as $|5\rangle$ means $|101\rangle$, not five qubits. In the input notation $x=x_0+2x_1+4x_2$; for 5, $x_0=1,x_1=0,x_2=1$. Qubit 0 is the least significant bit.

| $n$ | $N$ | Labels |
|---:|---:|---|
| 1 | 2 | 0, 1 |
| 2 | 4 | 0–3 |
| 3 | 8 | 0–7 |
| 4 | 16 | 0–15 |

A three-qubit state has the form $|\psi\rangle=\sum_\lbrace x=0\rbrace ^\lbrace 7\rbrace \alpha_x|x\rangle$. Each $\alpha_x$ is a complex amplitude. The sum means eight terms, one for each label, and not eight physical qubits. Measurement returns a single label $x$ with probability $|\alpha_x|^2$. For a normalized state $\sum_x|\alpha_x|^2=1$.

Example: 
$$\frac{1}{\sqrt2}(|0\rangle+|4\rangle)$$
 on three qubits has nonzero entries at binary 000 and 100, each amplitude $1/\sqrt2$. Squaring gives $1/2$ each and $1/2+1/2=1$. The minus-sign version has identical computational-basis measurement probabilities, but it is a different state.

### 2.2 Complex numbers, rotation, and roots of unity

A complex number $z=a+ib$ has real part $a$ and imaginary part $b$, with $i^2=-1$. Its conjugate $z^*=a-ib$ reverses the imaginary part. Thus
$$|z|^2=z^*z=(a-ib)(a+ib)=a^2+iab-iab-i^2b^2=a^2+b^2.$$
Euler's formula $e^\lbrace i\theta\rbrace =\cos\theta+i\sin\theta$ means a unit-length arrow at angle $\theta$ radians. Multiplication by $e^\lbrace i\theta\rbrace $ rotates a complex number by $\theta$. For example $i=e^\lbrace i\pi/2\rbrace $ is a quarter turn, and $i\cdot i=-1$. The conjugate $e^\lbrace -i\theta\rbrace $ rotates back.

For $N$ evenly spaced directions, define the **primitive root of unity** $\omega=e^\lbrace 2\pi i/N\rbrace $. Then $\omega^k=e^\lbrace 2\pi ik/N\rbrace $ is $k$ steps around the unit circle. Since one full turn is $2\pi$, $\omega^N=e^\lbrace 2\pi i\rbrace =1$. Powers repeat modulo $N$: $\omega^\lbrace N+k\rbrace =\omega^N\omega^k=\omega^k$. In this lecture $\omega$ denotes the root; $\gamma$ is an output/frequency index.

For $N=8$, each step is 45°:

| $k$ | Angle | $\omega^k$ |
|---:|---:|---|
|0|0°|1|
|1|45°|$(1+i)/\sqrt2$|
|2|90°|$i$|
|3|135°|$(-1+i)/\sqrt2$|
|4|180°|$-1$|
|5|225°|$(-1-i)/\sqrt2$|
|6|270°|$-i$|
|7|315°|$(1-i)/\sqrt2$|
|8|360°|1|

For instance $\omega^\lbrace 35\rbrace =\omega^\lbrace 4\cdot8+3\rbrace =\omega^3$. It is important that this is the *primitive* root: it visits all $N$ directions, not a root such as 1 that immediately repeats.

[Open roots-of-unity animation](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/roots-of-unity.html). Change $N$ and the step number; observe how the arrow rotates and wraps back to 1.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/roots-of-unity.html"
  title="Roots Of Unity"
  minHeight={560}
/>

### 2.3 The key sum: why waves cancel

The Fourier transform works because equally spaced arrows cancel. For any integer $m$, let $z=\omega^m$. Then $z^N=1$ and
$$S=1+z+z^2+\cdots+z^{N-1}.$$
$$zS=z+z^2+\cdots+z^N.$$
$$S-zS=1-z^N=0.$$
If $z\ne1$, divide $(1-z)S=0$ by $1-z$ to get $S=0$. If $z=1$, all $N$ terms are 1, so $S=N$. In full:
$$\sum_{k=0}^{N-1}\omega^{mk}=\begin{cases}N,&m\equiv0\pmod N,\\0,&\text{otherwise}.\end{cases}$$
Example: $N=4,m=1$ gives $1+i-1-i=0$. For $m=2$, $1-1+1-1=0$. For $m=4$, $1+1+1+1=4$. Adding amplitudes before taking probabilities is called **interference**. Do not add the individual squared lengths of the arrows first.

### 2.4 Hadamard, tensor products, and conjugate transpose
$$H=\frac1{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix}.$$
Multiply by $|0\rangle=(1,0)^T$: first row $1\cdot1+1\cdot0=1$; second row $1\cdot1-1\cdot0=1$. The result is $|+\rangle=(|0\rangle+|1\rangle)/\sqrt2$. Multiplying by $(0,1)^T$ gives $(1,-1)^T/\sqrt2=|-\rangle$. Multiplying again by $H$ gives the original state since $H^2=I$.

Tensor product means combine independent systems. For example,
$$\frac{|0\rangle+a|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+b|1\rangle}{\sqrt2}=\frac12(|00\rangle+b|01\rangle+a|10\rangle+ab|11\rangle).$$
Each term selects one component from each factor. If $a=-1,b=i$, the vector is $(1,i,-1,-i)^T/2$. The symbol $\dagger$ means transpose and complex conjugate. A unitary matrix satisfies $U^\dagger U=I$, so its inverse is $U^\dagger$ and lengths and inner products are preserved.

**Check Your Understanding:** (1) How many amplitudes for 4 qubits? (2) For $N=8$, what is $\omega^\lbrace 10\rbrace $? (3) Why is $|i|^2=1$? Answers: 16; $\omega^2=i$; $i^*i=(-i)i=1$.

## 3. Main lecture content

### 3.1 From Simon's hidden XOR mask to ordinary periodicity

**Transcript opening and later recap; PDF pp. 33, 35, 37.** In Simon's problem a promise says that $f(x)=f(x\oplus s)$ for a hidden nonzero bit string $s$, with no other collisions. $\oplus$ is XOR, not integer addition. Example: $s=101_2$ pairs 000 with 101, 001 with 100, 010 with 111, and 011 with 110. Applying XOR with $s$ twice returns the original string.

Now imagine a function on integer labels $0,1,\ldots,N-1$ that satisfies $f(x+r)=f(x)$ wherever defined, with a hidden least positive period $r$. Under the illustrative promise that different residues have different function values, the equal-color groups are residues modulo $r$.

For $N=16,r=4$, the four groups are $\\lbrace 0,4,8,12\\rbrace $, $\\lbrace 1,5,9,13\\rbrace $, $\\lbrace 2,6,10,14\\rbrace $, $\\lbrace 3,7,11,15\\rbrace $. Every group has the same spacing. Unlike Simon's pairs, groups can contain many entries. If a cyclic model is used and the least period divides $N$, the groups fit perfectly. For an arbitrary finite window the last group may be incomplete.

A concrete future factoring connection from the handwritten slides: $7^x\bmod15$ gives $1,7,4,13,1,\ldots$ because $7^2=49\equiv4$, $7^3\equiv28\equiv13$, $7^4\equiv91\equiv1\pmod\lbrace 15\rbrace $. Its period (multiplicative order) is 4. The lecture motivates factoring through such periodic structures; it does not yet derive Shor's algorithm. Supplementary illustration: since $7^\lbrace 4/2\rbrace =49$, $\gcd(49-1,15)=\gcd(48,15)=3$, and $\gcd(49+1,15)=\gcd(50,15)=5$. The existence of a usable order and the choice of base require conditions explained later in Shor's algorithm. Trial division becomes expensive for large numbers (the handwritten slide illustrates a 100-digit number); gcd is efficiently computable by Euclid's algorithm, unlike general factoring by trial division.

[Explore hidden periodic groups](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/periodic-groups.html). Adjust the hidden period and see the same colors repeat; use the reveal button to compare your guess.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/periodic-groups.html"
  title="Periodic Groups"
  minHeight={560}
/>

**Check Your Understanding:** Why does a period of 4 not mean the function has four qubits? Which indices match 2 for period 4 and $N=16$? Answers: the period is spacing, unrelated to register size; 2, 6, 10, 14.

### 3.2 Define the Quantum Fourier Transform — what it actually does

**PDF pp. 1–10; transcript opening recap.** Instead of describing a state using only computational basis vectors (spikes), describe it using waves with different phase patterns. Think of separating a musical chord into notes of distinct frequencies. The notes are analogous to basis waves; here the waves are complex-valued sequences, not sound traveling through a chip.

For every $\gamma=0,\ldots,N-1$, define
$$|f_\gamma\rangle=\frac1{\sqrt N}\sum_{x=0}^{N-1}\omega^{\gamma x}|x\rangle.$$
Why $1/\sqrt N$? Each of the $N$ complex factors has magnitude 1, so the squared norm is $N(1/\sqrt N)^2=1$. The index $\gamma$ determines how quickly the phase advances as $x$ increases. These waves are the **Fourier basis**. The function $\chi_\gamma(x)=\omega^\lbrace \gamma x\rbrace $ is a *character* of the cyclic group: $\chi_\gamma(x+y)=\chi_\gamma(x)\chi_\gamma(y)$ (addition modulo $N$). Indeed the exponents add and $\omega^N=1$.

Define the linear operator $F_N$ by specifying its action on each computational basis ket:
$$F_N|x\rangle=|f_x\rangle=\frac1{\sqrt N}\sum_{\gamma=0}^{N-1}\omega^{\gamma x}|\gamma\rangle.$$
This is the course's positive-exponent convention. Its matrix is $N\times N$, row $\gamma$, column $x$, entry $(F_N)_\lbrace \gamma x\rbrace =\omega^\lbrace \gamma x\rbrace /\sqrt N$. Multiplication by the one-hot column vector $|x\rangle$ picks column $x$ (the zero-based $x$th column). For example $|5\rangle$ has a 1 in position 5 (sixth row); all other entries are 0. The matrix is symmetric because $\gamma x=x\gamma$, but symmetry is not the same as Hermitian.

If $|\psi\rangle=\sum_x\alpha_x|x\rangle$, linearity gives
$$F_N|\psi\rangle=\sum_x\alpha_x F_N|x\rangle=\sum_\gamma\left(\frac1{\sqrt N}\sum_x\alpha_x\omega^{\gamma x}\right)|\gamma\rangle.$$
The expression in brackets is the new amplitude. Each output amplitude is the sum of many rotated input amplitudes, which can reinforce or cancel.

#### Why is this a legitimate quantum gate?

The basis waves are orthonormal. Compute the inner product (conjugate the bra coefficients):
$$\langle f_a|f_b\rangle=\frac1N\sum_{x,y}\omega^{-ax}\omega^{by}\langle x|y\rangle.$$
Since $\langle x|y\rangle=0$ when $x\ne y$ and 1 when equal, only $x=y$ terms remain:
$$\langle f_a|f_b\rangle=\frac1N\sum_x\omega^{(b-a)x}=\begin{cases}1&a=b,\\0&a\ne b.\end{cases}$$
We used the key sum in §2.3. Thus the columns are an orthonormal basis and $F_N^\dagger F_N=I$. The inverse is the conjugate transpose, whose entry is $\omega^\lbrace -\gamma x\rbrace /\sqrt N$.

#### Smallest cases: $N=2$ and $N=4$

For $N=2$, $\omega=e^\lbrace \pi i\rbrace =-1$. Using row and column indices 0 and 1:
$$F_2=\frac1{\sqrt2}\begin{pmatrix}(-1)^0&(-1)^0\$-1)^0&(-1)^1\end{pmatrix}=H.$$
For $N=4$, $\omega=e^\lbrace \pi i/2\rbrace =i$, $i^0=1,i^1=i,i^2=-1,i^3=-i,i^4=1$. Row 0 has all ones. Row 1 has $1,i,-1,-i$. Row 2 has $1,i^2,i^4,i^6=1,-1,1,-1$. Row 3 has $1,i^3,i^6,i^9=1,-i,-1,i$.
$$F_4=\frac12\begin{pmatrix}1&1&1&1\\1&i&-1&-i\\1&-1&1&-1\\1&-i&-1&i\end{pmatrix}.$$
Multiply by $|1\rangle=(0,1,0,0)^T$. Row by row, the unscaled dot products are $0+1+0+0=1$, $0+i+0+0=i$, $0-1+0+0=-1$, $0-i+0+0=-i$. Therefore
$$F_4|1\rangle=\tfrac12(|0\rangle+i|1\rangle-|2\rangle-i|3\rangle).$$
Each outcome has probability $1/4$. For inverse, take the inner product of row $k$ of $F_4^\dagger$ with $(1,i,-1,-i)/2$. For $k=0$ it is $(1+i-1-i)/4=0$; $k=1$ it is $(1+(-i)i+(-1)(-1)+i(-i))/4=1$; $k=2$ it is $(1-i-1+i)/4=0$; $k=3$ it is $(1+i^2+1+(-i)^2)/4=0$. So the inverse returns $|1\rangle$.

**Interactive:** [Fourier matrix and column multiplication](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/fourier-matrix.html). Select $N$ and input $x$; advance through rows to see exponent reduction, the selected column and the actual probability.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/fourier-matrix.html"
  title="Fourier Matrix"
  minHeight={620}
/>

#### Not the same as applying Hadamard to every qubit
$$H\otimes H=\frac12\begin{pmatrix}1&1&1&1\\1&-1&1&-1\\1&1&-1&-1\\1&-1&-1&1\end{pmatrix}.$$
It has real signs only; $F_4$ includes $\pm i/2$. For example $H\otimes H|01\rangle=(1,-1,1,-1)^T/2$, different from $F_4|1\rangle$. The difference comes from the underlying operation, not the number of qubits.

| | Binary vector Fourier transform | Cyclic Fourier transform |
|---|---|---|
| Group | $\mathbb Z_2^n$ | $\mathbb Z_N$ |
| Operation | bitwise XOR | integer addition modulo $N$ |
| Character | $(-1)^\lbrace \gamma\cdot x\rbrace $, dot product mod 2 | $\omega^\lbrace \gamma x\rbrace $, integer multiplication |
| Transform | $H^\lbrace \otimes n\rbrace $ | $F_N$ |
| Inverse | same transform | $F_N^\dagger$ |
| Application | Bernstein–Vazirani, Simon | period finding, Shor |

Example of different operations: $01\oplus01=00$ but $(1+1)\bmod4=2$. Same Fourier recipe (characters, normalization, basis change), different group.

#### Conventions: do not confuse forward and inverse

For the Fourier coefficient $\widehat\alpha_\gamma=\langle f_\gamma|\psi\rangle$,
$$\widehat\alpha_\gamma=\frac1{\sqrt N}\sum_x\omega^{-\gamma x}\alpha_x.$$
The minus sign appears because the bra is the conjugate transpose of the ket. Thus $|\psi\rangle=\sum_\gamma\widehat\alpha_\gamma|f_\gamma\rangle$ and $F_N^\dagger|\psi\rangle=\sum_\gamma\widehat\alpha_\gamma|\gamma\rangle$. Measurement gives $\gamma$ with probability $|\widehat\alpha_\gamma|^2$. The forward $F_N$ gives amplitudes $\widehat\alpha_\lbrace -\gamma\rbrace $ (indices modulo $N$). The same probability values occur at negated labels, not necessarily the same label.

The course uses the Qiskit/Nielsen–Chuang positive sign. In the convention used by NumPy's default FFT, $\mathrm\lbrace fft\rbrace =\sqrt N F_N^\dagger$ and $\mathrm\lbrace ifft\rbrace =F_N/\sqrt N$. This is the mathematical convention, not a claim about a newly verified software API. In phase estimation, use the inverse to extract a positive phase written with a positive exponential.

**Check Your Understanding:** (1) What does multiplying by $|2\rangle$ select? (2) Why is the normalization $1/\sqrt N$? (3) Is $H^\lbrace \otimes2\rbrace =F_4$? Answers: column 2; the $N$ squared magnitudes sum to 1; no, compare the entries containing $i$.

### 3.3 Spikes and waves — what the Fourier transform reveals

**PDF pp. 11–31 (slides 17–22).** These worked examples appear in the slides; the transcript recaps their purpose before constructing the circuit. Study them now to understand why building the circuit matters.

A spike is a state with amplitude at one computational label. A pure Fourier wave has nonzero amplitude at every label with a repeating phase pattern. $F_N|x\rangle=|f_x\rangle$ makes the wave; $F_N^\dagger|f_\gamma\rangle=|\gamma\rangle$ extracts the frequency. Applying the forward transform twice is different:
$$F_N|f_\gamma\rangle=\frac1N\sum_{x,y}\omega^{\gamma x}\omega^{yx}|y\rangle=\sum_y\left(\frac1N\sum_x\omega^{(\gamma+y)x}\right)|y\rangle.$$
The sum survives only when $\gamma+y=0\pmod N$, giving $|-\gamma\bmod N\rangle$. Hence $F_N^2|x\rangle=|-x\bmod N\rangle$ and $F_N^4|x\rangle=|x\rangle$. For $N=8$, $F_8^2|3\rangle=|5\rangle$; applying twice more gives 3. For $N=2$ the negative of each label equals itself, which is why $H^2=I$. For $N>2$, $F_N^2\ne I$. The slide's physics aside: position and momentum wavefunctions are Fourier-related; narrow in one domain tends to spread in the other. The actual uncertainty principle is a bound on standard deviations, not merely this discrete example.

#### Example 1 — $N=8$, one basis state
$$F_8|0\rangle=\frac1{\sqrt8}(|0\rangle+|1\rangle+\cdots+|7\rangle).$$
Every phase is 1 because $\omega^\lbrace \gamma\cdot0\rbrace =1$. For input 3, the exponents are $0,3,6,9,12,15,18,21$, reduced modulo 8 to $0,3,6,1,4,7,2,5$:
$$F_8|3\rangle=\frac1{\sqrt8}(|0\rangle+\omega^3|1\rangle+\omega^6|2\rangle+\omega|3\rangle+\omega^4|4\rangle+\omega^7|5\rangle+\omega^2|6\rangle+\omega^5|7\rangle).$$
For any output $\gamma$, $P(\gamma)=|\omega^\lbrace 3\gamma\rbrace /\sqrt8|^2=1/8$. Page 16 shows a single input probability bar at 3 and eight equal output bars. The output states for inputs 0 and 3 have identical probabilities, but different relative phases and zero inner product. A computational-basis measurement alone cannot tell them apart. An inverse QFT can.

The professor's input 5 illustration is similar: exponents $0,5,10,15,20,25,30,35$ become $0,5,2,7,4,1,6,3$. All eight terms have magnitude $1/\sqrt8$.

#### Example 2 — Two equal spikes at 0 and 4

Input $|\psi_+\rangle=(|0\rangle+|4\rangle)/\sqrt2$. Expand by linearity:
$$F_8|\psi_+\rangle=\frac1{\sqrt2}\left[\frac1{\sqrt8}\sum_\gamma |\gamma\rangle+\frac1{\sqrt8}\sum_\gamma\omega^{4\gamma}|\gamma\rangle\right].$$
Combine the sums and note $\sqrt2\sqrt8=\sqrt\lbrace 16\rbrace =4$:
$$b_\gamma=\frac14(1+\omega^{4\gamma})=\frac14(1+(-1)^\gamma).$$
Because $\omega^4=e^\lbrace \pi i\rbrace =-1$, if $\gamma$ is even, $(-1)^\gamma=1$ and $b_\gamma=(1+1)/4=1/2$. If odd, $b_\gamma=(1-1)/4=0$. Thus
$$F_8|\psi_+\rangle=\frac12(|0\rangle+|2\rangle+|4\rangle+|6\rangle).$$
The four surviving probabilities are each $(1/2)^2=1/4$, summing to 1. This is interference: two equal contributions point the same way for even $\gamma$ and opposite ways for odd $\gamma$.

#### Example 3 — Change only the sign; get odd peaks

For $|\psi_-\rangle=(|0\rangle-|4\rangle)/\sqrt2$, the output amplitude is
$$b_\gamma=\frac14(1-\omega^{4\gamma})=\frac14(1-(-1)^\gamma).$$
For even $\gamma$ this is 0; for odd $\gamma$ it is $(1-(-1))/4=1/2$. The result is $\frac12(|1\rangle+|3\rangle+|5\rangle+|7\rangle)$. Input probabilities were identical for plus and minus states. Output outcomes are now disjoint. This is the same type of idea as using $H$ to distinguish $|+\rangle$ and $|-\rangle$, and as the mirror circuit revealing a hidden relative phase.

[Explore spikes, waves and interference](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/spikes-and-waves.html). Select a basis state, two spikes with either sign, or a pure wave. Step through the output indices and inspect every nonzero contribution to each amplitude. Watch the arrows add before their squared magnitude becomes a probability.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/spikes-and-waves.html"
  title="Spikes And Waves"
  minHeight={560}
/>

**Check Your Understanding:** Why do $F_8|0\rangle$ and $F_8|3\rangle$ look the same in a probability plot? What outputs survive for the minus input? Answers: phases differ, magnitudes do not; 1,3,5,7.

### 3.4 Periodic states: the spacing rule

Suppose $r$ divides $N$ and a register is in a uniform superposition of multiples of $r$. There are $M=N/r$ terms. Each amplitude is $1/\sqrt M=\sqrt\lbrace r/N\rbrace $ so the norm is 1:
$$|\psi\rangle=\sqrt{\frac rN}\sum_{j=0}^{M-1}|jr\rangle.$$
The goal is to discover $r$ even when this pattern starts at an unknown offset. For now the start is 0. Apply $F_N$ and collect the coefficient of output $|\gamma\rangle$:
$$b_\gamma=\sqrt{\frac rN}\frac1{\sqrt N}\sum_{j=0}^{M-1}\omega^{\gamma jr}=\frac{\sqrt r}{N}\sum_{j=0}^{M-1}(\omega^{\gamma r})^j.$$
Let $z=\omega^\lbrace \gamma r\rbrace =e^\lbrace 2\pi i\gamma r/N\rbrace =e^\lbrace 2\pi i\gamma/M\rbrace $. Then $z^M=e^\lbrace 2\pi i\gamma\rbrace =1$.

- If $\gamma$ is a multiple of $M$, $z=1$; all $M$ terms add to $M$. Then $b_\gamma=(\sqrt r/N)(N/r)=\sqrt r/r=1/\sqrt r$.
- Otherwise $z\ne1$ and the geometric sum is $(1-z^M)/(1-z)=0$.

Exactly $r$ labels survive: $0,M,2M,\ldots,(r-1)M$.
$$\boxed{F_N|\psi\rangle=\frac1{\sqrt r}\sum_{k=0}^{r-1}|kN/r\rangle.}$$
Thus input spacing $r$ becomes output spacing $N/r$, each peak with probability $1/r$. The inverse transform has the same result for this unshifted equal positive comb, since the negative of a multiple of $M$ is another such multiple modulo $N$.

| $N$ | Input period $r$ | Input labels | Output spacing | Output labels |
|---:|---:|---|---:|---|
|8|4|0,4|2|0,2,4,6|
|8|2|0,2,4,6|4|0,4|
|16|8|0,8|2|0,2,4,6,8,10,12,14|
|16|4|0,4,8,12|4|0,4,8,12|
|8|1|all labels|8|0|
|8|8|0|1|all labels|

The $N=16,r=8$ example appears in the handwritten PDF page 27. Its two input amplitudes $1/\sqrt2$ become eight output amplitudes $1/\sqrt8$. This is a useful reciprocal pattern: narrow in one domain, broad in the other.

One measurement does **not** generally reveal the spacing. If $N=16$ and we observe 8, that is compatible with multiple possible periods. Repeated samples and number-theoretic processing are needed. In the ideal divisible case, the gcd of $N$ and measured peak indices eventually gives $N/r$ if their multipliers have gcd 1 with $r$. The lecture's proof assumes $r\mid N$; when it does not, peaks may spread around multiples of $N/r$ and further processing is necessary. This is why the full period-finding algorithm matters.

#### What if the first spike is not at 0? (PDF pp. 29–31)

For $N=8$, shift the plus input by 1: $|\psi'\rangle=(|1\rangle+|5\rangle)/\sqrt2$. The amplitude becomes
$$b'_\gamma=\frac14(\omega^\gamma+\omega^{5\gamma})=\frac{\omega^\gamma}{4}(1+\omega^{4\gamma}).$$
For even $\gamma$, $b'_\gamma=\omega^\gamma/2$; for odd $\gamma$ it is zero. Since $\omega^0=1,\omega^2=i,\omega^4=-1,\omega^6=-i$,
$$F_8|\psi'\rangle=\tfrac12(|0\rangle+i|2\rangle-|4\rangle-i|6\rangle).$$
Same four measurement probabilities $1/4$. The offset only changes phases. General proof: if $\alpha'_x=\alpha_\lbrace x-k\rbrace $ (indices modulo $N$), substitute $y=x-k$, so $x=y+k$ and all labels still occur once:
$$b'_\gamma=\frac1{\sqrt N}\sum_x\omega^{\gamma x}\alpha_{x-k}=\frac1{\sqrt N}\sum_y\omega^{\gamma(y+k)}\alpha_y=\omega^{\gamma k}b_\gamma.$$
Since $|\omega^\lbrace \gamma k\rbrace |^2=1$, the output probabilities are unchanged. For the inverse the phase factor is $\omega^\lbrace -\gamma k\rbrace $. Why useful? A periodic function measurement may select any residue class; we do not need to know which offset occurred to infer its spacing.

[Explore period-to-frequency spacing](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/period-to-frequency.html). Change $N$, period $r$, and offset; advance through output indices and compare input/output peaks and complex amplitudes.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/period-to-frequency.html"
  title="Period To Frequency"
  minHeight={560}
/>

**Check Your Understanding:** If $N=16,r=2$, what output labels survive? Does shifting by 3 change these labels? Answers: 0 and 8; no, only phases change.

### 3.5 Gates needed for the QFT

**PDF p. 32 and transcript circuit discussion.** Recall phase gates from the earlier Gates lecture. The family $R_k$ is
$$R_k=\begin{pmatrix}1&0\\0&e^{2\pi i/2^k}\end{pmatrix}.$$
For input $a|0\rangle+b|1\rangle$, row multiplication gives $1a+0b=a$ and $0a+e^\lbrace 2\pi i/2^k\rbrace b=e^\lbrace 2\pi i/2^k\rbrace b$. Only the phase of the $|1\rangle$ amplitude changes. This is not the same matrix as the conventional $R_z(\theta)=\operatorname\lbrace diag\rbrace (e^\lbrace -i\theta/2\rbrace ,e^\lbrace i\theta/2\rbrace )$; the single-qubit difference is global phase, but controlled versions require care.

| Gate | Calculation of angle | Phase on $\vert 1\rangle$ |
|---|---|---|
|$R_1=Z$|$360°/2=180°$|$-1$|
|$R_2=S$|$360°/4=90°$|$i$|
|$R_3=T$|$360°/8=45°$|$e^\lbrace i\pi/4\rbrace $|
|$R_4$|$360°/16=22.5°$|$e^\lbrace i\pi/8\rbrace $|
|$R_5$|$360°/32=11.25°$|$e^\lbrace i\pi/16\rbrace $|

Controlled-$R_k$ on basis $(|00\rangle,|01\rangle,|10\rangle,|11\rangle)$ is $\operatorname\lbrace diag\rbrace (1,1,1,e^\lbrace 2\pi i/2^k\rbrace )$. The first three basis states remain unchanged. If both bits are 1, multiply their amplitude by the phase. Because both must be 1, control and target may be exchanged for this diagonal gate. Not true for a CNOT in general.

Example: control 1 and target $|+\rangle$ gives $CR_2(|1\rangle|+\rangle)=(|10\rangle+i|11\rangle)/\sqrt2$. Control 0 gives $(|00\rangle+|01\rangle)/\sqrt2$. If control is itself in superposition, the gate acts on each branch by linearity and can entangle the qubits. The circuit construction relies on phase gates and $H$; no special multi-qubit Fourier hardware is required.

[Open controlled phase gate animation](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/controlled-phase.html). Toggle the control bit, target basis/superposition, and $k$; watch only the affected amplitude rotate.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/controlled-phase.html"
  title="Controlled Phase"
  minHeight={560}
/>

**Check Your Understanding:** What angle does $R_3$ rotate by? Which amplitude of a general two-qubit state changes under $CR_3$? Answers: 45°; only $|11\rangle$.

### 3.6 The main insight — factor the huge QFT into individual qubits

**Transcript detailed derivation; PDF pp. 34–40.** This is the crucial idea the professor emphasizes. Direct matrix multiplication appears impossible for many qubits: $F_N$ has $N^2=4^n$ entries. But we do not need to store or explicitly multiply this matrix. For a computational basis input, the output is a tensor product of individual qubit states. We can construct those states with a short circuit, and linearity then extends it to every input.

**Bit-order warning.** Input $x=x_0+2x_1+\cdots+2^\lbrace n-1\rbrace x_\lbrace n-1\rbrace $, where $x_0$ is least significant. The slides label outputs in the reverse convention: $\gamma=2^\lbrace n-1\rbrace \gamma_0+2^\lbrace n-2\rbrace \gamma_1+\cdots+\gamma_\lbrace n-1\rbrace $, so $\gamma_0$ is most significant. A wire holding $x_j$ ends holding output factor $\gamma_j$. We read the wires in that output order. A usual same-endianness circuit uses final swaps instead.

![Bit order diagram](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/images/bit-order.svg)

#### Derive the product for 3 qubits, one step at a time

For $N=8$, $\gamma=4\gamma_0+2\gamma_1+\gamma_2$, with each bit 0 or 1. Substitute:
$$F_8|x\rangle=\frac1{\sqrt8}\sum_{\gamma_0,\gamma_1,\gamma_2\in\{0,1\}}\omega^{(4\gamma_0+2\gamma_1+\gamma_2)x}|\gamma_0\gamma_1\gamma_2\rangle.$$
Distribute the multiplication by $x$ in the exponent, then use $\omega^\lbrace a+b+c\rbrace =\omega^a\omega^b\omega^c$:
$$\omega^{(4\gamma_0+2\gamma_1+\gamma_2)x}=\omega^{4\gamma_0x}\omega^{2\gamma_1x}\omega^{\gamma_2x}.$$
Each factor depends on only one output bit. The ket is $|\gamma_0\rangle\otimes|\gamma_1\rangle\otimes|\gamma_2\rangle$. Since the sum runs independently over all three bits, distribute the tensor product of three two-term sums. Since $(\sqrt2)^3=\sqrt8$, the result is
$$F_8|x\rangle=\frac{|0\rangle+\omega^{4x}|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+\omega^{2x}|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+\omega^x|1\rangle}{\sqrt2}.$$
Why is the coefficient of $|0\rangle$ always 1 inside each factor? When that bit is 0, its exponent is 0 and $\omega^0=1$. Verify every term by naming $A=\omega^\lbrace 4x\rbrace , B=\omega^\lbrace 2x\rbrace , C=\omega^x$:

| Output bits | Select from factors | Product | Expected phase |
|---|---|---|---|
|000|1,1,1|1|$\omega^\lbrace 0x\rbrace $|
|001|1,1,C|C|$\omega^\lbrace x\rbrace $|
|010|1,B,1|B|$\omega^\lbrace 2x\rbrace $|
|011|1,B,C|BC|$\omega^\lbrace 3x\rbrace $|
|100|A,1,1|A|$\omega^\lbrace 4x\rbrace $|
|101|A,1,C|AC|$\omega^\lbrace 5x\rbrace $|
|110|A,B,1|AB|$\omega^\lbrace 6x\rbrace $|
|111|A,B,C|ABC|$\omega^\lbrace 7x\rbrace $|

Multiply every entry by $1/\sqrt8$. In particular the professor's example $010$ selects only $\omega^\lbrace 2x\rbrace $, matching the direct QFT formula for label 2. The two descriptions are exactly the same state.

#### General product formula

For $N=2^n$, expand the output label into binary, and factor the exponent into $n$ contributions:
$$\omega^{\gamma x}=\prod_{j=0}^{n-1}\omega^{2^{n-1-j}\gamma_jx}.$$
The normalization $1/\sqrt N=(1/\sqrt2)^n$ distributes across factors. Sum over each bit independently:
$$\boxed{F_N|x\rangle=\bigotimes_{j=0}^{n-1}\frac{|0\rangle+e^{2\pi ix/2^{j+1}}|1\rangle}{\sqrt2}.}$$
To obtain the exponential, substitute $\omega=e^\lbrace 2\pi i/2^n\rbrace $ into $\omega^\lbrace 2^\lbrace n-1-j\rbrace x\rbrace $: the powers of 2 cancel to leave $2\pi ix/2^\lbrace j+1\rbrace $. The order of the tensor factors is $\gamma_0,\gamma_1,\ldots,\gamma_\lbrace n-1\rbrace $. This factorization is for **basis inputs**. A superposition of basis inputs can produce entanglement; it is not generally a product state. For example, a product input $|0\rangle\otimes|+\rangle$ equals $(|0\rangle+|1\rangle)/\sqrt2$; the two $F_4$ columns yield coefficients proportional to $(2,1+i,0,1-i)$, whose $ad-bc=2(1-i)\ne0$ before normalization. Thus the QFT can entangle a general input.

[Explore QFT tensor factorization](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/tensor-factorization.html). Select $x$ and an output index; see which term each qubit contributes and how their product equals the full matrix entry.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/tensor-factorization.html"
  title="Tensor Factorization"
  minHeight={560}
/>

**Check Your Understanding:** For $x=3$ and $\gamma=010_2=2$, what phase is selected? How many terms appear in 4 two-term factors? Answers: $\omega^6=-i$ for $N=8$; $2^4=16$.

### 3.7 Each output factor needs only the lower input bits

**PDF pp. 41–45.** We know how to express the output; now turn the formula into gates. Write $x=x_0+2x_1+4x_2+8x_3+\cdots$.

First factor $\gamma_0$: its $|1\rangle$ phase is $e^\lbrace 2\pi ix/2\rbrace =e^\lbrace \pi ix\rbrace $. Expand $x$:
$$e^{\pi i(x_0+2x_1+4x_2+\cdots)}=e^{\pi ix_0}e^{2\pi ix_1}e^{4\pi ix_2}\cdots=(-1)^{x_0}.$$
All higher bits give an integer number of full turns, hence 1. The factor is $(|0\rangle+(-1)^\lbrace x_0\rbrace |1\rangle)/\sqrt2=H|x_0\rangle$. This is why only $H$ is needed on wire $x_0$.

Second factor $\gamma_1$: $e^\lbrace 2\pi ix/4\rbrace $:
$$e^{2\pi i(x_0+2x_1+4x_2+\cdots)/4}=e^{2\pi ix_0/4}e^{2\pi ix_1/2}e^{2\pi ix_2}\cdots=i^{x_0}(-1)^{x_1}.$$
Why $i$? $\omega^\lbrace N/4\rbrace =e^\lbrace 2\pi i(N/4)/N\rbrace =e^\lbrace i\pi/2\rbrace =\cos(\pi/2)+i\sin(\pi/2)=i$. To make this phase, first $H$ on $x_1$ creates $(-1)^\lbrace x_1\rbrace $. Then controlled-$R_2$ from $x_0$ multiplies the target's $|1\rangle$ amplitude by $i$ only if $x_0=1$. For $x_1=1,x_0=1$, the phase is $(-1)i=-i$.

Third factor $\gamma_2$: $e^\lbrace 2\pi ix/8\rbrace $:
$$e^{2\pi ix/8}=e^{2\pi ix_0/8}e^{2\pi ix_1/4}e^{2\pi ix_2/2}e^{2\pi ix_3}\cdots=(-1)^{x_2}i^{x_1}e^{i\pi x_0/4}.$$
The three phase contributions are 180° if $x_2=1$, 90° if $x_1=1$, and 45° if $x_0=1$. The rest vanish modulo a full turn. The gate recipe: $H$ on $x_2$, controlled-$R_2$ from $x_1$, controlled-$R_3$ from $x_0$.

For the general factor $\gamma_j$:
$$e^{2\pi ix/2^{j+1}}=\prod_{l=0}^{n-1}e^{2\pi i2^l x_l/2^{j+1}}.$$
If $l>j$, the exponent is $2\pi i$ times an integer, giving 1. If $l=j$, the factor is $e^\lbrace \pi ix_j\rbrace =(-1)^\lbrace x_j\rbrace $. For $l<j$, the factor is $e^\lbrace 2\pi ix_l/2^\lbrace j-l+1\rbrace \rbrace $. Hence
$$\boxed{e^{2\pi ix/2^{j+1}}=(-1)^{x_j}\prod_{l<j}e^{2\pi ix_l/2^{j-l+1}}.}$$
Set $k=j-l+1$. Apply $H$ to $x_j$, then $CR_k$ from each lower bit $x_l$ to the wire $x_j$. Process $j=n-1,n-2,\ldots,0$ (highest input significance first) so the control bits are still the original computational input bits when needed. On general inputs the gates are applied coherently, not by measuring the control bits.

**Common mistakes:** $\gamma_j$ labels a qubit factor, not a predetermined measurement bit. The order is not to apply $H$ to every wire first. Also, the expression $(-1)^\lbrace x_j\rbrace $ is a phase, not the classical value $x_j$.

### 3.8 Build the actual circuits: $F_4$, $F_8$, $F_\lbrace 16\rbrace $

**PDF pp. 46–54.** Read these gate sequences from left to right in time. Physical wire order in the lecture diagram is $x_0,x_1,x_2$ top to bottom. Output order is $\gamma_0,\gamma_1,\gamma_2$ top to bottom.

#### $F_4$ worked in full for input $|1\rangle=|01\rangle$

Input bits $x_0=1,x_1=0$. Process wire $x_1$ first:

1. $H|x_1\rangle=H|0\rangle=(|0\rangle+|1\rangle)/\sqrt2$.
2. Apply $CR_2$ from $x_0=1$ to wire $x_1$. The $|1\rangle$ term becomes $i|1\rangle$; the factor $\gamma_1=(|0\rangle+i|1\rangle)/\sqrt2$ (notation means the state of that wire).
3. Apply $H$ to $x_0=1$ to get $\gamma_0$'s state $(|0\rangle-|1\rangle)/\sqrt2$.
4. Read $\gamma_0$ as the most significant output factor. Expand the tensor product:
$$\frac{|0\rangle-|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+i|1\rangle}{\sqrt2}=\frac12(|00\rangle+i|01\rangle-|10\rangle-i|11\rangle).$$
This is $(1,i,-1,-i)^T/2$, precisely column 1 of $F_4$. If you read $\gamma_1$ first, you get $(1,-1,i,-i)^T/2$, a bit-reversed answer. The professor corrects this bit-order slip during the lecture. The circuit is correct only with consistent output significance.

#### $F_8$ worked for input $|5\rangle=|101\rangle$

$x_2=1,x_1=0,x_0=1$. The six gates and their effect:

| Step | Gate | Result on target wire |
|---:|---|---|
|1|$H$ on $x_2$|$(\vert 0\rangle-\vert 1\rangle)/\sqrt2$|
|2|$CR_2$: $x_1\to x_2$|control 0, unchanged|
|3|$CR_3$: $x_0\to x_2$|$(\vert 0\rangle-e^\lbrace i\pi/4\rbrace \vert 1\rangle)/\sqrt2$|
|4|$H$ on $x_1$|$(\vert 0\rangle+\vert 1\rangle)/\sqrt2$|
|5|$CR_2$: $x_0\to x_1$|$(\vert 0\rangle+i\vert 1\rangle)/\sqrt2$|
|6|$H$ on $x_0$|$(\vert 0\rangle-\vert 1\rangle)/\sqrt2$|

Final order: $A=-1$, $B=i$, $C=-e^\lbrace i\pi/4\rbrace =\omega^5$ in the tensor product of §3.6. Check label 3 ($011$): $1\cdot i\cdot\omega^5=i\omega^5=\omega^7$, agreeing with $\omega^\lbrace 15\rbrace =\omega^7$. Check label 7: $(-1)i\omega^5=\omega^\lbrace 4+2+5\rbrace =\omega^3$, agreeing with $\omega^\lbrace 35\rbrace $. All probabilities $1/8$. You have generated eight amplitudes using six gates, not computed and read all eight separately.

![F8 circuit reference](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/images/qft-f8-circuit.svg)

#### $F_\lbrace 16\rbrace $ and recursion

Process $x_3$ using $H$, $CR_2$ controlled by $x_2$, $CR_3$ by $x_1$, $CR_4$ by $x_0$. Then the remaining wires execute exactly the $F_8$ circuit. There are 4+3+2+1=10 gates. Example input $x=9=1001_2$: the four $|1\rangle$ phases in output order are $e^\lbrace 2\pi i9/2\rbrace =-1$, $e^\lbrace 2\pi i9/4\rbrace =i$, $e^\lbrace 2\pi i9/8\rbrace =e^\lbrace i\pi/4\rbrace $, $e^\lbrace 2\pi i9/16\rbrace =e^\lbrace 9\pi i/8\rbrace $. The last phase can also be obtained by $H$ on $x_3=1$ then $CR_4$ from $x_0=1$, multiplying $-1$ by $e^\lbrace i\pi/8\rbrace $.

The recursive pattern is $F_\lbrace 16\rbrace $ = four initial gates + $F_8$ on the other three wires; $F_8$ = three gates + $F_4$; $F_4$ = two gates + $F_2$; $F_2=H$ is the base case.

[Run the QFT circuit gate by gate](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/qft-circuit.html). Choose 2, 3 or 4 qubits and a basis input. Watch the active gate, current wire state, phase contributions and probabilities. The simulator uses a full small state vector, so it can also demonstrate the inverse and verify the final bit order.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/qft-circuit.html"
  title="Qft Circuit"
  minHeight={560}
/>

**Check Your Understanding:** What controls the $R_3$ gate on $x_2$? Why process $x_2$ before $x_0$? How many gates for $F_\lbrace 16\rbrace $? Answers: $x_0$; the lower wires must still carry their original input bits for the basis-state derivation; 10.

### 3.9 Gate count, speedup and the limitations of measurement

**PDF pp. 55–57.** Wire $x_j$ needs one Hadamard plus $j$ controlled phases. Sum from $j=0$ to $n-1$:
$$G=n+\sum_{j=0}^{n-1}j=n+\frac{n(n-1)}2=\frac{n(n+1)}2.$$
The formula for the sum follows by writing $S=1+2+\cdots+n$ and $S=n+(n-1)+\cdots+1$, adding term by term to get $2S=n(n+1)$. Thus the circuit has $O(n^2)$ gates. It uses $n$ Hadamards and $n(n-1)/2$ controlled phase gates, excluding final SWAPs. With same significance order at both ends add $\lfloor n/2\rfloor$ SWAPs (each may decompose into 3 CNOTs as learned in Part D).

| Qubits $n$ | Dimension $N$ | QFT gates | $N\log_2N$ classical FFT scaling quantity |
|---:|---:|---:|---:|
|2|4|3|8|
|3|8|6|24|
|4|16|10|64|
|10|1024|55|10240|
|20|1048576|210|20971520|

The last column is a scaling quantity, not an exact measured count or a direct hardware-time comparison. Classical FFT produces an explicit length-$N$ vector in $O(N\log N)=O(n2^n)$ arithmetic operations. QFT acts on an encoded quantum state using $O(n^2)$ ideal gates. It does **not** give a classical list of $N$ amplitudes. State preparation, reading output, implementing gates, and fault tolerance are additional costs. An exponential gate-count separation does not make every classical Fourier analysis exponentially faster end-to-end.

Example: with input $|5\rangle$ one measurement of $F_8|5\rangle$ gives a uniform random label. The value 5 is hidden in phases; no single probability reveals it. The algorithm becomes useful when interference concentrates probability on informative labels (e.g., period peaks), or inverse QFT converts an eigenphase wave into a spike.

**Small rotations and hardware:** $R_k$ has angle $360°/2^k$, so for $k=10$ it is about 0.352°. A universal gate set can approximate such rotations to finite precision; the real circuit must account for approximation, noise, connectivity and routing. The professor's numerical remarks about hardware qubit counts were conversational, not a certified current benchmark; physical and logical qubits are different and there is no fixed conversion ratio. Approximate QFT drops tiny controlled phases: keeping only gates up to $k=K$ limits each wire to at most $K-1$ controlled phases, so count is $O(nK)$; choosing $K=O(\log(n/\epsilon))$ for an error target $\epsilon$ gives $O(n\log(n/\epsilon))$ gates, $O(n\log n)$ for fixed accuracy. Supplementary bound intuition: each omitted gate is close to identity with operator-norm difference at most its angle; summing the tail over wires bounds total error by a constant times $n2^\lbrace -K\rbrace $. This is a controlled approximation, not an exact circuit.

[Explore gate-count scaling](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/gate-count.html). Change the number of qubits and the retained rotation cutoff; compare the exact and approximate counts with the FFT scaling quantity.

**Check Your Understanding:** For 6 qubits, how many Hadamards and controlled phases? Can measuring once output all 64 coefficients? Answers: 6 and 15, total 21; no.

### 3.10 Inverse QFT — undoing the wave

**PDF pp. 58–60; transcript after circuit construction.** Suppose you put socks on and then shoes. Undoing requires removing shoes first, then socks. A circuit inverse is like that: reverse gate order and replace each gate with its adjoint.

If $U=G_m\cdots G_2G_1$, then $G_1$ acts first and $G_m$ last. Multiplying $U^\dagger=G_1^\dagger G_2^\dagger\cdots G_m^\dagger$ by $U$ cancels the middle $G_m^\dagger G_m=I$, then $G_\lbrace m-1\rbrace ^\dagger G_\lbrace m-1\rbrace $ and so on until $I$.

$H^\dagger=H$. For phase gates,
$$R_k^\dagger=\operatorname{diag}(1,e^{-2\pi i/2^k}),\qquad R_k^\dagger R_k=\operatorname{diag}(1,1).$$
Use the negative angle in the controlled version too. For a forward $F_4$ sequence $H(x_1),CR_2(x_0,x_1),H(x_0)$, reverse on the same wires: $H(x_0),CR_2^\dagger(x_0,x_1),H(x_1)$. The forward circuit has bit-reversed output, so the inverse acting on that physical output restores the original input. If you instead present a conventional little-endian input wave, relabel/reverse wire order (as the slide's upside-down inverse diagram does) or use swaps consistently.

For any $|f_\gamma\rangle$, $F_N^\dagger|f_\gamma\rangle=|\gamma\rangle$. Example: for $|f_1\rangle=(1,i,-1,-i)/2$, inverse returns exactly $|1\rangle$. Forward again instead gives $|3\rangle$ for $N=4$. This sign matters in QPE.

The slides give Qiskit's historical example `QFT(n, do_swaps=False)` and `QFT(n, inverse=True, do_swaps=False)`; this is lecture reference syntax, not required for the offline files. Verify wire-order conventions when using it, especially because the adjoint of a swap-free forward circuit is not obtained by ignoring the bit reversal at its input. Use the [QFT circuit animation](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/qft-circuit.html) in inverse mode to practice on a Fourier wave.

### 3.11 Why choose $N=2^n$? (Optional slide)

**PDF pp. 61–63.** QFT is mathematically defined for any positive integer $N$, but our factorization uses every possible $n$-bit string. If $N=3$, two physical qubits have four basis states; one is unused. $F_3|0\rangle=(|00\rangle+|01\rangle+|10\rangle)/\sqrt3$ is not a product of two single-qubit states. To see why, a product $(a_0|0\rangle+a_1|1\rangle)\otimes(b_0|0\rangle+b_1|1\rangle)$ has coefficients $a=a_0b_0,b=a_0b_1,c=a_1b_0,d=a_1b_1$; hence $ad-bc=a_0a_1b_0b_1-a_0a_1b_1b_0=0$. In this example $a=b=c=1/\sqrt3,d=0$, so $ad-bc=0-1/3=-1/3\ne0$. The state is entangled. A QFT on a three-dimensional subspace can still be extended to a unitary on four dimensions, but the simple product recipe no longer works. With a phase-estimation register we choose its size ourselves, so a power of two is natural.

### 3.12 Phase kickback revisited — why an eigenvector is useful

**Transcript second half; phase estimation is discussed verbally beyond the supplied slides.** Earlier oracle circuits used $U_f|x\rangle|y\rangle=|x\rangle|y\oplus f(x)\rangle$. If $f(x)=0$, the target is unchanged; if 1, apply $X$.

Recall an eigenvector $|u\rangle\ne0$ satisfies $U|u\rangle=\lambda|u\rangle$. The operator may change its complex phase but not the ray it represents. $\lambda$ is the eigenvalue, not the eigenvector.
$$X=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad X\begin{pmatrix}a\\b\end{pmatrix}=\begin{pmatrix}b\\a\end{pmatrix}.$$
For $|+\rangle=(1,1)^T/\sqrt2$, $X|+\rangle=(1,1)^T/\sqrt2=+|+\rangle$. For $|-\rangle=(1,-1)^T/\sqrt2$, $X|-\rangle=(-1,1)^T/\sqrt2=-|-\rangle$. The eigenvalues are $+1,-1$ respectively. Both are unit-length complex numbers.

Why prepare the second qubit in $|-\rangle$ in Deutsch's algorithm? Because the target flips into itself up to a sign. For $f(x)=0$, $U_f|x\rangle|-\rangle=|x\rangle|-\rangle$. For $f(x)=1$ it is $|x\rangle X|-\rangle=-|x\rangle|-\rangle$. Combine:
$$U_f|x\rangle|-\rangle=(-1)^{f(x)}|x\rangle|-\rangle.$$
If $x$ is in a superposition, the sign appears on the corresponding branch, creating a relative phase. The helper stays in the same eigenstate and can be discarded in the ideal circuit. With $|+\rangle$ as target, both cases have eigenvalue +1 and no useful sign appears.

#### Unitary eigenvalues lie on the unit circle

For unitary $U$, $\|Uu\|=\|u\|$ because
$$\|Uu\|^2=(Uu)^\dagger(Uu)=u^\dagger U^\dagger Uu=u^\dagger u=\|u\|^2.$$
If $Uu=\lambda u$, then $\|Uu\|=\|\lambda u\|=|\lambda|\|u\|$. Since $u\ne0$, divide by $\|u\|$ to get $|\lambda|=1$. So $\lambda=e^\lbrace 2\pi i\phi\rbrace $ for some real $\phi$ modulo 1. $\lambda=2$ is impossible: it would double the length. $\lambda=-1$ is allowed. The S gate provides another example: $S|0\rangle=|0\rangle$, $S|1\rangle=i|1\rangle$, eigenphases 0 and 1/4 of a turn. Unlike the Fourier roots, a general unitary eigenvalue need not be a root of unity: an irrational $\phi$ need never return to 1 after finitely many powers.

#### Generalize controlled-X to controlled-U

Given $U|u\rangle=e^\lbrace 2\pi i\phi\rbrace |u\rangle$, let a control qubit be $|+\rangle$. Controlled-$U$ acts as identity for control 0 and as $U$ for control 1. Work through the tensor expansion:
$$CU\left(\frac{|0\rangle+|1\rangle}{\sqrt2}\otimes|u\rangle\right)$$
$$=\frac{|0\rangle|u\rangle+|1\rangle U|u\rangle}{\sqrt2}$$
$$=\frac{|0\rangle|u\rangle+e^{2\pi i\phi}|1\rangle|u\rangle}{\sqrt2}$$
$$=\frac{|0\rangle+e^{2\pi i\phi}|1\rangle}{\sqrt2}\otimes|u\rangle.$$
We moved the scalar into the amplitude of the control branch. The target remains $|u\rangle$. This is **generalized phase kickback**. Applying $U$ to $|u\rangle$ alone only produces an unobservable global phase; the control creates a reference branch that makes the phase relative. For this exact eigenstate the final state is separable, despite the controlled interaction. If the target were not an eigenstate, entanglement can arise.

[Open generalized phase kickback](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/phase-kickback.html). Adjust $\phi$ or choose a power of $U$; watch the control's phase and target's unchanged state.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/phase-kickback.html"
  title="Phase Kickback"
  minHeight={560}
/>

**Check Your Understanding:** Why can $U$ not have eigenvalue 2? Why use a control? Answers: a unitary preserves norm; the two control branches create a measurable relative phase.

### 3.13 The phase estimation problem and powers of U

**What are we given?** A unitary gate $U$, its controlled version (and means of implementing controlled powers), and a prepared eigenstate $|u\rangle$ satisfying
$$U|u\rangle=e^{2\pi i\phi}|u\rangle.$$
**What is unknown?** The phase $\phi$. We want its first $t$ binary fractional digits, or an approximation with $t$ bits. $\phi$ is a fraction of a full turn, not the angle in radians itself: $\theta=2\pi\phi$. Because $e^\lbrace 2\pi im\rbrace =1$ for integer $m$, integer parts of $\phi$ do not matter. For example $5.5$ and $0.5$ both give $e^\lbrace \pi i\rbrace =-1$. Choose $0\le\phi<1$. If $\phi$ is irrational there may be infinitely many digits, so only an approximation is possible.

**Why is this hard?** We are not told the eigenvalue numerically and cannot look at the quantum state directly. In the kickback state, measuring without another gate gives 0 or 1 equally often for every $\phi$. We must convert phase into outcome probabilities.

#### Why powers of U help
$$U^2|u\rangle=U(U|u\rangle)=U(\lambda|u\rangle)=\lambda U|u\rangle=\lambda^2|u\rangle.$$
Repeat inductively: $U^m|u\rangle=\lambda^m|u\rangle=e^\lbrace 2\pi im\phi\rbrace |u\rangle$. For $m=1,2,4,8,16,\ldots$, these are doubled phase angles. Controlled-$U^m$ on $|+\rangle|u\rangle$ produces
$$\frac{|0\rangle+e^{2\pi im\phi}|1\rangle}{\sqrt2}\otimes|u\rangle.$$
If $U=P(\theta)=\operatorname\lbrace diag\rbrace (1,e^\lbrace i\theta\rbrace )$, then $U^2=P(2\theta)$ and $U^4=P(4\theta)$. These may be simple gates. But for an arbitrary black-box $U$, implementing $U^\lbrace 2^j\rbrace $ by repeated $U$ calls costs $2^j$ applications. The QPE circuit diagram counts a controlled power as a block; it is not free. In factoring, modular exponentiation can be structured efficiently; the full cost depends on the application.

#### Binary fractions and left shifts

Binary point digits have weights $1/2,1/4,1/8,1/16,\ldots$. Example:
$$0.101_2=1\cdot2^{-1}+0\cdot2^{-2}+1\cdot2^{-3}=1/2+0+1/8=5/8=0.625.$$
Multiplying by 2 shifts left: $2\phi=1.01_2=1.25$. The integer part is one full turn and can be discarded for the phase, leaving $0.01_2=1/4$. Then $4\phi=10.1_2=2.5$ leaves $0.1_2=1/2$. Then $8\phi=101_2=5$ leaves 0. Thus for $\phi=5/8$:

| Power | Fractional part of $m\phi$ | Angle modulo 360° | Eigenvalue |
|---:|---:|---:|---|
|1|5/8|225°|$e^\lbrace 5\pi i/4\rbrace $|
|2|1/4|90°|$i$|
|4|1/2|180°|$-1$|
|8|0|0°|1|

The shifts expose progressively different digits. But directly measuring these states in the computational basis gives no phase information; a later transformation is necessary. Compare these powers-of-two phases with the product formula of the QFT.

[Explore binary phase shifts](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/binary-phase-shifts.html). Choose a binary fraction, apply successive powers of $U$, and see the discarded full turns and remaining angle.

**Check Your Understanding:** What is $0.011_2$ as a fraction? If $\phi=3/8$, what phase remains after $U^4$? Answers: $1/4+1/8=3/8$; $4\cdot3/8=1.5$, fractional part $1/2$.

### 3.14 One-bit phase estimation: a complete worked example

**Transcript final section.** Start with $|0\rangle|u\rangle$. Suppose the promise is $\phi=0$ or $1/2$ (eigenvalue +1 or −1). The binary fraction is $0.b_1$ with $b_1=2\phi\in\\lbrace 0,1\\rbrace $.

![One-bit phase circuit](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/images/one-bit-phase.svg)

Step 1: apply $H$ on the control: $|+\rangle|u\rangle$.

Step 2: apply $CU$: $(|0\rangle+e^\lbrace 2\pi i\phi\rbrace |1\rangle)|u\rangle/\sqrt2$. For the promised phases $e^\lbrace 2\pi i\phi\rbrace =e^\lbrace i\pi b_1\rbrace =(-1)^\lbrace b_1\rbrace $, so the control is either $|+\rangle$ or $|-\rangle$.

Step 3: apply $H$ again. $H|+\rangle=|0\rangle$ and $H|-\rangle=|1\rangle$. Therefore the control becomes $|b_1\rangle$ and measurement gives $b_1$ with certainty. Divide the output by 2 to find $\phi$. This is the familiar Hadamard interference from Deutsch, now phrased as estimating an eigenphase.

#### General phase with the same one-bit circuit

Let $\lambda=e^\lbrace 2\pi i\phi\rbrace $. After kickback, the control is $(|0\rangle+\lambda|1\rangle)/\sqrt2$. Apply $H$ using its action on the two basis states:
$$H\frac{|0\rangle+\lambda|1\rangle}{\sqrt2}=\frac1{\sqrt2}\left(\frac{|0\rangle+|1\rangle}{\sqrt2}+\lambda\frac{|0\rangle-|1\rangle}{\sqrt2}\right)$$
$$=\frac{1+\lambda}{2}|0\rangle+\frac{1-\lambda}{2}|1\rangle.$$
The probability of 0 is the amplitude times its conjugate:
$$P(0)=\left|\frac{1+e^{2\pi i\phi}}2\right|^2=\frac14(1+e^{2\pi i\phi})(1+e^{-2\pi i\phi})$$
$$=\frac14(2+e^{2\pi i\phi}+e^{-2\pi i\phi})=\frac14(2+2\cos(2\pi\phi))$$
$$=\frac12(1+\cos(2\pi\phi))=\cos^2(\pi\phi).$$
The last equality follows from $\cos(2a)=2\cos^2a-1$. Similarly
$$P(1)=\frac12(1-\cos(2\pi\phi))=\sin^2(\pi\phi).$$
Check that $P(0)+P(1)=1$. The eigenstate $|u\rangle$ remains unchanged, so it does not alter these probabilities.

| $\phi$ | $\lambda$ | $P(0)$ | $P(1)$ |
|---:|---|---:|---:|
|0|1|1|0|
|1/8|$e^\lbrace i\pi/4\rbrace $|$(2+\sqrt2)/4\approx0.8536$|0.1464|
|1/4|$i$|1/2|1/2|
|1/2|−1|0|1|
|3/4|$-i$|1/2|1/2|

For $\phi=1/8$, compute $P(0)=(1+\cos(\pi/4))/2=(1+1/\sqrt2)/2\approx0.8536$. In 1000 independent preparations expect about 854 zeros, not exactly 854 every run. The observed fraction fluctuates; more repetitions reduce statistical uncertainty. The transcript suggests recovering the phase from the fraction of zeros; **important qualification:** $\cos^2(\pi\phi)=\cos^2(\pi(1-\phi))$, so this circuit alone cannot distinguish, for example, 1/4 from 3/4 even with infinitely many shots. Another measurement setting (e.g., Y basis, sensitive to sine) or additional information is needed. The one-bit circuit illustrates the mechanism, not an efficient complete arbitrary-precision method.

[Run the one-bit phase estimation experiment](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/one-bit-phase-estimation.html). Adjust the phase, step through $H\to CU\to H$, then sample repeated shots. Compare the theoretical and observed probabilities.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/one-bit-phase-estimation.html"
  title="One Bit Phase Estimation"
  minHeight={560}
/>

**Check Your Understanding:** What happens if $\phi=1/2$? Why do 1/4 and 3/4 give the same counts? Answers: output 1 deterministically; cosine-squared is symmetric about 1/2.

### 3.15 Where we are headed — multi-qubit QPE preview (supplementary)

The professor stops here and says the next lecture will combine the kicked-back phases using the QFT. The following preview is a teaching addition, not a claim that the full algorithm was covered in this session. It connects all the moving parts.

Use $t$ control qubits, each prepared in $|+\rangle$, and a target in the eigenstate $|u\rangle$. Let $M=2^t$ (a separate register dimension from the $N$ used earlier). On control bit $j$ apply controlled-$U^\lbrace 2^j\rbrace $. Since $k=\sum_j2^jk_j$, the joint control state becomes
$$\frac1{\sqrt M}\sum_{k=0}^{M-1}e^{2\pi i k\phi}|k\rangle.$$
Why? Each branch $|k\rangle$ applies $U^\lbrace 2^j\rbrace $ only where $k_j=1$, so total power is $\sum_j2^jk_j=k$. The target still factors as $|u\rangle$. If $\phi=m/M$ exactly, then $e^\lbrace 2\pi ik\phi\rbrace =e^\lbrace 2\pi ikm/M\rbrace $, the Fourier wave $|f_m\rangle$. Apply $F_M^\dagger$ to get $|m\rangle$. Measure $m$ and divide by $M$ to estimate $\phi$.

For $t=3$, $M=8$, $\phi=5/8$, the control phases are $\lambda=e^\lbrace 5\pi i/4\rbrace $, $\lambda^2=i$, $\lambda^4=-1$. In conventional output significance order (high bit first), the kickback state is
$$\frac{|0\rangle-|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+i|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+e^{5\pi i/4}|1\rangle}{\sqrt2}=|f_5\rangle.$$
Inverse QFT yields $|101\rangle=|5\rangle$. $5/8=0.625$. Forward instead would yield $|-5\bmod8\rangle=|3\rangle$, giving the wrong sign convention. For a non-exact phase, the inverse amplitudes are
$$a_y=\frac1M\sum_{k=0}^{M-1}e^{2\pi ik(\phi-y/M)},\qquad P(y)=|a_y|^2.$$
This is again the geometric sum. If $\phi=y/M$, every term is 1 and $a_y=1$. Otherwise the arrows partly cancel; nearby grid points usually have large probabilities. More control bits give finer spacing $1/M$, not absolute certainty for every phase. Example $t=3,\phi=0.3$ gives $M\phi=2.4$, so the peaks are near labels 2 and 3. Measuring 2 gives 0.25, measuring 3 gives 0.375. Repetitions/precision choices can improve an estimate.

[Preview multi-qubit QPE](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/qpe-preview.html). Compare an exact binary phase with a non-exact one. Observe the flat input probabilities and the concentrated inverse-QFT output. This is a conceptual ideal simulator; it does not implement Shor's modular arithmetic or real hardware noise.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/qpe-preview.html"
  title="Qpe Preview"
  minHeight={560}
/>

**Why teach these algorithms?** The professor relates period finding to factoring and the impact on cryptography. Shor's algorithm targets factoring (and related discrete-log problems) on a sufficiently capable fault-tolerant quantum computer. Post-quantum cryptography designs cryptosystems to resist quantum attacks; it does not mean every encryption system is broken. Quantum search (e.g., Grover's algorithm) is a distinct algorithmic use of interference; it is not generally a direct application of QFT. QPE itself also estimates eigenphases in suitable simulation problems. These clarifications distinguish the lecture's broad motivation from precise algorithmic claims.

## 4. Important formulas

| Formula | Meaning / when to use |
|---|---|
| $N=2^n$ | dimension of $n$ qubits |
| $\omega=e^\lbrace 2\pi i/N\rbrace $ | primitive root, one step around circle |
| $\omega^N=1$ | reduce exponents modulo $N$ |
| $\sum_\lbrace x=0\rbrace ^\lbrace N-1\rbrace \omega^\lbrace mx\rbrace =N$ if $N\mid m$, else 0 | cancellation/orthogonality |
| $(F_N)_\lbrace \gamma x\rbrace =\omega^\lbrace \gamma x\rbrace /\sqrt N$ | matrix entry / amplitude from basis input |
| $F_N^\dagger=F_N^\lbrace -1\rbrace $ | inverse via conjugate transpose |
| $\widehat\alpha_\gamma=\sum_x\omega^\lbrace -\gamma x\rbrace \alpha_x/\sqrt N$ | Fourier coefficient / inverse output |
| $F_N^2\vert x\rangle=\vert -x\bmod N\rangle$; $F_N^4=I$ | repeated QFT |
| $r\mapsto N/r$ | reciprocal output spacing for a periodic comb, $r\mid N$ |
| $b'_\gamma=\omega^\lbrace \gamma k\rbrace b_\gamma$ | shifting input by $k$ changes only phases |
| $R_k=\operatorname\lbrace diag\rbrace (1,e^\lbrace 2\pi i/2^k\rbrace )$ | phase gate; angle $360°/2^k$ |
| $F_N\vert x\rangle=\bigotimes_\lbrace j=0\rbrace ^\lbrace n-1\rbrace (\vert 0\rangle+e^\lbrace 2\pi ix/2^\lbrace j+1\rbrace \rbrace \vert 1\rangle)/\sqrt2$ | product factors in MSB-first output order |
| $G=n(n+1)/2$ | exact no-SWAP QFT gate count |
| $U\vert u\rangle=e^\lbrace 2\pi i\phi\rbrace \vert u\rangle$ | eigenphase definition |
| $U^m\vert u\rangle=e^\lbrace 2\pi im\phi\rbrace \vert u\rangle$ | power phase kickback |
| $P(0)=\cos^2(\pi\phi)$; $P(1)=\sin^2(\pi\phi)$ | one-bit H–CU–H test |
| $\phi=m/2^t$ | exact phase recovered by $t$-bit QPE (preview) |

## 5. Key concepts summary

- Simon's XOR hidden mask and ordinary modular period are related but different problems; choose the Fourier transform for the appropriate group.
- QFT is a unitary change from computational basis spikes to complex waves. The inverse extracts Fourier coefficients; measurement reads one sampled label.
- Interference makes period and relative phase observable. Input shifts only rotate phases in the Fourier output; exact periodic combs have reciprocal spacing.
- Factorizing basis-output amplitudes explains why QFT can be implemented with a small recursive network of Hadamards and controlled phases. Preserve bit order.
- A phase on an eigenstate alone is global; controlled-$U$ places it on a measurable branch. Powers of two create related phase patterns.
- One-bit phase estimation is exact for two promised phases, not for arbitrary phases. Multi-bit inverse QFT is the next idea.

## 6. Glossary

| Term | Simple meaning | Why it matters |
|---|---|---|
| Period | distance between repeating values | hidden structure to recover |
| XOR | bitwise addition mod 2 | Simon's symmetry |
| Modulo | remainder after division | cyclic labels / angles |
| Complex amplitude | complex coefficient of a ket | determines probability and interference |
| Relative phase | angle difference between amplitudes | affects interference |
| Global phase | common multiplier of whole state | unobservable on its own |
| Root of unity | unit complex number whose power is 1 | Fourier waves |
| Character | function taking group addition to complex multiplication | defines Fourier basis |
| Orthogonal | inner product zero | basis states distinguishable in principle |
| Unitary | preserves inner products, inverse is adjoint | reversible gate |
| Fourier basis | normalized phase waves | encodes frequency |
| QFT / IQFT | positive / negative exponent unitary transforms | prepare / analyze waves |
| Constructive interference | amplitudes add | creates peaks |
| Destructive interference | amplitudes cancel | removes unwanted outcomes |
| Tensor product | combination of state factors | efficient circuit derivation |
| LSB / MSB | least / most significant bit | correct output reading |
| Controlled phase | phase only on joint 11 branch | builds QFT phases |
| Eigenvector | state changed only by a scalar | stable target for kickback |
| Eigenvalue | that scalar | unknown phase in QPE |
| Phase kickback | controlled eigenvalue becomes relative phase | encodes unknown eigenphase |
| Binary fraction | sum of powers of 1/2 | specifies precision |
| Shot | one preparation and measurement | samples a probability distribution |
| QPE | estimates a unitary eigenphase | subroutine for order finding |
| FFT | classical fast Fourier transform | different output/cost from QFT |

## 7. Practice questions

Attempt these without the answer section, then compare your working. [Separate answer sheet](../practice/solutions.md).

1. Define $n$, $N$, $x$, $\gamma$, $\omega$ in the QFT formula. Represent label 6 on three qubits and give its one-hot vector.
2. For $N=8$, simplify $\omega^\lbrace 22\rbrace $ and $\omega^\lbrace 36\rbrace $; compute their angles modulo 360°.
3. Calculate $\sum_\lbrace k=0\rbrace ^\lbrace 3\rbrace i^\lbrace 2k\rbrace $ and explain why.
4. Build $F_4$'s column 3, showing each exponent and normalized amplitude.
5. MCQ: $F_4$ equals (A) $H\otimes H$, (B) a matrix with some imaginary entries, (C) $I$, (D) a nonunitary matrix. Explain.
6. Apply $F_8^2$ and $F_8^4$ to $|6\rangle$.
7. Apply $F_8$ to $(|0\rangle+|4\rangle)/\sqrt2$; show why odd outputs cancel.
8. Change the sign of the input in Q7. Compare before/after measurement probabilities.
9. For $N=16,r=4$, write the normalized periodic state and its QFT; repeat with offset 1.
10. A sample of 8 comes from a QFT comb with $N=16$. Does it prove $r=2$? Explain.
11. Find the matrix of $R_4$ and apply $CR_2$ to $(|00\rangle+|11\rangle)/\sqrt2$.
12. Expand the QFT product for $N=8,x=2$. Check the amplitude of output $\gamma=5$ by both formulas.
13. Trace the three-gate $F_4$ circuit for input 3 with correct output order.
14. List gates of $F_8$ in time order and count gates for $n=7$.
15. Why does a QFT of 20 qubits not return a classical list of 1,048,576 amplitudes?
16. For $N=3$ embedded in two qubits, prove the $F_3|0\rangle$ state is not separable.
17. What is the inverse of $R_3$? Why must gate order be reversed to invert a circuit?
18. Find the eigenpairs of $X$ and $S$. Why is $2$ impossible as a unitary eigenvalue?
19. Given $\phi=3/8$, compute the kickback phases for controlled-$U$, $U^2$, $U^4$.
20. Convert $0.1101_2$ to a decimal fraction. Find the fraction left after multiplying by 4.
21. In one-bit phase estimation with $\phi=1/3$, calculate $P(0)$ and $P(1)$. Expected zeros in 400 shots?
22. MCQ: With $\phi=1/4$ versus $3/4$, the H–CU–H test gives (A) different probabilities, (B) the same probabilities, (C) deterministic 0, (D) deterministic 1. Why?
23. Preview: for $t=4,\phi=11/16$, which label does inverse QFT give? What if forward QFT is used instead?
24. Application: list $7^x\bmod15$ for $x=0,1,2,3,4$ and find the period. Explain which part of Shor is motivated here and which remains for the next lecture.

## 8. Final revision notes

If you have limited time, reread §3.2 (matrix definition), §3.4 (period), §3.6–3.8 (product and circuit), and §3.12–3.14 (phase estimation). Then solve Q7, Q12, Q13, Q19 and Q21 above. [Quick revision sheet](../practice/quick-revision.md).

**Memory anchors:** root = rotation; wave = phase pattern; inverse = frequency reader; period $r$ gives spacing $N/r$; $H$ supplies the sign of the current bit and controlled rotations add smaller phase contributions; inverse QFT turns a phase wave into a readable label. Do not confuse the $n$ qubits with $N$ basis labels, the sign of the Fourier exponent, or the bit significance reversal.

## 9. Interactive learning index

All lessons are standalone HTML, with inline CSS, SVG and JavaScript, no external dependencies. Use the controls to pause, reset and step through each calculation.

| Lesson | What to observe |
|---|---|
| [Roots of unity](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/roots-of-unity.html) | angular steps and wrapping |
| [Periodic groups](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/periodic-groups.html) | hidden repeating colors |
| [Fourier matrix](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/fourier-matrix.html) | column selection and complex entries |
| [Spikes and waves](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/spikes-and-waves.html) | amplitude addition, cancellation, inverse |
| [Period to frequency](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/period-to-frequency.html) | spacing reciprocity and offsets |
| [Controlled phase](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/controlled-phase.html) | phase only on a controlled branch |
| [Tensor factorization](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/tensor-factorization.html) | choosing one term per factor |
| [QFT circuit](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/qft-circuit.html) | gate-by-gate state evolution and bit order |
| [Gate count](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/gate-count.html) | quadratic versus exponential scaling |
| [Phase kickback](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/phase-kickback.html) | phase on a control, not a classical bit |
| [Binary phase shifts](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/binary-phase-shifts.html) | powers and fractional binary digits |
| [One-bit phase estimation](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/one-bit-phase-estimation.html) | probability, shot sampling, ambiguity |
| [QPE preview](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-part-e/animations/qpe-preview.html) | exact and approximate phase recovery |

### Source clarifications

- The PDF includes many repeated progressive slide builds and handwritten pages. These are combined rather than duplicated. PDF pages 1–63 cover the QFT; the latter phase-estimation material comes from the transcript. The preview, extra practice, and selected explanatory examples are supplementary.
- Transcription slips (e.g. “root of infinity,” “phase feedback,” missing normalization, confusion over input/output bits, and the $F_4$ example's signs) were corrected using the displayed formulas and calculations. Simon's promise uses XOR, not integer addition. The phase values of general unitaries are unit-circle points, not necessarily finite roots of unity.
- The hand-drawn period/factoring motivation on pp. 33, 35 and 37 is interpreted as an introduction to modular order; the full factoring/QPE derivation was explicitly deferred. The extra factoring arithmetic is illustrative, not a replacement for that lecture.
- The professor's hardware remarks are qualitative; ideal gate counts and simulation results are not claims of present-day physical hardware performance.
