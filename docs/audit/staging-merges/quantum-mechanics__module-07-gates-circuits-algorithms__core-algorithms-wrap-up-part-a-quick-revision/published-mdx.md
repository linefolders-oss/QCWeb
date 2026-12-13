---
title: "Core Algorithms Wrap-up Part A — quick revision"
description: "Core Algorithms Wrap-up Part A — quick revision"
sidebar:
  order: 8
---

# Quick revision — Quantum Phase Estimation

## Core flow

1. U has eigenvector u with eigenvalue $e^\lbrace 2\pi i\varphi\rbrace $.
2. H on t control qubits, $T=2^t$.
3. Controlled powers $U^\lbrace 2^j\rbrace $, j=0,...,t−1. Result $T^\lbrace -1/2\rbrace \sum_y e^\lbrace 2\pi i\varphi y\rbrace |y\rangle\otimes|u\rangle$.
4. Inverse QFT then measure k. Report $k/T$.

## Examples to memorize through understanding

- $\varphi=5/8$: phases from U, U², U⁴ are $e^\lbrace 5\pi i/4\rbrace ,i,-1$. IQFT returns 101 with certainty.
- $\varphi=1/3,t=4$: k=5 has probability about 0.685; k=6 about 0.172.
- Exact phase: one spike. Inexact phase: multiple outcomes, nearest at least $4/\pi^2$.
- Hadamard test: $P(0)=\cos^2(\pi\varphi)$, sine quadrature with S† gives $(1+\sin 2\pi\varphi)/2$.
- Confidence: $p=\lceil\log_2(2+1/(2\eta))\rceil$, total t=n+p. Error criterion is circular distance at most $2^\lbrace -n\rbrace $.
- Cost: t blocks, $2^t-1$ repeated calls. Direct powered circuits may be cheaper. IQFT O(t²).
- Arbitrary target: mixture with weights $|c_j|^2$. Exactly resolved phases project onto corresponding eigenspace.
- SWAP test: $P(0)=(1+|\langle\alpha|\beta\rangle|^2)/2$. Identical states always zero; orthogonal states give 50/50; |0⟩ and |+⟩ give 75% zero.
- Energy phase: $\varphi=-E\tau/(2\pi)\pmod1$; watch phase wrap.
- Modular multiplication: invertible iff coprime; 3 mod 16 has order 4; 6 mod 18 has no inverse.

## Avoid these mistakes

Phase 1/2 means 180°, not 90°. Do not confuse $t$ with $T=2^t$, or phase k/T with integer k. Keep the bit reversal convention consistent. Never interpret the nearest-outcome bound as a guarantee that every sample is right. Never assume a non-eigenvector always collapses to a unique eigenvector. SWAP test estimates squared overlap, not the signed or complex inner product.
