---
title: "Core Algorithms (Part F)"
description: "Order finding, period finding, and Shor building blocks."
sidebar:
  order: 2
---

import LessonEmbed from '../../../../components/LessonEmbed.astro';

# Core Algorithms (Part F) — From RSA to Shor’s Order-Finding Problem

**Course:** Quantum Computing and AI, IIT Delhi  
**Professor:** Amit Kumar | **Lecture:** 5 December 2026  
**Source:** IIT Delhi *Core Algorithms Part F* lecture (spoken lecture and slides consolidated in these notes).

> **Learning goal:** Understand why finding the length of a repeating cycle can help us factor a large number, and why quantum phase estimation is useful for finding that cycle length. We will develop the mathematics slowly, using small numbers that you can calculate yourself.

## 1. Introduction

### 1.1 What are we trying to achieve?

Imagine being given the number 15 and asked to find two numbers greater than 1 whose product is 15. You can quickly answer 3 and 5. Now imagine being given a number with hundreds of decimal digits. Multiplying two known large numbers is easy for a computer, but recovering those two numbers from their product is a different problem. This is **integer factorization**.

RSA, a public-key cryptographic method, uses the fact that factoring a suitably chosen large product of primes is believed to be difficult for classical computers. Shor's algorithm approaches the problem differently. Instead of testing possible factors one by one, it transforms factoring into a problem about **repeating patterns**.

The professor emphasizes that most of the work in Shor's algorithm is classical mathematics. The hard missing piece is efficiently finding an order (a period), which quantum phase estimation can help solve. The two tools to remember from the previous lectures are the Hadamard transform and the quantum Fourier transform (QFT): they change the representation of information so that certain hidden patterns become observable.

![Roadmap: classical preparation, quantum order finding, classical factor extraction](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/images/shor-roadmap.svg)

### 1.2 How to study this lecture

Read the recap first, even if eigenvectors and phase estimation are not fresh in your mind. Work through the RSA example, then the number theory. Spend extra time on the order and factoring examples: these are the bridge between the classical and quantum parts. Open each interactive HTML file, predict the next result, then use Next Step to check your prediction. You do not need to memorize every theorem before moving forward.

**Scope:** The recording stops at a break, just as the professor is about to return to period finding and phase estimation in the next session. The supplied PDF ends at slide 19 (PDF page 60). The notes cover the supplied lecture; a short, clearly marked conceptual bridge explains how the phases encode a cycle, but the later full Shor circuit and continued-fraction algorithm are not presented as material taught in this recording.

## 2. Prerequisite concepts

### 2.1 Numbers, factors, primes and remainders

A **factor** of a positive integer is a positive integer that divides it without leaving a remainder. For 15 the factors are 1, 3, 5 and 15. A non-trivial factor is neither 1 nor the number itself. A prime number has exactly two positive factors, 1 and itself. For instance, 7 is prime but 15 is composite because $15=3\times5$.

Division can always be written as
$$a=qb+r,\qquad 0\le r<b.$$
Here $a$ is the number being divided, $b$ is the positive divisor, $q$ is the integer quotient, and $r$ is the remainder. For example, $17=3\times5+2$, so the remainder of 17 divided by 5 is 2. We write $17\bmod5=2$.

The **greatest common divisor**, or gcd, is the largest positive number that divides both numbers. For example, 12 has factors 1, 2, 3, 4, 6, 12; 18 has factors 1, 2, 3, 6, 9, 18. Their largest common factor is 6. If the gcd is 1, the numbers are called **coprime**. They do not have to be prime individually: 8 and 15 are coprime.

### 2.2 Powers and binary notation

An exponent counts repeated multiplication: $2^3=2\times2\times2=8$. The exponent zero gives $A^0=1$ for nonzero $A$. Exponents add when multiplying powers of the same base: $A^x A^y=A^\lbrace x+y\rbrace $ because there are $x+y$ factors of $A$. Squaring a power doubles its exponent: $(A^x)^2=A^\lbrace 2x\rbrace $.

A bit is 0 or 1. A binary number uses place values 1, 2, 4, 8, 16, … from right to left. Thus $(1101)_2=1\cdot8+1\cdot4+0\cdot2+1\cdot1=13$. Dividing a nonnegative integer by 2 and discarding its remainder removes the rightmost bit. This is why halving an exponent repeatedly is fast.

The number of bits in a positive integer $M$ is $\lfloor\log_2M\rfloor+1$. An $n$-bit number may be close to $2^n$ in value. An algorithm that tries every integer up to $M$ can therefore be exponentially slow in the length of the input, even if a single division is fast.

### 2.3 Qubits, matrices, complex phases and measurement

A qubit can be described by a column vector. Its computational basis consists of $|0\rangle=(1,0)^T$ and $|1\rangle=(0,1)^T$. With two qubits, there are four basis states, $|00\rangle,|01\rangle,|10\rangle,|11\rangle$. In general $n$ qubits have $T=2^n$ basis states. We can label them by decimal integers $0,\ldots,T-1$ without changing the states themselves.

A state is a weighted sum of basis vectors. For example, $|\psi\rangle=\frac35|0\rangle+\frac45|1\rangle$. The weights are amplitudes, and their squared magnitudes are probabilities: $|3/5|^2=9/25$ and $|4/5|^2=16/25$, which add to 1. For a complex amplitude $a+ib$, where $i^2=-1$, its conjugate is $a-ib$ and its magnitude squared is $(a+ib)(a-ib)=a^2+b^2$.

A unitary matrix $U$ represents a reversible, length-preserving quantum transformation. $U^\dagger$ means conjugate transpose and $U^\dagger U=I$, with $I$ the identity matrix. Thus
$$\langle Ux|Ux\rangle=\langle x|U^\dagger U|x\rangle=\langle x|I|x\rangle=\langle x|x\rangle.$$
An eigenvector is a nonzero vector whose direction in complex vector space is preserved up to multiplication by a scalar: $U|u\rangle=\lambda|u\rangle$. The scalar $\lambda$ is its eigenvalue. Because $U$ preserves length,
$$\|u\|=\|Uu\|=\|\lambda u\|=|\lambda|\|u\|.$$
Divide both sides by the nonzero $\|u\|$ to get $|\lambda|=1$. Every complex number of magnitude 1 lies on the unit circle and may be written as $e^\lbrace 2\pi i\varphi\rbrace =\cos(2\pi\varphi)+i\sin(2\pi\varphi)$, where $0\le\varphi<1$ is the phase expressed in turns. For example, $\varphi=1/4$ means a quarter-turn, $90^\circ$, and gives eigenvalue $i$. Phase is not the same as a measurement probability.

**Check Your Understanding:** (1) Why is 21 composite? (2) How many basis states are there for 4 qubits? (3) What is $|3+4i|^2$? Answers: $21=3\times7$; 16; 25.

## 3. Main lecture content (in teaching order)

### 3.1 Recap: quantum Fourier transform (QFT)

*Source: PDF pp. 1–2, 5; opening portion of the transcript.*

**Simple explanation.** A change of basis is like describing the same information in a new coordinate system. A Fourier transform describes data in terms of patterns of oscillation rather than just individual positions. The quantum version changes the basis of a quantum register. The professor's example of four qubits has 16 possible basis states, not four.

**Mathematical representation.** Let $T=2^n$ and $\omega=e^\lbrace 2\pi i/T\rbrace $. The QFT convention used here is
$$F_T|x\rangle=\frac1{\sqrt T}\sum_{y=0}^{T-1}\omega^{xy}|y\rangle=\frac1{\sqrt T}\sum_{y=0}^{T-1}e^{2\pi ixy/T}|y\rangle.$$
- $x$: the integer represented by the input basis state.
- $y$: the output basis-state label; the sum runs over all $T$ possible labels.
- $\omega$: a $T$-th root of unity, meaning $\omega^T=e^\lbrace 2\pi i\rbrace =1$.
- $1/\sqrt T$: the normalization factor. Each of the $T$ amplitudes has squared magnitude $1/T$, so the probabilities add to $T/T=1$.

**Example: two qubits, input $|01\rangle=|1\rangle$.** $T=4$ and $\omega=e^\lbrace 2\pi i/4\rbrace =i$. Calculate each power $i^\lbrace 1\cdot y\rbrace $:

| $y$ | Basis | Phase factor | Amplitude |
|---:|---|---|---|
| 0 | $\vert 00\rangle$ | $i^0=1$ | $1/2$ |
| 1 | $\vert 01\rangle$ | $i^1=i$ | $i/2$ |
| 2 | $\vert 10\rangle$ | $i^2=-1$ | $-1/2$ |
| 3 | $\vert 11\rangle$ | $i^3=-i$ | $-i/2$ |

Therefore
$$F_4|1\rangle=\tfrac12(|0\rangle+i|1\rangle-|2\rangle-i|3\rangle).$$
The four amplitudes have different phases but equal probabilities $1/4$. The QFT does not allow us to read all $T$ amplitudes from one measurement; its power comes from arranging interference to expose a useful property. The inverse QFT $F_T^\dagger$ undoes $F_T$; in its formula the sign in the exponential is negative.

**Interactive visualization — QFT phase wheel**

[Open QFT phase wheel](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/qft-phases.html)

**What to observe:** Change the input x and see how every output amplitude changes direction while its magnitude stays constant.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/qft-phases.html"
  title="QFT phase wheel"
  minHeight={560}
/>

**Check Your Understanding:** (1) Why is the normalization for 3 qubits $1/\sqrt8$? (2) What phases appear for $F_4|0\rangle$? Answers: eight amplitudes have probability $1/8$ each; all four phase factors are 1.

### 3.2 Recap: what phase estimation actually estimates

*Source: PDF pp. 2–5, including the professor's handwritten recap.*

**The problem:** Given a unitary operation $U$ and a state $|u\rangle$ with eigenvalue $e^\lbrace 2\pi i\varphi\rbrace $, estimate $\varphi$. You may know how to implement $U$ without knowing its eigenvalues. This is like knowing how a clock mechanism moves, but not knowing its exact rotation angle per tick.

We use two registers. The first has $t$ counting qubits, which provide $T=2^t$ possible labels. The second contains $|u\rangle$ and may have a different number of qubits. The professor often calls the counting width $n$; we use $t$ to distinguish it from the bit length of the integer being factored later.

**Step 1 — prepare the counting register.** Start with $|0\rangle^\lbrace \otimes t\rbrace |u\rangle$. Apply a Hadamard to each counting qubit. For two counting qubits,
$$H|0\rangle\otimes H|0\rangle=\frac{|0\rangle+|1\rangle}{\sqrt2}\otimes\frac{|0\rangle+|1\rangle}{\sqrt2}=\frac{|00\rangle+|01\rangle+|10\rangle+|11\rangle}{2}.$$
In general the state becomes $\frac1\lbrace \sqrt T\rbrace \sum_\lbrace y=0\rbrace ^\lbrace T-1\rbrace |y\rangle|u\rangle$.

**Step 2 — controlled powers of U.** A controlled-$U$ gate applies $U$ to the target only if the control is 1. Counting bit $j$ controls $U^\lbrace 2^j\rbrace $. For a binary label $y=\sum_j y_j2^j$, these gates apply $U^y$ to the target, because powers of the same matrix multiply by adding their exponents. For example, $y=5=(101)_2$ means applying $U^4$ and $U^1$, but not $U^2$.

