---
title: "Core Algorithms Wrap-up Part A"
description: "QPE circuit, precision, and modular arithmetic tools."
sidebar:
  order: 7
---

import LessonEmbed from '../../../../components/LessonEmbed.astro';

# Core Algorithms Wrap-up — Part A
## Quantum Phase Estimation, the SWAP Test and the Road to Shor's Algorithm

Based on Prof. Amit Kumar's Quantum Algorithms 4 lecture (IIT Delhi). Page references below mean physical slide-deck pages, not the repeated slide numbers. The spoken lecture determines the teaching order; optional proofs and examples from the slides are inserted at the corresponding topics. Supplementary explanations are marked where they extend the lecture.

## 1. Introduction: what are we actually trying to find?

Last time we learned the Quantum Fourier Transform (QFT). It turns an ordinary basis state into a wave of complex amplitudes. Today we use that idea backwards: **given a hidden rotation, build a wave that contains the rotation and use inverse QFT to read it.** This procedure is quantum phase estimation (QPE).

Imagine a clock with no visible hands, but with a mechanism that advances by an unknown fraction of a turn each time you press a button. If you could compare its motion after one, two, four and eight presses, you could work out the hidden fraction. QPE does something related with quantum amplitudes. The clock analogy is not literal: we cannot directly see the quantum phase. Controlled gates and interference make it observable.

