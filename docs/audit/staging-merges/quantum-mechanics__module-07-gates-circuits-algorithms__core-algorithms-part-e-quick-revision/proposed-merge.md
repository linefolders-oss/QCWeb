# Quick revision — Core Algorithms Part E

[Full notes](../notes/lecture-notes.md) · [Interactive homepage](../index.html)

## The big picture

A hidden period is a repeated pattern. Fourier analysis detects patterns by adding complex amplitudes; matching phases reinforce and mismatching phases cancel. A QFT is a unitary on $n$ qubits, not a classical list of $2^n$ numbers. The inverse QFT reads the Fourier basis into computational labels.

## QFT essentials

- $N=2^n$, $\omega=e^{2\pi i/N}$, $\omega^N=1$.
- $F_N|x\rangle=\frac1{\sqrt N}\sum_\gamma\omega^{x\gamma}|\gamma\rangle$. Inverse replaces exponent by negative.
- $F_2=H$; $F_4\ne H\otimes H$; $F_N^2|x\rangle=|-x\bmod N\rangle$, $F_N^4=I$.
- Two spikes at 0 and 4 in $N=8$: plus → even outputs, minus → odd; all four surviving probabilities 1/4.
- Exact periodic comb with $r\mid N$: input spacing $r$ → output spacing $N/r$. Shift input → change phases only.

## Circuit

Input $x_0$ LSB; output $\gamma_0$ MSB. For wire $x_j$ first apply $H$, then controlled $R_{j-l+1}$ from each lower bit $x_l$ ($l<j$); do highest input wire first. Phase gate $R_k$ has angle $360°/2^k$: Z 180°, S 90°, T 45°, R4 22.5°. Only $|11\rangle$ changes for a controlled phase. Gate count $n(n+1)/2$ (without swaps); 3, 6, 10 gates for 2, 3, 4 qubits. Invert by reversing gates and negating phase angles; $H$ is its own inverse.

## Phase estimation

$U|u\rangle=e^{2\pi i\phi}|u\rangle$, with $0\le\phi<1$. Eigenvalue has magnitude 1. Controlled-$U^m$ changes $|+\rangle|u\rangle$ to $(|0\rangle+e^{2\pi im\phi}|1\rangle)|u\rangle/\sqrt2$. $0.101_2=5/8$; multiply by 2 and discard integer turns to get $1/4$. H–CU–H yields $P(0)=\cos^2(\pi\phi)$ and $P(1)=\sin^2(\pi\phi)$. Exact bit for $\phi=0$ or 1/2. Ambiguous for general phases (e.g. 1/4 and 3/4).

**Next lecture preview:** $t$ control qubits + controlled powers produce $\sum_k e^{2\pi ik\phi}|k\rangle/\sqrt{2^t}$. For exact $\phi=m/2^t$, inverse QFT yields $m$. This is not a full factoring algorithm yet.


<!--
RECONCILIATION REQUIRED: Published MDX body differs from converted Linefolders source.
Review published-mdx.md and obsidian-historical.md in this folder before merging.
Do not drop website-only explanations, LessonEmbed blocks, or interactive components.
-->