Why does this generate a phase? Start from $U|u\rangle=\lambda|u\rangle$:
$$U^2|u\rangle=U(\lambda|u\rangle)=\lambda U|u\rangle=\lambda^2|u\rangle.$$
Repeating the argument gives $U^y|u\rangle=\lambda^y|u\rangle=e^\lbrace 2\pi i\varphi y\rbrace |u\rangle$. The target stays in the same eigenvector, but each counting component now has a different complex amplitude. This is phase kickback. The joint state is
$$\left(\frac1{\sqrt T}\sum_{y=0}^{T-1}e^{2\pi i\varphi y}|y\rangle\right)|u\rangle.$$
**Step 3 — inverse QFT.** If $\varphi=k/T$ for an integer $k$, the counting state is exactly $F_T|k\rangle$. Applying $F_T^\dagger$ gives $|k\rangle$. A measurement reads $k$, and dividing by $T$ recovers $\varphi$.

For example, let $t=3$ so $T=8$, and let $\varphi=3/8$. The counting state is $F_8|3\rangle$. After inverse QFT the register is $|011\rangle$. The binary value 011 is 3, so $\hat\varphi=3/8=0.375$. The measurement is exact in the ideal circuit.

**What if the phase does not fit?** Let $\varphi=0.30$ and $t=3$. The available grid points are $0,1/8,2/8,\ldots,7/8$. The nearest is $2/8=0.25$ (distance 0.05), not $3/8=0.375$ (distance 0.075). Phase is periodic, so distances are interpreted around a circle near 0 and 1. The most useful outcome is the nearest grid point. The probability of that nearest outcome is at least $4/\pi^2\approx0.405$ for ideal QPE. It is a lower bound, not a fixed 40% for every phase; for an exact grid phase the probability is 1.

For the curious learner, here is the reason for the probability peak. The inverse QFT amplitude of output $k$ is
$$a_k=\frac1T\sum_{y=0}^{T-1}e^{2\pi iy(\varphi-k/T)}.$$
The factor $1/T$ comes from multiplying the two $1/\sqrt T$ factors. Put $\delta=\varphi-k/T$. When $\delta=0$, each of the $T$ terms equals 1 and $a_k=1$. Otherwise, using the geometric series $1+z+\cdots+z^\lbrace T-1\rbrace =(1-z^T)/(1-z)$ with $z=e^\lbrace 2\pi i\delta\rbrace $ gives
$$P(k)=|a_k|^2=\frac{\sin^2(\pi T\delta)}{T^2\sin^2(\pi\delta)}.$$
This follows from $|1-e^\lbrace i\theta\rbrace |=2|\sin(\theta/2)|$, obtained by squaring the magnitude and using $2-2\cos\theta=4\sin^2(\theta/2)$. For the nearest grid point, $|T\delta|\le1/2$. The inequalities $|\sin(\pi T\delta)|\ge2T|\delta|$ and $|\sin(\pi\delta)|\le\pi|\delta|$ then give $P(k)\ge(2/\pi)^2$. The exact-grid case is handled by its limit 1. Other outcomes may occur because the rotating amplitudes do not cancel perfectly at every other label.

**Interactive visualization — Phase estimation probability explorer**

[Open Phase estimation probability explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/phase-estimation.html)

**What to observe:** Select an exact phase and then a non-exact phase. Increase counting qubits; watch the grid become finer and the peak move. Use Sample to simulate measurement.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/phase-estimation.html"
  title="Phase estimation probability explorer"
  minHeight={560}
/>

**Important:** Implementing the controlled powers efficiently is part of the problem. Merely assuming that $U^\lbrace 2^j\rbrace $ is easy would not establish an efficient algorithm.

**Check Your Understanding:** (1) With four counting qubits and $\varphi=5/16$, what is the output? (2) Does an arbitrary phase always produce the nearest grid point? Answers: $|0101\rangle$; no, that outcome has the stated probability lower bound.

### 3.3 What if the input is not an eigenvector?

*Source: PDF p. 3 and slide 2 recap.*

We may not know an eigenvector of $U$. Fortunately, a unitary matrix has an orthonormal eigenbasis, and any normalized input can be expressed as
$$|x\rangle=\alpha_1|u_1\rangle+\cdots+\alpha_L|u_L\rangle,\qquad \sum_{j=1}^L|\alpha_j|^2=1.$$
Here $|u_j\rangle$ are eigenvectors, $\alpha_j$ are their complex amplitudes, and $L$ is the number of components. Orthogonality makes the norm calculation simple: expanding $\langle x|x\rangle$ gives $\sum_\lbrace j,k\rbrace \alpha_j^*\alpha_k\langle u_j|u_k\rangle$. Terms with $j\ne k$ vanish, since the eigenvectors are orthogonal; those with $j=k$ equal $|\alpha_j|^2$. Hence the sum is 1.

Suppose $|x\rangle=\sqrt\lbrace 3/4\rbrace |u_1\rangle+\sqrt\lbrace 1/4\rbrace |u_2\rangle$, with phases $1/4$ and $1/2$. With two counting qubits both phases fit exactly. Linearity means QPE acts on each term:
$$|00\rangle|x\rangle\longrightarrow\sqrt{3/4}|01\rangle|u_1\rangle+\sqrt{1/4}|10\rangle|u_2\rangle.$$
Measurement yields $01$ with probability $3/4$, or $10$ with probability $1/4$. It does not average the two phases into one number. For non-exact phases, the distribution is a mixture of the corresponding QPE distributions. The weight $|\alpha_j|^2$ is the probability associated with eigencomponent $j$; conditional on that component, the nearest estimate has probability at least $4/\pi^2$. The overall probability contribution for that component and its nearest estimate is at least $|\alpha_j|^2\,4/\pi^2$. If two components have the same phase, their contributions to the same outcome add.

**Interactive visualization — Phase estimation without an eigenvector**

[Open Phase estimation without an eigenvector](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/eigenphase-mixture.html)

**What to observe:** Change the eigenvector weights and see the two phase peaks change. Both example phases are exactly representable.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/eigenphase-mixture.html"
  title="Phase estimation without an eigenvector"
  minHeight={560}
/>

**Check Your Understanding:** (1) If $\alpha_1=1,\alpha_2=0$, which phase can be sampled? (2) With weights 0.2 and 0.8, which phase is more likely? Answers: the first phase; the second phase.

### 3.4 Permutations, cycles and why their phases are useful

*Source: PDF pp. 3–5; handwritten 1 → 5 → 7 → 13 → 1 example.*

A **permutation** rearranges objects without losing or duplicating any. If four students change seats but every student still has one seat, the rearrangement can be undone. Likewise, a matrix that permutes computational basis states is unitary.

Consider the handwritten example $|00\rangle\to|01\rangle$, $|01\rangle\to|11\rangle$, $|10\rangle\to|10\rangle$, $|11\rangle\to|00\rangle$. Its matrix in the basis order 00, 01, 10, 11 is
$$P=\begin{pmatrix}0&0&0&1\\1&0&0&0\\0&0&1&0\\0&1&0&0\end{pmatrix}.$$
Each column describes the output for the corresponding input basis vector. Multiply by a general column vector:
$$P\begin{pmatrix}a\\b\\c\\d\end{pmatrix}=\begin{pmatrix}0a+0b+0c+1d\\1a+0b+0c+0d\\0a+0b+1c+0d\\0a+1b+0c+0d\end{pmatrix}=\begin{pmatrix}d\\a\\c\\b\end{pmatrix}.$$
The squared norm is still $|a|^2+|b|^2+|c|^2+|d|^2$. No amplitudes were destroyed. The columns are orthonormal, so $P^\dagger P=I$. Repeated application produces the cycle 00 → 01 → 11 → 00 (length 3) and the fixed point 10 (length 1).

Now imagine the professor's four-element cycle $1\to5\to7\to13\to1$. Four applications return every basis vector in that cycle to where it started. On the four-dimensional subspace, $U^4=I$. If $U|v\rangle=\lambda|v\rangle$, applying $U$ four times gives $\lambda^4|v\rangle=|v\rangle$. Since $|v\rangle\ne0$, $\lambda^4=1$. Thus the possible eigenvalues on that cycle are $1,i,-1,-i$, corresponding to phases $0,1/4,1/2,3/4$. A cycle of length $s$ produces phases $j/s$ for $j=0,\ldots,s-1$. This statement is about cyclic permutations; not every general unitary has eigenvalues that are roots of unity of finite integer order.

The professor's key chain of ideas is:

**reversible permutation → cycles → eigenphases → phase estimation.**

The question now is where to get a permutation whose cycle length helps factor an integer. That is the purpose of the following classical number theory.

**Interactive visualization — Permutation and eigenphase cycle**

[Open Permutation and eigenphase cycle](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/permutation-cycle.html)

**What to observe:** Step through the four-element cycle, and change its length. Observe how the possible phases divide a complete turn.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/permutation-cycle.html"
  title="Permutation and eigenphase cycle"
  minHeight={560}
/>

**Check Your Understanding:** (1) Why is a map that sends both 1 and 2 to 5 not a permutation? (2) What are the possible phases for a cycle of length 3? Answers: it loses the identity of the input; $0,1/3,2/3$.

### 3.5 Why factoring matters: RSA and modular multiplication

*Source: PDF pp. 6–10 (including handwritten pp. 7–8).* 

RSA is a public-key system. Think of the public key as an open lock that anyone can close, and the private key as the key that opens it. The public key can be shared; the secret information is kept private. The mathematical model in this lecture uses small integers to illustrate the idea, not an implementation of secure real-world encryption.

Before discussing keys, the professor introduces multiplication modulo a number. Imagine a clock with 10 positions numbered 0 through 9. We only keep the remainder after division by 10. For example $7\times7=49=4\cdot10+9$, so $7\times7\equiv9\pmod\lbrace 10\rbrace $. Here $\equiv$ means congruent, i.e. the difference is divisible by the modulus. This is not ordinary equality: 49 and 9 are different integers but have the same remainder modulo 10.

**Modular division and inverses.** In ordinary arithmetic, the reciprocal of 3 is $1/3$. In modular arithmetic we want an integer $r$ satisfying $3r\equiv1\pmod\lbrace 10\rbrace $. Try 7: $3\cdot7=21=2\cdot10+1$, so $3^\lbrace -1\rbrace \equiv7\pmod\lbrace 10\rbrace $. Hence modular division by 3 means multiplying by 7:
$$7/3\equiv7\cdot3^{-1}\equiv7\cdot7=49\equiv9\pmod{10}.$$
Check: $9\cdot3=27\equiv7\pmod\lbrace 10\rbrace $. Not every number has an inverse. Suppose 2 had an inverse $r$ modulo 10. Since $2\cdot5\equiv0$, multiplying by $r$ would give $(r\cdot2)\cdot5\equiv0$. But $r\cdot2\equiv1$, so this implies $5\equiv0\pmod\lbrace 10\rbrace $, which is impossible. Therefore 2 has no inverse. Similarly 4, 5, 6, 8 and 0 have none. The invertible residues are exactly $1,3,7,9$.

The set of residues coprime to $M$ is called $\mathbb Z_M^*$. The star means that only invertible elements are included. For prime 13, every nonzero residue is coprime to 13, so $\mathbb Z_\lbrace 13\rbrace ^*=\\lbrace 1,2,\ldots,12\\rbrace $. For 10 the set is $\\lbrace 1,3,7,9\\rbrace $. All products of these numbers, reduced mod 10, remain in this set. For example $3\cdot3=9$, $9\cdot3=27\equiv7$, $7\cdot3=21\equiv1$, and $7\cdot9=63\equiv3$.