Why care? Hidden cycles occur in modular multiplication (the foundation of Shor's factoring algorithm). Energy eigenvalues of molecules also become phases under time evolution. Other algorithms use phase estimation for amplitudes and linear systems. This lecture teaches the shared tool, not yet the full factoring algorithm.

**Learning route:** QFT recap → eigenvalues and cycles → controlled powers → binary fractions → one and two bits → full QPE → approximate phases → input superpositions → SWAP test → energy and modular arithmetic.

## 2. Prerequisites: a small mathematical toolbox

### 2.1 Kets, amplitudes and probabilities

A ket $|\psi\rangle$ describes a quantum state. A one-qubit state is $\alpha|0\rangle+\beta|1\rangle$, or the column vector $(\alpha,\beta)^T$. The numbers $\alpha,\beta$ are amplitudes, not probabilities. To obtain probabilities, take the squared absolute value.

If $z=a+ib$, then $z^*=a-ib$ and $|z|^2=z^*z=(a-ib)(a+ib)=a^2+b^2$ because $i^2=-1$ and the cross terms cancel. For instance $|(1+i)/2|^2=1/4+1/4=1/2$.

A normalized state has total probability one:
$$\langle\psi|\psi\rangle=(\alpha^*,\beta^*)\begin{pmatrix}\alpha\\\beta\end{pmatrix}=\alpha^*\alpha+\beta^*\beta=|\alpha|^2+|\beta|^2=1.$$
The bra is the conjugate transpose of the ket. For two states the inner product $\langle a|b\rangle$ multiplies corresponding amplitudes, conjugating the first, and sums them. Orthogonal means inner product zero; orthonormal means orthogonal and each has length one.

### 2.2 Phase, radians and the unit circle

Euler's formula $e^\lbrace i\theta\rbrace =\cos\theta+i\sin\theta$ says a complex number of length one can be drawn as an arrow making angle $\theta$ with the positive real axis. One complete turn is $2\pi$ radians or 360 degrees. We use $\varphi$ in **turns**, so $\theta=2\pi\varphi$.

| Phase $\varphi$ | Degrees | $e^\lbrace 2\pi i\varphi\rbrace $ |
|---|---:|---|
| 0 | 0 | 1 |
| 1/8 | 45 | $(1+i)/\sqrt2$ |
| 1/4 | 90 | $i$ |
| 1/2 | 180 | $-1$ |
| 3/4 | 270 | $-i$ |
| 1 | 360 | 1 |

Integer turns change nothing: $e^\lbrace 2\pi i(2.71)\rbrace =e^\lbrace 2\pi i\cdot2\rbrace e^\lbrace 2\pi i\cdot0.71\rbrace =e^\lbrace 2\pi i\cdot0.71\rbrace $. We can always choose $0\le\varphi<1$. In contrast, $\varphi$ itself need not be a rational number. General unitary eigenvalues are unit-circle points, not necessarily roots of unity.

### 2.3 The gates we will use
$$X=\begin{pmatrix}0&1\\1&0\end{pmatrix},\quad H=\frac1{\sqrt2}\begin{pmatrix}1&1\\1&-1\end{pmatrix},\quad R_k=\begin{pmatrix}1&0\\0&e^{2\pi i/2^k}\end{pmatrix}.$$
$X(a,b)^T=(0a+1b,1a+0b)^T=(b,a)^T$. $H(a,b)^T=((a+b)/\sqrt2,(a-b)/\sqrt2)^T$. Thus $H|0\rangle=|+\rangle$, $H|1\rangle=|-\rangle$, where $|\pm\rangle=(|0\rangle\pm|1\rangle)/\sqrt2$. Applying H twice returns the input, as the new first component is $((a+b)+(a-b))/2=a$ and the second is $((a+b)-(a-b))/2=b$.

$R_1=Z$, $R_2=S$, $R_3=T$ (the gate T, not the register size T used later). They add 180°, 90°, 45° to the $|1\rangle$ amplitude respectively. The adjoint $R_k^\dagger$ uses the negative angle; $S^\dagger=\mathrm\lbrace diag\rbrace (1,-i)$. A controlled gate acts as identity if the control is 0 and as the specified operation if it is 1. If the control is in superposition, apply this rule to each term, not by measuring the control.

### 2.4 Tensor products and binary indices

For $a|0\rangle+b|1\rangle$ and $c|0\rangle+d|1\rangle$, the combined state is
$$ac|00\rangle+ad|01\rangle+bc|10\rangle+bd|11\rangle.$$
Multiply each amplitude of the first by each of the second: $(a,b)^T\otimes(c,d)^T=(ac,ad,bc,bd)^T$. For $|+\rangle\otimes|1\rangle$, the four coefficients are $0,1/\sqrt2,0,1/\sqrt2$. Three qubits give eight entries. In ordinary numerical notation $|y_2y_1y_0\rangle$, $y=4y_2+2y_1+y_0$. The least significant bit is $y_0$.

**Check Your Understanding:** Why is the length of $i$ one? What is $H|-\rangle$? What decimal number is $110_2$? Answers: $0^2+1^2=1$ for its squared length; $|1\rangle$; $4+2=6$.

## 3. Main lecture content

### 3.1 Recap: QFT as a wave maker and inverse QFT as a wave reader

The professor begins by recalling the previous lecture. Use $N=2^n$ for a register of $n$ qubits and $\omega=e^\lbrace 2\pi i/N\rbrace $. The QFT is
$$F_N|x\rangle=\frac1{\sqrt N}\sum_{y=0}^{N-1}\omega^{xy}|y\rangle=\frac1{\sqrt N}\sum_{y=0}^{N-1}e^{2\pi ixy/N}|y\rangle=|f_x\rangle.$$
Here $x$ labels an input basis state and $y$ labels every possible output. $\sum$ is a compact way of writing repeated addition. For $N=4,x=1$, the powers of $i$ are $1,i,-1,-i$, so the output is $(|0\rangle+i|1\rangle-|2\rangle-i|3\rangle)/2$. Every term has probability $1/4$, yet the phase pattern distinguishes this state from the transform of $|0\rangle$ (all four amplitudes $+1/2$).

The inverse $F_N^\dagger$ has entries $e^\lbrace -2\pi ixy/N\rbrace /\sqrt N$; it reverses the transformation. To check this, the amplitude of $|k\rangle$ after applying it to $|f_x\rangle$ is
$$\frac1N\sum_{y=0}^{N-1}e^{2\pi i(x-k)y/N}.$$
For $x=k$ every factor is 1, so the sum is $N/N=1$. Otherwise $q=e^\lbrace 2\pi i(x-k)/N\rbrace \ne1$, $q^N=1$ and the sum is $(1-q^N)/(1-q)=0$. The phases cancel. Thus $F_N^\dagger|f_x\rangle=|x\rangle$.

This uses the course's positive-exponent forward transform. The inverse uses negative exponents. A circuit takes $n(n+1)/2$ H and controlled-phase gates, plus bit-reversal swaps if required. Classical FFT transforms an explicit length-$N$ array in $O(N\log N)$ arithmetic steps. The quantum circuit is only $O(n^2)$ gates, but it does not output a classical list of $N$ coefficients. Reading a single state gives one sample. In QPE the sample is precisely the information we want.

**Common mistake:** Saying that $n$ qubits store $2^n$ freely readable numbers. They have $2^n$ amplitudes; measurement does not reveal that list.

**Check Your Understanding:** Which transform reads a positive-exponent wave? How many basis states do 4 qubits have? What is the no-SWAP gate count for 4 qubits? Answers: inverse QFT; 16; $4+3+2+1=10$.

### 3.2 Why eigenvalues? A hidden cycle as a concrete example

The lecture starts with an example of two disjoint three-element cycles (PDF pp. 9–11). Think of six numbered seats. Every time the operation U is applied, everyone moves one seat forward in their own group:
$$0\to1\to2\to0,\qquad 3\to4\to5\to3.$$
If the coordinates of a vector are $(a,b,c,d,e,f)^T$, after U they are $(c,a,b,f,d,e)^T$. We can see this because the old coordinate at 2 moves to 0, the old coordinate at 0 moves to 1, and so on. The squared length before and after is the same sum of six squared magnitudes. U is a permutation matrix, hence unitary. A unitary satisfies $U^\dagger U=I$ and preserves inner products and lengths.

An eigenvector $|u\rangle$ is a nonzero vector satisfying $U|u\rangle=\lambda|u\rangle$. It is special because U changes only its overall multiplier, not its ray in complex vector space. Since U is unitary,
$$\|u\|=\|Uu\|=\|\lambda u\|=|\lambda|\|u\|.$$
Divide by the nonzero length: $|\lambda|=1$. Therefore $\lambda=e^\lbrace 2\pi i\varphi\rbrace $. The phase is the fraction of a turn.

**Example:** $X|+\rangle=|+\rangle$, since exchanging the equal coefficients does nothing. $X|-\rangle=( -|0\rangle+|1\rangle)/\sqrt2=-|-\rangle$. Thus $|+\rangle$ and $|-\rangle$ are eigenvectors with phases 0 and 1/2. Similarly Z has phases 0,1/2; S has 0,1/4; T has 0,1/8, with eigenvectors $|0\rangle,|1\rangle$.

**Construct the cycle eigenvector step by step.** Let $\theta=2\pi/3=120^\circ$, $z=e^\lbrace i\theta\rbrace $, so $z^3=1$. For the forward cycle $0\to1\to2\to0$ choose
$$|u\rangle=\frac1{\sqrt3}(|0\rangle+z|1\rangle+z^2|2\rangle).$$
After applying U:
$$U|u\rangle=\frac1{\sqrt3}(|1\rangle+z|2\rangle+z^2|0\rangle).$$
Reorder the kets and factor $z^\lbrace -1\rbrace =z^2$:
$$U|u\rangle=\frac1{\sqrt3}(z^2|0\rangle+|1\rangle+z|2\rangle)=z^{-1}\frac{|0\rangle+z|1\rangle+z^2|2\rangle}{\sqrt3}=z^{-1}|u\rangle.$$
So the eigenphase is $2/3$, not $1/3$ for this choice of vector. To obtain phase $1/3$, use $(|0\rangle+z^\lbrace -1\rbrace |1\rangle+z^\lbrace -2\rbrace |2\rangle)/\sqrt3$ instead. The other eigenvector $(|0\rangle+|1\rangle+|2\rangle)/\sqrt3$ has eigenphase 0. The three phases are $0,1/3,2/3$. The same holds for the second cycle. **Correction:** the spoken explanation mixes the sign of the eigenvalue; the result depends on the direction and the sign of the coefficients. Both nontrivial phases reveal the cycle length 3.

More generally, a cycle $a_0\to a_1\to\cdots\to a_\lbrace r-1\rbrace \to a_0$ has eigenvectors
$$|u_s\rangle=\frac1{\sqrt r}\sum_{j=0}^{r-1}e^{-2\pi i sj/r}|a_j\rangle,$$
with eigenvalues $e^\lbrace 2\pi i s/r\rbrace $. To see why, replace $j$ by $l-1$ modulo r after shifting the ket: $e^\lbrace -2\pi i s(l-1)/r\rbrace =e^\lbrace 2\pi i s/r\rbrace e^\lbrace -2\pi i sl/r\rbrace $, so the common factor comes out. This general formula is a supplementary derivation of the professor's cycle example. A phase such as $2/4=1/2$ can reveal only a divisor of r; one sample need not recover the entire period.

**Modular multiplication preview:** Start at 3 and repeatedly multiply by 3 modulo 16. $3\cdot3=9$, $9\cdot3=27=16+11$, $11\cdot3=33=32+1$, $1\cdot3=3$. Thus $3\to9\to11\to1\to3$, length 4. The transcript says 17 after 33; that is not the reduced remainder. Modular multiplication by 3 is a permutation since 3 and 16 are coprime. This is the bridge between cycles and Shor, not yet a full factorization demonstration (16 is even and trivial to factor).

[Open cycle and eigenphase explorer](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/cycle-eigenphases.html). Watch coordinates shift and the eigenvalue multiply the whole eigenvector. Try cycle lengths 3 and 4.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/cycle-eigenphases.html"
  title="Cycle Eigenphases"
  minHeight={560}
/>

**Check Your Understanding:** Why cannot a unitary have eigenvalue 2? What are the possible phases for a four-cycle? Answers: it would double a nonzero vector's length; 0,1/4,1/2,3/4.

### 3.3 Phase kickback revisited: why the controlled gate is essential

The slides (pp. 1–8) connect this to the Boolean oracle from earlier lectures. Recall $U_f|x\rangle|y\rangle=|x\rangle X^\lbrace f(x)\rbrace |y\rangle$. If $f(x)=0$, nothing happens to the target. If $f(x)=1$, X acts. With target $|-\rangle$ we have $X|-\rangle=-|-\rangle$, so
$$U_f|x\rangle|-\rangle=(-1)^{f(x)}|x\rangle|-\rangle.$$
The sign attaches to the branch labelled x. In a superposition of x's, it is a relative sign; Deutsch and Bernstein–Vazirani exploit that sign.

Generalize X to any U. Suppose $U|u\rangle=e^\lbrace 2\pi i\varphi\rbrace |u\rangle$. Applying U to this eigenvector alone gives a global phase: every measurement probability remains the same because $|e^\lbrace 2\pi i\varphi\rbrace \alpha|^2=|\alpha|^2$. To make it visible, prepare a reference branch where U is not applied.

Start with control $|0\rangle$ and target $|u\rangle$. H on the control gives
$$\frac{|0\rangle+|1\rangle}{\sqrt2}\otimes|u\rangle=\frac{|0\rangle|u\rangle+|1\rangle|u\rangle}{\sqrt2}.$$
Apply controlled-U. In the first term the target stays unchanged; in the second term apply U:
$$\frac{|0\rangle|u\rangle+|1\rangle U|u\rangle}{\sqrt2}=\frac{|0\rangle|u\rangle+e^{2\pi i\varphi}|1\rangle|u\rangle}{\sqrt2}=\frac{|0\rangle+e^{2\pi i\varphi}|1\rangle}{\sqrt2}\otimes|u\rangle.$$
The target is still $|u\rangle$. The control's $|1\rangle$ amplitude received the eigenvalue relative to its $|0\rangle$ amplitude. This is phase kickback. Both control measurement probabilities are still 1/2 in the Z basis before interference.

Example: $U=S$, $|u\rangle=|1\rangle$. $S|1\rangle=i|1\rangle$. The control becomes $(|0\rangle+i|1\rangle)/\sqrt2$, and the target remains $|1\rangle$. The phase is $1/4$.

**Important subtlety:** U and $e^\lbrace i\eta\rbrace U$ have indistinguishable action on an isolated system, but their controlled versions differ by the relative phase on the control=1 branch. QPE assumes the controlled operations are available with the specified phase convention.

![Phase kickback circuit](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/images/kickback.svg)

[Open phase kickback animation](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/phase-kickback.html). Change phase and see the difference between global and relative phase before the final H.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/phase-kickback.html"
  title="Phase Kickback"
  minHeight={560}
/>

**Check Your Understanding:** If U has eigenvalue $-1$, which control state results from kickback? Why can't U alone reveal this sign? Answers: $|-\rangle$; the sign multiplies the entire state and disappears in squared magnitudes.

### 3.4 The phase-estimation problem and controlled powers

**Given:** a circuit U, its controlled powers $U,U^2,U^4,\ldots,U^\lbrace 2^\lbrace t-1\rbrace \rbrace $, and a target eigenstate $|u\rangle$ (later we relax that condition). **Find:** an estimate of the unknown phase $\varphi$ to t binary digits, ideally with high probability.

Why powers? If $U|u\rangle=\lambda|u\rangle$ then
$$U^2|u\rangle=U(U|u\rangle)=U(\lambda|u\rangle)=\lambda U|u\rangle=\lambda^2|u\rangle.$$
Apply the same reasoning repeatedly: $U^m|u\rangle=\lambda^m|u\rangle=e^\lbrace 2\pi i m\varphi\rbrace |u\rangle$. A controlled-$U^m$ transfers $m\varphi$ to the control. U twice is not the same as doubling a matrix's entries.

How to construct controlled-U? If U is a known sequence of gates $G_1,\ldots,G_m$, control each gate on the same control qubit, preserving order and global-phase convention. Controlled-X is CNOT; controlled-CNOT is Toffoli. A black-box implementation of the powers may require $2^j$ repetitions of controlled-U. Sometimes powers have short circuits of their own. For $U=\operatorname\lbrace diag\rbrace (1,e^\lbrace i\theta\rbrace )$, multiplying the diagonal matrix by itself gives $U^2=\operatorname\lbrace diag\rbrace (1,e^\lbrace 2i\theta\rbrace )$; $U^4$ is a rotation by $4\theta$. No need to build four copies of the gate if a direct rotation is available.

For modular multiplication $U|x\rangle=|Ax\bmod M\rangle$ (with $\gcd(A,M)=1$ and a reversible extension outside the valid residues), $U^\lbrace 2^j\rbrace $ multiplies by $A^\lbrace 2^j\rbrace \bmod M$. Repeated squaring computes these constants classically. Example modulo 16: $3^2=9$, $3^4=81\bmod16=1$. This is why the power cost in Shor can be far smaller than blindly repeating U.

### 3.5 Binary fractions: why powers of two matter

In decimal, $0.57=5/10+7/100$. In binary, $0.\varphi_1\varphi_2\varphi_3\ldots=\varphi_1/2+\varphi_2/4+\varphi_3/8+\cdots$, where each digit is 0 or 1. So $0.101_2=1/2+0/4+1/8=5/8=0.625$. Another lecture example: $0.1101_2=1/2+1/4+0/8+1/16=13/16$.

Multiply by 2: $2\varphi=\varphi_1+\varphi_2/2+\varphi_3/4+\cdots$. The first digit is now an integer. In $e^\lbrace 2\pi i2\varphi\rbrace $ it contributes factor $e^\lbrace 2\pi i\varphi_1\rbrace =1$. Thus the fractional part starts at $\varphi_2$. Multiplying by 4 discards the first two digits from the phase, and so on. The digits have not vanished from the original number; they no longer affect this particular eigenvalue.

| Operation for $\varphi=5/8$ | Multiply | Fractional part | Eigenvalue |
|---|---|---|---|
| U | $5/8$ | $0.101_2$ | $e^\lbrace 5\pi i/4\rbrace $ |
| $U^2$ | $10/8=1+2/8$ | $0.01_2$ | $i$ |
| $U^4$ | $20/8=2+4/8$ | $0.1_2$ | $-1$ |
| $U^8$ | 5 | 0 | 1 |

If the phase has exactly three binary digits, the largest power $U^4$ gives a pure sign determined by the last digit. This is the reason to decode the least significant fractional digit first. If there are more digits, the pure-sign claim no longer holds exactly.

[Open binary fraction and controlled powers animation](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/binary-powers.html). Select a numerator and bit length, then double the phase repeatedly. Watch the binary point and rotating arrow.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/binary-powers.html"
  title="Binary Powers"
  minHeight={560}
/>

**Check Your Understanding:** Convert $0.011_2$ to a fraction. What is the fractional part after multiplying by four? Why not use $U^3$ instead of $U^4$ to discard two bits? Answers: $3/8$; $1/2$; only the power of two shifts the binary point by exactly two positions.

### 3.6 One bit: the simplest phase-estimation circuit

Assume $\varphi$ is either 0 or 1/2, i.e. $\varphi=\varphi_1/2$. Then $e^\lbrace 2\pi i\varphi\rbrace =e^\lbrace \pi i\varphi_1\rbrace =(-1)^\lbrace \varphi_1\rbrace $. The phase kickback circuit makes $|+\rangle$ for $\varphi_1=0$ or $|-\rangle$ for $\varphi_1=1$. Apply another H:
$$H\frac{|0\rangle+(-1)^{\varphi_1}|1\rangle}{\sqrt2}=\frac{(1+(-1)^{\varphi_1})|0\rangle+(1-(-1)^{\varphi_1})|1\rangle}{2}.$$
If the sign is +1, the coefficients are $(2/2,0/2)=(1,0)$. If the sign is −1 they are $(0/2,2/2)=(0,1)$. The output is $|\varphi_1\rangle$ with certainty. Read k=0 or 1, then divide by 2. The professor emphasizes this is a general version of earlier ±1 interference algorithms; $F_2=H=F_2^\dagger$.

### 3.7 The Hadamard test: arbitrary phase (slides pp. 24–26)

What if $\varphi$ is not exactly 0 or 1/2? The same circuit produces, with $\theta=2\pi\varphi$,
$$H\frac{|0\rangle+e^{i\theta}|1\rangle}{\sqrt2}=\frac{1+e^{i\theta}}2|0\rangle+\frac{1-e^{i\theta}}2|1\rangle.$$
Derive $P(0)$ rather than memorizing it:
$$\begin{aligned}P(0)&=\left|\frac{1+e^{i\theta}}2\right|^2\\&=\frac{(1+e^{i\theta})(1+e^{-i\theta})}{4}\\&=\frac{2+e^{i\theta}+e^{-i\theta}}4\\&=\frac{2+2\cos\theta}{4}\\&=\frac{1+\cos(2\pi\varphi)}2=\cos^2(\pi\varphi).\end{aligned}$$
We used $e^\lbrace i\theta\rbrace e^\lbrace -i\theta\rbrace =1$ and $1+\cos 2a=2\cos^2a$. Similarly $P(1)=(1-\cos\theta)/2=\sin^2(\pi\varphi)$. Their sum is one.

| $\varphi$ | P(0) | P(1) |
|---|---:|---:|
| 0 | 1 | 0 |
| 1/4 | 1/2 | 1/2 |
| 1/3 | 1/4 | 3/4 |
| 1/2 | 0 | 1 |

At $\varphi=1/3$, $\cos(\pi/3)=1/2$, so $P(0)=(1/2)^2=1/4$. Repeat on newly prepared states; the fraction of zeros estimates P(0). For R independent runs the sample fraction has standard deviation $\sqrt\lbrace P(0)(1-P(0))/R\rbrace $, at most $1/(2\sqrt R)$. Therefore estimating a probability to error scale $\epsilon$ typically requires $O(1/\epsilon^2)$ shots. This scaling also applies to phase recovery with both quadratures and suitable estimation; a single cosine test is ambiguous and locally ill-conditioned at its extrema.

**Ambiguity:** $\cos^2(\pi\varphi)=\cos^2(\pi(1-\varphi))$. E.g. 1/4 and 3/4 both give 1/2. Insert $S^\dagger$ before the final H; then $e^\lbrace i\theta\rbrace $ becomes $-ie^\lbrace i\theta\rbrace $ and $P(0)=(1+\sin\theta)/2$. Together the two tests estimate cosine and sine and identify the phase modulo one.

[Open Hadamard test experiment](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/hadamard-test.html). Compare 1/4 and 3/4, toggle the sine test, and measure repeatedly. Observe the random counts approach the theoretical probability.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/hadamard-test.html"
  title="Hadamard Test"
  minHeight={560}
/>

**Check Your Understanding:** What is P(0) for $\varphi=1/6$? Why repeat? How can we distinguish 1/4 from 3/4? Answers: 3/4; one sample is random; the sine test gives P(0)=1 and 0 respectively.

### 3.8 Two bits by hand: remove the known phase before reading the next digit

Suppose $\varphi=0.\varphi_1\varphi_2=\varphi_1/2+\varphi_2/4$. Prepare two controls $y_0,y_1$, using $U$ on $y_0$ and $U^2$ on $y_1$. The second control's relative phase is
$$e^{2\pi i\cdot2\varphi}=e^{2\pi i(\varphi_1+\varphi_2/2)}=1\cdot(-1)^{\varphi_2}.$$
H converts its sign to the computational bit $\varphi_2$. We can measure it. The first control has
$$e^{2\pi i\varphi}=e^{\pi i\varphi_1}e^{2\pi i\varphi_2/4}=(-1)^{\varphi_1}i^{\varphi_2}.$$
The sign we want is multiplied by an extra factor $i^\lbrace \varphi_2\rbrace $. Since we already know $\varphi_2$, multiply the $|1\rangle$ amplitude by $(-i)^\lbrace \varphi_2\rbrace $. This cancels it because $i(-i)=-i^2=1$. The remaining phase is $(-1)^\lbrace \varphi_1\rbrace $. H gives the first digit.

**Lecture example $\varphi=3/4=0.11_2$ (PDF pp. 27–31):**

1. $y_1$: $2\varphi=3/2=1+1/2$, so its state is $(|0\rangle-|1\rangle)/\sqrt2$. H yields $|1\rangle$. Last digit is 1.
2. $y_0$: $e^\lbrace 2\pi i(3/4)\rbrace =e^\lbrace 3\pi i/2\rbrace =-i$, so its state is $(|0\rangle-i|1\rangle)/\sqrt2$.
3. Since last digit is 1, apply $R_2^\dagger=S^\dagger=\operatorname\lbrace diag\rbrace (1,-i)$. The new coefficient of $|1\rangle$ is $(-i)(-i)=-1$.
4. H gives $|1\rangle$. First digit is 1. Read 11, i.e. $k=3$, and divide by 4 to obtain 3/4.

What if last digit is 0? No corrective phase is needed. The principle extends to three bits: read the third with $U^4$, remove its 90° contribution from the $U^2$ control, then read the second. Remove the 90° contribution of the second and the 45° contribution of the third from the U control, then read the first.

### 3.9 Two bits coherently: this is inverse QFT

Instead of measuring the second control immediately and using a classical if-statement, leave its computed bit in a qubit. Use it as the control for $R_2^\dagger$ on the first. Then apply H to the first. This is exactly the two-qubit inverse QFT circuit in the slide p. 31. The negative phase rotations undo the phase offsets; the Hadamards turn corrected signs into bits.

For the general inverse QFT, reverse the forward gate sequence and adjoint each gate. $H^\dagger=H$; the inverse phase gate is $R_k^\dagger$. The coherent circuit can handle superposed phases too. The lecturer uses top wire y0 (weight 1) at input, but reads the swap-free output top-to-bottom most significant bit first. In standard numerical ket notation, write the final bit string most significant first; if physical wires retain little-endian numbering, include the final swaps or explicitly reverse the readout. Do not both swap and reverse.

[Open bit-by-bit inverse QFT decoder](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/bit-decoder.html). Try 0.11 and 0.101. Follow the phase of each control and see the negative rotation remove previously decoded digits.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/bit-decoder.html"
  title="Bit Decoder"
  minHeight={560}
/>

**Check Your Understanding:** For $\varphi=1/4=0.01_2$, what is the last digit? Which phase is removed from the first control? Answers: 1; multiply i by −i to get 1, yielding first digit 0.

### 3.10 The full phase-estimation circuit: build the wave

This is the central observation of the lecture (PDF pp. 32–42). We use t control qubits and an additional target register, which can contain one or many qubits. Define $T=2^t$; capital T denotes the number of possible control outcomes, not the T gate. Prepare the controls in $|0\rangle^\lbrace \otimes t\rbrace $ and target in $|u\rangle$. H on every control creates
$$\frac1{\sqrt T}\sum_{y=0}^{T-1}|y\rangle\otimes|u\rangle.$$
Apply controlled-$U^\lbrace 2^j\rbrace $ using control $y_j$, for $j=0,1,\ldots,t-1$. In a branch with integer $y=\sum_j2^j y_j$, exactly the powers selected by its 1 bits act. Their product is $U^y$, so it contributes eigenvalue $e^\lbrace 2\pi i\varphi y\rbrace $. The target factors out and the control register is
$$|w_\varphi\rangle=\frac1{\sqrt T}\sum_{y=0}^{T-1}e^{2\pi i\varphi y}|y\rangle.$$
To understand why, explicitly write the three-qubit product in **numerical MSB-first order** $y_2y_1y_0$. Let $z=e^\lbrace 2\pi i\varphi\rbrace $. Then
$$\frac{|0\rangle+z^4|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+z^2|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+z|1\rangle}{\sqrt2}.$$
Choose one term from each factor. Each chosen coefficient multiplies the others. The denominator is $(\sqrt2)^3=\sqrt8$. Here are all eight selections:

| Bits | Decimal y | Product of coefficients |
|---|---:|---|
| 000 | 0 | $1\cdot1\cdot1=1$ |
| 001 | 1 | $1\cdot1\cdot z=z$ |
| 010 | 2 | $1\cdot z^2\cdot1=z^2$ |
| 011 | 3 | $1\cdot z^2\cdot z=z^3$ |
| 100 | 4 | $z^4\cdot1\cdot1=z^4$ |
| 101 | 5 | $z^4\cdot1\cdot z=z^5$ |
| 110 | 6 | $z^4\cdot z^2\cdot1=z^6$ |
| 111 | 7 | $z^4\cdot z^2\cdot z=z^7$ |

For example, the professor picks 011 and 110. For 011 add the exponents $2+1=3$; for 110 add $4+2=6$. The complete result is
$$\frac1{\sqrt8}(|0\rangle+z|1\rangle+z^2|2\rangle+z^3|3\rangle+z^4|4\rangle+z^5|5\rangle+z^6|6\rangle+z^7|7\rangle).$$
All probabilities are $1/8$. Measuring now is useless for estimating the phase. The purpose of QFT is to convert the phase pattern into measurable probabilities.

**The key comparison:**
$$\begin{aligned}F_T|k\rangle&=\frac1{\sqrt T}\sum_y e^{2\pi i(k/T)y}|y\rangle,\\|w_\varphi\rangle&=\frac1{\sqrt T}\sum_y e^{2\pi i\varphi y}|y\rangle.\end{aligned}$$
They are identical if $\varphi=k/T$. Any t-bit binary fraction can be written like that: $0.\varphi_1\ldots\varphi_t=(2^\lbrace t-1\rbrace \varphi_1+\cdots+\varphi_t)/2^t$. The numerator is the ordinary binary integer k. Thus $|w_\varphi\rangle=F_T|k\rangle$. Apply $F_T^\dagger$ to cancel $F_T$ and get $|k\rangle$. Measure k and compute $\varphi=k/T$. Nothing about this requires us to know k when building the circuit.

![Three-bit phase estimation circuit](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/images/qpe-circuit.svg)

**Complete worked example: $\varphi=5/8$, t=3.** Let $U=\operatorname\lbrace diag\rbrace (1,e^\lbrace 2\pi i5/8\rbrace )$ and $|u\rangle=|1\rangle$. In a real problem the phase is unknown; here we choose a known value to verify the procedure.

- Control $y_0$ receives $e^\lbrace 2\pi i5/8\rbrace =(-1-i)/\sqrt2$.
- Control $y_1$ receives $e^\lbrace 2\pi i10/8\rbrace =e^\lbrace 2\pi i2/8\rbrace =i$.
- Control $y_2$ receives $e^\lbrace 2\pi i20/8\rbrace =e^\lbrace 2\pi i4/8\rbrace =-1$.

The control state is $|f_5\rangle$. Inverse QFT produces $|5\rangle=|101\rangle$ with probability one. Divide 5 by 8: 0.625. The first fractional digit contributes 1/2, second 0, third 1/8.

Another example from the spoken explanation: $\varphi=5/16$ with t=4 produces $|0101\rangle$. Do not drop the leading zero if you are writing four binary fractional digits. $\varphi=0.0101_2=1/4+1/16$.

[Open full QPE simulator](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/qpe-circuit.html). Choose a phase, adjust t, execute H, controlled powers, inverse QFT gates and sample the output. Notice the uniform probabilities before inverse QFT and the peak after it.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/qpe-circuit.html"
  title="Qpe Circuit"
  minHeight={560}
/>

**Check Your Understanding:** For t=3 and $\varphi=3/8$, what is k and its bit string? If t=4, how many controlled powers are used? Why is inverse QFT essential? Answers: 3 and 011; four (U through $U^8$); it reads the frequency encoded in relative phases rather than sampling a uniform distribution.

### 3.11 What if the phase is not exactly a t-bit fraction?

Usually the phase is not a multiple of $1/T$. Imagine a ruler with only marks at 0, 1/4, 1/2 and 3/4. The value 0.3 is between marks. QPE tends to report the nearest marks but has nonzero probability of other outcomes. This is inherent to finite precision, even without hardware noise.

After inverse QFT, the amplitude at k is obtained by taking the inner product with the k-th Fourier wave:
$$\begin{aligned}a_k&=\langle k|F_T^\dagger|w_\varphi\rangle\\&=\frac1{\sqrt T}\sum_y e^{2\pi i\varphi y}\langle k|F_T^\dagger|y\rangle\\&=\frac1T\sum_{y=0}^{T-1}e^{2\pi i(\varphi-k/T)y}.\end{aligned}$$
There are two factors $1/\sqrt T$, one from the prepared wave and one from inverse QFT, so their product is $1/T$. Probability is $P(k)=|a_k|^2$. It is the **sum of complex amplitudes first, squared magnitude second**. Squaring each term first would destroy the interference.

**Slide example (pp. 46–48):** $\varphi=0.3,t=2,T=4$. For k=1, $\delta=0.3-0.25=0.05$ and
$$a_1=\tfrac14[1+e^{i0.1\pi}+e^{i0.2\pi}+e^{i0.3\pi}].$$
Using cos and sin for each term gives real part $(1+0.951057+0.809017+0.587785)/4\approx0.836965$ and imaginary part $(0+0.309017+0.587785+0.809017)/4\approx0.426455$. Square and add: $P(1)\approx0.8824$. All outcomes:

| k | k/4 | P(k) (approx.) |
|---|---:|---:|
| 0 | 0 | 0.033 |
| 1 | 0.25 | 0.882 |
| 2 | 0.5 | 0.063 |
| 3 | 0.75 | 0.022 |

The best estimate 0.25 differs from 0.3 by 0.05, less than half a grid step $1/(2T)=0.125$. With t=3, the two nearby points are $2/8=0.25$ and $3/8=0.375$; the nearest is 2/8. More qubits make the grid finer, though a single run need not give the nearest point.

**Lecture example (p. 49):** $\varphi=1/3,t=4,T=16$. Since $16/3=5.333\ldots$, the nearest integer is 5. $P(5)\approx0.685$ and $P(6)\approx0.172$, totaling approximately 0.857. The estimates are $5/16=0.3125$ and $6/16=0.375$. Other outcomes are possible but less likely. On p. 45 with t=6, $\varphi=0.1$ gives k=6 with probability ≈0.57 and $\varphi=1/3$ gives k=21 with probability ≈0.68.

[Open precision and Fourier interference explorer](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/precision-interference.html). Choose t and phase, select one possible k, and watch the complex arrows add head-to-tail. Their resultant length determines P(k). Try exact 5/8 and inexact 1/3.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/precision-interference.html"
  title="Precision Interference"
  minHeight={560}
/>

### 3.12 Optional mathematical proof: why the nearest outcome has at least 40.5% probability

The lecturer skips this calculation in the live session but pp. 50–53 contain it. It is useful for understanding Shor later. Let k be the nearest integer to $T\varphi$, reducing modulo T if it equals T. Use the signed circular difference $\delta=\varphi-k/T$ modulo 1 chosen near zero. Then $|\delta|\le1/(2T)$. Set $q=e^\lbrace 2\pi i\delta\rbrace $. The sum $S=1+q+\cdots+q^\lbrace T-1\rbrace $ satisfies
$$qS=q+q^2+\cdots+q^T,\quad S-qS=1-q^T,\quad S=\frac{1-q^T}{1-q}$$
when $q\ne1$. For q=1 the sum is T and P(k)=1 directly. To convert complex magnitude to a sine, factor $1-e^\lbrace ix\rbrace =e^\lbrace ix/2\rbrace (e^\lbrace -ix/2\rbrace -e^\lbrace ix/2\rbrace )=-2ie^\lbrace ix/2\rbrace \sin(x/2)$. Taking magnitudes gives $2|\sin(x/2)|$. Substitute into the geometric sum:
$$|a_k|=\frac1T\frac{|\sin(\pi T\delta)|}{|\sin(\pi\delta)|},\qquad P(k)=\frac1{T^2}\frac{\sin^2(\pi T\delta)}{\sin^2(\pi\delta)}.$$
For $|x|\le\pi/2$, $|\sin x|\ge2|x|/\pi$ because the sine curve lies above the chord joining (0,0) and $(\pi/2,1)$ on the positive half, with symmetry for negative x. Also $|\sin x|\le|x|$. Therefore
$$|\sin(\pi T\delta)|\ge 2T|\delta|,\quad |\sin(\pi\delta)|\le\pi|\delta|.$$
Substitute the lower numerator and upper denominator:
$$P(k)\ge\frac1{T^2}\frac{4T^2\delta^2}{\pi^2\delta^2}=\frac4{\pi^2}\approx0.405285.$$
This is a guaranteed lower bound in the ideal circuit, not the probability of every outcome. If the true phase is halfway between two grid points, both can be nearly equally likely; if it is exactly on a point, success is 100%. Near phase 1 the nearest estimate can be 0, since 1 turn and 0 turns are equivalent.

**Check Your Understanding:** What makes the geometric sum vanish for the wrong integer when the phase is exact? Is 40.5% always the actual probability? Answers: $q^T=1$ with $q\ne1$; no, it is a lower bound.

### 3.13 Extra qubits buy confidence, not merely digits

The slides (pp. 54–60) distinguish desired accuracy n bits, extra control qubits p, and failure tolerance $\eta$. Set t=n+p and T=$2^t$. The goal is a circular phase error no larger than $2^\lbrace -n\rbrace $ with probability at least $1-\eta$. This is a distance guarantee, not a promise that every leading binary digit literally matches near rounding boundaries. Use the measured fine-grid estimate, and round for display if desired (rounding can introduce extra error, so assess the guarantee using the fine-grid estimate).

A sufficient textbook choice is
$$p=\left\lceil\log_2\left(2+\frac1{2\eta}\right)\right\rceil.$$
The ceiling rounds upward to an integer. For 90% confidence $\eta=0.1$: $2+1/0.2=7$, $\log_2 7\approx2.807$, so p=3. For 99%: $2+1/0.02=52$, p=6. For 99.9%: $2+1/0.002=502$, p=9. The slide's numerical worst-case successes for n=3 and p=0,1,2,3,4,5 are 0.82, 0.91, 0.95, 0.976, 0.988, 0.994 (rounded, depending on the chosen error window). The theoretical p is conservative, not the minimal p for every phase.

**Optional tail proof (pp. 57–60):** Define $d_k$ as the distance from k to $T\varphi$ on a circle of circumference T; choose $|\delta_k|=d_k/T\le1/2$. Bound $|\sin(\pi T\delta_k)|\le1$ and $|\sin(\pi\delta_k)|\ge2|\delta_k|$. For $d_k>0$,
$$|a_k|\le\frac1{2T|\delta_k|}=\frac1{2d_k},\qquad P(k)\le\frac1{4d_k^2}.$$
Start at the floor of $T\varphi$. For outcomes more than e integer steps away, the distances on either side are at least $e,e+1,\ldots$. Summing the bound on each side yields
$$P(\text{bad})\le2\sum_{m=e}^\infty\frac1{4m^2}=\frac12\sum_{m=e}^\infty\frac1{m^2}\le\frac12\int_{e-1}^\infty\frac{dx}{x^2}=\frac1{2(e-1)}.$$
The integral bound uses that $1/x^2$ decreases, so the area from m−1 to m bounds the corresponding term. The antiderivative is $-1/x$. Choose $e=2^p-1$; any outcome within e steps of the floor is within $2^p$ steps of the actual phase, because the floor differs from the actual value by less than one. Thus the error in phase is at most $2^p/T=2^\lbrace -n\rbrace $. Require $1/[2(2^p-2)]\le\eta$. Rearrange: $2^p-2\ge1/(2\eta)$, take log2, then ceiling. This proves the stated sufficient number. The tail argument uses e>1. Another strategy, when an estimate lies in a reliable local phase interval, is repeated independent runs with a median; handle the circular wrap carefully and require a majority-success probability above 1/2.

[Open confidence calculator](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/extra-qubits.html). Change the desired precision and failure probability; compare the theorem with the exact probability for a selected phase. This uses the fine-grid circular error criterion.

**Check Your Understanding:** For n=5 and 99% confidence, how many control qubits suffice by the theorem? Why not just add extra target qubits? Answers: $5+6=11$; the controls determine readout precision, not the target-register size.

### 3.14 How many uses of U does QPE need?

Distinguish the number of controlled-power *blocks* from the number of elementary calls to U. For t=3 there are three blocks, but using repetition they cost $1+2+4=7$ calls. General sum $1+2+4+\cdots+2^\lbrace t-1\rbrace =2^t-1$ (double the sum and subtract the original). If phase resolution is approximately $\epsilon=2^\lbrace -t\rbrace $, this is about $1/\epsilon$. The repeated Hadamard test uses about $1/\epsilon^2$ for the corresponding sampling accuracy with both quadratures. The QPE scaling at fixed confidence is often called Heisenberg scaling; the comparison is in ideal query cost, not a guaranteed hardware runtime.

For $\epsilon=10^\lbrace -6\rbrace $ the order-of-magnitude comparison from p. 61 is $10^\lbrace 12\rbrace $ versus $10^6$ calls. Inverse QFT costs only $O(t^2)$ gates. When each powered operation has an efficient direct circuit (e.g. modular multiplication by precomputed powers), the actual cost can be polynomial in t and the other problem parameters. The cost of preparing input states, implementing controlled powers, and handling noise is not magically zero.

[Open query-cost comparison](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/query-cost.html). Increase precision by one bit and observe the doubling in repeated-U cost and quadrupling in simple sampling cost.

### 3.15 What if the input is not an eigenvector?

This matters because knowing a cycle eigenvector may already require the unknown cycle length! Fortunately, the spectral theorem says a finite-dimensional unitary has an orthonormal eigenbasis $|u_j\rangle$, with eigenvalues $e^\lbrace 2\pi i\varphi_j\rbrace $. Eigenvalues can repeat; choose an orthonormal basis within each degenerate subspace. Any normalized state $|\psi\rangle$ can be written
$$|\psi\rangle=\sum_j c_j|u_j\rangle,\quad c_j=\langle u_j|\psi\rangle,\quad \sum_j|c_j|^2=1.$$
Why the coefficient formula? Multiply the expansion by $\langle u_l|$: only j=l survives since $\langle u_l|u_j\rangle=0$ for different basis vectors and 1 for the same. We do not have to calculate these coefficients to run QPE.

By linearity, if QPE maps $|0^t\rangle|u_j\rangle$ to $|w_j^\lbrace \rm out\rbrace \rangle|u_j\rangle$, then
$$|0^t\rangle\sum_jc_j|u_j\rangle\longrightarrow\sum_jc_j|w_j^{\rm out}\rangle|u_j\rangle.$$
For exactly representable distinct phases, $|w_j^\lbrace \rm out\rbrace \rangle=|k_j\rangle$, so measuring k gives phase $\varphi_j=k_j/T$ with probability $|c_j|^2$ and the target becomes $|u_j\rangle$. Example with $c_1=\sqrt\lbrace 0.8\rbrace $ and $c_2=\sqrt\lbrace 0.2\rbrace $: probabilities 0.8 and 0.2, not the amplitudes themselves. The phase is not their weighted average.

**Important qualification to the slide statement (p. 67):** For arbitrary phases, let $a_k(\varphi_j)$ denote the amplitude derived in §3.11. The unnormalized target after measuring k is $\sum_j c_j a_k(\varphi_j)|u_j\rangle$. Its squared length is
$$P(k)=\sum_j|c_j|^2|a_k(\varphi_j)|^2$$
because cross terms contain $\langle u_j|u_l\rangle=0$ when j≠l. Divide the target vector by $\sqrt\lbrace P(k)\rbrace $ to normalize. If different phases have overlapping readout distributions, the target can still be a superposition. If equal eigenphases are exactly resolved, the measurement projects onto their common eigenspace, not necessarily a unique vector. The phase sampling interpretation remains correct: a mixture of the individual outcome distributions with weights $|c_j|^2$.

For the three-cycle of §3.2, the basis input $|0\rangle=(|u_0\rangle+|u_1\rangle+|u_2\rangle)/\sqrt3$ because the sum of each set of nontrivial roots is zero. Its overlap weights are all 1/3. Thus preparing the simple basis state is enough to sample phases near 0, 1/3, 2/3, without constructing the eigenvectors first. This is a supplementary explanation of the earlier question about unknown eigenvectors.

### 3.16 Example: X on |0⟩

X has eigenbasis plus and minus. Add their expansions:
$$\frac{|+\rangle+|-\rangle}{\sqrt2}=\frac{(|0\rangle+|1\rangle)+(|0\rangle-|1\rangle)}2=|0\rangle.$$
Thus t=1 QPE reports k=0 ($\varphi=0$) with probability 1/2 and target plus, or k=1 ($\varphi=1/2$) with probability 1/2 and target minus.

Direct circuit check (slide p. 71):
$$|00\rangle\xrightarrow{H\otimes I}\frac{|00\rangle+|10\rangle}{\sqrt2}\xrightarrow{\text{CNOT}}\frac{|00\rangle+|11\rangle}{\sqrt2}$$
$$\xrightarrow{H\otimes I}\frac{|00\rangle+|10\rangle+|01\rangle-|11\rangle}{2}=\frac{|0\rangle|+\rangle+|1\rangle|-\rangle}{\sqrt2}.$$
The first qubit is the control. H–CNOT–H on the control performs a measurement of the target in the X eigenbasis, even though the physical measurement reads the control in Z. Notice target and control become entangled before measurement for this non-eigenvector input.

[Open eigenbasis sampling experiment](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/eigenbasis-sampling.html). Choose weights and phases, run QPE and inspect the probability distribution and conditional target weights. Compare exact and inexact phases.

**Check Your Understanding:** If the X input is $|-\rangle$, what is the output? If two eigenvectors share an eigenvalue, can QPE distinguish them using that phase alone? Answers: 1 with certainty; no.

### 3.17 SWAP: a two-qubit unitary with four eigenvectors

SWAP exchanges the two registers. In order 00,01,10,11 its matrix is
$$\operatorname{SWAP}=\begin{pmatrix}1&0&0&0\\0&0&1&0\\0&1&0&0\\0&0&0&1\end{pmatrix}.$$
Multiplying $(a,b,c,d)^T$ returns $(a,c,b,d)^T$ by selecting one component per row. Clearly $|00\rangle$ and $|11\rangle$ remain unchanged. Define $|s\rangle=(|01\rangle+|10\rangle)/\sqrt2$ and $|a\rangle=(|01\rangle-|10\rangle)/\sqrt2$. Applying SWAP sends $|s\rangle$ to itself, and sends $|a\rangle$ to $(|10\rangle-|01\rangle)/\sqrt2=-|a\rangle$. These states are orthogonal to each other and to 00,11; all are normalized. This gives an orthonormal eigenbasis with a three-dimensional symmetric (+1) subspace and one-dimensional antisymmetric (−1) subspace.

Input $|01\rangle=(|s\rangle+|a\rangle)/\sqrt2$. With t=1 the output control 0 or 1 occurs with probability 1/2 each. Conditional target states are $|s\rangle$ and $|a\rangle$. Both are entangled even though the original input was a product state. This is a concrete example of measurement preparing an eigenstate. A controlled-SWAP is the Fredkin gate: one control, two targets.

### 3.18 SWAP test: how similar are two quantum states?

The professor asks how to estimate alignment of two independently prepared qubits. An inner product measures overlap, but cannot simply be read from their amplitudes. We can use the phase-estimation circuit of SWAP with t=1.

Start with $|0\rangle|\alpha\rangle|\beta\rangle$. H on the control creates
$$\frac{|0\rangle|\alpha\rangle|\beta\rangle+|1\rangle|\alpha\rangle|\beta\rangle}{\sqrt2}.$$
Controlled-SWAP exchanges the target states only on the control=1 branch:
$$\frac{|0\rangle|\alpha\beta\rangle+|1\rangle|\beta\alpha\rangle}{\sqrt2}.$$
Final H gives, after collecting control kets,
$$\frac12|0\rangle(|\alpha\beta\rangle+|\beta\alpha\rangle)+\frac12|1\rangle(|\alpha\beta\rangle-|\beta\alpha\rangle).$$
The probability of control 0 is the squared length of its whole target vector, not one scalar amplitude. Write $A=|\alpha\beta\rangle,B=|\beta\alpha\rangle$:
$$\begin{aligned}P(0)&=\frac14(\langle A|+\langle B|)(|A\rangle+|B\rangle)\\&=\frac14(\langle A|A\rangle+\langle A|B\rangle+\langle B|A\rangle+\langle B|B\rangle)\\&=\frac14(1+|\langle\alpha|\beta\rangle|^2+|\langle\alpha|\beta\rangle|^2+1)\\&=\frac{1+|\langle\alpha|\beta\rangle|^2}{2}.\end{aligned}$$
Here $\langle A|B\rangle=\langle\alpha|\beta\rangle\langle\beta|\alpha\rangle=z z^*=|z|^2$. Similarly $P(1)=(1-|\langle\alpha|\beta\rangle|^2)/2$. Solve for overlap squared: $|\langle\alpha|\beta\rangle|^2=2P(0)-1$.

| Input pair | Overlap squared | P(0) |
|---|---:|---:|
| $|0\rangle,|0\rangle$ | 1 | 1 |
| $|0\rangle,|1\rangle$ | 0 | 1/2 |
| $|0\rangle,|+\rangle$ | 1/2 | 3/4 |
| $|+\rangle,|-\rangle$ | 0 | 1/2 |

For $|0\rangle$ and $|+\rangle$, multiply $(1,0)$ by $(1/\sqrt2,1/\sqrt2)^T$ to get $1/\sqrt2$. Squared gives 1/2, so P(0)=(1+1/2)/2=3/4. If 750 of 1000 fresh runs give 0, the observed overlap squared is $2(750/1000)-1=0.5$. Finite-shot estimates can fluctuate below zero; the true overlap squared cannot. The test does not measure the complex inner product itself or its sign, only magnitude squared. It also cannot distinguish states that differ only by global phase. One sample is not proof the states are equal.

For a general pair of qubits, write $|\alpha\rangle=a|0\rangle+b|1\rangle$ and $|\beta\rangle=c|0\rangle+d|1\rangle$. Then $A=(ac,ad,bc,bd)^T$ and $B=(ac,bc,ad,bd)^T$. The symmetric projection $(A+B)/2=(ac,(ad+bc)/2,(ad+bc)/2,bd)^T$. The antisymmetric projection $(A-B)/2=(0,(ad-bc)/2,(bc-ad)/2,0)^T$. Squaring the latter gives $P(1)=|ad-bc|^2/2$. This explicit expansion is another way to see why overlap affects the result.

![SWAP test circuit](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/images/swap-test.svg)

[Open SWAP test interactive laboratory](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/swap-test.html). Adjust both qubit states including relative phase, inspect the inner product and symmetric/antisymmetric components, and run repeated measurements.

<LessonEmbed
  src="/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/swap-test.html"
  title="Swap Test"
  minHeight={560}
/>

**Check Your Understanding:** If P(0)=0.9, what is overlap squared? If two states differ by global minus sign, what is P(0)? Does a 0 outcome guarantee equality? Answers: 0.8; 1; no.

### 3.19 Other applications: measuring energies and beyond

Slides pp. 78–83 give context not expanded in the live talk. A Hamiltonian H is a Hermitian matrix describing energy, not the Hadamard gate H despite the shared symbol. To avoid confusion here write $\mathcal H$. It has real eigenvalues $E_j$ and orthonormal eigenvectors $|u_j\rangle$:
$$\mathcal H=\sum_jE_j|u_j\rangle\langle u_j|,\quad \mathcal H|u_j\rangle=E_j|u_j\rangle.$$
Set $\hbar=1$ (natural units). Time evolution for duration $\tau$ is $U=e^\lbrace -i\mathcal H\tau\rbrace $. Using the exponential series $e^A=I+A+A^2/2!+\cdots$, applying U to an eigenvector replaces each $\mathcal H^m$ by $E_j^m$:
$$U|u_j\rangle=\left(1-iE_j\tau+\frac{(-iE_j\tau)^2}{2!}+\cdots\right)|u_j\rangle=e^{-iE_j\tau}|u_j\rangle.$$
Therefore $\varphi_j=-E_j\tau/(2\pi)\pmod1$. Recover energy by choosing the correct phase branch based on a known energy interval. Choose $\tau$ so the interval of interest has width smaller than $2\pi/\tau$; without this knowledge phase wrap can hide distinct energies. Example: $E=1$, $\tau=\pi/2$ gives $e^\lbrace -i\pi/2\rbrace =-i$, phase 3/4. On the signed branch −1/4, $E=-2\pi(-1/4)/(\pi/2)=1$.

Prepare a guess $|\psi\rangle$ with overlap $c_0=\langle u_0|\psi\rangle$ with ground state (lowest energy). A resolved QPE energy sample selects that eigenspace with weight $|c_0|^2$. It cannot guarantee a ground-state sample if the guess has zero overlap. Simulating $U^\lbrace 2^j\rbrace =e^\lbrace -i\mathcal H2^j\tau\rbrace $ often requires longer physical evolution; finer energy accuracy costs simulation time of order inverse error, under the ideal assumptions of the lecture.

[Open energy-to-phase explorer](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/energy-phase.html). Change the energy and duration, observe the phase wrapping, and sample two eigenenergies with an adjustable ground-state overlap.

Other applications named in the lecture: Shor's factoring and discrete logarithms (phase gives modular order); amplitude estimation and quantum counting (phase relates to a success probability; quadratic query improvement under suitable oracle assumptions); HHL linear systems (encode eigenvalues and use their reciprocals to apply an inverse to a state, under restrictions such as conditioning and input/output access). These are previews, not complete derivations in this lecture.

### 3.20 How today's algorithm connects to earlier ones

| Algorithm | Where the phase comes from | Readout |
|---|---|---|
| Deutsch | Boolean oracle with X eigenstate minus; sign depends on function | H |
| Deutsch–Jozsa | Phase pattern of Boolean function | H on all inputs |
| Bernstein–Vazirani | Sign $(-1)^\lbrace s\cdot x\rbrace $, each hidden bit contributes phase 0 or 1/2 | H on each input |
| Hadamard test | Controlled U, arbitrary eigenphase | H and repeated samples |
| QPE | Controlled $U^\lbrace 2^j\rbrace $ on each control | Inverse QFT |
| Shor (next lecture) | Modular multiplication eigenphases | Inverse QFT, continued fractions, classical checks |

The pattern is superpose → apply a query that encodes relative phases → interfere → measure. Phase estimation generalizes the ±1 case to arbitrary unitary eigenvalues. This does not imply every quantum algorithm uses QPE. It is a particularly powerful abstraction for this part of the course.

**Subroutine checklist (pp. 85–89):** controlled powers that are preferably cheap; an eigenvector or a guess with useful overlap; enough controls for resolution and confidence. For Shor the target can start in $|1\rangle$ and a typical register size is about $2\log_2 M$ controls (plus appropriate confidence overhead). Full order recovery is deferred.

### 3.21 Final lecture preview: modular arithmetic and why division can fail

The professor spends the final minutes introducing the number theory needed next time. Modulo M means keep the remainder after division by M. For example $17\bmod16=1$ because $17=16\cdot1+1$. In modulo 18 arithmetic:

- $15+13=28=18+10$, so result 10.
- $5\cdot7=35=18+17$, result 17.
- $6\cdot6=36=2\cdot18+0$, result 0.
- $7\cdot7=49=2\cdot18+13$, result 13.
- The additive inverse of 5 is 13 since $5+13=18\equiv0\pmod\lbrace 18\rbrace $.

Division is an inverse operation. Writing $4/3\pmod\lbrace 18\rbrace $ asks for an integer x with $3x\equiv4\pmod\lbrace 18\rbrace $. The left-hand side has possible remainders 0,3,6,9,12,15; 4 never appears. No solution. Similarly suppose 6 has a reciprocal x: $6x\equiv1$. Multiply by 6: $36x\equiv6$. But $36x\equiv0\pmod\lbrace 18\rbrace $, contradicting $0\not\equiv6$. This is why nonzero elements with zero products (zero divisors) obstruct division. If M is prime, every nonzero residue has a multiplicative inverse.

**Supplementary bridge to next lecture:** $\mathbb Z_M^*$ is the set of residues coprime to M with multiplication modulo M. An element a has an inverse iff $\gcd(a,M)=1$. To see sufficiency, Bézout's identity gives integers x,y such that $ax+My=1$, hence $ax\equiv1\pmod M$. Necessity: if $ax=1+kM$, every common divisor of a and M divides 1. For 18 the set is $\\lbrace 1,5,7,11,13,17\\rbrace $. Example $5\cdot11=55=3\cdot18+1$, so $5^\lbrace -1\rbrace =11$.

The Euclidean algorithm calculates the greatest common divisor using remainders: $\gcd(18,12)=\gcd(12,6)=\gcd(6,0)=6$. For 18 and 5, $18=3\cdot5+3$, $5=1\cdot3+2$, $3=1\cdot2+1$, $2=2\cdot1+0$, so gcd is 1. These are illustrative examples of the next lecture's tools, not a complete factoring proof.

The multiplicative order r is the smallest positive integer with $A^r\equiv1\pmod M$ when A is coprime to M. A cycle starting from |1⟩ has this length. As we saw earlier, $A=3,M=16$ has powers 1,3,9,11,1, so r=4. As a supplementary factoring hint, if r is even and $A^\lbrace r/2\rbrace \not\equiv-1\pmod M$, then $A^r-1=(A^\lbrace r/2\rbrace -1)(A^\lbrace r/2\rbrace +1)$ is divisible by M. GCDs with those two factors can give nontrivial divisors. The professor will develop the conditions and algorithm later.

Primality testing asks whether a number is prime; factorization asks for its actual divisors. The two tasks are not computationally equivalent just because trial division can do both. Classical primality testing has polynomial-time algorithms; no general polynomial-time classical integer-factorization algorithm is known. Shor supplies a quantum algorithm, assuming efficient fault-tolerant quantum operations. The lecture's specific “2 seconds” comment is illustrative, not a universal benchmark.

[Open modular arithmetic and cycles](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/modular-cycles.html). Test division mod 18, find inverses and observe when repeated multiplication returns to 1.

**Check Your Understanding:** Does 7 have an inverse modulo 18? Can 4/3 mod 18 be evaluated? What is the order of 3 mod 16? Answers: yes, $7\cdot13=91\equiv1$; no; 4.

## 4. Important formulas

| Formula | When to use it |
|---|---|
| $U|u\rangle=e^\lbrace 2\pi i\varphi\rbrace |u\rangle$ | Define eigenphase in turns |
| $U^\lbrace 2^j\rbrace |u\rangle=e^\lbrace 2\pi i2^j\varphi\rbrace |u\rangle$ | Controlled powers |
| $(|0\rangle+e^\lbrace 2\pi i\varphi\rbrace |1\rangle)/\sqrt2$ | Kickback control state |
| $P_H(0)=\cos^2(\pi\varphi)$ | Cosine Hadamard test |
| $P_\lbrace S^\dagger,H\rbrace (0)=(1+\sin 2\pi\varphi)/2$ | Sine test |
| $T=2^t$ | Number of outcomes for t controls |
| $|w_\varphi\rangle=T^\lbrace -1/2\rbrace \sum_y e^\lbrace 2\pi i\varphi y\rbrace |y\rangle$ | Before inverse QFT |
| $a_k=T^\lbrace -1\rbrace \sum_y e^\lbrace 2\pi i(\varphi-k/T)y\rbrace $ | Output amplitude |
| $P(k)=|a_k|^2$ | Measurement probability |
| $\hat\varphi=k/T$ | Phase estimate |
| $P(k_\lbrace \rm nearest\rbrace )\ge4/\pi^2$ | Ideal nearest-grid guarantee |
| $p=\lceil\log_2(2+1/(2\eta))\rceil$ | Extra qubits for failure tolerance eta |
| $2^t-1$ | Calls to U if powers implemented by repetition |
| $P(k)=\sum_j|c_j|^2|a_k(\varphi_j)|^2$ | General target input |
| $P_\lbrace \rm SWAP\rbrace (0)=(1+|\langle\alpha|\beta\rangle|^2)/2$ | State overlap test |
| $\varphi_j=-E_j\tau/(2\pi)\pmod1$ | Energies from time evolution |
| $\gcd(A,M)=1$ | Invertible modular multiplier |

## 5. Key concepts summary

The central idea is not to measure a phase directly. A controlled gate compares a branch that undergoes U with a branch that does not. Powers of U turn the eigenphase into a wave with progressively doubled phase increments. Inverse QFT adds those amplitudes coherently and concentrates measurement probability at the corresponding frequency. If the phase is exactly on the control-register grid, the outcome is deterministic. Otherwise the output is a distribution. Extra control bits improve resolution and confidence. Arbitrary input states sample a mixture of eigenphases, which makes phase estimation useful even when the eigenstate is not known. The SWAP test is one-bit QPE of SWAP, and modular permutation cycles set up the next lecture on factoring.

## 6. Glossary

| Term | Simple meaning | Why it matters |
|---|---|---|
| Eigenvector | Nonzero vector U multiplies by one complex number | Input for ideal phase kickback |
| Eigenvalue | That complex multiplier | Contains the phase |
| Unitary | Reversible, length-preserving quantum operation | Eigenvalues have unit magnitude |
| Global phase | Common multiplier of entire state | Not visible in isolated measurement |
| Relative phase | Difference of phases between amplitudes | Can change interference |
| Controlled U | U acts only when control branch is 1 | Makes eigenphase observable |
| Binary fraction | Sum of powers 1/2,1/4,… | Describes phase digits |
| QFT | Changes spikes to Fourier waves | Encodes frequency |
| Inverse QFT | Changes Fourier wave to spike | Reads phase |
| Register | Collection of qubits | Holds control digits or target state |
| Hadamard test | One-bit interference experiment | Estimates real/imaginary part |
| Geometric sum | Sum of successive powers of a number | Explains QPE peaks |
| Precision | Closeness of estimate to phase | Set by control-register size |
| Confidence | Chance of falling within desired error | Improved with extra qubits |
| Spectral theorem | Unitary has orthonormal eigenbasis | Explains arbitrary target input |
| Degenerate phase | Several eigenvectors share same phase | Cannot uniquely resolve those states |
| Fredkin | Controlled-SWAP | Core of overlap test |
| Hamiltonian | Energy operator | Energy encoded in unitary phase |
| Modulo | Remainder arithmetic | Modular cycles |
| Coprime | Greatest common divisor is 1 | Ensures modular inverse |
| Order | First positive power giving 1 modulo M | Key quantity in factoring |

## 7. Practice questions

Try these before opening [worked solutions](../practice/solutions.md).

1. Explain in your own words why QPE uses inverse QFT, not a direct measurement of the kickback state.
2. Show $X|-\rangle=-|-\rangle$ by matrix multiplication.
3. Can a unitary have eigenvalue $2i$? Prove your answer.
4. Compute the eigenphase of the eigenvalue $-i$.
5. For the forward three-cycle, compute U acting on $(1,z,z^2)^T/\sqrt3$ with $z=e^\lbrace 2\pi i/3\rbrace $.
6. Convert $0.1101_2$ to a rational number; compute its fractional part after multiplying by 4.
7. Calculate the phases received by controls U, $U^2$, $U^4$ for $\varphi=3/8$.
8. Derive P(0) for the Hadamard test; evaluate it for phase 1/6.
9. MCQ: which test distinguishes 1/4 from 3/4? A direct Z measurement before H, B cosine Hadamard test, C sine Hadamard test, D neither.
10. Decode $\varphi=0.01_2$ by hand using $U^2$, $R_2^\dagger$, U and H.
11. Expand the three-control product and identify the coefficient of $|110\rangle$.
12. For t=4 and phase 7/16, give the output integer, bit string and probability.
13. If t=3 and phase 1/3, predict the nearest k and estimate.
14. For t=2, phase 0.3, use the geometric sum to calculate P(1).
15. Derive the $4/\pi^2$ lower bound for the nearest integer.
16. Calculate extra controls for 99% confidence with n=8.
17. How many powered blocks and repeated U calls are needed for t=10?
18. Target $\sqrt\lbrace 0.3\rbrace |+\rangle+\sqrt\lbrace 0.7\rbrace |-\rangle$, U=X, t=1. Find probabilities and conditional states.
19. Explain why an exactly resolved degenerate phase need not leave a unique eigenvector.
20. For SWAP acting on $|10\rangle$, predict both outcomes and conditional targets (global phase irrelevant).
21. Compute SWAP-test P(0) for $|0\rangle$ and $(\sqrt3|0\rangle+|1\rangle)/2$.
22. If 620 of 1000 SWAP tests produce zero, estimate overlap squared.
23. In energy estimation with $\tau=\pi/2$, find the phase of E=2; why is branch information needed?
24. Calculate $11\cdot3\bmod16$, the inverse of 5 mod 18 and explain why 6 has no inverse mod 18.
25. MCQ: what is the multiplicative order of 3 mod 16? A 2, B 3, C 4, D 16.
26. Distinguish primality testing and factoring, and explain what QPE is expected to contribute to Shor.

## 8. Final revision notes

Remember three stages: H on all controls → controlled powers → inverse QFT → measure (measurement is readout). For exact phase 0.101 use three controls, prepare relative phases $e^\lbrace 5\pi i/4\rbrace ,i,-1$, obtain k=5, divide by 8. For an inexact phase use the probability distribution rather than a deterministic answer. For an arbitrary target use eigenbasis overlap probabilities. A SWAP test is a special one-bit QPE measuring symmetric versus antisymmetric weight. See [quick revision sheet](../practice/quick-revision.md).

## 9. Interactive learning index

1. [Cycle eigenphases](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/cycle-eigenphases.html) — Follow a cyclic permutation and see why its eigenvalues are roots of unity.
2. [Phase kickback](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/phase-kickback.html) — A control creates a reference branch: global phase becomes relative phase.
3. [Binary fractions and controlled powers](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/binary-powers.html) — Double the phase and discard whole turns. Read the last fractional digit first.
4. [Hadamard test and sampling](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/hadamard-test.html) — Read cosine or sine of the unknown phase using repeated independent trials.
5. [Decode exact phase digits](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/bit-decoder.html) — Read the easiest sign first, then cancel the known lower fractional digits.
6. [Full quantum phase estimation](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/qpe-circuit.html) — Simulate the control-register statevector gate by gate, including the inverse QFT. Target is an eigenstate.
7. [Fourier interference and finite precision](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/precision-interference.html) — Add complex phasors one at a time for a selected output k; compare all theoretical probabilities.
8. [Extra qubits and confidence](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/extra-qubits.html) — Compare the sufficient-qubit theorem with the exact circular-error probability for a selected phase.
9. [QPE query cost](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/query-cost.html) — Compare repeated controlled-U calls with ordinary independent Hadamard-test sampling.
10. [Eigenbasis sampling](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/eigenbasis-sampling.html) — A general target samples a mixture of eigenphases; inspect the conditional target weights.
11. [SWAP test laboratory](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/swap-test.html) — Change two normalized qubits, calculate their overlap and observe ancilla measurement.
12. [Energy estimation](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/energy-phase.html) — Convert energies to phases using time evolution. Observe phase wrap and sample a two-energy system.
13. [Modular arithmetic and cycles](/quantum-mechanics/module-07-gates-circuits-algorithms/core-algorithms-wrap-up-part-a/animations/modular-cycles.html) — Explore multiplication, division and repeated powers. Check whether the multiplier is invertible.

All interactive lessons run offline.
