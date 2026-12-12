---
title: "Core Algorithms Wrap-up (Part B)"
description: "Full Shor workflow, QPE, and continued fractions."
sidebar:
  order: 3
---

import LessonEmbed from '../../../../components/LessonEmbed.astro';

# Core Algorithms Wrap-up (Part B) — Shor's algorithm, from phase estimation to factors

**IIT Delhi | Quantum Computing and AI | Prof. Amit Kumar | Final core algorithms lecture**

This is a self-study companion to the *Core Algorithms Wrap-up Part B* lecture (slides 21–51, with incremental reveals and handwritten exercise pages). The explanation follows the spoken lecture: recap of factoring, construction of the unitary and its eigenvectors, preparation of the target, phase-estimation circuit, precision, continued fractions, retries and costs, then revision exercises and discussion. Material shown only on slides is included alongside the related spoken topic. Supplemental examples and corrections are explicitly identified.

## 1. Introduction — what are we actually trying to do?

Suppose I tell you that a number is 21, but I do not tell you which two prime numbers were multiplied to produce it. You may quickly find $3\times7=21$. Now imagine the number has hundreds of digits. Multiplying two known primes is easy; reversing that multiplication is believed to be hard for classical computers in general. The previous lecture explained why finding those factors threatens RSA encryption.

The remarkable idea is **not** to ask a quantum computer to try every possible divisor. Instead, we choose a number $A$, construct a repeating pattern by multiplying by $A$ modulo $M$, discover its repetition length using quantum phase estimation, then use ordinary arithmetic to recover a factor.

![Roadmap: from a composite number to its factors](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/images/shor-roadmap.svg)

For example, $M=15$, $A=7$:

- Classical setup: choose 7 and check $\gcd(7,15)=1$.
- Quantum order finding: recover the cycle length $s=4$ from a phase such as $1/4$.
- Classical finish: compute $7^\lbrace 4/2\rbrace \bmod15=4$, then $\gcd(4-1,15)=3$ and $\gcd(4+1,15)=5$.

The quantum step provides information about a pattern; the classical steps make that information useful. The difficult part of this lecture is the bridge from the cycle length to a phase and back to the exact integer length.

## 2. Prerequisite concepts

### 2.1 Remainders, congruence and coprimality

Imagine a clock with 15 positions numbered 0 through 14. After 14 the clock returns to 0. Modular arithmetic works this way. $49=3\times15+4$, so $49\bmod15=4$. We write $49\equiv4\pmod\lbrace 15\rbrace $: the two numbers leave the same remainder, or equivalently their difference is divisible by 15. The modulus is the number of positions, not the exponent.

The greatest common divisor (GCD) is the largest positive integer dividing both inputs. For example, the common divisors of 12 and 18 are 1, 2, 3 and 6, so $\gcd(12,18)=6$. If the GCD is 1, the numbers are **coprime** (they need not individually be prime). Euclid's algorithm computes this quickly: $18=1\cdot12+6$, $12=2\cdot6+0$. The last nonzero remainder is 6.

The notation $\mathbb Z_M^*$ means the invertible residue classes modulo $M$. These are the integers from 1 through $M-1$ coprime to $M$. For 15 this is $\\lbrace 1,2,4,7,8,11,13,14\\rbrace $. Each has a multiplicative inverse: $7\cdot13=91\equiv1\pmod\lbrace 15\rbrace $. Multiplying by an invertible number is reversible. The number of members is Euler's totient $\varphi(M)$; for distinct primes $p,q$, $\varphi(pq)=(p-1)(q-1)$. Here $\varphi(15)=8$.

An **order** $s$ is the smallest positive exponent for which $A^s\equiv1\pmod M$. Starting from 1 and multiplying by 7 gives residues $1,7,4,13,1$. Four multiplications return us to 1. Therefore $\operatorname\lbrace ord\rbrace _\lbrace 15\rbrace (7)=4$. Order is a period, not the number of elements of the entire group. By Lagrange's theorem, $s\mid\varphi(M)$, hence $s<M$ for $M>1$.

A **least common multiple** (LCM) is the smallest positive common multiple. Multiples of 2: 2,4,6,8; multiples of 3: 3,6,9. Thus $\operatorname\lbrace lcm\rbrace (2,3)=6$. In general $\operatorname\lbrace lcm\rbrace (a,b)=ab/\gcd(a,b)$ for positive integers. This will help combine incomplete measurements.

### 2.2 Complex numbers, roots of unity, and kets

The imaginary unit $i$ obeys $i^2=-1$. Multiplying by $i$ rotates a complex number counterclockwise by 90°. Starting from 1: $i^0=1$, $i^1=i$, $i^2=-1$, $i^3=-i$, $i^4=1$. Also $1/i=-i$, because $i(-i)=-i^2=1$. These four points are fourth roots of unity. A complex number on the unit circle is $e^\lbrace i\theta\rbrace =\cos\theta+i\sin\theta$, where $\theta$ is an angle in radians. Writing $\theta=2\pi\phi$ expresses phase $\phi$ as a fraction of a full turn.

For a positive integer $s$, let $\omega=e^\lbrace 2\pi i/s\rbrace $. Then $\omega^s=e^\lbrace 2\pi i\rbrace =1$. The distinct roots are $\omega^k$ for $k=0,1,\ldots,s-1$. For $s=4$ this is $1,i,-1,-i$. They sum to zero for $s>1$. More generally, for $0<j<s$, write $r=\omega^\lbrace -j\rbrace $; since $r\ne1$ and $r^s=1$, the geometric series satisfies
$$(1-r)(1+r+\cdots+r^{s-1})=1-r^s=0.$$
Divide by the nonzero number $1-r$: the sum is zero. For $j=0$, every term is 1 and the sum is $s$. This cancellation is the secret behind Fourier transforms and why we can start Shor's algorithm with an ordinary basis state.

A ket $|y\rangle$ represents a basis vector indexed by integer $y$, encoded as binary. Four qubits give 16 basis states; $|1\rangle=|0001\rangle$, $|7\rangle=|0111\rangle$. This does not mean $|1\rangle$ is one qubit. A superposition $|\psi\rangle=\sum_y c_y|y\rangle$ has complex amplitudes $c_y$. The probability of observing $y$ is $|c_y|^2$, and the squared magnitudes sum to 1. The bra is the conjugate transpose of a ket: conjugation changes $i$ to $-i$. For $c=a+ib$, $c^*c=(a-ib)(a+ib)=a^2+b^2$. This is why probabilities are nonnegative real numbers. Distinct basis states have inner product zero and each has norm 1.

### 2.3 Eigenvectors and quantum phase estimation (QPE)

A unitary operator $U$ preserves lengths and inner products. If $U|u\rangle=\lambda|u\rangle$ for a nonzero vector, $|u\rangle$ is an eigenvector and $\lambda$ its eigenvalue. Taking norms, $\|u\|=\|Uu\|=|\lambda|\|u\|$, so $|\lambda|=1$. Consequently $\lambda=e^\lbrace 2\pi i\phi\rbrace $ for $0\le\phi<1$. A general unitary's eigenvalues need not be roots of unity; here they are roots because the operator cycles after finitely many applications.

Quantum phase estimation gives an estimate of $\phi$ by applying controlled powers of $U$ and an inverse Quantum Fourier Transform. With $t$ control qubits and $N=2^t$, it returns an integer $\gamma$ representing $\gamma/N$. If $\phi=k/N$ for an integer $k$, the output is exactly $k$. Otherwise the nearest outcome is obtained with probability at least $4/\pi^2\approx0.4053$. This is a lower bound, not a fixed probability for all phases.

If the target is a superposition of orthonormal eigenvectors $\sum_k c_k|u_k\rangle$, measurement statistics are a mixture of their phase-estimation distributions, with weights $|c_k|^2$. You do not need to know the eigenvectors to supply a simple state that contains them.

**Check Your Understanding:** Why is 7 invertible modulo 15? What are the four fourth roots of unity? How many basis states are represented by 5 qubits? (Answers: GCD 1; $1,i,-1,-i$; $2^5=32$.)

## 3. Main lecture content

### 3.1 The order-finding problem and the big picture (PDF pp. 1–12)

**Simple explanation.** Imagine walking around a circular track. The order is the number of steps required to return to the starting point for the first time. We need that length without having to walk every step. For an $n$-bit composite $M$, $2^\lbrace n-1\rbrace \le M<2^n$. The order could be comparable to $M$. Trying successive exponents is therefore exponential in input length $n$, even if each multiplication is fast. No general polynomial-time classical order-finding algorithm is known.

**Why this helps factor a number.** Suppose $A$ is coprime to $M$ and its order $s$ is even. Let $r=A^\lbrace s/2\rbrace \bmod M$. By exponent rules,
$$r^2\equiv (A^{s/2})^2=A^s\equiv1\pmod M.$$
Rearrange: $r^2-1\equiv0\pmod M$. Use the difference of squares:
$$(r-1)(r+1)=r^2-1.$$
So $M$ divides the product. If $r\not\equiv1$ and $r\not\equiv-1\pmod M$, neither factor individually is divisible by $M$. They share proper factors with $M$. To see why $\gcd(r-1,M)>1$, suppose it were 1. Then $r-1$ would have an inverse; multiplying the congruence by that inverse would imply $r+1\equiv0$, a contradiction. Also $\gcd(r-1,M)<M$ because $r\ne1$. Thus GCD produces a nontrivial factor. The same reasoning applies to $r+1$. For odd $M=pq$ with distinct primes, these give the two prime factors.

**Algorithm from slides:** first handle even composite $M$ (factor 2), detect perfect powers such as $27=3^3$ by testing integer roots, and test primality when recursively factoring. Pick random $2\le A<M$. If $d=\gcd(A,M)>1$, you already have a factor. Otherwise find the order $s$ using quantum phase estimation. If $s$ is odd, retry. If $r=-1\pmod M$, retry. If $r=1$, then the candidate is not the true even order, so reject it as well. A successful GCD gives a proper factor. Repeat recursively if a factor is composite; at most $O(n)$ splits suffice. All steps other than order finding use efficient classical arithmetic.

**Worked example (15, 7).** $7^1=7$, $7^2=49\equiv4$, $7^3\equiv4\cdot7=28\equiv13$, $7^4\equiv13\cdot7=91\equiv1$. Hence $s=4$, $r=4$, and $r-1=3$, $r+1=5$. GCD gives 3 and 5. For a bad choice $A=14$, $14^2\equiv1$, but $r=14\equiv-1$; GCD(13,15)=1 and GCD(15,15)=15. Neither is useful. If $A=6$, GCD(6,15)=3 immediately, so no quantum step is needed.

**How often does the choice work?** The slide theorem assumes odd $M$ with at least two distinct prime factors and uniform $A\in\mathbb Z_M^*$. At least half of choices have even order with nontrivial halfway residue. This is not the probability of the complete quantum algorithm succeeding in one measurement. Examples:

| M | Good coprime A | Bad coprime A | Success among units |
|---|---|---|---|
| 15 | 2,4,7,8,11,13 | 1,14 | 6/8 = 75% |
| 21 | 2,8,10,11,13,19 | 1,4,16 (odd order); 5,17,20 (halfway -1) | 6/12 = 50% |