**Interactive visualization — Modular arithmetic and inverse explorer**

[Open Modular arithmetic and inverse explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/modular-inverses.html)

**What to observe:** Change the modulus and multiplier. Watch the products and see which choices have an inverse. Try 3 and 2 modulo 10.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/modular-inverses.html"
  title="Modular arithmetic and inverse explorer"
  minHeight={560}
/>

**Euler's totient function.** How many residues are coprime to $M$? We write $\phi(M)=|\mathbb Z_M^*|$. When $M=pq$ for distinct primes $p,q$, count numbers from 1 through $pq$ (the last, $pq$, will be excluded). There are $q$ multiples of $p$, $p$ multiples of $q$, and one multiple of both ($pq$). Subtract the two sets and add back their shared element once:
$$\begin{aligned}\phi(pq)&=pq-q-p+1\\&=pq-p-q+1\\&=(p-1)(q-1).\end{aligned}$$
Example: $M=21=3\cdot7$. There are 7 multiples of 3, 3 multiples of 7, and one multiple of both. So $\phi(21)=21-7-3+1=12$. Explicitly the 12 residues are $1,2,4,5,8,10,11,13,16,17,19,20$. Knowing $p,q$ gives the totient immediately.

**RSA key generation (textbook model).**

1. Choose distinct large primes $p,q$ and calculate the public modulus $M=pq$.
2. Compute the private totient $\phi(M)=(p-1)(q-1)$.
3. Pick a public exponent $e$ with $\gcd(e,\phi(M))=1$.
4. Find the private exponent $d$ satisfying $ed\equiv1\pmod\lbrace \phi(M)\rbrace $.
5. Publish $(M,e)$; keep $d$ and the primes secret.

For message $m$ (an integer residue modulo $M$), the sender computes ciphertext $c=m^e\bmod M$. The receiver computes $c^d\bmod M=m$. The important distinction is that **encryption and decryption use modulus $M$, but calculating the private exponent uses modulus $\phi(M)$**.

Small verbal example: $M=21$, $\phi(21)=12$, choose $e=5$ because $\gcd(5,12)=1$. Since $5\cdot5=25=2\cdot12+1$, the inverse is also 5, so $d=5$. For a supplementary numerical message $m=2$, $c=2^5\bmod21=32\bmod21=11$. Then $11^2\equiv16$, $11^4\equiv16^2=256\equiv4$, and $11^5\equiv4\cdot11=44\equiv2\pmod\lbrace 21\rbrace $. The message returns. The coincidence $d=e$ here is specific to this small example.

**Why does factoring matter?** Knowing only $M,e$ does not directly tell you $\phi(M)$. If you can factor $M$, you can compute $\phi(M)$ and then calculate $d$ efficiently using extended Euclid. This compromises the mathematical private key. Factoring is sufficient to break textbook RSA; the lecture does not prove that every conceivable way to attack RSA must factor the modulus. Actual RSA deployments require secure padding and protocols; the examples are educational. The professor links Shor's algorithm to the motivation for post-quantum cryptography (RSA dates to 1977 and Shor's algorithm to 1994, per the slide).

**Check Your Understanding:** (1) Is 5 invertible modulo 10? (2) What is $\phi(35)$ if $35=5\cdot7$? (3) Which modulus do you use when finding $d$? Answers: no; $4\cdot6=24$; $\phi(M)$.

### 3.6 A complete RSA toy example: 55

*Source: PDF pp. 11, 15.*

**Given:** $p=5,q=11,m=7$. We first prepare the keys, then encrypt, then decrypt.
$$M=pq=5\cdot11=55,\qquad \phi(M)=(5-1)(11-1)=4\cdot10=40.$$
Pick $e=3$ because $\gcd(3,40)=1$. We need $3d=1+k\cdot40$ for some integer $k$. Try $k=2$: $3d=81$, so $d=27$. Check $3\cdot27=81=2\cdot40+1$. Later we will learn how to compute $d$ without guessing.

Public key $(55,3)$; private exponent 27. The sender raises the message to the public exponent:
$$7^3=7\cdot7\cdot7=49\cdot7=343=6\cdot55+13.$$
Thus the transmitted ciphertext is 13. Decrypting means calculating $13^\lbrace 27\rbrace \bmod55$. We can avoid a huge intermediate number by reducing each multiplication modulo 55:

| Power | Calculation | Remainder mod 55 |
|---|---|---:|
| $13^1$ | 13 | 13 |
| $13^2$ | $169=3\cdot55+4$ | 4 |
| $13^4$ | $4^2=16$ | 16 |
| $13^8$ | $16^2=256=4\cdot55+36$ | 36 |
| $13^\lbrace 16\rbrace $ | $36^2=1296=23\cdot55+31$ | 31 |

Because $27=16+8+2+1$,
$$\begin{aligned}13^{27}&=13^{16}\cdot13^8\cdot13^2\cdot13\\&\equiv31\cdot36\cdot4\cdot13\\&\equiv16\cdot4\cdot13\quad(31\cdot36=1116=20\cdot55+16)\\&\equiv9\cdot13\quad(64=55+9)\\&=117\equiv7\pmod{55}.\end{aligned}$$
The original message is recovered. The four squarings and three combining multiplications give seven multiplications after the base value is available. We will prove why this process works later using Euler's theorem. The lecture's slide compares this toy modulus with a 2048-bit RSA modulus (about 617 decimal digits).

**Interactive visualization — RSA key, encryption and decryption walkthrough**

[Open RSA key, encryption and decryption walkthrough](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/rsa-toy.html)

**What to observe:** Step through key generation, encryption, repeated squaring and recovery. Change the small primes, exponent or message.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/rsa-toy.html"
  title="RSA key, encryption and decryption walkthrough"
  minHeight={560}
/>

**Common mistake:** $d$ is not $1/e$ as a real fraction, and $3d\equiv1$ must be checked modulo 40 here, not 55.

**Check Your Understanding:** (1) Why is 27 an inverse of 3 mod 40? (2) Encrypt message 2 using the same public key. Answers: $81\bmod40=1$; $2^3\bmod55=8$.

### 3.7 Three algorithmic questions: why classical computation is already useful

*Source: PDF pp. 12–14; verbal discussion before the complexity slide.*

The professor asks: how can we find large primes, compute very large powers, and calculate inverses? Trying every possible number is infeasible if the number has 100 digits. In particular, a 100-digit number can be of order $10^\lbrace 100\rbrace $, so a linear scan through its value is not a practical method.

**Primality testing versus factoring.** Checking whether a number is prime is a different question from recovering its factors. Efficient primality tests exist; the lecture does not derive a specific primality algorithm. Generating a large prime can be done by selecting candidates and testing them. The professor gives illustrative timing estimates, not a guaranteed universal running time. The complexity depends on the algorithm and bit length, not simply a claimed fixed number of seconds.

**Fast powers: repeated squaring.** To compute $x^8$, naive multiplication needs seven multiplications, but reuse the intermediate answers: $x^2=x\cdot x$, $x^4=x^2\cdot x^2$, $x^8=x^4\cdot x^4$. Three multiplications! For $x^\lbrace 10\rbrace $, compute $x^2$, then $x^4$, then $x^5=x\cdot x^4$, then $x^\lbrace 10\rbrace =(x^5)^2$. Four multiplications. When the exponent $k$ is even,
$$x^k=(x^{k/2})^2.$$
When it is odd and greater than 1,
$$x^k=x\,(x^{(k-1)/2})^2.$$
Compute the smaller power once and reuse it. Every recursion step roughly halves $k$, which removes a binary digit. A $b$-bit exponent needs at most about $2b$ multiplications using this method. If working modulo $M$, reduce after each multiplication: $((a\bmod M)(b\bmod M))\bmod M=(ab)\bmod M$. To see why, write $a=qM+r$, $b=pM+s$. Their product is $qpM^2+qsM+prM+rs$; all but $rs$ are multiples of $M$. This prevents intermediate values from growing with the full exponent.

**GCD and inverses.** The professor recalls Euclid's algorithm: instead of testing every possible divisor, reduce the larger number to a remainder. Example $\gcd(15,48)=\gcd(15,3)=3$, since $48=3\cdot15+3$ and $15=5\cdot3+0$. Running the steps backwards gives integer coefficients, e.g. $5\cdot2+3\cdot(-3)=1$ and $5\cdot(-2)+11\cdot1=1$. From $xe+yN=1$ follows $xe=1-yN$, hence $xe\equiv1\pmod N$. Thus $x$ is an inverse of $e$ modulo $N$. This answers the private-exponent question if $N=\phi(M)$ is known. Sections 3.10–3.11 develop the algorithm in detail.

**Check Your Understanding:** (1) How many squarings are needed to obtain $x^\lbrace 16\rbrace $ from $x$? (2) Does an efficient primality test automatically give you a factorization? Answers: four; no.

### 3.8 How hard is factoring?

*Source: PDF pp. 16–17, slide 5.*

For an integer $M$ of $n$ bits, naive trial division only needs to try factors up to $\sqrt M$. If $M=ab$ and both $a,b$ exceeded $\sqrt M$, their product would exceed $M$, a contradiction. But $\sqrt M$ can be about $2^\lbrace n/2\rbrace $, an enormous number when $n$ is large.

| Method | Approximate scaling in the slide | Interpretation |
|---|---|---|
| Trial division | $2^\lbrace n/2\rbrace $ | Exponential in bit length |
| General number field sieve | $\exp(c n^\lbrace 1/3\rbrace (\log n)^\lbrace 2/3\rbrace )$ | Subexponential, but not polynomial |
| Shor's quantum algorithm | About $n^3$ gates (standard illustrative construction) | Polynomial in bit length |

Here $c$ is a constant, $\exp(z)=e^z$, and $\log$ is a logarithm. These are asymptotic growth comparisons, not elapsed seconds. For an illustrative $n=20$, $2^\lbrace n/2\rbrace =1024$ trial candidates, whereas $n^3=8000$ is a gate-count scale; these quantities are not directly comparable in real time. At $n=100$, the growth distinction becomes dramatic: $2^\lbrace 50\rbrace \approx1.13\times10^\lbrace 15\rbrace $ versus $100^3=10^6$. Actual quantum resources include arithmetic circuits, precision, repetition, error correction, and hardware overhead. A small theoretical gate scaling does not mean that real RSA can be factored today in seconds.

The slides mention roughly 830-bit classical RSA challenge factorizations in 2020 and thousands of CPU-years; this is lecture context, not a survey of the current record. No proof is known in the lecture that classical factoring must be hard. Efficient multiplication, primality testing, GCD and modular exponentiation were already classical tools. The lecture mentions unverified rumors about AI cracking factoring; they are not evidence of a general efficient factoring algorithm.

**Check Your Understanding:** (1) Why stop trial division at $\sqrt M$? (2) Is subexponential the same as polynomial? Answers: at least one factor of a factor pair is no larger than $\sqrt M$; no.

### 3.9 Arithmetic modulo M: the clock model

*Source: PDF pp. 18–19, slide 6.*

