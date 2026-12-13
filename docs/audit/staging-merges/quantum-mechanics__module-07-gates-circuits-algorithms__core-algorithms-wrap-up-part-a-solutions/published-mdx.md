---
title: "Core Algorithms Wrap-up Part A — solutions"
description: "Core Algorithms Wrap-up Part A — solutions"
sidebar:
  order: 9
---

# Worked answers — Wrap-up A

Return to [lecture notes](../notes/notes.md).

1. The kickback state has amplitudes of equal magnitude $1/\sqrt T$, so all direct Z-basis outcomes have probability $1/T$. Inverse QFT combines phases; if $\varphi=k/T$, the result is $|k\rangle$ rather than a uniform distribution.
2. $X(1,-1)^T/\sqrt2=(-1,1)^T/\sqrt2=-(1,-1)^T/\sqrt2$.
3. No. $\|Uu\|=\|u\|$ but $\|2iu\|=2\|u\|$; the eigenvector is nonzero, so contradiction.
4. $-i=e^\lbrace 3\pi i/2\rbrace =e^\lbrace 2\pi i(3/4)\rbrace $, so phase 3/4.
5. The permutation shifts coordinates to $(z^2,1,z)^T/\sqrt3=z^\lbrace -1\rbrace (1,z,z^2)^T/\sqrt3$, using $z^3=1$. The phase is 2/3.
6. $1/2+1/4+1/16=13/16$. Four times is $13/4=3+1/4$; fractional part 1/4.
7. U gives $e^\lbrace 2\pi i3/8\rbrace =(-1+i)/\sqrt2$. $U^2$ gives $e^\lbrace 2\pi i6/8\rbrace =-i$. $U^4$ gives $e^\lbrace 2\pi i12/8\rbrace =e^\lbrace 2\pi i/2\rbrace =-1$.
8. Final H gives $(1+e^\lbrace i\theta\rbrace )/2$ on zero. Multiply by conjugate: $(2+2\cos\theta)/4=\cos^2(\pi\varphi)$. At 1/6, $\cos^2(\pi/6)=3/4$.
9. C. In the cosine test both yield P(0)=1/2. The sine test yields P(0)=1 for 1/4 and 0 for 3/4.
10. $U^2$ kicks back $e^\lbrace 2\pi i(1/2)\rbrace =-1$; H reads last bit 1. U gives i; multiply by −i to cancel it. The coefficient becomes +1 and H reads first bit 0. Output 01 means 1/4.
11. In MSB-first order take the $z^4$ term, $z^2$ term, and 1 term. Coefficient is $z^6/\sqrt8=e^\lbrace 2\pi i6\varphi\rbrace /\sqrt8$.
12. $T=16$, $k=T\varphi=7$. Output 0111 with probability 1. Divide by 16.
13. $T=8$, $T\varphi=8/3=2.667$, nearest k=3; estimate $3/8=0.375$. This is most likely but not certain.
14. $\delta=0.3-1/4=0.05$. $P(1)=\sin^2(4\pi\delta)/(16\sin^2(\pi\delta))=\sin^2(0.2\pi)/(16\sin^2(0.05\pi))\approx0.8824$.
15. Nearest k gives $|\delta|\le1/(2T)$. Using $|\sin(\pi T\delta)|\ge2T|\delta|$ and $|\sin(\pi\delta)|\le\pi|\delta|$, substitute into the sine-ratio probability to get $4/\pi^2$. If $\delta=0$, probability is 1.
16. $\eta=0.01$, p=$\lceil\log_2(52)\rceil=6$, so total $t=8+6=14$ controls.
17. Ten powered blocks; $1+2+4+\cdots+512=2^\lbrace 10\rbrace -1=1023$ repeated controlled-U calls. The IQFT requires 55 H and controlled-phase gates, excluding swaps.
18. X phase 0 on plus and 1/2 on minus. Outcome 0 has probability 0.3 and leaves plus; outcome 1 has probability 0.7 and leaves minus.
19. Both eigenvectors yield identical control readout. The measurement projects onto their shared eigenspace; the original superposition within it survives.
20. $|10\rangle=(|s\rangle-|a\rangle)/\sqrt2$. Control 0 leaves $|s\rangle$ with probability 1/2. Control 1 leaves $-|a\rangle$ (same physical state as $|a\rangle$) with probability 1/2.
21. Inner product is $\sqrt3/2$. Squared overlap is 3/4. P(0)=$(1+3/4)/2=7/8$.
22. Observed fraction 0.62. Overlap squared estimate $2(0.62)-1=0.24$.
23. $\varphi=-2(\pi/2)/(2\pi)=-1/2\equiv1/2\pmod1$. Energy is defined modulo $2\pi/\tau=4$ by this evolution, so knowing an energy interval is necessary to identify the correct branch.
24. $11\cdot3=33=2\cdot16+1$. Inverse of 5 is 11 since $55\equiv1\pmod\lbrace 18\rbrace $. If $6x\equiv1$, multiply by 6 to get $36x\equiv6$, impossible since $36\equiv0$.
25. C. Starting with 1, successive powers are 3,9,11,1. The first return is fourth power.
26. Primality returns a yes/no result; factoring returns divisors. QPE estimates eigenphases of modular multiplication; these contain information about the order, which can be used with classical continued fractions and GCD calculations. Full factoring procedure is for the next lecture.