For uniform units, the expected number of independent choices is at most 2. Excluding 1 or finding a GCD early does not worsen the overall factoring chance.

**Optional proof sketch (PDF pp. 8–10).** Split $M=M_1M_2$ with odd coprime factors and take $M_1$ to be an odd prime power. By the Chinese remainder theorem (CRT), a uniform residue corresponds to independent uniform residues $A_1,A_2$ modulo the factors. If their orders are $s_1,s_2$, the global order is $s=\operatorname\lbrace lcm\rbrace (s_1,s_2)$, because the exponent must return both to 1 simultaneously. Write $s_i=2^\lbrace d_i\rbrace b_i$ with $b_i$ odd. If $d_1>d_2$, $s/2$ is still a multiple of $s_2$, so $A^\lbrace s/2\rbrace \equiv1\pmod\lbrace M_2\rbrace $; it cannot be globally $-1$ modulo odd $M_2$. It is not globally $+1$ either by minimality of $s$. The same argument works with roles reversed. A bad choice therefore requires equal $d_i$. The units modulo an odd prime power form a cyclic group of even size $L$. For a generator $g$, uniform $g^j$ has order $L/\gcd(L,j)$; odd $j$ (half the exponents) gives the maximum power of two in that order. Any fixed other power of two also has probability at most half. Since the two residues are independent, $\Pr(d_1=d_2)\le1/2$. This explains the bound; the cyclic-group theorem is assumed by the slides.

[Open the factoring workflow animation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/factoring-workflow.html). Try A=7, A=14 and A=6 for M=15. Observe which steps are classical, when the quantum step is necessary, and why a retry is not a mathematical error.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/factoring-workflow.html"
  title="Factoring Workflow"
  minHeight={560}
/>

**Common mistake:** the period is not itself necessarily a factor; $4$ is not a divisor of 15. It tells us which exponent to use in the GCD.

**Check Your Understanding:** (1) Why do we reject odd $s$? (2) Why does $r=-1$ fail? (3) What happens when GCD(A,M)>1? (Answers: cannot halve the order in the required integer exponent; one GCD is trivial; we already found a factor.)

### 3.2 The modular multiplication unitary and its cycles (PDF pp. 13–19)