A clock is a useful mental model. An ordinary 12-hour clock wraps back to the start after 12 hours. A modular clock has $M$ positions, from 0 to $M-1$. Numbers that differ by a multiple of $M$ point to the same position.
$$a\equiv b\pmod M\iff M\mid(a-b).$$
The symbol $M\mid(a-b)$ means that $a-b$ is an integer multiple of $M$. The set of all residues is $\mathbb Z_M=\\lbrace 0,1,\ldots,M-1\\rbrace $. Using the professor's 15-position clock:

- $7+11=18=1\cdot15+3$, so $7+11\equiv3$.
- $7\cdot11=77=5\cdot15+2$, so the product is 2 mod 15.
- $2^4=16=15+1$, so $2^4\equiv1$.
- $-1\equiv14$, because $-1-14=-15$ is a multiple of 15.

The earlier QFT used addition mod $T$ (an additive group). Shor also needs multiplication mod $M$, for which not every residue is invertible. The distinction is important.

**Interactive visualization — 15-position modular clock**

[Open 15-position modular clock](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/modular-clock.html)

**What to observe:** Move around the clock one step at a time. Change the starting value, number of steps, or modulus, including negative shifts.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/modular-clock.html"
  title="15-position modular clock"
  minHeight={560}
/>

**Check Your Understanding:** (1) What is $19\bmod15$? (2) What is $-2\bmod15$? Answers: 4; 13.

### 3.10 Euclid's algorithm and extended Euclid

*Source: PDF pp. 20–23 (slide 7) and pp. 12–14 handwritten notes.*

Instead of listing all divisors, repeatedly divide and retain the remainder. If $a=qb+r$, every common divisor of $a,b$ divides $r=a-qb$. Conversely every common divisor of $b,r$ divides $a=qb+r$. Therefore the two pairs have exactly the same common divisors:
$$\gcd(a,b)=\gcd(b,a\bmod b).$$
Repeat until the remainder is zero. Since every number divides 0, $\gcd(d,0)=d$ for positive $d$; the last nonzero remainder is the answer.

**Example: $\gcd(77,15)$.**

| Step | Divide | Quotient | Remainder | Next pair |
|---:|---|---:|---:|---|
| 1 | $77=5\cdot15+2$ | 5 | 2 | (15, 2) |
| 2 | $15=7\cdot2+1$ | 7 | 1 | (2, 1) |
| 3 | $2=2\cdot1+0$ | 2 | 0 | (1, 0) |

Thus $\gcd(77,15)=\gcd(15,2)=\gcd(2,1)=\gcd(1,0)=1$. The numbers are coprime. Why is this fast? If a remainder is at most half its divisor, it has already halved. If it is larger than half, the next remainder is the divisor minus that remainder, which is less than half the earlier divisor. Therefore the remainder at least halves every two steps, giving $O(n)$ divisions for $n$-bit numbers (individual arithmetic operations also have bit costs).

**Run it backwards (extended Euclid).** The final nonzero remainder is 1. Rearrange the second division and substitute the first:
$$\begin{aligned}1&=15-7\cdot2\\2&=77-5\cdot15\\1&=15-7(77-5\cdot15)\\&=15-7\cdot77+35\cdot15\\&=36\cdot15-7\cdot77.\end{aligned}$$
Check: $36\cdot15=540$, $7\cdot77=539$, $540-539=1$. We have expressed 1 as an integer combination of the starting numbers. In general extended Euclid produces $u,v$ such that $ua+vb=\gcd(a,b)$. The coefficients may be negative; they are not required to be unique.

**Interactive visualization — Euclid and extended Euclid**

[Open Euclid and extended Euclid](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/euclidean-algorithm.html)

**What to observe:** Step through the changing pairs, quotients, and remainders; then see how the coefficient updates produce a Bézout identity.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/euclidean-algorithm.html"
  title="Euclid and extended Euclid"
  minHeight={560}
/>

**Check Your Understanding:** (1) Find $\gcd(48,15)$. (2) Check that $2\cdot5-3\cdot3=1$. Why does this show 5 and 3 are coprime? Answers: 3; any common divisor must divide the linear combination 1, hence it can only be 1.

### 3.11 When does an inverse exist? How to calculate it

*Source: PDF pp. 24–27, slide 8.*

**Theorem:** $a$ has a multiplicative inverse modulo $M$ exactly when $\gcd(a,M)=1$.

First assume the gcd is 1. Extended Euclid gives $ua+vM=1$. Rearrange $ua=1-vM$. Taking modulo $M$ removes $vM$, leaving $ua\equiv1\pmod M$, so $u$ is an inverse.

Conversely suppose $ua\equiv1\pmod M$. Then $ua=1+tM$ for some integer $t$, or $ua-tM=1$. Any common divisor of $a,M$ must divide the left side, hence divides 1. So the gcd must be 1. Both directions are needed for the phrase “exactly when”.

From the previous example $36\cdot15-7\cdot77=1$:

- Modulo 77, $36\cdot15\equiv1$, so $15^\lbrace -1\rbrace \equiv36\pmod\lbrace 77\rbrace $.
- Modulo 15, $-7\cdot77\equiv1$. Since $77\equiv2$ and $-7\equiv8$, we get $2^\lbrace -1\rbrace \equiv8\pmod\lbrace 15\rbrace $. Check $2\cdot8=16\equiv1$.

**Calculate the private exponent from the RSA example.** We want $3^\lbrace -1\rbrace \pmod\lbrace 40\rbrace $. Euclid gives $40=13\cdot3+1$ and $3=3\cdot1+0$. Running backwards gives $1=40-13\cdot3$. Thus the coefficient of 3 is $-13$, whose residue modulo 40 is $27$ because $-13+40=27$. So $d=27$ without guessing.

**Connection to factoring:** If we choose $1\le a<M$ and $\gcd(a,M)>1$, the gcd is already a non-trivial factor of $M$; we can stop the factor search. If the gcd is 1, $a$ has an inverse and can be used to construct the reversible multiplication needed later.

**Check Your Understanding:** (1) Find an inverse of 3 modulo 7. (2) What happens if $M=21$ and $a=14$? Answers: 5, since $15\equiv1$; the gcd is 7, a non-trivial factor, and 14 has no inverse.

### 3.12 The multiplicative group $\mathbb Z_M^*$

*Source: PDF pp. 28–30, slide 9.*

A group is a collection of elements with an operation that can combine and undo them without leaving the collection. Here the operation is multiplication modulo $M$, and the elements are
$$\mathbb Z_M^*=\{a\in\mathbb Z_M:\gcd(a,M)=1\}.$$
The group properties are closure (the product stays inside), associativity ($(ab)c=a(bc)$), identity 1 (multiplying by 1 changes nothing), and an inverse for every element. Closure can be seen from $(ab)(b^\lbrace -1\rbrace a^\lbrace -1\rbrace )=a(bb^\lbrace -1\rbrace )a^\lbrace -1\rbrace =1$: the product has an inverse, so it belongs to the group. The modular operation is also commutative, though not all groups are.

For 15, $\mathbb Z_\lbrace 15\rbrace ^*=\\lbrace 1,2,4,7,8,11,13,14\\rbrace $ and $\phi(15)=8$. For 21, the 12 residues were listed in section 3.5 and $\phi(21)=12$. For a prime $p$, $\phi(p)=p-1$. When $M=pq$ for distinct primes, $\phi(M)=(p-1)(q-1)$.

**Why not include 3 in $\mathbb Z_\lbrace 15\rbrace ^*$?** Because $\gcd(3,15)=3$. Multiplying by 3 is not reversible on all residues (for example $3\cdot0\equiv3\cdot5\equiv0$). This is exactly the kind of information loss we must avoid for a unitary operation.

**Check Your Understanding:** (1) List $\mathbb Z_8^*$. (2) What is the identity for multiplication? Answers: $\\lbrace 1,3,5,7\\rbrace $; 1.

### 3.13 Fast modular exponentiation: the oracle can be computed efficiently

*Source: PDF pp. 31–33, slide 10.*

The professor returns to repeated squaring, now explicitly with modular arithmetic. If $x$ is a $k$-bit exponent, write $x=\sum_\lbrace j=0\rbrace ^\lbrace k-1\rbrace x_j2^j$, where each $x_j$ is a bit. The power rule gives
$$A^x=\prod_{j:x_j=1} A^{2^j}.$$
The product symbol $\prod$ means multiply all selected factors. Start with $A$, square repeatedly to obtain $A^2,A^4,A^8,\ldots$, reducing each result modulo $M$. Multiply only those associated with 1 bits. This requires about $2k$ modular multiplications, not $x$ multiplications.

**Professor's example: $2^\lbrace 13\rbrace \bmod21$.** $13=(1101)_2=8+4+1$.

| Binary place | Power | Computation mod 21 | Use? |
|---:|---|---|---|
| 1 | $2^1$ | 2 | yes |
| 2 | $2^2$ | $2\cdot2=4$ | no |
| 4 | $2^4$ | $4\cdot4=16$ | yes |
| 8 | $2^8$ | $16\cdot16=256=12\cdot21+4$ | yes |

$$2^{13}\equiv 2^8\cdot2^4\cdot2^1\equiv4\cdot16\cdot2=128=6\cdot21+2\equiv2\pmod{21}.$$
Direct check: $2^\lbrace 13\rbrace =8192=390\cdot21+2$. For $n$-bit modulus and $k$-bit exponent, using ordinary schoolbook arithmetic the lecture gives $O(kn^2)$ bit operations. Reversible arithmetic can implement the modular multiplication oracle
$$U_f|x\rangle|y\rangle=|x\rangle|y\cdot A^x\bmod M\rangle$$
on valid residues when $A$ is coprime to $M$. The first register stays unchanged. With $y=1$ the target becomes $A^x\bmod M$. Reversibility comes from the existence of the inverse $A^\lbrace -x\rbrace $, so the operation can be undone while retaining $x$. An actual qubit register may contain unused labels $y\ge M$; a reversible extension such as leaving those labels fixed is needed. The slides give an $O(kn^2)$ gate estimate for a suitable reversible construction. Building this modular arithmetic is the classical algorithmic part; the quantum benefit comes from using the operation coherently and performing phase estimation.

**Interactive visualization — Fast modular exponentiation**

[Open Fast modular exponentiation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/repeated-squaring.html)

**What to observe:** Set base 2, exponent 13, modulus 21. Follow the binary bits, repeated squares, and chosen products; compare with the naive operation count.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/repeated-squaring.html"
  title="Fast modular exponentiation"
  minHeight={560}
/>

**Check Your Understanding:** (1) Which powers are needed for exponent 11? (2) Compute $3^5\bmod7$ by repeated squaring. Answers: 8, 2, 1; $3^2\equiv2$, $3^4\equiv4$, $3^5\equiv12\equiv5$.

### 3.14 The order of an element: finding a repeating cycle

*Source: PDF pp. 34–36, slide 11; extensive verbal examples.*

**Intuition.** Imagine a machine that multiplies a number by 7 and takes the remainder modulo 15. Put in 1 and keep feeding its output back into the machine. Every time you use it, the output changes, but eventually it returns to 1.

| Exponent $x$ | Multiplication using previous residue | $7^x\bmod15$ |
|---:|---|---:|
| 0 | $7^0=1$ | 1 |
| 1 | $1\cdot7=7$ | 7 |
| 2 | $7\cdot7=49=3\cdot15+4$ | 4 |
| 3 | $4\cdot7=28=15+13$ | 13 |
| 4 | $13\cdot7=91=6\cdot15+1$ | 1 |
| 5 | $1\cdot7$ | 7 |

