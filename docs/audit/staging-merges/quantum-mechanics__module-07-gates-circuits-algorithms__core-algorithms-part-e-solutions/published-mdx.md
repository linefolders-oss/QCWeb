---
title: "Core Algorithms (Part E) — solutions"
description: "Core Algorithms (Part E) — solutions"
sidebar:
  order: 6
---

# Worked solutions — Core Algorithms Part E

Return to [lecture notes](../notes/notes.md) after checking each answer. All indices start at zero.

1. $n$ is the qubit count; $N=2^n$ is dimension; $x$ is input label; $\gamma$ is output label; $\omega=e^\lbrace 2\pi i/N\rbrace $ is the primitive root. For 6, $6=4+2=110_2$, vector $(0,0,0,0,0,0,1,0)^T$.
2. $22=2\cdot8+6$ so $\omega^\lbrace 22\rbrace =\omega^6=e^\lbrace 3\pi i/2\rbrace =-i$ (270°). $36=4\cdot8+4$ so $\omega^\lbrace 36\rbrace =\omega^4=-1$ (180°).
3. $1+i^2+i^4+i^6=1-1+1-1=0$. The phase ratio −1 has fourth power 1 but is not 1, so the geometric sum vanishes.
4. $F_4$ column 3: exponents $0,3,6,9$ modulo 4 are $0,3,2,1$. Multiply each by the common factor $1/2$: $(1,-i,-1,i)^T/2$. Each squared magnitude is 1/4.
5. **B.** $F_4$ includes $\pm i/2$, whereas $H\otimes H$ includes only real entries. It is unitary by the orthonormal-column argument.
6. $F_8^2|6\rangle=|-6\bmod8\rangle=|2\rangle$. Applying $F_8^2$ again gives $|-2\bmod8\rangle=|6\rangle$. Therefore $F_8^4|6\rangle=|6\rangle$.
7. Each output amplitude is $(1+\omega^\lbrace 4\gamma\rbrace )/(\sqrt2\sqrt8)=(1+(-1)^\gamma)/4$. Even outputs get 1/2, odd outputs get 0. The state is $(|0\rangle+|2\rangle+|4\rangle+|6\rangle)/2$.
8. With minus, $(1-(-1)^\gamma)/4$ equals 0 for even and 1/2 for odd. Both inputs have probabilities 1/2 at 0 and 4; after QFT the plus has probability 1/4 at each even label, the minus at each odd label.
9. $M=16/4=4$. Input is $(|0\rangle+|4\rangle+|8\rangle+|12\rangle)/2$. The same four labels survive, each with amplitude 1/2. Offset 1 gives input $(|1\rangle+|5\rangle+|9\rangle+|13\rangle)/2$. Multiply the four surviving output amplitudes by $\omega^\lbrace \gamma\rbrace $ for $\gamma=0,4,8,12$; these factors are $1,i,-1,-i$. Output is $(|0\rangle+i|4\rangle-|8\rangle-i|12\rangle)/2$. Each probability still 1/4.
10. No. For $r=2$, spacing is 8 and peaks are 0,8. For $r=4$, spacing is 4 and peaks are 0,4,8,12. Both can give 8 (also other periods can). Repeated observations are needed.
11. $R_4=\operatorname\lbrace diag\rbrace (1,e^\lbrace i\pi/8\rbrace )$; angle 22.5°. $CR_2$ multiplies only $|11\rangle$ by $i$, resulting in $(|00\rangle+i|11\rangle)/\sqrt2$.
12. $x=2=010_2$. For $N=8$, factors' phases are $A=\omega^8=1$, $B=\omega^4=-1$, $C=\omega^2=i$. Product is $(|0\rangle+|1\rangle)\otimes(|0\rangle-|1\rangle)\otimes(|0\rangle+i|1\rangle)/\sqrt8$. Output 5 has bits 101, so choose A,1,C: phase $1\cdot1\cdot i=i$. Directly $\omega^\lbrace 5\cdot2\rbrace =\omega^\lbrace 10\rbrace =i$. Both amplitudes are $i/\sqrt8$. Expanded state is $(|0\rangle+i|1\rangle-|2\rangle-i|3\rangle+|4\rangle+i|5\rangle-|6\rangle-i|7\rangle)/\sqrt8$.
13. Input 3 means $x_1=x_0=1$. $H$ on $x_1$ gives $|-\rangle$; $CR_2$ from $x_0=1$ changes its $|1\rangle$ coefficient from −1 to −i. $H$ on $x_0$ gives $|-\rangle$. Read $x_0$ wire first (MSB output): $(|0\rangle-|1\rangle)\otimes(|0\rangle-i|1\rangle)/2=(|00\rangle-i|01\rangle-|10\rangle+i|11\rangle)/2$.
14. $H(x_2)$, $CR_2(x_1,x_2)$, $CR_3(x_0,x_2)$, $H(x_1)$, $CR_2(x_0,x_1)$, $H(x_0)$. For $n=7$, 7 Hadamards and $7\cdot6/2=21$ controlled phases, total 28 excluding swaps.
15. A quantum register has $2^\lbrace 20\rbrace =1,048,576$ amplitudes but a computational-basis measurement returns one 20-bit label sampled according to squared magnitudes. It does not list the amplitudes, nor their phases. Repeated state preparation and other measurements would be needed to reconstruct a general state.
16. The coefficient matrix of a product state has determinant $a_0b_0a_1b_1-a_0b_1a_1b_0=0$. For $F_3|0\rangle=(1,1,1,0)^T/\sqrt3$, determinant is $(1/\sqrt3)\cdot0-(1/\sqrt3)^2=-1/3$. Nonzero means entangled.
17. $R_3^\dagger=\operatorname\lbrace diag\rbrace (1,e^\lbrace -i\pi/4\rbrace )$. If the forward applies A then B, the matrix is BA. Inverse applies $B^\dagger$ first then $A^\dagger$, so $A^\dagger B^\dagger BA=A^\dagger A=I$.
18. $X|+\rangle=|+\rangle$, $X|-\rangle=-|-\rangle$. $S|0\rangle=|0\rangle$, $S|1\rangle=i|1\rangle$. For unitary $U$, $\|Uu\|=\|u\|$; if eigenvalue were 2, $\|2u\|=2\|u\|$, a contradiction for nonzero $u$.
19. $\phi=3/8$ gives $e^\lbrace 3\pi i/4\rbrace =(-1+i)/\sqrt2$. Double gives $2\phi=3/4$, eigenvalue $-i$. Quadruple gives $4\phi=1.5\equiv1/2$ and eigenvalue −1. In each case the control is $(|0\rangle+\lambda^m|1\rangle)/\sqrt2$ and target unchanged.
20. $0.1101_2=1/2+1/4+0/8+1/16=13/16=0.8125$. Multiply by 4: $13/4=3.25=11.01_2$. Drop the integer part, leaving $0.01_2=1/4$.
21. $P(0)=\cos^2(\pi/3)=(1/2)^2=1/4$, $P(1)=3/4$. Expect $400/4=100$ zeros, but actual samples fluctuate.
22. **B.** $\cos^2(\pi/4)=\cos^2(3\pi/4)=1/2$. The sign of the cosine is lost when squared. Other measurements are needed to resolve the ambiguity.
23. $M=2^4=16$, $M\phi=11$. Inverse QFT gives $|11\rangle=|1011\rangle$; estimate $11/16$. Forward gives $|-11\bmod16\rangle=|5\rangle=|0101\rangle$.
24. Sequence $1,7,4,13,1$; period 4. The lecture motivates using Fourier interference to learn periodicity and begins eigenphase estimation. Full phase-estimation circuit and modular-arithmetic reduction in Shor are later material; the supplementary example in §3.1 shows how a favorable period can give 3 and 5 by gcd.