We need a quantum gate whose eigenvalues contain the unknown order. The professor chooses the operator
$$U_A|y\rangle=|Ay\bmod M\rangle,$$
where $A$ is fixed and $y$ labels an input basis state. Do not confuse $A$ (the multiplier) with $y$ (the register's current value). The inverse on units is multiplication by $A^\lbrace -1\rbrace $. If $Ay\equiv Az$, multiply both sides by $A^\lbrace -1\rbrace $ and get $y\equiv z$. Distinct inputs go to distinct outputs. Thus the mapping is a permutation of the unit residues, so its matrix has one 1 in each row and column. It preserves inner products and is unitary.

For $M=15$, $A=7$, the professor's two cycles are
$$1\to7\to4\to13\to1,\qquad2\to14\to8\to11\to2.$$
Check the second: $2\cdot7=14$, $14\cdot7=98=6\cdot15+8$, $8\cdot7=56=3\cdot15+11$, $11\cdot7=77=5\cdot15+2$. Both have length 4. In general a unit $y$ returns after $j$ applications if $A^jy\equiv y$. Cancel the invertible $y$ to get $A^j\equiv1$. The first such positive $j$ is $s$, independently of $y$. Each cycle therefore has length $s$.

On the first cycle, use the ordered basis $B=(|1\rangle,|7\rangle,|4\rangle,|13\rangle)$. The first column of the matrix is the coordinates of $U_7|1\rangle=|7\rangle$, or $(0,1,0,0)^T$. The second is $(0,0,1,0)^T$, third $(0,0,0,1)^T$, fourth $(1,0,0,0)^T$. Thus
$$P=\begin{pmatrix}0&0&0&1\\1&0&0&0\\0&1&0&0\\0&0&1&0\end{pmatrix},\quad P\begin{pmatrix}a\\b\\c\\d\end{pmatrix}=\begin{pmatrix}d\\a\\b\\c\end{pmatrix}.$$
The first row selects $d$; second selects $a$; third $b$; fourth $c$. A ket's amplitude moves with the corresponding basis state. Four shifts return everything to where it began, so $P^4=I$.

**From cycle length to eigenvalues.** If $U_Au=\lambda u$, then $U_A^2u=U_A(\lambda u)=\lambda^2u$. After $s$ applications, $U_A^su=\lambda^su$. On the cycle $U_A^s=I$, so $u=\lambda^su$. Since $u\ne0$, $\lambda^s=1$. Thus the possible eigenvalues are the $s$-th roots of unity $e^\lbrace 2\pi ik/s\rbrace $, $k=0,\ldots,s-1$. The cycle size is encoded in these phases. Next we verify that every one of the possible roots actually occurs.

[Open modular cycle and matrix explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/modular-cycles.html). Change M and A, see the cycles, advance a shift and watch the basis-state mapping. Compare 15/7 and 21/2.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/modular-cycles.html"
  title="Modular Cycles"
  minHeight={560}
/>

**Check Your Understanding:** Why is multiplication by 7 reversible? What is the size of the first cycle? Why must $\lambda^4=1$? (Answers: inverse 13; 4; four shifts equal identity.)

### 3.3 Building eigenvectors from roots of unity (PDF pp. 14–23)

Think of four seats arranged in a circle, each containing a complex amplitude. A shift moves the occupants one seat forward. Is it possible to arrange the amplitudes so that the shifted arrangement differs only by one common rotation? Yes: choose consecutive powers of a root of unity.

On the cycle through a unit $y$, write $|c_j\rangle=|A^jy\bmod M\rangle$, $j=0,\ldots,s-1$. Let $\omega=e^\lbrace 2\pi i/s\rbrace $ and define
$$|u_k\rangle=\frac1{\sqrt s}\sum_{j=0}^{s-1}\omega^{-kj}|c_j\rangle,\qquad k=0,1,\ldots,s-1.$$
$j$ is the position around the cycle; $k$ chooses the root/phase; $\omega^\lbrace -kj\rbrace $ is its amplitude before normalization. The factor $1/\sqrt s$ makes the vector unit length: every root has modulus 1, so the sum of $s$ squared amplitudes is $s\cdot(1/s)=1$. For $k=0$ all amplitudes are equal; for $k=1$ they step backward by $2\pi/s$; for other k they rotate faster.

**Full derivation.** Apply the shift $U_A|c_j\rangle=|c_\lbrace j+1\bmod s\rbrace \rangle$ to the sum:
$$\begin{aligned}U_A|u_k\rangle&=\frac1{\sqrt s}\sum_{j=0}^{s-1}\omega^{-kj}|c_{j+1\bmod s}\rangle\\&=\frac1{\sqrt s}\sum_{\ell=0}^{s-1}\omega^{-k(\ell-1)}|c_\ell\rangle\\&=\frac1{\sqrt s}\sum_{\ell=0}^{s-1}\omega^k\omega^{-k\ell}|c_\ell\rangle\\&=\omega^k\frac1{\sqrt s}\sum_{\ell=0}^{s-1}\omega^{-k\ell}|c_\ell\rangle\\&=\omega^k|u_k\rangle.\end{aligned}$$
Here $\ell$ is the new position after shifting. At wraparound, $j=s-1$ and $\ell=0$. Its amplitude $\omega^\lbrace -k(s-1)\rbrace =\omega^\lbrace -ks\rbrace \omega^k=\omega^k$ because $\omega^s=1$. Therefore the relabeling is legitimate even for the first seat. We intentionally used negative powers in the eigenvector so the eigenvalue has a positive exponent. Thus $\lambda_k=\omega^k=e^\lbrace 2\pi ik/s\rbrace $ and the phase is $\phi=k/s$.

**Example: all four eigenvectors of $U_7$ modulo 15.** Here $\omega=i$, $1/\sqrt4=1/2$. Basis order is 1,7,4,13, NOT sorted decimal order.

| k | Unnormalized amplitudes in that order | Eigenvalue | Phase |
|---:|---|---|---|
| 0 | $1,1,1,1$ | 1 | 0 |
| 1 | $1,-i,-1,i$ | $i$ | $1/4$ |
| 2 | $1,-1,1,-1$ | $-1$ | $2/4$ |
| 3 | $1,i,-1,-i$ | $-i$ | $3/4$ |

Divide every row by 2 to get its normalized vector. For k=1, $i^\lbrace -1\rbrace =-i$, $i^\lbrace -2\rbrace =-1$, $i^\lbrace -3\rbrace =i$. Verify manually:
$$\begin{aligned}u_1&=\tfrac12(|1\rangle-i|7\rangle-|4\rangle+i|13\rangle),\\U_7u_1&=\tfrac12(|7\rangle-i|4\rangle-|13\rangle+i|1\rangle)\\&=\tfrac12(i|1\rangle+|7\rangle-i|4\rangle-|13\rangle)\\&=i\,\tfrac12(|1\rangle-i|7\rangle-|4\rangle+i|13\rangle)=iu_1.\end{aligned}$$
Matrix check: multiplying $P\cdot(1,-i,-1,i)^T/2$ gives $(i,1,-i,-1)^T/2$. Multiplying the original vector by $i$ gives exactly the same vector, since $i(-i)=1$ and $i(i)=-1$.

**Orthogonality.** To calculate $\langle u_a|u_b\rangle$, conjugate the first vector: $\omega^\lbrace -aj\rbrace $ becomes $\omega^\lbrace aj\rbrace $. Distinct basis kets have zero cross inner product, so only equal j terms remain:
$$\langle u_a|u_b\rangle=\frac1s\sum_{j=0}^{s-1}\omega^{(a-b)j}.$$
For $a=b$ the sum is $s$, giving 1; otherwise the geometric sum is zero. Hence these $s$ vectors form an orthonormal basis for that cycle. Other cycles supply other eigenvectors with the same eigenvalues. For the second cycle of 15, $\frac12(|2\rangle-i|14\rangle-|8\rangle+i|11\rangle)$ also has eigenvalue $i$. Thus repeated eigenvalues can have multiple independent eigenvectors. Across the units of 15 there are eight basis states and eight independent eigenvectors, but only four distinct eigenvalues.

[Open eigenvector shift and roots-of-unity animation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/cycle-eigenvectors.html). Select k=0,1,2,3 and compare the original phasor arrows to the shifted ones. All arrows rotate by the same angle $2\pi k/4$.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/cycle-eigenvectors.html"
  title="Cycle Eigenvectors"
  minHeight={560}
/>

**Common mistakes:** Do not use a plus exponent with the same eigenvalue convention. A positive-exponent Fourier vector yields the conjugate eigenvalue for this direction of shift. Do not confuse the eigenvalue $i$ with its phase $1/4$.

**Check Your Understanding:** (1) Why divide by 2? (2) What is the eigenvalue for k=2? (3) Why can two independent vectors have eigenvalue i? (Answers: normalization; -1; distinct cycles have the same length.)

### 3.4 We do not need to know the eigenvector! (PDF pp. 23–26)

The professor now raises a crucial objection: to make $u_k$ we would need to know $s$, but $s$ is exactly what we are looking for. That would be circular. Instead prepare the very easy basis state $|1\rangle$ (on an n-bit target, all bits zero except the least significant bit).

For the four vectors above, add their coefficients column by column:

| Basis ket | Sum before dividing by 2 |
|---|---|
| $\vert 1\rangle$ | $1+1+1+1=4$ |
| $\vert 7\rangle$ | $1-i-1+i=0$ |
| $\vert 4\rangle$ | $1-1+1-1=0$ |
| $\vert 13\rangle$ | $1+i-1-i=0$ |

Since each $u_k$ already carries the factor 1/2, their sum is $2|1\rangle$. Divide by 2 once more:
$$|1\rangle=\frac12(u_0+u_1+u_2+u_3).$$
General proof, using the cycle through 1 ($|c_j\rangle=|A^j\bmod M\rangle$):
$$\begin{aligned}\frac1{\sqrt s}\sum_k|u_k\rangle&=\frac1s\sum_{k=0}^{s-1}\sum_{j=0}^{s-1}\omega^{-kj}|c_j\rangle\\&=\frac1s\sum_{j=0}^{s-1}\left(\sum_{k=0}^{s-1}\omega^{-kj}\right)|c_j\rangle\\&=\frac1s(s|c_0\rangle+0+\cdots+0)\\&=|1\rangle.\end{aligned}$$
The term for $j=0$ contributes $s$ because all powers are 1; for other j, the roots cancel. The identity means the target is a uniform superposition in the eigenbasis even though it is a single computational basis state. Phase estimation samples the phase associated with a uniformly random $k$. Each eigenbasis coefficient is $1/\sqrt s$, and its squared magnitude is $1/s$. No one secretly prepares an eigenvector or measures k directly. In exact phase estimation, reading the control outcome selects the associated target eigenvector; in approximate QPE the target may remain a superposition conditioned on the observed outcome (the slide's “used eigenvector” is a useful statistical interpretation).

For $s=4$ and $t=3$, $N=8$. The four phases $0,1/4,1/2,3/4$ give integers $0,2,4,6$ because $\gamma=N\phi$. Each appears with probability 1/4. The result $\gamma=4$ is not the order: $4/8=1/2$ is the reduced phase and only suggests a divisor 2.

[Open eigenvector cancellation animation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/eigenvector-cancellation.html). Add rows one at a time, then see the final normalization. The non-1 columns cancel even though their individual amplitudes were nonzero.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/eigenvector-cancellation.html"
  title="Eigenvector Cancellation"
  minHeight={560}
/>

**Check Your Understanding:** Why is $|1\rangle$ easy to prepare? What is the probability associated with a given k? Is $|1\rangle$ an eigenvector of $U_7$? (Answers: bit string 0001 for 4 qubits; $1/s$; no, it maps to $|7\rangle$.)

### 3.5 Controlled powers, and the actual quantum circuit (PDF pp. 26–29)

The second obstacle is that QPE asks us to implement $U_A, U_A^2, U_A^4,\ldots,U_A^\lbrace 2^\lbrace t-1\rbrace \rbrace $. If we executed the last operation by applying $U_A$ that many times, the circuit would be exponential. But modular arithmetic provides a shortcut.
$$U_A^2|y\rangle=|A(Ay\bmod M)\bmod M\rangle=|A^2y\bmod M\rangle.$$
After $m$ applications, $U_A^m|y\rangle=|A^my\bmod M\rangle$. Define the constants $C_j=A^\lbrace 2^j\rbrace \bmod M$. Classically compute $C_0=A\bmod M$, $C_\lbrace j+1\rbrace =C_j^2\bmod M$. Each controlled power is one reversible modular multiplication by a known constant $C_j$. It is not $2^j$ separate gates implementing the full operator. For $A=2$, $M=21$, $C_0=2$, $C_1=4$, $C_2=16$, $C_3=256\bmod21=4$, and so on. For $A=7$, $M=15$, the sequence is 7,4,1,1,... .

Suppose the three control bits are $x_2x_1x_0=101_2=5$. The controlled gates with $j=0$ and $j=2$ act; $j=1$ is inactive. On target $|1\rangle$, for A=2, M=21, the steps are $1\to2\to2\to2\cdot16\bmod21=11$. The final target is $|2^5\bmod21\rangle=|11\rangle$. Generally $x=\sum_j 2^jx_j$ and the product of active constants is $\prod_j A^\lbrace 2^jx_j\rbrace =A^x$ modulo M. Therefore the controlled powers map $|x\rangle|1\rangle$ to $|x\rangle|A^x\bmod M\rangle$.

**Register sizes.** Let $n$ be the number of bits needed to represent M. Use an n-qubit target, plus workspace if needed, and $t\approx2n$ control qubits, with $N=2^t$. Choose the smallest power of 2 satisfying $N\ge M^2$ so $M^2\le N<2M^2$ (why in §3.7). For M=21, $n=5$, $M^2=441$, $N=512=2^9$, so $t=9$. The two registers have 14 data qubits, plus arithmetic ancillas. For M=15, n=4 and t=8.

**What about unused basis states?** The professor defines $U_A$ on units, but n qubits represent all numbers 0 through $2^n-1$. A valid extension fixes the non-unit and out-of-range labels while permuting the unit labels. Another common extension multiplies all residues below M by A modulo M and fixes labels $\ge M$. Both are reversible when gcd(A,M)=1, and both agree on the cycle through 1. Starting in 1 never visits the other states. It is incorrect to apply a non-injective mapping to every possible binary label and call it unitary.

![Three-control-qubit schematic of the quantum step](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/images/qpe-circuit.svg)

**Gate by gate:**

1. Initialize controls to $|0\rangle^\lbrace \otimes t\rbrace $ and target to $|1\rangle$.
2. Apply Hadamard to each control. Since $H|0\rangle=(|0\rangle+|1\rangle)/\sqrt2$, the joint control state is $\frac1\lbrace \sqrt N\rbrace \sum_\lbrace x=0\rbrace ^\lbrace N-1\rbrace |x\rangle$. For three qubits this is eight equally weighted terms, each amplitude $1/\sqrt8$.
3. Apply controlled modular multiplications. On an eigenvector $u_k$, $U_A^xu_k=(e^\lbrace 2\pi ik/s\rbrace )^xu_k=e^\lbrace 2\pi ikx/s\rbrace u_k$. The joint state is $\frac1\lbrace \sqrt N\rbrace \sum_x e^\lbrace 2\pi ikx/s\rbrace |x\rangle u_k$. The phase has been kicked back to the control register.
4. Apply inverse QFT to controls only. Its action is $F_N^\dagger|x\rangle=\frac1\lbrace \sqrt N\rbrace \sum_\lbrace \gamma=0\rbrace ^\lbrace N-1\rbrace e^\lbrace -2\pi ix\gamma/N\rbrace |\gamma\rangle$. Multiplying amplitudes gives
$$\frac1N\sum_{\gamma=0}^{N-1}\left(\sum_{x=0}^{N-1}e^{2\pi ix(k/s-\gamma/N)}\right)|\gamma\rangle u_k.$$
5. Measure controls. Their integer result is $\gamma$; target need not be measured. The QFT output is exactly $\gamma=N k/s$ if integral. Otherwise amplitudes concentrate around it.

The controlled gates cost about $O(n^2)$ elementary gates each in the slide's arithmetic model; $t=O(n)$ such gates give $O(n^3)$. The inverse QFT costs $O(t^2)=O(n^2)$. This explains why the multiplications, not the final Fourier transform, dominate.

[Open the gate-by-gate controlled modular exponentiation animation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/controlled-powers-circuit.html). Choose x and watch the activated multipliers; the circuit shows a single basis branch, with a separate stage describing the full superposition. Compare x=5 on 21/2.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/controlled-powers-circuit.html"
  title="Controlled Powers Circuit"
  minHeight={560}
/>

**Check Your Understanding:** Why not apply $U_A$ repeatedly? What does control bit 0 do? Which register is measured? (Answers: precompute constants; leaves target unchanged; controls.)

### 3.6 Measurement: exact phases and approximate peaks (PDF pp. 30–36)

The output is a measured integer, not a real number with infinitely many decimal digits. The quantum computer gives us a number $\gamma/N$ near some $k/s$. If $s$ divides $N$, every phase has an exact binary representation of t bits. Otherwise only some phases may be exact. For $s=6$, $N=512$, k=0 or 3 are exact, while 1/6, 2/6, 4/6 and 5/6 are approximate. The latent k is uniform because the target started at 1.

For a fixed k, define $\delta=k/s-\gamma/N$. The amplitude is $a_\gamma=\frac1N\sum_\lbrace x=0\rbrace ^\lbrace N-1\rbrace e^\lbrace 2\pi i x\delta\rbrace $. If $\delta$ is an integer, all terms are 1, giving probability 1. If not, set $z=e^\lbrace 2\pi i\delta\rbrace $; multiplying the geometric sum by $1-z$ gives $1-z^N$. Thus $a_\gamma=(1-z^N)/(N(1-z))$. The identity $|1-e^\lbrace 2i\theta\rbrace |=2|\sin\theta|$ follows from factoring $e^\lbrace i\theta\rbrace (e^\lbrace -i\theta\rbrace -e^\lbrace i\theta\rbrace )=-2i e^\lbrace i\theta\rbrace \sin\theta$. Squaring the amplitude yields
$$P(\gamma\mid k)=\frac{\sin^2(\pi N\delta)}{N^2\sin^2(\pi\delta)}$$
with the limiting value 1 at integer $\delta$. The actual control probability is the average $P(\gamma)=\frac1s\sum_k P(\gamma\mid k)$ because the target eigenvectors are orthogonal. This is the formula used in the interactive probability graph.

**Why at least $4/\pi^2$?** The nearest grid point has $|\delta|\le1/(2N)$. On $0\le z\le\pi/2$, $\sin z\ge2z/\pi$ and $|\sin z|\le|z|$. Then $|\sin(\pi N\delta)|\ge2N|\delta|$ and $N|\sin(\pi\delta)|\le N\pi|\delta|$. Their ratio is at least $2/\pi$, giving probability at least $4/\pi^2$. For $\delta=0$ the probability is 1 by continuity. Here the phase is away from the modular endpoint under the chosen precision; QPE in general uses circular phase distance.

**The second example: M=21, A=2.** Its two unit cycles are $1\to2\to4\to8\to16\to11\to1$ and $5\to10\to20\to19\to17\to13\to5$. Each has length 6, so $s=6$. Only the first is reached from $|1\rangle$. There are six distinct eigenvalues $e^\lbrace 2\pi ik/6\rbrace $, each occurring twice among the units. For $N=512$ the six theoretical positions and nearest integers are:

| k | phase | $Nk/s$ | nearest $\gamma$ | approximate $P(\gamma)$ |
|---:|---|---:|---:|---:|
| 0 | 0 | 0 | 0 | 0.167 |
| 1 | 1/6 | 85.333 | 85 | 0.114 |
| 2 | 2/6 | 170.667 | 171 | 0.114 |
| 3 | 3/6 | 256 | 256 | 0.167 |
| 4 | 4/6 | 341.333 | 341 | 0.114 |
| 5 | 5/6 | 426.667 | 427 | 0.114 |

The slide graph (PDF p. 36) shows six sharp peaks and smaller probabilities nearby. Total at those six nearest integers is about 0.79 (the rounded rows sum to 0.79). Not all of these peaks reveal the full order. The nearest integer 427 gives phase estimate $427/512=0.833984375$, close to $5/6=0.833333\ldots$. Difference $427/512-5/6=(2562-2560)/3072=1/1536\approx0.000651042$. We will recover the exact fraction, without knowing it in advance.

[Open the probability spectrum simulator](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/phase-measurement.html). Choose order 4 or 6 and control bits; compare the sharp exact peaks with approximate peaks and sample measurements. The graph computes ideal QPE probabilities, not hardware noise.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/phase-measurement.html"
  title="Phase Measurement"
  minHeight={560}
/>

**Check Your Understanding:** What is measured if k=3, s=6 and N=512? Is 1/6 exactly representable using nine binary fraction bits? Why are there six peaks? (Answers: 256; no, 6 does not divide 512; six eigenphases.)

### 3.7 Why choose $N\ge M^2$? (PDF pp. 24–25, 37–39)

**The problem:** An approximate decimal might represent many fractions. For instance, 0.33 might be near 1/3 or 33/100. If we know the denominator is smaller than M and use enough precision, the possibilities cannot be too close together.

Let two distinct rational numbers $a/b$ and $c/d$ have positive denominators $b,d<M$. Subtract them by using the common denominator bd:
$$\left|\frac ab-\frac cd\right|=\left|\frac{ad-bc}{bd}\right|=\frac{|ad-bc|}{bd}.$$
The numerator is a nonzero integer, so $|ad-bc|\ge1$. The denominator is less than $M^2$. Therefore
$$\left|\frac ab-\frac cd\right|\ge\frac1{bd}>\frac1{M^2}.$$
That is, any two distinct candidate rational values are separated by more than $1/M^2$. A nearest QPE outcome obeys $|\gamma/N-k/s|\le1/(2N)$. If $N\ge M^2$, its error is at most $1/(2M^2)$; twice that error is at most $1/M^2$. Two distinct candidate fractions cannot both be inside the window. This proves uniqueness of the **rational value**, not the unreduced numerator and denominator (2/6 and 1/3 are the same rational).

For M=21, $1/M^2=1/441\approx0.002268$. With N=512, the error radius is $1/1024\approx0.00097656$, and width $1/512\approx0.001953125<1/441$. The actual error for 427/512 from 5/6 is 1/1536, which fits inside the window. No other distinct rational with denominator &lt;21 can also fit. If M is n bits, $\log_2 M\approx n$, so $t=\lceil\log_2(M^2)\rceil\approx2n$. Squaring the numeric bound doubles the bit length, not squares the number of qubits.

The professor uses illustrative decimals and denominator bounds (95, 105) to motivate the spacing argument. Those were not all asserted to have an actual qualifying fraction; uniqueness holds **at most one**, and existence follows when the estimate is sufficiently close to a promised phase. For example, 0.762552 need not have a fraction within half the spacing bound just because it has six decimal digits. The promise matters.

[Open fraction precision explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/fraction-precision.html). Change the control-bit count and observe the interval, the nearby fractions and whether the uniqueness guarantee applies. Small bounded-denominator enumeration is for visualization only; it is not the efficient large-input recovery algorithm.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/fraction-precision.html"
  title="Fraction Precision"
  minHeight={560}
/>

**Check Your Understanding:** Why is the numerator of the difference at least 1 in absolute value? How many control qubits suffice for M=9? What does uniqueness not guarantee? (Answers: distinct fractions give a nonzero integer; $N=128\ge81$, so 7; recovering the unreduced s.)

### 3.8 Continued fractions — finding the exact rational efficiently (PDF pp. 40–50)

Now the quantum part is finished. We have a good binary estimate, but cannot search all denominators below M when M is huge. Continued fractions offer an efficient classical procedure. The idea is to repeatedly split a number into its whole-number part and its fractional remainder, invert that remainder, and repeat. The quotients are the same ones used by Euclid's algorithm.

**First worked example from the lecture: 93/11.** Divide 93 by 11: quotient 8, remainder 5. Then
$$\frac{93}{11}=8+\frac5{11}=8+\frac1{11/5}=8+\frac1{2+1/5}.$$
Here $11=2\cdot5+1$ and $5=5\cdot1+0$. We write $[8;2,5]$. Stopping early gives the convergents 8, $8+1/2=17/2$, and $8+1/(2+1/5)=8+5/11=93/11$. Each truncation is a rational approximation. The process stops when the remainder is zero (not simply whenever a quotient is 1).

**Second spoken example: 95/17.** $95=5\cdot17+10$, $17=1\cdot10+7$, $10=1\cdot7+3$, $7=2\cdot3+1$, $3=3\cdot1+0$. Therefore $95/17=[5;1,1,2,3]$. Substituting upward:
$$\frac{95}{17}=5+\frac1{1+\frac1{1+\frac1{2+\frac13}}}.$$
To verify, $2+1/3=7/3$, $1+3/7=10/7$, $1+7/10=17/10$, $5+10/17=95/17$. Convergents: $5/1,6/1,11/2,28/5,95/17$. Notice how a complicated ratio becomes a short sequence of integers.

**General definition:** $x=[a_0;a_1,a_2,\ldots]=a_0+1/(a_1+1/(a_2+\cdots))$. $a_i$ are integer quotients, not digits of the decimal expansion. The truncations are $p_i/q_i$. Rather than calculating nested fractions every time, start with $(p_\lbrace -2\rbrace ,q_\lbrace -2\rbrace )=(0,1)$, $(p_\lbrace -1\rbrace ,q_\lbrace -1\rbrace )=(1,0)$ and update
$$p_i=a_ip_{i-1}+p_{i-2},\qquad q_i=a_iq_{i-1}+q_{i-2}.$$
This recurrence comes from composing the map $z\mapsto a+1/z=(az+1)/z$. Its numerator and denominator transform via 
$$\begin{pmatrix}a&1\\1&0\end{pmatrix}$$
. Multiply these matrices for the successive terms: if the prior product is 
$$\begin{pmatrix}p_{i-1}&p_{i-2}\\q_{i-1}&q_{i-2}\end{pmatrix}$$
, multiplying by 
$$\begin{pmatrix}a_i&1\\1&0\end{pmatrix}$$
 gives first column $(a_ip_\lbrace i-1\rbrace +p_\lbrace i-2\rbrace ,a_iq_\lbrace i-1\rbrace +q_\lbrace i-2\rbrace )^T$ and second column $(p_\lbrace i-1\rbrace ,q_\lbrace i-1\rbrace )^T$. This is exactly the update rule. The Euclidean algorithm reduces remainders rapidly, taking $O(\log N)$ division steps for a fraction with denominator N; arithmetic on its bits is polynomial.

**Why continued fractions solve our specific problem.** Legendre's theorem (stated in the slides, proof not required in the lecture) says: if a reduced fraction $p/q$ satisfies $|x-p/q|<1/(2q^2)$ then it is a convergent of x. We know the reduced phase $k/s=p/q$, where $q\le s<M$. On a nearest measurement,
$$|\gamma/N-k/s|\le\frac1{2N}\le\frac1{2M^2}<\frac1{2s^2}\le\frac1{2q^2}.$$
Thus the correct reduced fraction is among the convergents. Check those with $q<M$ against the precision window and modular power. This is a short list rather than a brute-force search. In the slide's guaranteed case the last convergent with denominator &lt;M is the desired fraction (any later convergent would be even closer, contradicting the uniqueness bound). Outside that case a measurement can be misleading; verify rather than blindly trusting the last convergent. Legendre's theorem is a sufficient condition, not a statement that every convergent is the true phase.

**Complete example: $\gamma=427$, $N=512$, $M=21$, $A=2$.**

Start $427=0\cdot512+427$, so $a_0=0$. Then:
$$\begin{aligned}512&=1\cdot427+85,\\427&=5\cdot85+2,\\85&=42\cdot2+1,\\2&=2\cdot1+0.\end{aligned}$$
Hence $427/512=[0;1,5,42,2]$.

Calculate each row using the recurrence, not a decimal guess:

| i | $a_i$ | $p_i$ calculation | $q_i$ calculation | convergent |
|---:|---:|---|---|---|
| 0 | 0 | $0\cdot1+0=0$ | $0\cdot0+1=1$ | 0/1 |
| 1 | 1 | $1\cdot0+1=1$ | $1\cdot1+0=1$ | 1/1 |
| 2 | 5 | $5\cdot1+0=5$ | $5\cdot1+1=6$ | 5/6 |
| 3 | 42 | $42\cdot5+1=211$ | $42\cdot6+1=253$ | 211/253 |
| 4 | 2 | $2\cdot211+5=427$ | $2\cdot253+6=512$ | 427/512 |

Denominators 253 and 512 are beyond M, so ignore them. $5/6$ is the last fraction with denominator below 21. Its error $1/1536<1/1024$. Candidate $q=6$. Check $2^6=64=3\cdot21+1$, so 6 is a period. Since $2^1=2$, $2^2=4$, $2^3=8$ are not 1 modulo 21 (the proper divisors of 6), this is the true order. As $s=6$ is even, $r=2^3=8$. Euclid gives $\gcd(7,21)=7$ because $21=3\cdot7$; $\gcd(9,21)=3$ because $21=2\cdot9+3$, $9=3\cdot3$. Thus $21=3\cdot7$. We have moved from a quantum bit string to a classical factor.

[Open the continued fraction calculator and animation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/continued-fractions.html). Start at 427/512; advance the Euclidean divisions and each convergent. Also enter 93/11 or 95/17 and compare with the handwritten examples on PDF p. 47.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/continued-fractions.html"
  title="Continued Fractions"
  minHeight={560}
/>

**Check Your Understanding:** What is a convergent? Why reject a denominator of 253? Compute the next quotient after $512=1\cdot427+85$. (Answers: fraction from a truncation; M=21 is the bound; 5.)

### 3.9 The hidden numerator, reduced denominators, retries and LCM (PDF pp. 51–53, 61–64)

Imagine someone tells you they travelled half a circle. Did they move 1 of 2 positions, 2 of 4, or 3 of 6? The fraction alone does not reveal how many positions there were. This is the remaining problem.

If $d=\gcd(k,s)$ then write $k=dp$ and $s=dq$. Dividing numerator and denominator by d gives $k/s=p/q$, and $q=s/d$ is a divisor of s. If d=1, the denominator is already s. Otherwise the continued fraction correctly recovers the reduced fraction, but it does not give the full order. For example, 15/39 reduces to 5/13; knowing 5/13 does not determine whether the original denominator was 13, 26 or 39. The lecture's verbal 5/30 was a transcription/arithmetic slip.

**Example with a failed order check:** M=21, A=2, N=512, measure 171 instead of 427. Euclid:
$$\begin{aligned}512&=2\cdot171+170,\\171&=1\cdot170+1,\\170&=170\cdot1+0.\end{aligned}$$
So $171/512=[0;2,1,170]$, whose convergents are $0/1,1/2,1/3,171/512$. Candidate q=3 (from 2/6 reduced). $2^3=8\not\equiv1\pmod\lbrace 21\rbrace $; this is not the order. But it is a useful divisor of the order if the phase estimate was good.

If another measurement is 256, then $256/512=1/2$, suggesting q=2. Combining the good reduced denominators yields $\operatorname\lbrace lcm\rbrace (3,2)=6$, then $2^6\equiv1$. The slide also gives measurement 85, which yields 1/6 and q=6 directly. $\operatorname\lbrace lcm\rbrace (3,6)=6$. Keep A and M fixed while combining runs; different multipliers have different orders.

**All six nearest peaks (slide 40; PDF pp. 61–62):**

| gamma | phase rational | denominator q | $2^q\bmod21$ | What to do |
|---:|---|---:|---:|---|
| 0 | 0 | 1 | 2 | no information; retry |
| 85 | 1/6 | 6 | 1 | full order |
| 171 | 1/3 | 3 | 8 | keep divisor/retry |
| 256 | 1/2 | 2 | 4 | keep divisor/retry |
| 341 | 2/3 | 3 | 8 | keep divisor/retry |
| 427 | 5/6 | 6 | 1 | full order |

The two indicated peaks alone give direct success about $0.114+0.114=0.228$ (23%). Some other non-nearest measurement values can also recover the correct convergent. Do not interpret the 0.79 mass of all six peaks as 79% direct success.

**Probability of full denominator.** For uniform k, the number of integers coprime to s is $\varphi(s)$, so $\Pr(\gcd(k,s)=1)=\varphi(s)/s$. For s=6, k=1,5 qualify, giving 2/6=1/3. The fraction is bounded below asymptotically by a constant times $1/\log\log s$ for sufficiently large s (the slides use $\Omega$). It is not equal to that expression for each s. Thus the expected repetition count using only coprime k is $O(\log\log s)$, or $O(\log n)$ as a worst-case bound in the bit length n because $s<2^n$. The slides list $O(\log\log n)$ with n described as bit length; that mixes numeric and bit-length variables. Constant expected repetitions can be obtained with the LCM approach.

**Why two good independent phase samples help (supplementary explanation of slide claim).** For a prime p dividing s, the LCM of two reduced denominators lacks the full power of p precisely if both numerators are divisible by p. Uniform independent k values have probability $1/p^2$ for this. The probability that any prime factor is missed is at most $\sum_\lbrace p\mid s\rbrace 1/p^2\le\sum_\lbrace m=2\rbrace ^\infty1/m^2=\pi^2/6-1<0.65$. Therefore the LCM equals s with a positive constant probability. Each nearest QPE outcome has conditional probability at least $4/\pi^2$; for two samples, multiplying the constant lower bounds still gives a positive constant success probability (condition on the latent k values first). One can repeat pairs. Incorrect phase samples are possible. Test candidate denominators or their LCM with $A^q\bmod M=1$, and discard or retry when unsuitable.

**Putting the probabilities together (slide 41):** A good random coprime multiplier occurs with probability at least 1/2. Conditional on a chosen good A, a uniform latent numerator is coprime with probability $\varphi(s)/s$, and conditional on that numerator the nearest measurement has probability at least $4/\pi^2$. The product gives a lower bound of $(4/\pi^2)\varphi(s)/s$ for this direct route with a fixed good A; averaging over good A gives at least half this factor using a uniform lower bound on the totient ratio. These are conditional bounds, not assumptions that every event is independent.

**Important verification nuance:** $A^q\equiv1$ proves that q is a multiple of the true order, not necessarily the smallest one. If the denominators are genuine divisors of s, their LCM divides s, so a passing LCM must equal s. For arbitrary noisy/off-peak samples, this guarantee may not hold. Test the candidate's halfway residue and only output a factor strictly between 1 and M which divides M. This verifies the actual goal without claiming that every passing exponent is minimal. A failed run is not a wrong factor: the classical checks protect the output. In a toy simulator we can enumerate the order for teaching, but the actual algorithm does not rely on this enumeration.

[Open reduced denominator and LCM recovery](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/lcm-recovery.html). Select the measured peak 171 and then 256; watch 3 and 2 combine into 6. Reset and try 427.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/lcm-recovery.html"
  title="Lcm Recovery"
  minHeight={560}
/>

**Check Your Understanding:** If k=4 and s=6, what denominator is recovered? Can a measurement of 0 reveal s? What must remain unchanged across LCM runs? (Answers: 3; no; A and M.)

### 3.10 Exact worked run: M=15, A=7, N=256 (PDF pp. 65–70)

Choose M=15 ($n=4$), A=7. Set $N=2^8=256\ge225$. The first cycle is length 4. The control starts at $|0\rangle^\lbrace \otimes8\rbrace $, target at $|1\rangle=\frac12\sum_\lbrace k=0\rbrace ^3 u_k$. After H gates and controlled powers, write the joint state as
$$\frac12\sum_{k=0}^3\left(\frac1{16}\sum_{x=0}^{255}e^{2\pi ikx/4}|x\rangle\right)u_k.$$
Here $\sqrt\lbrace 256\rbrace =16$. Because 4 divides 256, the inverse QFT turns each control wave exactly into $|64k\rangle$:
$$\frac12\big(|0\rangle u_0+|64\rangle u_1+|128\rangle u_2+|192\rangle u_3\big).$$
All four coefficients have magnitude 1/2, so each outcome has probability 1/4.

| gamma | Binary (8 bits) | gamma/256 | reduced q | modular test | result |
|---:|---|---|---:|---|---|
| 0 | 00000000 | 0 | 1 | $7^1=7$ | retry |
| 64 | 01000000 | 1/4 | 4 | $7^4\equiv1$ | $\gcd(3,15)=3$ |
| 128 | 10000000 | 1/2 | 2 | $7^2\equiv4$ | keep 2 or retry |
| 192 | 11000000 | 3/4 | 4 | $7^4\equiv1$ | same as 64 |

For q=4, $r=7^2\bmod15=4$. Check $4^2=16\equiv1$, and $r\ne\pm1$. Then $\gcd(4-1,15)=3$ and $\gcd(4+1,15)=5$. This is direct success with probability 1/2 for the fixed good choice A=7 in the ideal exact simulation. The M=21 run required an approximate phase and continued fraction recovery; M=15 happens to be unusually convenient because the period is a power of 2. The lecture notes that early experimental demonstration of factoring 15 (2001, NMR, 7 qubits) was a small compiled example, not an arbitrary full-scale factoring machine.

[Open the end-to-end Shor lab](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/shor-complete-run.html). Switch between 15/7 and 21/2; sample an ideal control outcome or choose a specific gamma, compute its convergents, and see the GCD or retry decision. The simulator uses the known small order only to generate ideal measurement statistics; the displayed post-processing uses gamma alone.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/shor-complete-run.html"
  title="Shor Complete Run"
  minHeight={560}
/>

**Check Your Understanding:** Why do 64 and 192 both yield q=4? Why is 128 not enough? Which of the four outputs reveal s directly? (Answers: reduced denominators 4; phase 1/2; 64 and 192.)

### 3.11 Computational cost and practical significance (PDF pp. 63–64, 71–81)

The lecture emphasizes the distinction between the size of the number and the number of bits describing it. A 100-bit integer is at most about $1.27\times10^\lbrace 30\rbrace $, whereas a 100-decimal-digit integer needs around 329–333 bits. In the lecture the words “digit” and “bit” were sometimes used interchangeably; resource formulas use **bits**. For n=100 bits, $n^3=1,000,000$ is the order-of-growth illustration, not a precise gate count. $3n=300$ data qubits is a schematic estimate, not a complete fault-tolerant design. A 100-decimal-digit integer instead needs about 1000 data qubits under this layout, plus workspace. Large-scale error correction can require vastly more physical qubits than logical ones.

| Part | Scaling in n (slide model) | Reason |
|---|---|---|
| Control register | about 2n logical qubits | $N\ge M^2$ |
| Target | n logical qubits | holds residues |
| Arithmetic workspace | implementation-dependent | reversible adders, uncomputation |
| Controlled modular powers | $O(n^3)$ gates | $O(n)$ times $O(n^2)$ |
| Inverse QFT | $O(n^2)$ gates | roughly one controlled rotation per pair |
| Classical preprocessing/postprocessing | polynomial time | GCD, repeated squaring, Euclid/continued fractions |
| Repetitions | constant expected with reliable LCM recovery | probabilistic choice and readout |

The slides contrast Shor's polynomial gate scaling with the number field sieve, whose heuristic running time is roughly $\exp(O(n^\lbrace 1/3\rbrace (\log n)^\lbrace 2/3\rbrace ))$ for n-bit numbers. That is subexponential in n but superpolynomial. This is not a proof that classical factoring must be hard; no such proof is known. The quantum circuit is efficient in the mathematical model but still requires sufficient hardware accuracy and error correction.

**Resource estimates reported in the lecture slides (not independently updated):** Gidney–Ekerå (2019 work): about 20 million noisy physical qubits and 8 hours for RSA-2048 under their assumptions; Gidney (2025): under one million noisy physical qubits and under a week under a different architecture/assumptions. The slides also cite early small compiled demonstrations factoring 15 and 21 (2001 and 2012). These are estimates and demonstrations, not claims of present RSA-2048 factoring capability. Physical qubits are error-prone; a logical qubit is an error-corrected encoded unit. Hardware resources depend on gate error, architecture, code distance, cycle time, connectivity and more. The lecturer's approximate hardware numbers are contextual, not verified current counts.

**Why post-quantum cryptography matters.** If a sufficiently capable fault-tolerant quantum computer factors the public RSA modulus $M=pq$, it can compute $\varphi(M)=(p-1)(q-1)$ and derive the private exponent using Extended Euclid. This motivates post-quantum algorithms based on problems with no known efficient quantum attacks (the slides mention lattices and the NIST 2024 ML-KEM and ML-DSA standards). “Harvest now, decrypt later” is the risk that data collected today might become decryptable in the future. Post-quantum cryptography runs on conventional systems; quantum communication is a different field using quantum physical effects to help protect communications. Shor does not break all encryption: symmetric cryptography and hashes face different considerations.

**Beyond factoring: discrete logarithms (slide 45).** Given prime p, a generator g of $\mathbb Z_p^*$ and $h=g^a\bmod p$, recover a. For example, p=7, g=3, h=4. Powers are $3^1=3,3^2=2,3^3=6,3^4=4$ modulo 7, so a=4 modulo 6. This is a different hard classical problem. The slides sketch Shor's other algorithm: $f(x,y)=g^xh^\lbrace -y\rbrace \bmod p=g^\lbrace x-ay\rbrace \bmod p$. Shift by $(a,1)$:
$$f(x+a,y+1)=g^{x+a-a(y+1)}=g^{x-ay}=f(x,y).$$
Thus there is a hidden direction in $\mathbb Z_\lbrace p-1\rbrace \times\mathbb Z_\lbrace p-1\rbrace $. A two-dimensional QFT reveals information about it. This underlies the threat to Diffie–Hellman and elliptic-curve variants; it is a hidden subgroup problem, not the same as factoring. This is slide-only context, not a full discrete log circuit taught in this session.

[Open discrete logarithm hidden-direction explorer](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/discrete-log.html). Follow the grid along the direction (a,1) and watch the function value remain unchanged.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/discrete-log.html"
  title="Discrete Log"
  minHeight={560}
/>

**Complete algorithm in one paragraph:** handle easy composite cases, choose A, use GCD, prepare controls and target 1, run modular phase estimation, recover a reduced rational with continued fractions, repeat and combine denominators when needed, validate the exponent, compute the halfway residue and GCD, retry on failure. Quantum phase estimation is the special subroutine; all surrounding number theory is classical.

**Check Your Understanding:** Why is $3n$ not the physical-qubit requirement? What dominates gate cost? Does an efficient quantum factoring algorithm prove classical factoring is hard? (Answers: logical qubits plus workspace/error correction; controlled arithmetic; no.)

### 3.12 Professor's revision exercise 3 — the four-state cyclic shift (PDF pp. 54–55, 60)

This exercise revisits the exact algebra that makes Shor's algorithm work, without modular multiplication. Let $P|x\rangle=|x+1\bmod4\rangle$, with basis $|0\rangle,|1\rangle,|2\rangle,|3\rangle$. The first column of P is $P|0\rangle=|1\rangle=(0,1,0,0)^T$. In the same way the next columns are $|2\rangle,|3\rangle,|0\rangle$. The matrix is
$$P=\begin{pmatrix}0&0&0&1\\1&0&0&0\\0&1&0&0\\0&0&1&0\end{pmatrix}.$$
Since $P^j|x\rangle=|x+j\bmod4\rangle$, $P^4|x\rangle=|x\rangle$ for every basis state. By linearity $P^4=I$. For a nonzero eigenvector $v$, $Pv=\lambda v$ implies $P^4v=\lambda^4v=v$, hence $\lambda^4=1$. Possible eigenvalues are $1,i,-1,-i$.

The previous course's Fourier basis uses **positive** powers of $\omega=i$:
$$|f_\gamma\rangle=\frac12(|0\rangle+\omega^\gamma|1\rangle+\omega^{2\gamma}|2\rangle+\omega^{3\gamma}|3\rangle).$$
Apply P: $P f_\gamma=\frac12(|1\rangle+\omega^\gamma|2\rangle+\omega^\lbrace 2\gamma\rbrace |3\rangle+\omega^\lbrace 3\gamma\rbrace |0\rangle)$. Rearrange by increasing ket index; since $\omega^\lbrace 3\gamma\rbrace =\omega^\lbrace -\gamma\rbrace $, factor out $\omega^\lbrace -\gamma\rbrace $:
$$P f_\gamma=\frac{\omega^{-\gamma}}2(|0\rangle+\omega^\gamma|1\rangle+\omega^{2\gamma}|2\rangle+\omega^{3\gamma}|3\rangle)=\omega^{-\gamma}f_\gamma.$$
Notice the minus sign in the eigenvalue; unlike Shor's u-vectors, the Fourier basis here has positive powers. Both conventions give the same set of roots of unity. The Fourier vectors have norm 1 and are orthogonal by the geometric sum proof in §3.3.

**Express $|0\rangle$ in this Fourier basis.** A basis expansion in an orthonormal basis has coefficient $\langle f_\gamma|0\rangle$. The bra is $\frac12(\langle0|+\omega^\lbrace -\gamma\rbrace \langle1|+\omega^\lbrace -2\gamma\rbrace \langle2|+\omega^\lbrace -3\gamma\rbrace \langle3|)$. Only $\langle0|0\rangle=1$ survives, so each coefficient is 1/2. Thus $|0\rangle=(f_0+f_1+f_2+f_3)/2$. This is the same cancellation as the Shor identity for $|1\rangle$.

**Generalization to $\mathbb C^L$:** The handwritten page 60 says mod N; use L here to avoid confusing with the Shor control dimension. For $P|x\rangle=|x+1\bmod L\rangle$, $\omega=e^\lbrace 2\pi i/L\rbrace $ and $f_\gamma=L^\lbrace -1/2\rbrace \sum_\lbrace x=0\rbrace ^\lbrace L-1\rbrace \omega^\lbrace \gamma x\rbrace |x\rangle$, the identical relabeling gives $P f_\gamma=\omega^\lbrace -\gamma\rbrace f_\gamma$. Hence all L-th roots are eigenvalues. The professor's spoken phrase about “no mod” is inconsistent with the written exercise; the cyclic modulo mapping is the well-defined finite-dimensional problem.

[Open Fourier shift exercise](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/fourier-shift.html). Change dimension and Fourier mode; inspect the coefficients and the shifted amplitudes. Observe the conjugate phase sign.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/fourier-shift.html"
  title="Fourier Shift"
  minHeight={560}
/>

**Check Your Understanding:** What is the last column of P? What is the eigenvalue of $f_1$ for L=4? (Answers: $|0\rangle$; $-i$.)

### 3.13 Revision exercise 6 — phase estimation of a rotation gate (PDF p. 56)

The gate is $U=\operatorname\lbrace diag\rbrace (1,e^\lbrace i\pi/4\rbrace )$, i.e. the T phase gate. On $|0\rangle=(1,0)^T$:
$$\begin{pmatrix}1&0\\0&e^{i\pi/4}\end{pmatrix}\begin{pmatrix}1\\0\end{pmatrix}=\begin{pmatrix}1\\0\end{pmatrix}.$$
On $|1\rangle=(0,1)^T$ the rows give $(0,e^\lbrace i\pi/4\rbrace )^T=e^\lbrace i\pi/4\rbrace |1\rangle$. The eigenvalues are 1 and $e^\lbrace i\pi/4\rbrace =e^\lbrace 2\pi i/8\rbrace $, phases 0 and 1/8. With 3 control qubits, $N=8$, so phase 1/8 is exactly binary $0.001_2$ and the measured integer is 1 (bit string 001). Phase 0 gives 000. The control register is separate from the one-qubit target.

If target is $|+\rangle=(|0\rangle+|1\rangle)/\sqrt2$, the two eigenbasis coefficients have magnitude $1/\sqrt2$, so their probabilities are 1/2. Exact QPE leaves joint state $(|000\rangle|0\rangle+|001\rangle|1\rangle)/\sqrt2$. Measurement returns 000 or 001 with equal probability, not a deterministic average phase 1/16.

Controlled powers: $U^2=\operatorname\lbrace diag\rbrace (1,e^\lbrace i\pi/2\rbrace )=S$, $U^4=\operatorname\lbrace diag\rbrace (1,e^\lbrace i\pi\rbrace )=Z$, $U^8=I$. The power $U^4$ kicks back -1 on the active target eigenvector $|1\rangle$, identifying the last binary phase bit as 1 in the iterative phase-estimation interpretation. $U^2$ gives i and U gives $e^\lbrace i\pi/4\rbrace $; after compensating known lower bits the remaining bits are 0. In the standard circuit the inverse QFT performs this interference collectively. The transcript's $U^2=e^\lbrace i\pi\rbrace $ statement is an exponent slip: it is $U^4$ that gives -1.

[Open T-gate phase estimation exercise](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/rotation-qpe.html). Switch target among 0, 1 and +, and change control precision. Inspect the output probabilities.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/rotation-qpe.html"
  title="Rotation Qpe"
  minHeight={560}
/>

**Check Your Understanding:** Which power equals Z? Why does plus yield two outcomes? (Answers: fourth power; it has equal components in the two eigenvectors.)

### 3.14 Revision exercise 1 — two-qubit QFT circuit by hand (PDF p. 57)

The professor traces a two-qubit circuit with input integer $x=x_0+2x_1$, lower wire holding the most significant input bit $x_1$, upper wire the least significant $x_0$. First H on lower, then controlled $R_2=\operatorname\lbrace diag\rbrace (1,i)$ with upper control and lower target, then H on upper. The output is interpreted as $\gamma=2\gamma_0+\gamma_1$ (upper output is most significant). This is the positive-exponent QFT $F_4|x\rangle=\frac12\sum_\lbrace y=0\rbrace ^3 i^\lbrace xy\rbrace |y\rangle$ in output order. The reversed significance handles the usual output bit reversal.

For x=2, $x_0=0,x_1=1$. The lower H maps $|1\rangle$ to $(|0\rangle-|1\rangle)/\sqrt2$. Control upper is 0, so the controlled phase does nothing. Upper H maps 0 to $(|0\rangle+|1\rangle)/\sqrt2$. Taking upper tensor lower (upper output is the more significant bit) gives
$$\begin{aligned}&\frac{|0\rangle+|1\rangle}{\sqrt2}\otimes\frac{|0\rangle-|1\rangle}{\sqrt2}\\&=\frac12(|00\rangle-|01\rangle+|10\rangle-|11\rangle)\\&=\frac12(|0\rangle-|1\rangle+|2\rangle-|3\rangle).\end{aligned}$$
The four products arise from multiplying each amplitude of the first ket by each amplitude of the second: 1·1, 1·(-1), 1·1, 1·(-1), divided by 2. This matches $i^\lbrace 2y\rbrace $: $1,-1,1,-1$.

For x=3 both input bits are 1. Lower H still gives $(|0\rangle-|1\rangle)/\sqrt2$. The controlled $R_2$ is active; it multiplies the coefficient of lower $|1\rangle$ by i, so lower becomes $(|0\rangle-i|1\rangle)/\sqrt2$. Upper H acts on **1**, not 0, producing $(|0\rangle-|1\rangle)/\sqrt2$. Thus
$$\begin{aligned}&\frac{|0\rangle-|1\rangle}{\sqrt2}\otimes\frac{|0\rangle-i|1\rangle}{\sqrt2}\\&=\frac12(|00\rangle-i|01\rangle-|10\rangle+i|11\rangle)\\&=\frac12(|0\rangle-i|1\rangle-|2\rangle+i|3\rangle).\end{aligned}$$
Check $i^\lbrace 3y\rbrace $: $1,i^3=-i,i^6=-1,i^9=i$. This confirms the result. **Correction:** the lecture's handwritten p.57 and transcript use a plus state on the upper wire for x=3; that would be H acting on 0, inconsistent with the input 1. The corrected signs above follow from the actual gate sequence and the Fourier definition. All four measurement probabilities for either x are 1/4; the difference is in the phases.

[Open the two-qubit QFT exercise](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/two-qubit-qft.html). Try x=2 and x=3, step through H, controlled phase and H, then inspect the tensor product and the direct Fourier formula.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/two-qubit-qft.html"
  title="Two Qubit Qft"
  minHeight={560}
/>

**Check Your Understanding:** For x=3 why is the controlled rotation active? Why does the upper H yield a minus state? (Answers: x0=1; H|1⟩=|−⟩.)

### 3.15 Revision exercise — SWAP eigenvectors and overlap (PDF pp. 58–59)

The SWAP gate maps $|a\rangle|b\rangle$ to $|b\rangle|a\rangle$. In basis 00,01,10,11 its columns come from 00→00, 01→10, 10→01, 11→11:
$$S_{\rm swap}=\begin{pmatrix}1&0&0&0\\0&0&1&0\\0&1&0&0\\0&0&0&1\end{pmatrix}.$$
This S is not the single-qubit phase gate S. SWAP twice is identity, so eigenvalues satisfy $\lambda^2=1$. Four orthonormal eigenvectors are $|00\rangle$, $|11\rangle$, $|\psi^+\rangle=(|01\rangle+|10\rangle)/\sqrt2$ (all eigenvalue +1), and $|\psi^-\rangle=(|01\rangle-|10\rangle)/\sqrt2$ (eigenvalue -1). For the last vector SWAP gives $(|10\rangle-|01\rangle)/\sqrt2=-|\psi^-\rangle$. Both Bell-like vectors have squared norm 1/2+1/2=1 and their inner product is $(1-1)/2=0$. They are perpendicular to 00 and 11 because those basis states are absent.

QPE returns phase 0 for eigenvalue +1 and phase 1/2 for -1. Since -1 has a one-dimensional eigenspace, the probability of phase 1/2 for any normalized product input is the squared projection onto $\psi^-$.

Example: $|a\rangle=|+\rangle$, $|b\rangle=|0\rangle$. Then $|a\rangle|b\rangle=(|00\rangle+|10\rangle)/\sqrt2$. Inner product:
$$\begin{aligned}\langle\psi^-|a,b\rangle&=\tfrac12(\langle01|-\langle10|)(|00\rangle+|10\rangle)\\&=\tfrac12(0+0-0-1)=-1/2.\end{aligned}$$
Therefore $P(1/2)=|-1/2|^2=1/4$; the remaining $P(0)=3/4$. More explicitly $|10\rangle=(\psi^+-\psi^-)/\sqrt2$, so input is $|00\rangle/\sqrt2+\psi^+/2-\psi^-/2$.

For general normalized qubits $a=a_0|0\rangle+a_1|1\rangle$, $b=b_0|0\rangle+b_1|1\rangle$, expand the product:
$$|a,b\rangle=a_0b_0|00\rangle+a_0b_1|01\rangle+a_1b_0|10\rangle+a_1b_1|11\rangle.$$
The projection amplitude is $(a_0b_1-a_1b_0)/\sqrt2$. So $P(1/2)=\tfrac12|a_0b_1-a_1b_0|^2$. The equivalent overlap form follows by expanding both sides. First $|a_0b_1-a_1b_0|^2=|a_0|^2|b_1|^2+|a_1|^2|b_0|^2-2\operatorname\lbrace Re\rbrace (a_0^*a_1b_1^*b_0)$. Also $|\langle a|b\rangle|^2=|a_0|^2|b_0|^2+|a_1|^2|b_1|^2+2\operatorname\lbrace Re\rbrace (a_0^*a_1b_0b_1^*)$. Adding cancels cross terms, leaving $(|a_0|^2+|a_1|^2)(|b_0|^2+|b_1|^2)=1$. Thus
$$P(1/2)=\frac{1-|\langle a|b\rangle|^2}{2},\qquad P(0)=\frac{1+|\langle a|b\rangle|^2}{2}.$$
If the states are identical up to global phase, overlap magnitude squared is 1 and negative outcome never occurs. If they are orthogonal, overlap is 0 and both phases occur with probability 1/2. Repeated runs estimate the squared magnitude of the inner product, not its signed or complex value. This is the principle behind the swap test.

[Open the SWAP phase/overlap lab](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/swap-overlap.html). Choose states with varying angles and phases; watch the antisymmetric amplitude and compare probabilities with the overlap formula.

<LessonEmbed
  src="/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/swap-overlap.html"
  title="Swap Overlap"
  minHeight={560}
/>

**Check Your Understanding:** What is P(1/2) for |0⟩⊗|1⟩? What if both states are |+⟩? (Answers: 1/2; zero.)

### 3.16 Revision exercise 5 — multiplication by 4 modulo 9 (PDF p. 59)

Here $U|y\rangle=|4y\bmod9\rangle$ for y=0 through 8. Since gcd(4,9)=1, this is a permutation on **all** nine residues, including nonunits, as specified in the exercise. The order of 4: $4^1=4$, $4^2=16\equiv7$, $4^3\equiv28\equiv1$. So s=3. Full cycles: $(0)$, $(1,4,7)$, $(2,8,5)$, $(3)$, $(6)$. The fixed points show why equal-length cycles are guaranteed only on units. Here the two length-three cycles yield eigenvalues $1,\omega,\omega^2$, $\omega=e^\lbrace 2\pi i/3\rbrace $; fixed states have eigenvalue 1. For instance the cycle through 1 gives $u_k=(|1\rangle+\omega^\lbrace -k\rbrace |4\rangle+\omega^\lbrace -2k\rbrace |7\rangle)/\sqrt3$, and the cycle through 2 similarly with 2,8,5. These plus $|0\rangle,|3\rangle,|6\rangle$ give nine orthonormal eigenvectors. If embedded in four qubits the remaining labels 9–15 may be fixed.

Phase 1/3 cannot be exactly represented in a finite binary fraction: $0.010101\ldots_2$. For Shor-style sufficient precision, M=9, $M^2=81$, choose $N=128=2^7$, $81\le128<162$. Nearest integer for k=1 is 43, $43/128=0.3359375$, error $1/384\approx0.002604<1/162$. The reduced denominator 3 is recoverable by continued fractions. The lecturer mentions 7 or 8 bits while estimating aloud; seven suffices under the formal bound. For M=9, the full factoring algorithm can handle the prime power classically; the exercise uses it only to practice order/phase estimation.

**Check Your Understanding:** How many fixed points are there? Why isn't every cycle length 3 here? (Answers: three; this exercise includes nonunits.)

### 3.17 Closing discussion and how the algorithms fit together (PDF pp. 82–86)

The final slides give one unified view: use reversible operations to write useful information into phases; then use a suitable Fourier transform to extract measurable information. The mathematics is related even when the application is different.

| Algorithm | Hidden information / phase | Readout |
|---|---|---|
| Deutsch | constant versus balanced; kickback $(-1)^\lbrace f(x)\rbrace $ from X on $\vert −\rangle$ | H ($F_2$), one-bit answer |
| Deutsch–Jozsa | constant vs balanced n-bit function | $H^\lbrace \otimes n\rbrace $; all-zero output distinguishes promise |
| Bernstein–Vazirani | hidden bit string a, phase $(-1)^\lbrace a\cdot x\rbrace $ | $H^\lbrace \otimes n\rbrace $ reveals a |
| Simon | hidden XOR period a, equal outputs for x and $x\oplus a$ | Hadamards sample strings y with $a\cdot y=0$ mod 2; classical linear algebra |
| QFT over $\mathbb Z_N$ | phases from ordinary cyclic arithmetic | Fourier wave basis; efficient $O(t^2)$ gate circuit |
| Phase estimation | eigenphase $\phi$ of U, encoded by powers of U | inverse QFT followed by measurement |
| Shor | multiplicative order s; phases k/s | inverse QFT plus classical continued fractions and GCD |

For Simon, the transform is over the group $\mathbb Z_2^n$ (bitwise XOR); for Shor it is over cyclic $\mathbb Z_N$ (addition modulo N). Both are examples of extracting hidden algebraic structure; they do not use interchangeable transforms for every problem. The final slides mention Grover search, amplitude estimation, Hamiltonian simulation and quantum error correction as possible subsequent topics, not as material fully covered in this lecture.

The professor's Q&A frames chemistry and materials simulation as promising applications (finding low-energy states of quantum systems), alongside ongoing exploration of finance, optimization, quantum machine learning and communication. These are possibilities, not proof of quantum advantage or deployed large-scale applications. The discussion explicitly warns against interpreting headlines as evidence that a classical computer cannot accomplish the same task. It mentions post-quantum migration, quantum communication, software development tools, hardware deployment, research opportunities in India and the later AI portion of the course. Specific hardware announcements, job openings and predictions are not verified here because this package is a study guide to the lecture, not a current industry survey. The course's stated objective is an end-to-end view from mathematical algorithm to gate-level implementation and later connections between quantum computing and AI.

**Check Your Understanding:** Why is the Hadamard a Fourier transform on one bit? What does Shor recover after the QFT? (Answers: it maps the two computational basis states to their sum/difference Fourier basis; a measured phase estimate, not a factor directly.)

## 4. Important formulas — quick reference

| Formula | Meaning / when to use |
|---|---|
| $A^s\equiv1\pmod M$ | s is the smallest positive exponent, multiplicative order |
| $s\mid\varphi(M)$ | order divides group size |
| $r=A^\lbrace s/2\rbrace \bmod M$ | halfway residue for even s |
| $d=\gcd(r-1,M)$ | proper factor if r is a nontrivial root of 1 |
| $U_A\vert y\rangle=\vert Ay\bmod M\rangle$ | reversible modular multiply on units |
| $\omega=e^\lbrace 2\pi i/s\rbrace $ | primitive s-th root |
| $u_k=s^\lbrace -1/2\rbrace \sum_j\omega^\lbrace -kj\rbrace \vert A^j\bmod M\rangle$ | normalized cycle eigenvector |
| $U_Au_k=e^\lbrace 2\pi ik/s\rbrace u_k$ | eigenphase is k/s |
| $\vert 1\rangle=s^\lbrace -1/2\rbrace \sum_k u_k$ | target preparation gives uniform latent k |
| $C_\lbrace j+1\rbrace =C_j^2\bmod M$ | compute controlled multipliers |
| $N=2^t\ge M^2$ | sufficient precision; $t\approx2n$ |
| $\vert \gamma/N-k/s\vert \le1/(2N)$ | nearest readout guarantee event |
| $P(\gamma\mid k)=\vert \sum_xe^\lbrace 2\pi ix(k/s-\gamma/N)\rbrace /N\vert ^2$ | conditional readout distribution |
| $4/\pi^2$ | lower bound for nearest readout probability |
| $\vert a/b-c/d\vert \ge1/(bd)>1/M^2$ | distinct rational spacing for b,d&lt;M |
| $\vert x-p/q\vert <1/(2q^2)$ | Legendre sufficient condition for reduced convergent |
| $p_i=a_ip_\lbrace i-1\rbrace +p_\lbrace i-2\rbrace $, $q_i=a_iq_\lbrace i-1\rbrace +q_\lbrace i-2\rbrace $ | continued-fraction recurrence |
| $q=s/\gcd(k,s)$ | denominator after simplification |
| $\operatorname\lbrace lcm\rbrace (q_1,q_2)$ | combine genuine divisors from same A and M |
| $\varphi(s)/s$ | probability of a coprime numerator |
| $P(1/2)=(1-\vert \langle a\vert b\rangle\vert ^2)/2$ | SWAP antisymmetric outcome probability |

## 5. Key concepts summary

1. The factoring problem is reduced to finding the order of an invertible multiplier modulo M.
2. A modular multiplication is reversible; on the units it consists of cycles all of length s.
3. A cyclic shift has root-of-unity eigenvalues. The associated phases are k/s.
4. The simple state $|1\rangle$ expands uniformly in the cycle's eigenbasis. We need no prior knowledge of the order to prepare it.
5. Repeated squaring enables the controlled powers efficiently. Inverse QFT converts phase patterns into peaks in the measured control register.
6. Sufficient precision separates fractions with small denominators. Continued fractions find the unique reduced rational on a good measurement.
7. Reducing k/s can hide s; combining denominators and checking modular powers helps. A final GCD extracts a verified factor.
8. The arithmetic costs dominate the ideal circuit; error correction adds major hardware requirements.

## 6. Glossary

| Term | Simple meaning | Why it matters |
|---|---|---|
| Modulus M | number by which we take remainders | defines the factoring task |
| Coprime | GCD equals one | makes multiplication reversible |
| Unit group | invertible residues modulo M | all cycles have equal length here |
| Totient | counts unit residues | upper bound on order |
| Order / period | first return to 1 | hidden quantity sought |
| Cycle | repeating sequence of states | encodes order in eigenvalues |
| Unitary | length-preserving reversible linear map | valid quantum operation |
| Eigenvector | state unchanged except scalar multiplier | phase estimation input component |
| Root of unity | complex number whose integer power equals 1 | spectrum of cyclic shifts |
| Eigenphase | fraction of one rotation in eigenvalue | k/s contains order information |
| Phase kickback | phase moved to control amplitudes | encodes information |
| Inverse QFT | maps phase waves back to localized outcomes | extracts estimate |
| Register | group of qubits | separate control and target |
| Ancilla / workspace | additional temporary qubits | reversible arithmetic |
| Convergent | truncation of continued fraction | efficient rational recovery |
| LCM | smallest shared multiple | combines partial orders |
| CRT | independent residues for coprime moduli | success probability proof |
| Logical qubit | encoded error-corrected qubit | theoretical algorithm resources |
| Physical qubit | actual hardware quantum device | error correction overhead |
| Post-quantum cryptography | conventional cryptography designed against quantum attacks | protects future communications |

## 7. Practice questions

Attempt these without reading the answers. The small values are intentionally chosen so arithmetic can be done by hand.

1. Explain in two sentences why Shor does not test all possible prime factors.
2. Compute the order of 4 modulo 15 and use it to factor 15.
3. For A=14, M=15, calculate s and both GCDs; explain the failure.
4. For M=21, A=3, what should happen before any quantum step?
5. List the two unit cycles for A=2 modulo 15.
6. Construct the four-state cyclic shift matrix and multiply it by $(1,-i,-1,i)^T/2$.
7. Show that the four k=0,1,2,3 eigenvectors of U7 on the cycle through 1 sum to $2|1\rangle$.
8. For s=4 and t=5, list all possible ideal gamma outputs and probabilities.
9. For M=35, find the smallest power of two satisfying the precision requirement.
10. Prove that the distinct fractions 5/6 and 4/5 have a gap of 1/30.
11. Find the continued fraction of 93/11 and its convergents.
12. Expand 427/512 by Euclid and recover the order of 2 modulo 21.
13. If gamma=341 for M=21, N=512, recover the reduced fraction and test its denominator.
14. If good phase samples from the same A give q=2, q=3, q=4, what is their LCM? Does that alone prove the order is 12?
15. Explain the difference between a good multiplier A and a good measurement gamma.
16. For A=2, M=21, control input 101 (LSB controls first power), compute the target after each multiplier.
17. For $U=\operatorname\lbrace diag\rbrace (1,e^\lbrace i\pi/4\rbrace )$, target |+⟩, t=3, give output probabilities.
18. Compute positive-exponent $F_4|3\rangle$ using the four powers of i.
19. For SWAP phase estimation with |+⟩⊗|0⟩, derive the probability of phase 1/2.
20. List the cycles of multiplication by 4 mod 9 on all residues; which states have eigenvalue 1?
21. Multiple choice: In Shor, the inverse QFT outputs (A) a prime factor, (B) a direct copy of s, (C) a phase estimate as an integer, (D) all possible factors.
22. Multiple choice: if $A^q\equiv1\pmod M$, then (A) q must be prime, (B) q is a multiple of s, (C) q=M, (D) q always equals s.
23. Multiple choice: what dominates the basic gate count? (A) measurement, (B) inverse QFT, (C) controlled modular multiplications, (D) preparing |1⟩.
24. In the toy discrete-log problem p=7, g=3, h=4, show f(0,0)=f(4,1).
25. Why should physical hardware counts not be inferred directly from the number 3n?

### Answers with explanations

1. Classical factoring is reduced to an order-finding task. QPE reveals information about a modular cycle; classical postprocessing recovers factors without exhaustive divisor testing.
2. $4^1=4$, $4^2=16\equiv1$; s=2. $r=4$, $\gcd(3,15)=3$, $\gcd(5,15)=5$.
3. s=2; r=14≡−1. GCD(13,15)=1, GCD(15,15)=15, both trivial. Retry with another A.
4. GCD(3,21)=3, a proper factor. Stop before phase estimation.
5. 1→2→4→8→1 and 7→14→13→11→7. Both length 4.
6. The matrix from §3.12 gives $(i,1,-i,-1)^T/2$, exactly i times the original.
7. In the ordered basis 1,7,4,13, add the four rows before normalization: (4,0,0,0). Divide by 2, giving (2,0,0,0); divide by 2 again to recover the target.
8. N=32; gamma=0,8,16,24, each probability 1/4.
9. $35^2=1225$, $2^\lbrace 10\rbrace =1024<1225$, $2^\lbrace 11\rbrace =2048\ge1225$, so N=2048, t=11.
10. $5/6-4/5=(25-24)/30=1/30$. The nonzero integer numerator is the spacing argument.
11. $93=8\cdot11+5$, $11=2\cdot5+1$, $5=5\cdot1$. Quotients [8;2,5]; convergents 8,17/2,93/11.
12. Divisions yield [0;1,5,42,2]. Convergents 0,1,5/6,211/253,427/512. q=6 is valid and $2^6\equiv1$; the proper divisor tests show minimality. Halfway residue 8, factors 3 and 7.
13. $341/512\approx0.666016$, within $1/1024$ of 2/3; continued fraction [0;1,1,1,170] gives 2/3. q=3, $2^3=8\not\equiv1$. Keep q if good or repeat.
14. LCM(2,3)=6, LCM(6,4)=12. If all q really divide s, then 12 divides s; test $A^\lbrace 12\rbrace \equiv1$, which would imply s divides 12 too. Without these assumptions LCM alone proves nothing about minimality.
15. A is good when the true order is even and halfway residue is nontrivial. A good gamma is a sufficiently accurate estimate (and may or may not reveal the whole denominator). Both events matter.
16. Start 1, j=0 active multiply 2→2, j=1 inactive stays 2, j=2 active multiply 16→32 mod21=11. This equals $2^5\bmod21$.
17. Eigenphases 0 and 1/8; amplitudes each $1/\sqrt2$; outputs 000 and 001 each 1/2.
18. $i^\lbrace 3y\rbrace $ for y=0,1,2,3 is 1,−i,−1,i; divide by 2 for normalization.
19. Projection $(\langle01|-\langle10|)(|00\rangle+|10\rangle)/2=-1/2$; squared modulus 1/4. Positive phase probability 3/4.
20. (0), (1,4,7), (2,8,5), (3), (6). The fixed kets 0,3,6 and equal superpositions on each 3-cycle have eigenvalue 1 (five independent vectors).
21. C. Gamma/N approximates an eigenphase.
22. B. Every returning exponent is a multiple of the minimal order; check further before claiming minimality.
23. C. About O(n) modular multiplications each O(n²).
24. $f(0,0)=1$. $f(4,1)=3^4\cdot4^\lbrace -1\rbrace \bmod7=4\cdot2\bmod7=1$. The shift (4,1) preserves f.
25. 3n counts the two logical data registers approximately. Workspace, hardware architecture and quantum error correction change the total physical resources substantially.

## 8. Final revision notes

Remember this chain: **factor → order → eigenphase → phase estimation → continued fractions → GCD → factor**. Memorize the role, not just the formula, of each stage. The two central facts are $U_Au_k=e^\lbrace 2\pi ik/s\rbrace u_k$ and $|1\rangle=s^\lbrace -1/2\rbrace \sum_k u_k$. The former encodes the unknown order; the latter avoids constructing an unknown eigenvector. $N\ge M^2$ ensures a nearest phase estimate has enough precision for rational recovery. The fraction can reduce, so retry and check. For the exam, work through M=15 and M=21 manually and explain why one has exact peaks while the other has approximate peaks.

## 9. Interactive learning — complete index

All HTML files are self-contained and use no internet resources. The visualizations are ideal mathematical simulations with small educational inputs, not hardware implementations. Use Play/Pause, Previous/Next, Reset, and speed control; change inputs to generate different examples.

| Animation | Learning goal |
|---|---|
| [Factoring workflow](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/factoring-workflow.html) | GCD early exit, good and bad A, order and final factors |
| [Modular cycles](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/modular-cycles.html) | permute basis states and find cycles |
| [Cycle eigenvectors](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/cycle-eigenvectors.html) | see shift versus common phase multiplication |
| [Eigenvector cancellation](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/eigenvector-cancellation.html) | sum eigenvectors to recover target | 
| [Controlled powers circuit](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/controlled-powers-circuit.html) | active and inactive controlled modular multipliers |
| [Phase measurement](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/phase-measurement.html) | ideal probability distribution and sampling |
| [Fraction precision](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/fraction-precision.html) | distinguish nearby fractions using precision window |
| [Continued fractions](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/continued-fractions.html) | Euclid divisions and convergents |
| [LCM recovery](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/lcm-recovery.html) | combine reduced denominators across runs |
| [Complete Shor run](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/shor-complete-run.html) | reproduce exact and approximate cases from start to finish |
| [Discrete log](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/discrete-log.html) | discover invariant hidden directions |
| [Fourier shift](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/fourier-shift.html) | positive-exponent Fourier eigenbasis |
| [Rotation QPE](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/rotation-qpe.html) | phase of T and arbitrary target mixture |
| [Two-qubit QFT](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/two-qubit-qft.html) | trace every gate and tensor product |
| [SWAP overlap](/quantum-mechanics/module-08-gates-circuits-algorithms/core-algorithms-wrap-up-part-b/animations/swap-overlap.html) | phase readout and squared overlap |

### Source and correction notes

- The PDF has progressive slide reveals; repeated pages have been merged in the written explanations. Pages 54–60 contain handwritten exercises that are incorporated in spoken teaching order.
- Corrected arithmetic in the transcript: $7^2\bmod15=4$, not 3; $\mathbb Z_\lbrace 15\rbrace ^*$ has 8 elements, not 12; $i^4=1$; $15/39=5/13$. The target post-measurement eigenvector statement is exact only when outcomes uniquely distinguish the phases. The phase gate and two-qubit QFT sign corrections are explained in their relevant exercises.
- The totient lower bound and repetition count use distinct numeric and bit-length variables; the notes explain the slide's notation inconsistency. Checking a returning exponent is not a proof of minimality. Additional explanatory derivations are included to make these subtleties explicit.
- Industry claims and resource estimates are presented as lecture context, not a current verified market or hardware report. The lecture material and small teaching simulations are the focus.