The first positive exponent giving 1 is 4. The **multiplicative order** of $A$ modulo $M$ is the smallest positive integer $s$ with
$$A^s\equiv1\pmod M,\qquad s=\operatorname{ord}_M(A).$$
For $A=7,M=15$, $s=4$. It is crucial that we ask for the *smallest positive* exponent. Although $7^8\equiv1$ too, 8 is not the order. The exponent 0 always gives 1 but is not a positive exponent.

**Why must we eventually return to 1?** Assume $\gcd(A,M)=1$. All powers of $A$ are in the finite set $\mathbb Z_M^*$. An infinite list of powers must therefore repeat at some pair of indices $i<j$. If $A^i\equiv A^j$, multiply both sides by the inverse of $A^i$:
$$A^{-i}A^i\equiv A^{-i}A^j\implies1\equiv A^{j-i}\pmod M.$$
The positive difference $j-i$ returns to 1, so a smallest positive exponent exists. For instance, if $A^7\equiv A^\lbrace 13\rbrace $, then $A^6\equiv1$. Likewise equality at powers 9 and 14 implies $A^5\equiv1$. These are illustrative equalities, not claims about every $A$. If $A$ is not coprime, this cancellation is unavailable and the order as defined may not exist: $2^x\bmod10$ never returns to 1 for positive $x$.

**All elements modulo 15 (professor's table).**

| $A$ | Successive powers $A^1,A^2,\ldots$ reduced mod 15, until 1 | Order $s$ |
|---:|---|---:|
| 1 | 1 | 1 |
| 2 | 2, 4, 8, 1 | 4 |
| 4 | 4, 1 | 2 |
| 7 | 7, 4, 13, 1 | 4 |
| 8 | 8, 4, 2, 1 | 4 |
| 11 | 11, 1 | 2 |
| 13 | 13, 4, 7, 1 | 4 |
| 14 | 14, 1 | 2 |

The order depends on both the base $A$ and modulus $M$. For $A=3,M=10$, the powers give $3,9,7,1$, so $s=4$. For $A=4,M=15$, the powers give $4,1$ and $s=2$.

**Why is every exponent returning 1 a multiple of the order?** Divide such an exponent $k$ by $s$: $k=qs+r$ with $0\le r<s$. Then $A^k=(A^s)^q A^r\equiv A^r$. If $A^k\equiv1$, then $A^r\equiv1$. A positive $r<s$ would contradict the definition of the smallest order. Thus $r=0$ and $s\mid k$. This explains why if the order is 5, exponents 10 and 15 return 1 but 7 cannot.

**Interactive visualization — Multiplication cycles and orders**

[Open Multiplication cycles and orders](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/order-cycles.html)

**What to observe:** Choose M=15, A=7 and see the cycle return to 1 at step 4. Try A=4 or M=21, A=2. Non-coprime choices explain why the method requires an inverse.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/order-cycles.html"
  title="Multiplication cycles and orders"
  minHeight={560}
/>

**Check Your Understanding:** (1) Find the order of 11 mod 15. (2) If an element has order 6, can its 15th power be 1? Answers: 2; no, because 15 is not a multiple of 6.

### 3.15 The main factoring trick: why knowing the order helps

*Source: verbal derivation immediately after order; PDF pp. 35–36, 58–60.*

This is the heart of the lecture. Suppose you know that the order of $A$ is $s=14$. Then $A^\lbrace 14\rbrace \equiv1\pmod M$. Subtract 1 and factor using the difference-of-squares identity $x^2-1=(x-1)(x+1)$ (expanding the product gives $x^2+x-x-1$):
$$A^{14}-1=(A^7-1)(A^7+1)\equiv0\pmod M.$$
The first factor is not divisible by $M$, because $A^7\not\equiv1$ (otherwise the order would be at most 7). The second could be divisible by $M$ if $A^7\equiv-1$. But when it is not, the whole product is divisible by $M$ while neither factor individually is. That means the factors of $M$ are shared between the two terms. Compute the gcd with $M$ to recover a non-trivial factor.

**General recipe.** Choose $1<A<M$ and compute $\gcd(A,M)$. If it is greater than 1, a factor is already found. Otherwise determine $s=\operatorname\lbrace ord\rbrace _M(A)$. If $s$ is odd, retry with another $A$. If $s$ is even, compute
$$r=A^{s/2}\bmod M.$$
By the definition of order, $r^2\equiv A^s\equiv1$, while $r\not\equiv1$. If $r\equiv-1$ (i.e. $r=M-1$), retry. Otherwise compute $d_-=\gcd(r-1,M)$ and $d_+=\gcd(r+1,M)$. These yield non-trivial factors. The GCD values are the same if you use the unreduced $A^\lbrace s/2\rbrace $, since reducing a number by a multiple of $M$ does not change its gcd with $M$.

**Example: factor 15 with A=7.** We already know $s=4$. Half the order is 2. $7^2=49\equiv4\pmod\lbrace 15\rbrace $, so $r=4$. Check that $4^2=16\equiv1$ and that $4$ is neither $1$ nor $14$ (the residue of -1).
$$\begin{aligned}d_-&=\gcd(4-1,15)=\gcd(3,15)=3,\\d_+&=\gcd(4+1,15)=\gcd(5,15)=5.\end{aligned}$$
Therefore $15=3\cdot5$. The professor also uses the unreduced numbers 48 and 50 from $49-1$ and $49+1$. Their product is $2400=160\cdot15$; $\gcd(48,15)=3$ and $\gcd(50,15)=5$. The number being factored is 15, not 48 or 50.

**Cases that fail.** For $M=15,A=14$, $14^2\equiv1$ and $s=2$, but $r=14\equiv-1$. Then $\gcd(13,15)=1$ and $\gcd(15,15)=15$, giving only trivial factors. For $M=21,A=4$, $4^1\equiv4$, $4^2\equiv16$, $4^3\equiv1$; $s=3$ is odd. Retry with another base. If you choose $A=6,M=15$, $\gcd(6,15)=3$ gives a factor immediately before finding an order.

The lecturer states that a random base has a reasonable chance of satisfying the needed conditions. For a product of two distinct odd primes, the standard bound (additional clarification of the lecture's qualitative claim) is at least one half of uniformly sampled coprime bases yield an even order with $A^\lbrace s/2\rbrace \not\equiv-1$. These two conditions are a joint event; their probabilities should not simply be multiplied as though independent. A proof of the probabilistic bound is not given in the supplied recording. The repeated random trials are classical steps apart from the order-finding routine.

**Interactive visualization — Factor an integer using its order**

[Open Factor an integer using its order](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/factor-from-order.html)

**What to observe:** Try the successful 15,7 example, then A=14, A=6, and 21,4. See the exact point each branch succeeds or requires a retry. The demo finds small orders classically only to illustrate the reduction.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/factor-from-order.html"
  title="Factor an integer using its order"
  minHeight={560}
/>

**Check Your Understanding:** (1) What are the two failure conditions after computing an order? (2) For $M=15,A=4$ and $s=2$, find the factors. Answers: odd order or half-power equal to -1; $r=4$, gcds 3 and 5.

### 3.16 Multiplication by A is a permutation of the group

*Source: PDF pp. 37–39, slide 12.*

We now know why the order is valuable. The next question is how to encode the order in a unitary matrix. Fix $A\in\mathbb Z_M^*$ and define the transformation $y\mapsto Ay\bmod M$. It is a permutation because it is reversible. If $Ay\equiv Ax$, multiplying both sides by $A^\lbrace -1\rbrace $ gives $y\equiv x$. No two distinct residues can have the same output. A one-to-one map from a finite set to itself is also onto.

For $M=15,A=7$, all eight group members map as follows (the two cycles are shown on PDF p. 39):

| Input $y$ | $7y$ | Output mod 15 |
|---:|---:|---:|
| 1 | 7 | 7 |
| 2 | 14 | 14 |
| 4 | 28 | 13 |
| 7 | 49 | 4 |
| 8 | 56 | 11 |
| 11 | 77 | 2 |
| 13 | 91 | 1 |
| 14 | 98 | 8 |

We can follow the arrows from any starting point. Cycle 1: $1\to7\to4\to13\to1$. Cycle 2: $2\to14\to8\to11\to2$. Each length is 4. When $A=4$, the group divides into four cycles of length 2: $(1,4),(2,8),(7,13),(11,14)$.

**Why must all cycles in this group have the same length?** If the order of $A$ is $s$, for any group member $y$ we have $A^s y\equiv y$. Conversely if $A^k y\equiv y$, the inverse of $y$ gives $A^k\equiv1$. The first return must therefore occur at $k=s$. This equal-cycle statement is for the coprime group. Other residues outside it may have different cycle lengths, even though multiplication by an invertible $A$ is reversible on all residues modulo $M$.

**The quantum operation.** Use each integer $y$ as the label of a computational basis state, and define
$$U_A|y\rangle=|Ay\bmod M\rangle.$$
This is a permutation of basis states and hence unitary on the valid domain. For $M=15$ we need four qubits to represent residues 0–14; the unused label 15 can be left fixed. Since $A$ is invertible, all valid residues are permuted, and the resulting map on all 16 labels is a valid unitary. The subspace spanned by coprime residues is invariant. $U_A^j|y\rangle=|A^j y\bmod M\rangle$ follows by repeated application. Its controlled powers use multiplication by the classically precomputed residues $A^\lbrace 2^j\rbrace \bmod M$.

For a small illustrative subspace with basis ordered $|1\rangle,|7\rangle,|4\rangle,|13\rangle$, the matrix is
$$U=\begin{pmatrix}0&0&0&1\\1&0&0&0\\0&1&0&0\\0&0&1&0\end{pmatrix}.$$
Multiplying $U(a,b,c,d)^T$ gives $(d,a,b,c)^T$ (row 1 selects $d$, row 2 selects $a$, row 3 selects $b$, row 4 selects $c$). For example, $U(1,0,0,0)^T=(0,1,0,0)^T$, corresponding to $|1\rangle\to|7\rangle$. Four such shifts return the vector to its original position.

Open the [multiplication cycles animation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/order-cycles.html) again. Instead of only following the cycle from 1, inspect all cycles of the invertible group. This is the permutation anticipated at the beginning of the lecture.

**Check Your Understanding:** (1) What makes $U_A$ reversible? (2) For $A=7,M=15$, what does $U_A^2|2\rangle$ produce? Answers: the inverse of $A$; $|8\rangle$ because $2\to14\to8$.

### 3.17 Order finding is period finding

*Source: PDF pp. 40–41, slide 13.*

Now express the cycle as a function of the exponent: $f(x)=A^x\bmod M$. Imagine a row of colored tiles that repeats a fixed sequence. We can ask the function for the color at position $x$, but the repeating block length is the hidden information we want. If $s$ is the order,
$$\begin{aligned}f(x+s)&=A^{x+s}\bmod M\\&=(A^x A^s)\bmod M\\&\equiv A^x\cdot1\pmod M\\&=f(x).\end{aligned}$$
There is no earlier repetition within a single block. If $0\le x<y<s$ and $f(x)=f(y)$, cancel $A^x$ to get $A^\lbrace y-x\rbrace \equiv1$, contradicting the minimal order because $0<y-x<s$. More generally the equality holds exactly when the exponents differ by a multiple of $s$:
$$f(x)=f(y)\iff x\equiv y\pmod s.$$
For $M=21,A=2$:

| $x$ | 0 | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 | 12 |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
| $2^x\bmod21$ | 1 | 2 | 4 | 8 | 16 | 11 | 1 | 2 | 4 | 8 | 16 | 11 | 1 |

The repeated block has length 6. The circle on PDF p. 41 depicts the same six residues connected by multiplication by 2. The input $x$ is an exponent and is not restricted to $0,\ldots,M-1$ in the mathematical function. Negative exponents can also be defined using the inverse of $A$ if it exists; the algorithm uses nonnegative integers in a finite register. For example, $2^\lbrace -1\rbrace \equiv11\pmod\lbrace 21\rbrace $ because $22\equiv1$; $2^\lbrace -5\rbrace $ means the fifth power of that inverse.

The lecture compares this to Simon's hidden-pattern problem. In Simon's problem the promise involves bitwise XOR by a secret string; here it involves ordinary integer addition by a hidden period. They are not the same algorithm, but both use quantum transformations to reveal a hidden repeating structure instead of scanning every input.

**Interactive visualization — Hidden period pattern explorer**

[Open Hidden period pattern explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/period-finding.html)

**What to observe:** Watch colored function values appear in a row. Try to guess the smallest repeating block; reveal it and compare points separated by one period.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/period-finding.html"
  title="Hidden period pattern explorer"
  minHeight={560}
/>

**Check Your Understanding:** (1) If $f(x)=2^x\bmod21$, what is $f(8)$? (2) Why is period 12 not the fundamental period? Answers: 4; 6 is the smallest positive repeat.

### 3.18 The order divides Euler's totient (Lagrange and Euler)

*Source: PDF pp. 42–44, slide 14. The professor refers to this result while discussing the cycles and skips detailed proof in speech; the slides supply the proof idea.*

We already know that multiplication by $A$ divides $\mathbb Z_M^*$ into equal-size cycles, each of length $s$. If there are $b$ cycles, the total number of group elements is $b s$. Since the group contains $\phi(M)$ elements, $\phi(M)=bs$, meaning
$$s\mid\phi(M).$$
Equivalently, the first cycle forms $S=\\lbrace 1,A,\ldots,A^\lbrace s-1\rbrace \\rbrace $, and a cycle starting from $B$ is $BS=\\lbrace B,BA,\ldots,BA^\lbrace s-1\rbrace \\rbrace $. Each contains exactly $s$ distinct elements. If two cycles share a point, following the deterministic, reversible arrows from that point visits both, so they are the same cycle. Otherwise they are disjoint. This proves the partition argument.

Now write $\phi(M)=bs$. Using $A^s\equiv1$,
$$A^{\phi(M)}=A^{bs}=(A^s)^b\equiv1^b=1\pmod M.$$
This is **Euler's theorem** for a coprime base. Examples: orders 1, 2 and 4 modulo 15 divide $\phi(15)=8$; orders 1, 2, 3 and 6 modulo 21 divide 12. For $M=p$ prime, $\phi(p)=p-1$, so $A^\lbrace p-1\rbrace \equiv1\pmod p$ when $p$ does not divide $A$ (Fermat's little theorem).

The order is at most $\phi(M)<M$ for $M>1$, so if $M$ has $n$ bits, $s$ fits in at most $n$ bits. That does not mean finding it by repeated multiplication takes only $n$ steps: it can be close to the value $M$.

**Check Your Understanding:** (1) Can an invertible element have order 3 modulo 15? (2) Calculate $2^\lbrace 12\rbrace \bmod21$ from the theorem. Answers: no, 3 does not divide 8; 1.

### 3.19 Why RSA decrypts correctly

*Source: PDF pp. 45–47, slide 15.*

We can finally explain why raising an encrypted message to $d$ restores it. The key relationship is $ed\equiv1\pmod\lbrace \phi(M)\rbrace $, meaning
$$ed=1+k\phi(M)$$
for some integer $k$. If $\gcd(m,M)=1$, Euler's theorem says $m^\lbrace \phi(M)\rbrace \equiv1\pmod M$.

Start from ciphertext $c\equiv m^e\pmod M$ and calculate:
$$\begin{aligned}c^d&\equiv(m^e)^d\\&=m^{ed}\\&=m^{1+k\phi(M)}\\&=m\,(m^{\phi(M)})^k\\&\equiv m\cdot1^k\\&=m\pmod M.\end{aligned}$$
Each step is either the rule for powers, substituting the key equation, or Euler's theorem. For the toy example $M=55,e=3,d=27$, $ed=81=1+2\cdot40$. Thus $7^\lbrace 81\rbrace =7(7^\lbrace 40\rbrace )^2\equiv7$. We do not need to compute $7^\lbrace 81\rbrace $ directly. The slide notes that messages not coprime to $M$ also decrypt correctly using the Chinese remainder theorem. For completeness, modulo either prime $p$ or $q$, a message divisible by that prime is 0 and remains 0; otherwise Fermat's theorem applies since $ed-1$ is a multiple of both $p-1$ and $q-1$. So the decrypted residue agrees with the original modulo both primes, hence modulo their product. This additional explanation expands the slide's parenthetical remark.

**Check Your Understanding:** (1) Which theorem replaces $m^\lbrace \phi(M)\rbrace $ by 1? (2) If $ed=1+3\phi(M)$, what does the remaining factor become? Answers: Euler's theorem; $1^3=1$ for a coprime message.

### 3.20 Non-trivial square roots of 1: the hidden number-theory fact

*Source: PDF pp. 48–51, slide 16; professor's explanation of the four roots.*

In real numbers the equation $r^2=1$ has only two solutions, $+1$ and $-1$. Modular arithmetic is different because it asks for the same remainder rather than exact equality. Modulo 15, the professor asks us to discover four square roots of 1:

| $r$ | $r^2$ | Remainder mod 15 | Type |
|---:|---:|---:|---|
| 1 | 1 | 1 | trivial +1 |
| 4 | 16 | 1 | non-trivial |
| 11 | 121 | 1 | non-trivial |
| 14 | 196 | 1 | trivial -1 |

Why do non-trivial roots give factors? If $r^2\equiv1\pmod M$ then $M\mid(r^2-1)= (r-1)(r+1)$. If $r\not\equiv\pm1$, neither factor is a multiple of $M$. Let $d=\gcd(r-1,M)$. It cannot be $M$, because $M$ does not divide $r-1$. It cannot be 1 either: if it were, $r-1$ would have an inverse modulo $M$, and multiplying $(r-1)(r+1)\equiv0$ by that inverse would imply $r+1\equiv0$, a contradiction. Thus $1<d<M$. The same reasoning works for $r+1$. This is the precise form of the slide's proof.

For $r=4$, $d_-=\gcd(3,15)=3$ and $d_+=\gcd(5,15)=5$. For $r=11$, $d_-=\gcd(10,15)=5$ and $d_+=\gcd(12,15)=3$. Both useful roots give the factors. The trivial roots yield only 1 or $M$ for odd $M$.

**Check Your Understanding:** (1) Why is 14 the trivial root -1 modulo 15? (2) Verify $11^2\equiv1\pmod\lbrace 15\rbrace $. Answers: $14-(-1)=15$; $121=8\cdot15+1$.

### 3.21 Chinese remainder theorem (CRT)

*Source: PDF pp. 52–57, slides 17–18; verbally described and partly skipped.*

**Intuition.** Suppose two clocks have 3 and 5 positions. Watching both clocks together distinguishes every position in a 15-step cycle because 3 and 5 are coprime. Knowing a number modulo 3 and modulo 5 uniquely identifies its remainder modulo 15.

For $M=M_1M_2$ with $\gcd(M_1,M_2)=1$, the theorem states that
$$x\bmod M\longleftrightarrow (x\bmod M_1,\ x\bmod M_2)$$
is a one-to-one correspondence that preserves addition and multiplication. If two integers have identical residues modulo both coprime moduli, their difference is divisible by both and therefore by the product. Conversely each pair of residues can be realized by a unique residue modulo the product, as the constructive method below shows.

**Why four square roots of 1 exist modulo 15.** If $r^2\equiv1\pmod\lbrace 15\rbrace $, then it is 1 modulo both 3 and 5. Modulo each odd prime, the only possibilities for $r$ are $+1$ or $-1$: a prime dividing $(r-1)(r+1)$ must divide one of the factors. Combine the choices independently:

| Mod 3 | Mod 5 | Unique residue mod 15 | Useful? |
|---|---|---:|---|
| +1 | +1 | 1 | no |
| -1 | -1 | 14 | no |
| +1 | -1 | 4 | yes |
| -1 | +1 | 11 | yes |

For example 4 leaves remainder 1 mod 3 and 4 (which is -1) mod 5. The mixed signs split the prime factors. For a product of three distinct odd primes such as $3\cdot7\cdot11$, there are $2\cdot2\cdot2=8$ square roots of 1 by the same argument. More generally, an odd modulus with at least two distinct prime factors has at least four such roots, including non-trivial ones (choose signs independently modulo its coprime prime-power factors).

**Slide example: reconstruct a number.** Find $x\bmod15$ such that $x\equiv2\pmod3$ and $x\equiv3\pmod5$. The residues congruent to 3 mod 5 in 0–14 are 3, 8, 13. Their remainders mod 3 are 0, 2, 1. Only 8 satisfies both conditions. Thus $x\equiv8\pmod\lbrace 15\rbrace $.

**General calculation using extended Euclid.** Let $a_1,a_2$ be the desired remainders modulo $M_1,M_2$. Find integers $u,v$ with $uM_1+vM_2=1$. Define
$$x=a_2uM_1+a_1vM_2.$$
Modulo $M_1$, the first term is 0, and $vM_2\equiv1$ from the Bézout identity, so $x\equiv a_1$. Modulo $M_2$, the second term is 0 and $uM_1\equiv1$, so $x\equiv a_2$. This constructs the desired solution. For $M_1=3,M_2=5$, $2\cdot3+(-1)\cdot5=1$, giving $u=2,v=-1$. With $a_1=2,a_2=3$,
$$x=3\cdot2\cdot3+2\cdot(-1)\cdot5=18-10=8.$$
Check $8\bmod3=2$ and $8\bmod5=3$. The CRT is also why RSA decrypts even for messages that are not coprime to the modulus. The professor uses it to motivate the existence of useful roots; the supplied recording does not provide a full probability proof for random-base order finding.

**Interactive visualization — Chinese remainder theorem and square roots**

[Open Chinese remainder theorem and square roots](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/chinese-remainder.html)

**What to observe:** Choose the two target remainders and see the unique matching position. Try mixed sign patterns to recover 4 and 11 modulo 15.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/chinese-remainder.html"
  title="Chinese remainder theorem and square roots"
  minHeight={560}
/>

**Check Your Understanding:** (1) Which residue gives +1 modulo 3 and -1 modulo 5? (2) How many square roots of 1 are there modulo the product of three distinct odd primes? Answers: 4; 8.

### 3.22 From order to a square root: the second complete factoring example

*Source: PDF pp. 58–60, slide 19.*

Let $M=21$ and choose $A=2$ (gcd 1). The cycle from section 3.17 is $1\to2\to4\to8\to16\to11\to1$. Thus $s=6$. It is even, so use the halfway point:
$$r=A^{s/2}\bmod M=2^3\bmod21=8.$$
Check $8^2=64=3\cdot21+1$ and $8\ne1,20$. Then
$$\begin{aligned}\gcd(r-1,M)&=\gcd(7,21)=7,\\\gcd(r+1,M)&=\gcd(9,21)=3. \end{aligned}$$
For the second gcd, $21=2\cdot9+3$ and $9=3\cdot3+0$, so it is 3. We have factored $21=3\cdot7$. All operations except obtaining the order are already efficient classical computations. The small hand calculation of the order would become slow if the cycle were enormous.

### 3.23 How the quantum part connects back to phase estimation

*Source: professor's closing recap and PDF pp. 2–5, 39–41, 60. The following explicit eigenvector expansion is a supplementary derivation of the recap, not a claim that the next lecture's full circuit was supplied.*

The input $|1\rangle$ is convenient, even though it is not usually an eigenvector of modular multiplication. Let $|b_j\rangle=|A^j\bmod M\rangle$ for $j=0,\ldots,s-1$. Then $U_A|b_j\rangle=|b_\lbrace j+1\bmod s\rbrace \rangle$. This is a cyclic shift. Define a Fourier-pattern vector
$$|u_\ell\rangle=\frac1{\sqrt s}\sum_{j=0}^{s-1}e^{-2\pi i\ell j/s}|b_j\rangle,\quad\ell=0,1,\ldots,s-1.$$
The coefficients all have magnitude $1/\sqrt s$; the sign in their phase is negative so the eigenvalue has positive phase. Apply $U_A$:
$$U_A|u_\ell\rangle=\frac1{\sqrt s}\sum_{j=0}^{s-1}e^{-2\pi i\ell j/s}|b_{j+1\bmod s}\rangle.$$
Relabel $k=j+1\bmod s$. Then $j=k-1$ modulo $s$, and changing by a multiple of $s$ does not change the exponential. Consequently
$$\begin{aligned}U_A|u_\ell\rangle&=\frac1{\sqrt s}\sum_{k=0}^{s-1}e^{-2\pi i\ell(k-1)/s}|b_k\rangle\\&=e^{2\pi i\ell/s}\left(\frac1{\sqrt s}\sum_{k=0}^{s-1}e^{-2\pi i\ell k/s}|b_k\rangle\right)\\&=e^{2\pi i\ell/s}|u_\ell\rangle.\end{aligned}$$
So each eigenphase is $\ell/s$. For $s=4$ the four eigenvectors have amplitude patterns (each row divided by 2):

| $\ell$ | Coefficients in cycle order | Eigenvalue | Phase |
|---:|---|---|---|
| 0 | $1,1,1,1$ | 1 | 0 |
| 1 | $1,-i,-1,i$ | $i$ | $1/4$ |
| 2 | $1,-1,1,-1$ | -1 | $1/2$ |
| 3 | $1,i,-1,-i$ | $-i$ | $3/4$ |

For example, shifting the $\ell=1$ coefficients produces $(i,1,-i,-1)/2$, exactly $i$ times the original coefficients. This verifies one eigenvector directly without a complicated matrix calculation.

Why is $|1\rangle$ usable? Summing all $s$ eigenvectors and dividing by $\sqrt s$ yields $\frac1s\sum_j(\sum_\ell e^\lbrace -2\pi i\ell j/s\rbrace )|b_j\rangle$. For $j=0$ the inner sum is $s$, giving coefficient 1. For other $j$, it is a geometric sum of all powers of a nontrivial $s$-th root of unity, equal to 0. Thus
$$|1\rangle=|b_0\rangle=\frac1{\sqrt s}\sum_{\ell=0}^{s-1}|u_\ell\rangle.$$
Each eigenphase has weight $1/s$. QPE on $|1\rangle$ can therefore sample an estimate of $\ell/s$ for uniformly distributed $\ell$ (subject to the precision distribution of QPE). For an order of 4 and three counting qubits, phases $0,1/4,1/2,3/4$ correspond exactly to integer measurements $0,2,4,6$, each with probability $1/4$. Measuring $2$ gives $2/8=1/4$, revealing denominator 4. Measuring $4$ gives $1/2$, whose reduced denominator 2 is not the full order; measuring 0 tells us little. Multiple samples, rational reconstruction and verification are necessary in general. When the order does not divide $T$, the phase will only be approximated; the full method of recovering $s$ is the next part of the course and is not present here.

**Interactive visualization — From a cycle length to phase-estimation peaks**

[Open From a cycle length to phase-estimation peaks](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/order-phase-bridge.html)

**What to observe:** Choose cycle length s and counting width t. The simulator computes the phase mixture for |1⟩; notice exact peaks for s=4 and approximate peaks for s=6. This is a conceptual preview, not a full scalable factoring implementation.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/order-phase-bridge.html"
  title="From a cycle length to phase-estimation peaks"
  minHeight={560}
/>

**The big picture:** the quantum machine does not need to try every possible factor. Classical mathematics converts factoring to order finding; modular multiplication gives a reversible operation; the cycle length determines its eigenphases; phase estimation exposes those phases; classical GCD then extracts a factor. The complete scalable order recovery is the remaining step beyond this recording.

**Check Your Understanding:** (1) Why are possible eigenphases fractions with denominator $s$? (2) Does a measured reduced fraction $1/2$ necessarily imply the order is 2? Answers: $U^s=I$ on the cycle, so eigenvalues are $s$-th roots of unity; no, it might be $2/4$, $3/6$, etc.

## 4. Important formulas

| Formula | Meaning / use |
|---|---|
| $T=2^t$ | Number of counting basis labels for $t$ qubits |
| $F_T\vert x\rangle=T^\lbrace -1/2\rbrace \sum_y e^\lbrace 2\pi ixy/T\rbrace \vert y\rangle$ | QFT of a basis state |
| $U\vert u\rangle=e^\lbrace 2\pi i\varphi\rbrace \vert u\rangle$ | Unitary eigenvector relation |
| $\hat\varphi=k/T$ | Estimate obtained from measured counting integer $k$ |
| $P(k)=\vert T^\lbrace -1\rbrace \sum_y e^\lbrace 2\pi iy(\varphi-k/T)\rbrace \vert ^2$ | Ideal QPE output distribution |
| $P(\text\lbrace nearest\rbrace )\ge4/\pi^2$ | Conditional on an eigenphase, nearest-grid success bound |
| $a\equiv b\pmod M\iff M\mid(a-b)$ | Equal remainder |
| $\gcd(a,b)=\gcd(b,a\bmod b)$ | Euclid's recursion |
| $ua+vb=\gcd(a,b)$ | Extended Euclid / Bézout identity |
| $a^\lbrace -1\rbrace \text\lbrace  exists mod \rbrace M\iff\gcd(a,M)=1$ | Inverse condition |
| $\phi(pq)=(p-1)(q-1)$ | Totient for distinct primes |
| $ed\equiv1\pmod\lbrace \phi(M)\rbrace $ | RSA exponent relationship |
| $c=m^e\bmod M$; $m=c^d\bmod M$ | Textbook RSA encryption and decryption |
| $A^x=\prod_\lbrace j:x_j=1\rbrace  A^\lbrace 2^j\rbrace $ | Fast exponentiation using binary bits |
| $s=\operatorname\lbrace ord\rbrace _M(A)$ | Smallest positive $s$ such that $A^s\equiv1$ |
| $s\mid\phi(M)$; $A^\lbrace \phi(M)\rbrace \equiv1$ | Order divides group size; Euler theorem |
| $U_A\vert y\rangle=\vert Ay\bmod M\rangle$ | Reversible modular multiplier for coprime $A$ |
| $f(x+s)=f(x)$ | Periodicity of $A^x\bmod M$ |
| $x=a_2uM_1+a_1vM_2$ | CRT solution when $uM_1+vM_2=1$ |
| $r=A^\lbrace s/2\rbrace \bmod M$ | Half-power for an even order |
| $\gcd(r\pm1,M)$ | Factor extraction if $r^2\equiv1$, $r\not\equiv\pm1$ |
| $\varphi_\ell=\ell/s$ | Eigenphases of the cycle of length $s$ |

**Notation reminder:** $\phi(M)$ is Euler's totient (integer count); $\varphi$ is a quantum phase (fraction of a full turn). They are different even though the Greek letters look similar. $M$ is the modulus to factor, $m$ is the message, $A$ is the chosen base, $s$ is the order, and $r$ is the half-power residue. $n$ denotes modulus bit length and $t$ the number of counting qubits in these notes.

## 5. Key concepts summary

| Question | Answer |
|---|---|
| What is hard in RSA? | Factoring a large public modulus into its secret primes. |
| What can classical computation do efficiently? | Multiplication, primality testing, GCD, modular inverses, modular powers. |
| Why restrict to coprime bases? | They have inverses, making modular multiplication reversible. |
| What is the order? | The first positive power returning to 1 modulo M. |
| Why is the order useful? | A suitable even order yields a non-trivial square root of 1 and therefore a factor. |
| Why does quantum computing enter? | The order is a cycle length encoded in eigenphases of a unitary permutation. QPE estimates those phases. |
| Why not just measure the superposition? | A measurement gives only one outcome; the inverse QFT uses interference to expose phase information. |
| Does one run always succeed? | No. A base may fail the number-theory conditions, or a phase sample may not reveal the full order. |

## 6. Glossary

| Term | Simple meaning | Why it matters |
|---|---|---|
| Prime | Integer greater than 1 with only 1 and itself as positive divisors | Building blocks of RSA modulus |
| Factorization | Breaking an integer into factors | Main problem Shor solves |
| Modulus | Number used for remainder arithmetic | Determines the modular world |
| Congruence | Two numbers have the same remainder | Enables modular algebra |
| GCD | Largest common divisor | Extracts factors and tests invertibility |
| Coprime | GCD equals 1 | Allows reversible multiplication |
| Inverse | Multiplier that produces 1 modulo M | Undoes multiplication; computes RSA d |
| Euclid's algorithm | Repeated remainder calculation | Efficient GCD |
| Bézout identity | Integer combination equal to GCD | Gives inverses |
| Totient | Count of residues coprime to M | RSA key generation and group size |
| Multiplicative group | Invertible residues under modular multiplication | Domain of equal-length cycles |
| Order | Smallest positive power returning 1 | Hidden period needed for factoring |
| Period | Smallest positive shift leaving a function unchanged | Quantum pattern-finding target |
| Permutation | Reversible rearrangement | Creates a unitary matrix |
| Cycle | Repeated applications returning to the start | Length equals the order on the group |
| Eigenvector | Nonzero vector scaled by a transformation | Input to phase estimation |
| Eigenvalue | Scaling factor for an eigenvector | Its complex phase encodes the cycle |
| Root of unity | Complex number whose integer power is 1 | Eigenvalues of cyclic permutations |
| Non-trivial modular square root | Residue not ±1 whose square is 1 | Produces factors via GCD |
| CRT | Combines residues from coprime moduli | Explains multiple modular roots |
| QFT | Quantum change to a Fourier basis | Enables phase interference |
| QPE | Quantum phase estimation | Samples phases of a unitary |
| Oracle | Implemented operation supplied to the quantum algorithm | Here, modular multiplication/powers |
| Post-quantum cryptography | Cryptographic methods designed to resist quantum attacks | Motivated in part by Shor's algorithm |

## 7. Practice questions

### A. Conceptual

1. Explain in your own words why multiplying two primes and factoring their product have different computational difficulty.
2. Why is $A=5$ not permitted for order finding modulo 15? Is it useless for factoring 15?
3. Why is a permutation matrix unitary? How do cycles appear in repeated application?
4. What is the difference between $\phi(M)$ and a phase $\varphi$?
5. Explain why the professor says the quantum part of Shor's algorithm is surrounded by classical computation.

### B. Numerical

6. Calculate $-7\bmod15$, $8\cdot11\bmod15$, and $\gcd(48,18)$.
7. Use extended Euclid to find $7^\lbrace -1\rbrace \pmod\lbrace 26\rbrace $.
8. Compute $3^\lbrace 13\rbrace \bmod17$ by repeated squaring. Show the binary exponent decomposition.
9. List $\mathbb Z_\lbrace 10\rbrace ^*$ and compute the order of 3 modulo 10.
10. For $M=35,A=2$, compute the order using small modular multiplications, then extract factors using the half-power.
11. Reconstruct $x\bmod15$ from $x\equiv1\pmod3$, $x\equiv2\pmod5$.
12. For textbook RSA with $p=3,q=11,e=3,m=4$, calculate $M,\phi(M),d,c$ and decrypt.

### C. Application and quantum connection

13. For $M=21,A=4$, show exactly why the order-to-factor method fails. What should the algorithm do?
14. A permutation contains a cycle of length 8. List its possible eigenphases. With $t=3$ counting qubits, which measurement integers can QPE output for the uniform eigenvector mixture on that cycle?
15. With $t=3$ and exact eigenphase $3/8$, describe the output of phase estimation after inverse QFT. What changes if $\varphi=0.4$?
16. If the true order is 6 and the exact sampled phase is $2/6$, what reduced fraction is observed? Why is it dangerous to assume its denominator is always the order?
17. Use the CRT to explain why the residue 11 is useful for factoring 15.

### D. Multiple choice

18. Which pair is coprime? A. (9,15) B. (8,15) C. (14,21) D. (6,12)
19. Which is the modular inverse of 2 mod 15? A. 1/2 B. 7 C. 8 D. 15
20. If $s$ is even and $r=A^\lbrace s/2\rbrace \equiv-1\pmod M$, what should we do? A. Claim M is prime B. Output 1 C. Retry with another A D. Always return r
21. The measurement in QPE returns: A. All eigenvalues in one run B. A sample of a phase estimate C. The secret primes directly D. The full state vector
22. For textbook RSA, $d$ is calculated as an inverse modulo: A. M B. p C. $\phi(M)$ D. m

### Answer section (try first, then compare)

1. Multiplication starts with known factors and is a polynomial-time arithmetic task. Factoring starts with their product and seeks unknown factors; no efficient general classical algorithm is known in the lecture. It is not proved impossible.
2. $\gcd(5,15)=5$, so 5 has no inverse mod 15. But that gcd immediately gives a non-trivial factor, making order finding unnecessary.
3. Its columns are distinct basis vectors and are orthonormal; therefore $P^\dagger P=I$. Following the repeated permutation must revisit the starting point because the map is finite and reversible.
4. Totient counts invertible residues; phase specifies a complex unit-circle eigenvalue in turns.
5. Classical preparation chooses a base and performs gcd, modular powers and reversible arithmetic design. The quantum subroutine estimates a phase to learn an order. Classical post-processing uses gcd to obtain factors, possibly retrying.
6. $-7+15=8$; $88=5\cdot15+13$ gives 13. $48=2\cdot18+12$, $18=1\cdot12+6$, $12=2\cdot6+0$, so gcd is 6.
7. $26=3\cdot7+5$, $7=1\cdot5+2$, $5=2\cdot2+1$. Thus $1=5-2(7-5)=3\cdot5-2\cdot7=3(26-3\cdot7)-2\cdot7=3\cdot26-11\cdot7$. The inverse is $-11\equiv15\pmod\lbrace 26\rbrace $. Check $7\cdot15=105=4\cdot26+1$.
8. $13=8+4+1$. $3^2=9$; $3^4\equiv81\equiv13$; $3^8\equiv169\equiv16$. Multiply $16\cdot13\equiv4$, then $4\cdot3=12$. Answer 12.
9. $\\lbrace 1,3,7,9\\rbrace $. Powers of 3: $3,9,7,1$. Order 4.
10. Starting at 1, the residues are $1,2,4,8,16,32,29,23,11,22,9,18,1$ (each step multiplies by 2 and reduces mod 35). Order 12, so $r=2^6\bmod35=29$. $\gcd(28,35)=7$, $\gcd(30,35)=5$. Product 35.
11. Candidates congruent to 2 mod 5: 2,7,12. Only 7 has remainder 1 mod 3. Answer 7.
12. $M=33$, $\phi(M)=20$. $3\cdot7=21\equiv1\pmod\lbrace 20\rbrace $, so $d=7$. $c=4^3\bmod33=64\bmod33=31$. Since $31\equiv-2$, $31^7\equiv(-2)^7=-128\equiv4\pmod\lbrace 33\rbrace $ (add $4\cdot33$). The message is recovered.
13. $4^1\equiv4$, $4^2\equiv16$, $4^3\equiv1$ mod 21. The order 3 is odd, so no integer half-order exists. Retry with another base, for example 2.
14. Phases $0,1/8,2/8,3/8,4/8,5/8,6/8,7/8$. With $T=8$, integers 0 through 7 each occur with probability $1/8$ in the ideal uniform mixture.
15. For $3/8$, the inverse QFT yields $|011\rangle$ exactly. For 0.4, the nearest grid point is still $3/8=0.375$ but the outcome is probabilistic, with other possible labels.
16. $2/6=1/3$. The denominator 3 is smaller than the true order 6. More samples and checking the candidate using modular powers are needed.
17. $11\equiv-1\pmod3$ and $11\equiv+1\pmod5$. So $11-1=10$ is divisible by 5 and $11+1=12$ by 3. GCDs with 15 give 5 and 3.
18. B: gcd(8,15)=1.
19. C: $2\cdot8=16\equiv1$.
20. C: the trivial square root gives no non-trivial factor in this branch.
21. B: one measured estimate, not all phase values or factors.
22. C: $ed\equiv1\pmod\lbrace \phi(M)\rbrace $.

## 8. Final revision notes

Before an exam, reproduce the following chain without looking:

1. $M=pq$; recovering $p,q$ reveals the totient and RSA private exponent.
2. Choose a base $A$; if gcd with $M$ is nontrivial, stop.
3. For coprime $A$, multiplication by $A$ is reversible and its cycles in $\mathbb Z_M^*$ all have length $s$.
4. $s$ is the smallest positive exponent with $A^s\equiv1$.
5. Quantum phase estimation helps find that order because the cycle has eigenphases $\ell/s$.
6. For even $s$, take $r=A^\lbrace s/2\rbrace \bmod M$. If $r\not\equiv\pm1$, use $\gcd(r-1,M)$ and $\gcd(r+1,M)$ to obtain factors; otherwise retry.

**Two examples to memorize by understanding, not rote learning:** $15, A=7, s=4, r=4\to3,5$ and $21,A=2,s=6,r=8\to7,3$. The order is not the number being factored, and an eigenphase is not necessarily the order itself.

## 9. Interactive learning index

All files are standalone HTML with embedded CSS and JavaScript. They do not need an internet connection. The modular arithmetic demos use small bounded integer inputs to make each calculation visible; the QPE demos compute ideal mathematical probability distributions, not a hardware simulation.

- [QFT phase wheel](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/qft-phases.html) — Change the input x and see how every output amplitude changes direction while its magnitude stays constant.
- [Phase estimation probability explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/phase-estimation.html) — Select an exact phase and then a non-exact phase. Increase counting qubits; watch the grid become finer and the peak move. Use Sample to simulate measurement.
- [Phase estimation without an eigenvector](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/eigenphase-mixture.html) — Change the eigenvector weights and see the two phase peaks change. Both example phases are exactly representable.
- [Permutation and eigenphase cycle](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/permutation-cycle.html) — Step through the four-element cycle, and change its length. Observe how the possible phases divide a complete turn.
- [Modular arithmetic and inverse explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/modular-inverses.html) — Change the modulus and multiplier. Watch the products and see which choices have an inverse. Try 3 and 2 modulo 10.
- [RSA key, encryption and decryption walkthrough](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/rsa-toy.html) — Step through key generation, encryption, repeated squaring and recovery. Change the small primes, exponent or message.
- [15-position modular clock](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/modular-clock.html) — Move around the clock one step at a time. Change the starting value, number of steps, or modulus, including negative shifts.
- [Euclid and extended Euclid](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/euclidean-algorithm.html) — Step through the changing pairs, quotients, and remainders; then see how the coefficient updates produce a Bézout identity.
- [Fast modular exponentiation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/repeated-squaring.html) — Set base 2, exponent 13, modulus 21. Follow the binary bits, repeated squares, and chosen products; compare with the naive operation count.
- [Multiplication cycles and orders](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/order-cycles.html) — Choose M=15, A=7 and see the cycle return to 1 at step 4. Try A=4 or M=21, A=2. Non-coprime choices explain why the method requires an inverse.
- [Factor an integer using its order](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/factor-from-order.html) — Try the successful 15,7 example, then A=14, A=6, and 21,4. See the exact point each branch succeeds or requires a retry. The demo finds small orders classically only to illustrate the reduction.
- [Hidden period pattern explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/period-finding.html) — Watch colored function values appear in a row. Try to guess the smallest repeating block; reveal it and compare points separated by one period.
- [Chinese remainder theorem and square roots](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/chinese-remainder.html) — Choose the two target remainders and see the unique matching position. Try mixed sign patterns to recover 4 and 11 modulo 15.
- [From a cycle length to phase-estimation peaks](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-part-f/animations/order-phase-bridge.html) — Choose cycle length s and counting width t. The simulator computes the phase mixture for |1⟩; notice exact peaks for s=4 and approximate peaks for s=6. This is a conceptual preview, not a full scalable factoring implementation.

### Source and correction notes

The transcript is the source for the sequence, analogies and verbal emphasis, and the annotated PDF is the source for the slide formulas and diagrams. The supplied PDF consists of progressive reveal copies of slides 1–19, not 60 different topics. Repeated slide pages have been consolidated. Administrative discussion about screen sharing, breaks, assignments and meeting links was omitted because it is not subject content. Some automatic transcript phrases and live arithmetic slips were corrected explicitly in the worked examples: the order returns to 1 (not 0); $7^2\bmod15=4$; the coprime group mod 15 has 8 (not 12) elements; $3\cdot3\bmod10=9$; the four roots mod 15 are 1, 4, 11, 14; the RSA encryption modulus in the 21 example is 21, and the 48/50 gcd example factors 15. “Chinese Riemann theorem” in the transcript is Chinese remainder theorem. An arbitrary unitary's eigenvalues have magnitude 1, not necessarily finite roots of unity; the finite-root claim applies to permutation cycles. The date 1994 for Shor's algorithm follows the slides. Complexity and cryptography claims are treated as mathematical lecture context rather than verified current hardware or security news. Supporting derivations and small additional examples are identified in the notes; the supplied lecture ends before the full period-recovery procedure.
