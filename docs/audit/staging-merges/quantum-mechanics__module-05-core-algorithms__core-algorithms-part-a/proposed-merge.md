# Core Algorithms — Part A: Beginner-Friendly Lecture Notes

## 1. Where we are in the course

This lecture connects earlier mathematical foundations to the quantum algorithms that follow. We have already studied **qubits**, **superposition**, **measurement**, **tensor products**, and **quantum gates**. We now need to combine those tools into actual algorithms. Before doing so, the session finishes the discussion of **eigenvalues and eigenvectors**.

**Everyday picture:** learning vectors and gates is like learning letters and words; algorithms are the complete sentences. We will first revisit the alphabet, then build a small but surprising program.

## 2. Quick review: basis, orthonormal basis, transformations and unitaries

### 2.1 Basis means a coordinate system

A vector is an arrow with a length and direction. A **basis** is a set of reference arrows we use to describe other arrows. In the ordinary 2D plane, the standard basis is

$$
e_1=\begin{pmatrix}1\\\\0\end{pmatrix},\qquad e_2=\begin{pmatrix}0\\\\1\end{pmatrix}.
$$

For example,

$$
v=\begin{pmatrix}3\\\\2\end{pmatrix}=3e_1+2e_2.
$$

This says: move three units along the first reference direction and two along the second. Change the basis and the *coordinates* can change even if the physical arrow does not.

An **orthonormal basis** has mutually perpendicular reference vectors, each of length one. Its special advantage is that the coordinate along a basis vector $b_i$ is simply $\langle b_i,v\rangle$. For complex vectors, the inner product conjugates the first argument: $\langle b_i,v\rangle=b_i^\dagger v$. This is why orthonormal bases make calculations convenient.

### 2.2 Matrices act on vectors

A linear transformation is a rule that respects addition and scaling:

$$
A(u+v)=Au+Av,\qquad A(cv)=cAv.
$$

A matrix is a way to write such a rule. If $A$ is an $m\times n$ matrix and $x$ has $n$ entries, $Ax$ has **$m$ entries**. The transcript says $n$ at one point; that is a dimensional slip, not the general rule.

### 2.3 Why quantum gates must be unitary

**What does “unitary” mean?** Start with the idea, then the equation. In closed quantum circuits, gates are **unitary** so the state stays physically valid and can be run forward and backward in principle.

#### 2.3.1 A gate as a “machine” on one qubit

Picture a single-qubit **quantum gate** $U$ as a box that updates the state **in place** on the qubit wire:

| Stage | What it is |
| --- | --- |
| **Input** | $\lvert\psi\rangle$ — some normalized qubit state |
| **Gate** | $U$ — a unitary operation |
| **Output** | $\lvert\psi'\rangle = U\lvert\psi\rangle$ — a new state on the same qubit |

$U$ **may change** the state, but it must **not destroy or leak** quantum information: amplitudes stay normalized, and the map is reversible (there is an inverse $U^\dagger$).

#### 2.3.2 Everyday analogy: rotate a photograph

Rotate a photo by $90^\circ$: the picture **looks different**, but **nothing is cropped or thrown away**. Rotate by $-90^\circ$ and you recover the original.

A unitary gate is similar:

- It **can** change the quantum state.
- It **must** preserve total probability (all amplitude “weight” stays in the system).
- It **can be undone** by applying the inverse operation $U^\dagger$.

#### 2.3.3 What the mathematics says

A single-qubit gate is a matrix $U$. It is **unitary** when

$$
U^\dagger U = I,
$$

where $U^\dagger$ is the **conjugate transpose** and $I$ is the **identity** (do nothing).

| Symbol | Meaning |
| --- | --- |
| $U$ | The gate as a matrix |
| $U^\dagger$ | Conjugate transpose of $U$ |
| $I$ | Identity matrix |

In words: apply $U$, then $U^\dagger$, and you return to the same state:

$$
U^\dagger U\,|\psi\rangle = |\psi\rangle.
$$

Equivalently, unitary maps **preserve lengths** (normalization):

$$
\|U\psi\| = \|\psi\|,\qquad U^\dagger U = I.
$$

Here $U^\dagger$ conjugates the first factor in inner products, as in §2.1. The columns of $U$ are **orthonormal** — perpendicular and length one — not merely perpendicular.

A normalized computational state satisfies

$$
|\psi\rangle = \alpha|0\rangle + \beta|1\rangle,\qquad |\alpha|^2 + |\beta|^2 = 1.
$$

Those squared magnitudes are measurement probabilities, so they must sum to $1$. A unitary gate cannot turn that into $0.25$ or $4$ total weight.

**Remember this:** valid gates keep total probability at $100\%$; invalid operations are not allowed as reversible quantum gates.

#### 2.3.4 Why this matters for quantum computing

1. **No loss of quantum information** — $Z$-basis probabilities stay normalized. For example,

   $$
   P(0) + P(1) = 1.
   $$

   If $P(0)=0.7$, then $P(1)=0.3$. A unitary gate preserves that total.

2. **Operations are reversible** — every unitary $U$ has inverse $U^\dagger$ on the same Hilbert space, so evolution can be undone in the mathematical model (hardware noise is a separate story).

3. **Interference is preserved** — algorithms combine amplitudes with **+** and **−** signs. Unitary evolution changes phases and mixes branches while keeping overall normalization so interference remains meaningful.

#### 2.3.5 Example: the Pauli-$X$ gate

The **Pauli-$X$** gate is the quantum **NOT**: it swaps basis kets,

$$
|0\rangle \longrightarrow |1\rangle,\qquad |1\rangle \longrightarrow |0\rangle.
$$

Its matrix is

$$
X = \begin{pmatrix}0&1\\\\1&0\end{pmatrix}.
$$

Apply $X$ twice:

$$
X^2 = X X = I.
$$

First $X$ flips $|0\rangle$ to $|1\rangle$; second $X$ flips back to $|0\rangle$. That is unitary “rotate and undo” on a discrete state swap.

## 3. Eigenvectors: directions that a matrix does not turn

### 3.1 Intuition before the equation

Imagine applying a matrix to many arrows. Most arrows may rotate to a different line. A few special arrows only become longer, shorter, reverse, or collapse to zero. These special nonzero arrows are **eigenvectors**.

$$
\boxed{Av=\lambda v,\qquad v\ne0}
$$

- $A$: the square matrix/transformation.
- $v$: a **nonzero eigenvector**.
- $\lambda$: its **eigenvalue**, the scale factor.

If $\lambda=3$, the arrow becomes three times as long; if $\lambda=-1$, it reverses; if $\lambda=0$, it collapses to zero. The zero *vector* is not an eigenvector, although zero can be an eigenvalue.

**Interactive:** drag the slider or pick a matrix to see how a linear map moves the grid. Eigenvector directions stay on their own line (only scale or flip).

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/eigenvectors-grid-transform.html?embed=1" title="Eigenvectors — animated grid transformation" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

### 3.2 First matrix example

$$
A=\begin{pmatrix}2&1\\\\1&2\end{pmatrix}.
$$

Try $v=(1,1)^T$:

$$
Av=\begin{pmatrix}2\cdot1+1\cdot1\\\\1\cdot1+2\cdot1\end{pmatrix}
=\begin{pmatrix}3\\\\3\end{pmatrix}=3\begin{pmatrix}1\\\\1\end{pmatrix}.
$$

So $(1,1)^T$ is an eigenvector with eigenvalue 3. The transcript briefly says $(3,1)$ for the result; the multiplication establishes that the correct result is **$(3,3)$**.

Try $w=(1,0)^T$: $Aw=(2,1)^T$. It is no longer on the original horizontal line, so **not** an eigenvector.

Try $q=(1,-1)^T$:

$$
Aq=(2-1,\,1-2)^T=(1,-1)^T=1q.
$$

So this is an eigenvector with eigenvalue 1. The vector $(2,2)^T$ is also an eigenvector with eigenvalue 3: $A(2,2)^T=(6,6)^T=3(2,2)^T$. Every **nonzero** multiple of an eigenvector works.

**Interactive:** try $(1,1)^T$, $(1,0)^T$, and $(1,-1)^T$ under the same $A$ — watch which arrows stay on their line.

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/first-matrix-eigenvectors.html?embed=1" title="First matrix example — eigenvectors under A = [[2,1],[1,2]]" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

### 3.3 Quantum X gate: swapping coordinates

The next example is the **Pauli-$X$** (quantum NOT) gate — a $2\times2$ flip matrix.

**Interactive:** coordinate swap, reflection across $y=x$, and eigen-directions on the same diagram as §3.3.1–3.3.3 below.

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/quantum-x-gate.html?embed=1" title="Quantum X gate — coordinate swap and reflection" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

#### 3.3.1 How the $X$ gate swaps coordinates

As a matrix,

$$
X=\begin{pmatrix}0&1\\\\1&0\end{pmatrix}.
$$

The superscript $T$ in $(a,b)^T$ means **column vector** (stack $a$ above $b$). Matrix multiply step by step:

$$
X\begin{pmatrix}a\\\\b\end{pmatrix}
=
\begin{pmatrix}0&1\\\\1&0\end{pmatrix}
\begin{pmatrix}a\\\\b\end{pmatrix}
=
\begin{pmatrix}0a+1b\\\\1a+0b\end{pmatrix}
=
\begin{pmatrix}b\\\\a\end{pmatrix}.
$$

Each **row** is one output entry: the top row outputs $b$, the bottom row outputs $a$. So $(3,1)^T$ becomes $(1,3)^T$.

#### 3.3.2 Why swapping is a reflection across $y=x$

Start at the tip $(3,1)$: 3 right, 1 up. After $X$, the tip is $(1,3)$: 1 right, 3 up.

The midpoint of $(3,1)$ and $(1,3)$ is $(2,2)$, on the line $y=x$. The segment between the tips meets that line at a **right angle**, so the two tips are **mirror images** across $y=x$. The tail stays at the origin (also on $y=x$), so the whole arrow **reflects** across $y=x$.

#### 3.3.3 Why $(1,1)^T$ and $(1,-1)^T$ are eigenvectors

A nonzero $v$ is an **eigenvector** when $Xv=\lambda v$: one number $\lambda$ scales **both** coordinates at once.

| Input $v$ | Output $Xv$ | Arrow picture | $\lambda$ |
| --- | --- | --- | --- |
| $(1,1)^T$ | $(1,1)^T=1\cdot(1,1)^T$ | On the mirror line $y=x$; unchanged | $+1$ |
| $(1,-1)^T$ | $(-1,1)^T=-1\cdot(1,-1)^T$ | On $y=-x$, **perpendicular** to the mirror; **reverses** along that line | $-1$ |

An eigenvector may **flip direction** ($\lambda=-1$) and still lie on the same line through the origin. That is not a failure of the definition — the tip moves to the opposite side of the origin **along the same ray**.

Check:

$$
X(1,1)^T=(1,1)^T,\qquad
X(1,-1)^T=(-1,1)^T=-(1,-1)^T.
$$

#### 3.3.4 Why it is called the quantum flip gate

In the **computational basis**, $\lvert0\rangle$ is the column $\begin{pmatrix}1\\\\0\end{pmatrix}$ and $\lvert1\rangle$ is $\begin{pmatrix}0\\\\1\end{pmatrix}$. The same swap gives

$$
X\lvert0\rangle
= X\begin{pmatrix}1\\\\0\end{pmatrix}
= \begin{pmatrix}0\\\\1\end{pmatrix}
= \lvert1\rangle,
\qquad
X\lvert1\rangle
= X\begin{pmatrix}0\\\\1\end{pmatrix}
= \begin{pmatrix}1\\\\0\end{pmatrix}
= \lvert0\rangle.
$$

The normalized states $\lvert+\rangle=\frac{1}{\sqrt2}(1,1)^T$ and $\lvert-\rangle=\frac{1}{\sqrt2}(1,-1)^T$ are still eigenvectors of $X$ with eigenvalues $+1$ and $-1$ (scaling $(1,1)^T$ and $(1,-1)^T$ does not change the eigenvalues).

### 3.4 Identity and the Hadamard exercise

**Identity $I$.** The identity matrix **copies** each coordinate to the same place. For every nonzero column $v$,

$$
Iv = v = 1\cdot v.
$$

So **every nonzero vector** is an eigenvector of $I$ with eigenvalue $\lambda=1$. That is expected: $I$ is the “do nothing” map — no direction is singled out, so **every** direction is an eigen-direction with the same eigenvalue.

**Hadamard $H$ — not every matrix is that generous.** The lecture suggests testing $(1,1)^T$ with the Hadamard matrix

$$
H=\frac{1}{\sqrt2}\begin{pmatrix}1&1\\\\1&-1\end{pmatrix}.
$$

Apply $H$ to $(1,1)^T$:

$$
H\begin{pmatrix}1\\\\1\end{pmatrix}
=
\frac{1}{\sqrt2}
\begin{pmatrix}1&1\\\\1&-1\end{pmatrix}
\begin{pmatrix}1\\\\1\end{pmatrix}
=
\begin{pmatrix}\sqrt2\\\\0\end{pmatrix}.
$$

The input lies on $y=x$. The output is $(\sqrt2,0)^T$ — along the **$x$-axis** only. For an eigenvector we need a single $\lambda$ with

$$
H\begin{pmatrix}1\\\\1\end{pmatrix}
\stackrel{?}{=}
\lambda\begin{pmatrix}1\\\\1\end{pmatrix}
=
\begin{pmatrix}\lambda\\\\\lambda\end{pmatrix}.
$$

But $\sqrt2\neq\lambda$ and $0\neq\lambda$ at the same time, so **no** $\lambda$ works. **$(1,1)^T$ is not an eigenvector of $H$.**

**How to read that:** $H$ **mixes** $x$ and $y$ components (it is not a simple swap or scale). Any eigenvector of $H$ would have to be a direction that $H$ only **stretches** or **flips**, not one that it **redirects** to a different line. You can find $H$’s true eigenvectors by solving $\det(H-\lambda I)=0$; they are not $(1,1)^T$ or $(1,-1)^T$.

**Exercise:** repeat the same test for $H(1,-1)^T$, or compute eigenvalues of $H$ and compare with $X$.

### 3.5 Why there are infinitely many eigenvectors

If $Av=\lambda v$, then for any nonzero scalar $c$,

$$
A(cv)=cAv=c\lambda v=\lambda(cv).
$$

Similarly, if $Av=\lambda v$ and $Aw=\lambda w$,

$$
A(v+w)=Av+Aw=\lambda(v+w).
$$

The set $\{v:Av=\lambda v\}$, **including zero**, is a vector subspace called an **eigenspace**. A sum that happens to be zero is in the eigenspace but is not itself an eigenvector. A basis describes this whole subspace without listing infinitely many vectors. Choosing length-one eigenvectors helps normalize the description, but does not always leave only two possibilities: in a higher-dimensional eigenspace there can still be infinitely many unit vectors.

## 4. Given a matrix $A$, how do we discover these special vectors and their corresponding eigenvalues?

### 4.1 What are we trying to find?

In the previous section, we learned about **eigenvectors** and **eigenvalues**.

Remember that when a matrix transforms a vector, normally the vector changes its direction and length.

However, some special vectors behave differently:

- Their direction stays along the same line.
- Their length may increase or decrease.
- They may even reverse direction.

These special vectors are called **eigenvectors**.

The number that tells us how the eigenvector is scaled is called its **eigenvalue**, represented by $\lambda$ (lambda).

Mathematically, this relationship is written as

$$
Av=\lambda v,
$$

where

- $A$ = the matrix representing the transformation,
- $v$ = an eigenvector (the special vector),
- $\lambda$ = an eigenvalue (the scaling factor).

**The question we want to answer is:** given a matrix $A$, how can we discover its eigenvalues and eigenvectors?

We cannot simply guess them. We need a systematic mathematical method.

That is what this section teaches us.

---

### 4.2 First understand a simpler problem: $Bx=0$

Before finding eigenvalues, the lecture introduces a simpler mathematical problem.

Consider

$$
Bx=0,
$$

where $B$ is a matrix and $x$ is an unknown vector.

Suppose

$$
B=\begin{pmatrix}a&b\\\\c&d\end{pmatrix},
\qquad
x=\begin{pmatrix}x_1\\\\x_2\end{pmatrix}.
$$

Multiplying $B$ by $x$ gives

$$
\begin{pmatrix}a&b\\\\c&d\end{pmatrix}
\begin{pmatrix}x_1\\\\x_2\end{pmatrix}
=
\begin{pmatrix}0\\\\0\end{pmatrix},
$$

which produces two equations:

$$
ax_1+bx_2=0,
$$

$$
cx_1+dx_2=0.
$$

**What are we looking for?** Values of $x_1$ and $x_2$ that satisfy both equations.

There is always one obvious solution:

$$
x=\begin{pmatrix}0\\\\0\end{pmatrix}.
$$

This is called the **trivial solution**.

But we are interested in something more useful: can we find a solution where at least one coordinate is nonzero? For example,

$$
x=\begin{pmatrix}1\\\\-1\end{pmatrix}
$$

is a **nontrivial solution**.

**Why is this important?** We will soon convert our eigenvector equation into exactly this type of problem.

But first, we need to understand when a nontrivial solution exists.

---

### 4.3 When does $Bx=0$ have a nonzero solution?

Use the two equations

$$
ax_1+bx_2=0,
$$

$$
cx_1+dx_2=0.
$$

Multiply the first equation by $d$:

$$
adx_1+bdx_2=0.
$$

Multiply the second equation by $b$:

$$
bcx_1+bdx_2=0.
$$

Subtract the second equation from the first:

$$
(ad-bc)x_1=0.
$$

For a nonzero solution, we need the matrix to be **singular**.

A matrix is called singular when its determinant is zero.

For a $2\times2$ matrix,

$$
B=\begin{pmatrix}a&b\\\\c&d\end{pmatrix},
$$

the determinant is

$$
\det(B)=ad-bc.
$$

Therefore, the condition for a nonzero solution is

$$
\boxed{ad-bc=0}
$$

or simply

$$
\boxed{\det(B)=0}.
$$

**What does this mean intuitively?** Think of a matrix as a machine that transforms vectors.

Usually, a nonsingular matrix cannot turn a nonzero vector into a zero vector.

But a singular matrix can.

For example,

$$
B=\begin{pmatrix}1&1\\\\1&1\end{pmatrix},
$$

with

$$
\det(B)=(1\times1)-(1\times1)=0.
$$

Now try

$$
x=\begin{pmatrix}1\\\\-1\end{pmatrix}.
$$

Then

$$
Bx=
\begin{pmatrix}1&1\\\\1&1\end{pmatrix}
\begin{pmatrix}1\\\\-1\end{pmatrix}
=
\begin{pmatrix}0\\\\0\end{pmatrix}.
$$

We found a nonzero vector that becomes zero after multiplication — because the matrix is singular.

**Remember:**

$$
Bx=0,\quad x\neq0
$$

has a nonzero solution **if and only if** $\det(B)=0$.

For a square matrix of any size, this same rule applies.

---

### 4.4 The important connection: turning the eigenvector equation into $Bx=0$

We want eigenvectors and eigenvalues. We know

$$
Av=\lambda v.
$$

The goal is to rewrite this into the simpler form $Bx=0$, because we already know how to solve that problem.

**Step 1 — start with the eigenvector equation**

$$
Av=\lambda v.
$$

Move everything to the left:

$$
Av-\lambda v=0.
$$

**Step 2 — introduce the identity matrix**

Remember that $Iv=v$. For example,

$$
\begin{pmatrix}1&0\\\\0&1\end{pmatrix}
\begin{pmatrix}3\\\\5\end{pmatrix}
=
\begin{pmatrix}3\\\\5\end{pmatrix}.
$$

So we can write

$$
Av-\lambda Iv=0.
$$

**Step 3 — factor out $v$**

$$
\boxed{(A-\lambda I)v=0}.
$$

This has exactly the same structure as $Bx=0$:

| Simpler equation | Eigenvector equation |
| --- | --- |
| $B$ | $A-\lambda I$ |
| $x$ | $v$ |
| $0$ | $0$ |

**Step 4 — apply what we learned about determinants**

We want an eigenvector, and an eigenvector cannot be the zero vector: $v\neq0$.

From §4.3, a nonzero solution exists only when the matrix is singular. Our matrix is $A-\lambda I$, so

$$
\boxed{\det(A-\lambda I)=0}.
$$

This is the **characteristic equation**.

**Main discovery of this section:** instead of guessing eigenvectors directly, first use the determinant to find the eigenvalues.

---

### 4.5 Let's calculate eigenvalues and eigenvectors using an example

Consider

$$
A=\begin{pmatrix}2&0\\\\0&3\end{pmatrix}.
$$

**Step 1 — write the characteristic equation**

$$
\det(A-\lambda I)=0.
$$

**Step 2 — subtract $\lambda I$ from $A$**

$$
A-\lambda I=
\begin{pmatrix}2-\lambda&0\\\\0&3-\lambda\end{pmatrix}.
$$

**Step 3 — calculate the determinant**

For a $2\times2$ matrix, $\det(B)=ad-bc$, so

$$
(2-\lambda)(3-\lambda)-0=0.
$$

Expand:

$$
\lambda^2-5\lambda+6=0.
$$

Factor:

$$
(\lambda-2)(\lambda-3)=0.
$$

So

$$
\boxed{\lambda=2\quad\text{or}\quad\lambda=3}.
$$

**Step 4 — find the eigenvectors**

For each eigenvalue, substitute it into $(A-\lambda I)v=0$.

**Eigenvector for $\lambda=2$**

$$
A-2I=
\begin{pmatrix}0&0\\\\0&1\end{pmatrix}.
$$

Let $v=\begin{pmatrix}v_1\\\\v_2\end{pmatrix}$. Then

$$
\begin{pmatrix}0&0\\\\0&1\end{pmatrix}
\begin{pmatrix}v_1\\\\v_2\end{pmatrix}
=
\begin{pmatrix}0\\\\0\end{pmatrix},
$$

which gives $v_2=0$. We can choose $v_1=1$, so

$$
\boxed{v=\begin{pmatrix}1\\\\0\end{pmatrix}}.
$$

**Eigenvector for $\lambda=3$**

$$
A-3I=
\begin{pmatrix}-1&0\\\\0&0\end{pmatrix},
$$

so $-v_1=0$ and we can choose $v_2=1$:

$$
\boxed{v=\begin{pmatrix}0\\\\1\end{pmatrix}}.
$$

| Eigenvalue | Corresponding eigenvector |
| --- | --- |
| $\lambda=2$ | $\begin{pmatrix}1\\\\0\end{pmatrix}$ |
| $\lambda=3$ | $\begin{pmatrix}0\\\\1\end{pmatrix}$ |

Verify:

$$
A\begin{pmatrix}1\\\\0\end{pmatrix}
=
\begin{pmatrix}2\\\\0\end{pmatrix}
=
2\begin{pmatrix}1\\\\0\end{pmatrix},
\qquad
A\begin{pmatrix}0\\\\1\end{pmatrix}
=
\begin{pmatrix}0\\\\3\end{pmatrix}
=
3\begin{pmatrix}0\\\\1\end{pmatrix}.
$$

---

### 4.6 The Y gate: eigenvalues and eigenvectors

So far we used ordinary real numbers. Quantum computing also uses complex numbers. This subsection works through the **Pauli-$Y$ gate** from start to finish.

#### 4.6.1 First, what are we trying to find?

We have a quantum gate called the **Y gate**:

$$
Y=\begin{pmatrix}0&-i\\\\i&0\end{pmatrix}.
$$

It takes an input quantum state and transforms it into another quantum state.

We want to find two things:

1. **Eigenvalues** — how does the gate affect its special states?
2. **Eigenvectors** — which special states behave this way?

Remember the eigenvector equation:

$$
Yv=\lambda v.
$$

In plain language: when we apply the Y gate to an eigenvector, the result is the same vector multiplied by a number called the eigenvalue.

For example, $Yv=2v$ scales the vector by $2$, and $Yv=-v$ scales it by $-1$ (direction reversed along the same line).

Our job is to discover these special values and vectors.

#### 4.6.2 Before proceeding, understand the imaginary number $i$

You might wonder what $i$ means. We already know

$$
i^2=-1,
$$

so $i\times i=-1$ and therefore $(-i)^2=1$ (equivalently $-i^2=1$ when read as $-(i^2)$).

Useful products:

| Calculation | Answer |
| --- | --- |
| $i\times i$ | $-1$ |
| $(-i)\times i$ | $+1$ |
| $i\times(-i)$ | $+1$ |
| $(-i)\times(-i)$ | $-1$ |

**Why do we need $i$?** Quantum states use complex amplitudes, so gates can contain imaginary entries. For this example, you only need the algebra above — not a full physical interpretation of $i$ yet.

#### 4.6.3 Finding the eigenvalues

We know $Yv=\lambda v$. From §4.4 this becomes $(Y-\lambda I)v=0$. For a nonzero eigenvector, the matrix must be singular:

$$
\boxed{\det(Y-\lambda I)=0}.
$$

That is our starting point.

**Step 1 — write $Y$ and $\lambda I$**

$$
Y=\begin{pmatrix}0&-i\\\\i&0\end{pmatrix},
\qquad
I=\begin{pmatrix}1&0\\\\0&1\end{pmatrix},
\qquad
\lambda I=
\begin{pmatrix}\lambda&0\\\\0&\lambda\end{pmatrix}.
$$

**Step 2 — subtract $\lambda I$ from $Y$**

Subtract entry by entry:

$$
Y-\lambda I
=
\begin{pmatrix}0&-i\\\\i&0\end{pmatrix}
-
\begin{pmatrix}\lambda&0\\\\0&\lambda\end{pmatrix}
=
\begin{pmatrix}-\lambda&-i\\\\i&-\lambda\end{pmatrix}.
$$

**Step 3 — calculate the determinant**

For $B=\begin{pmatrix}a&b\\\\c&d\end{pmatrix}$, $\det(B)=ad-bc$. Here $a=-\lambda$, $b=-i$, $c=i$, $d=-\lambda$, so

$$
\det(Y-\lambda I)=(-\lambda)(-\lambda)-(-i)(i).
$$

Compute each factor:

$$
(-\lambda)(-\lambda)=\lambda^2,
\qquad
(-i)(i)=-i^2=1.
$$

So

$$
\det(Y-\lambda I)=\lambda^2-1.
$$

Set the determinant to zero:

$$
\lambda^2-1=0
\quad\Rightarrow\quad
(\lambda-1)(\lambda+1)=0.
$$

**Result:** the Y gate has two eigenvalues:

$$
\boxed{\lambda=+1}
\qquad\text{and}\qquad
\boxed{\lambda=-1}.
$$

Next we find the eigenvectors that go with each eigenvalue.

#### 4.6.4 Finding the eigenvector for $\lambda=+1$

Substitute $\lambda=+1$ into $Yv=\lambda v$:

$$
Yv=v.
$$

We are looking for a vector that is **unchanged** when the Y gate is applied.

**Step 1 — matrix equation**

Let $v=\begin{pmatrix}v_1\\\\v_2\end{pmatrix}$. Then

$$
\begin{pmatrix}0&-i\\\\i&0\end{pmatrix}
\begin{pmatrix}v_1\\\\v_2\end{pmatrix}
=
\begin{pmatrix}v_1\\\\v_2\end{pmatrix}.
$$

**Step 2 — multiply**

First row: $0\cdot v_1+(-i)v_2=-iv_2$. Second row: $iv_1+0\cdot v_2=iv_1$. So

$$
\begin{pmatrix}-iv_2\\\\iv_1\end{pmatrix}
=
\begin{pmatrix}v_1\\\\v_2\end{pmatrix},
$$

which gives

$$
-iv_2=v_1 \qquad (1),
\qquad
iv_1=v_2 \qquad (2).
$$

**Step 3 — solve**

From (2), choose $v_1=1$ (any nonzero scale of an eigenvector is still an eigenvector). Then $v_2=i$:

$$
\boxed{v=\begin{pmatrix}1\\\\i\end{pmatrix}}.
$$

**Step 4 — verify**

$$
Y\begin{pmatrix}1\\\\i\end{pmatrix}
=
\begin{pmatrix}
0(1)+(-i)(i)\\\\
i(1)+0(i)
\end{pmatrix}
=
\begin{pmatrix}1\\\\i\end{pmatrix}.
$$

**Verified:** eigenvalue $+1$ with eigenvector $\begin{pmatrix}1\\\\i\end{pmatrix}$.

#### 4.6.5 Finding the eigenvector for $\lambda=-1$

Substitute $\lambda=-1$:

$$
Yv=-v.
$$

The vector should become its **negative** under $Y$.

**Step 1 — equation**

$$
\begin{pmatrix}0&-i\\\\i&0\end{pmatrix}
\begin{pmatrix}v_1\\\\v_2\end{pmatrix}
=
-\begin{pmatrix}v_1\\\\v_2\end{pmatrix}.
$$

**Step 2 — multiply**

$$
\begin{pmatrix}-iv_2\\\\iv_1\end{pmatrix}
=
\begin{pmatrix}-v_1\\\\-v_2\end{pmatrix},
$$

so $-iv_2=-v_1$ and $iv_1=-v_2$. From $iv_1=-v_2$, take $v_1=1$, then $v_2=-i$:

$$
\boxed{v=\begin{pmatrix}1\\\\-i\end{pmatrix}}.
$$

**Step 3 — verify**

$$
Y\begin{pmatrix}1\\\\-i\end{pmatrix}
=
\begin{pmatrix}(-i)(-i)\\\\i\end{pmatrix}
=
\begin{pmatrix}-1\\\\i\end{pmatrix},
$$

and

$$
-\begin{pmatrix}1\\\\-i\end{pmatrix}
=
\begin{pmatrix}-1\\\\i\end{pmatrix}.
$$

**Verified:** eigenvalue $-1$ with eigenvector $\begin{pmatrix}1\\\\-i\end{pmatrix}$.

#### 4.6.6 Why divide by $\sqrt{2}$?

The lecture often writes normalized eigenvectors as

$$
\frac{1}{\sqrt{2}}\begin{pmatrix}1\\\\i\end{pmatrix}
$$

instead of $\begin{pmatrix}1\\\\i\end{pmatrix}$.

In quantum computing, states are **normalized**: for $v=\begin{pmatrix}a\\\\b\end{pmatrix}$,

$$
|a|^2+|b|^2=1.
$$

For $\begin{pmatrix}1\\\\i\end{pmatrix}$, $|1|^2+|i|^2=1+1=2$. Divide both components by $\sqrt{2}$:

$$
\boxed{
v_+=\frac{1}{\sqrt{2}}
\begin{pmatrix}1\\\\i\end{pmatrix}
}.
$$

Then $\frac{1}{2}+\frac{1}{2}=1$. The same scaling applies to the $\lambda=-1$ eigenvector:

$$
\boxed{
v_-=\frac{1}{\sqrt{2}}
\begin{pmatrix}1\\\\-i\end{pmatrix}
}.
$$

#### 4.6.7 Final results: what did we discover?

| Eigenvalue | Normalized eigenvector | Effect of applying $Y$ |
| --- | --- | --- |
| $\lambda=+1$ | $v_+=\dfrac{1}{\sqrt{2}}\begin{pmatrix}1\\\\i\end{pmatrix}$ | Leaves this state unchanged |
| $\lambda=-1$ | $v_-=\dfrac{1}{\sqrt{2}}\begin{pmatrix}1\\\\-i\end{pmatrix}$ | Maps the state to its negative |

The recipe is the same as in §4.5: characteristic equation from $\det(Y-\lambda I)=0$, then $(Y-\lambda I)v=0$ for each $\lambda$. Only the arithmetic involves complex numbers.

**Check your understanding:** short quiz on the Y gate eigenvalues, eigenvectors, and $i$ arithmetic.

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/y-gate-quiz.html?embed=1" title="Y gate — test your understanding" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

---

### 4.7 Rotation example: why do we need complex eigenvectors?

#### 4.7.1 First, what is the problem we are trying to solve?

Remember what an eigenvector means. For a transformation matrix $A$,

$$
Av=\lambda v.
$$

An eigenvector is a special vector whose direction stays along the **same line** through the origin after the transformation:

- The original arrow points in one direction.
- The transformed arrow stays on that line.
- Its length may change.
- It may reverse direction along the line.

**Question for this section:** what if the transformation is a **rotation**? Can we find eigenvectors for rotation?

We investigate that next — first with a concrete $90^\circ$ example, then with complex numbers.

#### 4.7.2 Imagine an arrow pointing to the right

Take a real arrow

$$
v=\begin{pmatrix}1\\\\0\end{pmatrix}
$$

(horizontal position $1$, vertical position $0$).

Rotate it **$90^\circ$ counterclockwise**. It points upward:

$$
\begin{pmatrix}1\\\\0\end{pmatrix}
\longrightarrow
\begin{pmatrix}0\\\\1\end{pmatrix}.
$$

The original arrow pointed right; the new arrow points up. They are **not** on the same line.

So this vector is **not** an eigenvector of a $90^\circ$ rotation.

#### 4.7.3 How does the rotation matrix do this?

A rotation by angle $\theta$ is represented by

$$
R_\theta=
\begin{pmatrix}
\cos\theta&-\sin\theta\\\\
\sin\theta&\cos\theta
\end{pmatrix}.
$$

For $90^\circ$: $\cos90^\circ=0$, $\sin90^\circ=1$, so

$$
R_{90^\circ}=
\begin{pmatrix}0&-1\\\\1&0\end{pmatrix}.
$$

Multiply by our arrow:

$$
R_{90^\circ}
\begin{pmatrix}1\\\\0\end{pmatrix}
=
\begin{pmatrix}
0(1)+(-1)(0)\\\\
1(1)+0(0)
\end{pmatrix}
=
\begin{pmatrix}0\\\\1\end{pmatrix}.
$$

**Could some other real arrow stay on its original line after a $90^\circ$ rotation?**

No. Every nonzero arrow in the plane turns by $90^\circ$ and ends up **perpendicular** to where it started.

So a $90^\circ$ rotation has **no nonzero real eigenvector**.

That is where we extend the story to **complex** vectors.

#### 4.7.4 What if we allow complex numbers?

So far we used real column vectors such as $\begin{pmatrix}1\\\\0\end{pmatrix}$.

In quantum computing, amplitudes can be complex, e.g.

$$
v=\begin{pmatrix}1\\\\i\end{pmatrix},
\qquad i^2=-1.
$$

Even though $90^\circ$ rotation has no real eigenvector, it **does** have complex eigenpairs. We find them with the same determinant recipe as in §4.4–§4.6.

#### 4.7.5 Find the eigenvalues of $R_{90^\circ}$

We already have

$$
R_{90^\circ}=
\begin{pmatrix}0&-1\\\\1&0\end{pmatrix}.
$$

Require

$$
\det(R_{90^\circ}-\lambda I)=0.
$$

Subtract $\lambda I$:

$$
R_{90^\circ}-\lambda I=
\begin{pmatrix}-\lambda&-1\\\\1&-\lambda\end{pmatrix}.
$$

Determinant:

$$
(-\lambda)(-\lambda)-(-1)(1)=\lambda^2+1=0,
$$

so $\lambda^2=-1$. Since $i^2=-1$,

$$
\boxed{\lambda=+i\quad\text{or}\quad\lambda=-i}.
$$

We could not get **real** eigenvalues here; allowing complex numbers gives two solutions.

#### 4.7.6 Find the eigenvectors

**Case A: $\lambda=+i$**

Start from $Rv=\lambda v$ with $R=R_{90^\circ}$:

$$
Rv=iv.
$$

Let $v=\begin{pmatrix}v_1\\\\v_2\end{pmatrix}$. Then

$$
\begin{pmatrix}0&-1\\\\1&0\end{pmatrix}
\begin{pmatrix}v_1\\\\v_2\end{pmatrix}
=
i\begin{pmatrix}v_1\\\\v_2\end{pmatrix},
$$

so

$$
\begin{pmatrix}-v_2\\\\v_1\end{pmatrix}
=
\begin{pmatrix}iv_1\\\\iv_2\end{pmatrix},
$$

giving $-v_2=iv_1$ and $v_1=iv_2$. Choose $v_1=1$: then $v_2=-i$,

$$
\boxed{v=\begin{pmatrix}1\\\\-i\end{pmatrix}}.
$$

**Verify:**

$$
R_{90^\circ}\begin{pmatrix}1\\\\-i\end{pmatrix}
=
\begin{pmatrix}i\\\\1\end{pmatrix},
\qquad
i\begin{pmatrix}1\\\\-i\end{pmatrix}
=
\begin{pmatrix}i\\\\-i^2\end{pmatrix}
=
\begin{pmatrix}i\\\\1\end{pmatrix}.
$$

So $R_{90^\circ}\begin{pmatrix}1\\\\-i\end{pmatrix}=i\begin{pmatrix}1\\\\-i\end{pmatrix}$.

**Case B: $\lambda=-i$**

Now $Rv=-iv$. The same multiplication gives $-v_2=-iv_1$. With $v_1=1$, $v_2=i$:

$$
\boxed{v=\begin{pmatrix}1\\\\i\end{pmatrix}}.
$$

**Check:**

$$
R_{90^\circ}\begin{pmatrix}1\\\\i\end{pmatrix}
=
\begin{pmatrix}-i\\\\1\end{pmatrix},
\qquad
-i\begin{pmatrix}1\\\\i\end{pmatrix}
=
\begin{pmatrix}-i\\\\-i^2\end{pmatrix}
=
\begin{pmatrix}-i\\\\1\end{pmatrix}.
$$

#### 4.7.7 How can a complex eigenvector “stay in the same direction”?

If you picture rotation on paper, every real arrow turns — so “same direction” sounds impossible.

A complex eigenvector is not just an arrow in the **real** $xy$-plane. The eigenvector condition is

$$
Rv=\lambda v:
$$

the output must be a **scalar multiple** of the input, and that scalar $\lambda$ may be **complex**.

For $v=\begin{pmatrix}1\\\\-i\end{pmatrix}$,

$$
R_{90^\circ}v=\begin{pmatrix}i\\\\1\end{pmatrix}=i\begin{pmatrix}1\\\\-i\end{pmatrix}.
$$

The two columns look different as real pictures, but they differ only by the factor $i$. That is exactly the definition of an eigenvector in $\mathbb{C}^2$.

We are not claiming an ordinary real arrow stays fixed on the page; we are claiming a **complex** linear relationship $Rv=\lambda v$.

#### 4.7.8 What does $e^{i\theta}$ mean?

**Euler's formula** (no derivation needed here):

$$
e^{i\theta}=\cos\theta+i\sin\theta.
$$

For $\theta=90^\circ$, $\cos90^\circ=0$, $\sin90^\circ=1$, so

$$
e^{i90^\circ}=i,
\qquad
e^{-i90^\circ}=-i.
$$

Our $90^\circ$ eigenvalues are $+i$ and $-i$ — the same numbers written in exponential form would be $e^{i\pi/2}$ and $e^{-i\pi/2}$.

For a **general** rotation $R_\theta$, the characteristic equation gives

$$
\det(R_\theta-\lambda I)=\lambda^2-2\lambda\cos\theta+1=0,
$$

$$
\boxed{\lambda=\cos\theta\pm i\sin\theta=e^{\pm i\theta}}.
$$

Eigenpairs for this convention (including $90^\circ$):

| Eigenvalue | Eigenvector (example) |
| --- | --- |
| $e^{i\theta}$ | $\begin{pmatrix}1\\\\-i\end{pmatrix}$ |
| $e^{-i\theta}$ | $\begin{pmatrix}1\\\\i\end{pmatrix}$ |

#### 4.7.9 What is the lesson?

**Real vectors in the plane**

- A $90^\circ$ rotation changes the direction of every nonzero **real** vector.
- There is no nonzero **real** eigenvector.

**Complex vectors**

$$
R_{90^\circ}\begin{pmatrix}1\\\\-i\end{pmatrix}=i\begin{pmatrix}1\\\\-i\end{pmatrix},
\qquad
R_{90^\circ}\begin{pmatrix}1\\\\i\end{pmatrix}=-i\begin{pmatrix}1\\\\i\end{pmatrix}.
$$

Two complex eigenpairs exist.

**Takeaways**

1. Not every real matrix has a **real** eigenvector.
2. Working over the complex numbers can produce eigenvalues and eigenvectors that do not exist using real numbers alone.
3. Quantum states use complex amplitudes, so this extension is standard — not optional decoration.

**Fact:** every $n\times n$ matrix with $n\ge1$ has at least one **complex** eigenvalue (and a corresponding nonzero complex eigenvector), counting multiplicities in the usual algebraic sense.

---

### 4.8 Eigenvalues of unitary matrices always have magnitude one

Quantum gates are **unitary** matrices: they preserve vector length, $\|Uv\|=\|v\|$.

Suppose $Uv=\lambda v$, where $v$ is an eigenvector and $\lambda$ its eigenvalue.

Because $U$ preserves length,

$$
\|Uv\|=\|v\|,
$$

but $Uv=\lambda v$, so

$$
\|\lambda v\|=\|v\|.
$$

Multiplying by $\lambda$ scales length by $|\lambda|$, hence

$$
|\lambda|\|v\|=\|v\|.
$$

Since $v\neq0$,

$$
\boxed{|\lambda|=1}.
$$

For real numbers, $| \lambda |=1$ means $\lambda=\pm1$ only.

For complex numbers, $|\lambda|^2=1$ is **not** the same as $\lambda^2=1$: $i$, $-i$, and $e^{i\theta}$ also lie on the unit circle.

**Key takeaway:** eigenvectors are special directions; eigenvalues describe scaling or phase along them. A unitary matrix cannot stretch or shrink eigenvector length — only rotate phase. That is why unitary quantum gates preserve normalized states.

---

### 4.9 Final summary: what have we learned?

**The process**

1. Start with $Av=\lambda v$.
2. Rearrange to $(A-\lambda I)v=0$.
3. Need $v\neq0$, so the matrix must be singular: $\det(A-\lambda I)=0$.
4. Solve for the eigenvalues $\lambda$.
5. For each $\lambda$, solve $(A-\lambda I)v=0$ for the eigenvectors $v$.

**Important concepts**

| Concept | Meaning |
| --- | --- |
| Eigenvector | A vector whose direction stays along the same line after transformation |
| Eigenvalue | The scaling factor $\lambda$ associated with that eigenvector |
| Singular matrix | A square matrix whose determinant is zero |
| Characteristic equation | $\det(A-\lambda I)=0$ |
| Complex eigenvalue | An eigenvalue that may involve $i$ |
| Unitary matrix | A matrix that preserves vector length |
| Unit magnitude | An eigenvalue with $\lvert\lambda\rvert=1$ |

**Big picture:** we started with $Bx=0$ and learned that a nonzero solution exists only when $\det(B)=0$. The eigenvector equation $Av=\lambda v$ becomes $(A-\lambda I)v=0$, so determinants discover eigenvalues first; then each eigenvalue gives its eigenvectors. That is the foundation for understanding how quantum gates transform quantum states.

---

## 5. Moving to quantum algorithms

The lecture now begins the central part of the course. The coming algorithms exploit behavior unavailable in the same form to ordinary classical queries. It previews **Deutsch**, **Deutsch–Jozsa**, and **Simon**, but this session works through Deutsch and only introduces the Deutsch–Jozsa problem. It also contrasts a small two-versus-one query improvement for Deutsch with a much larger classical-versus-quantum query separation for Deutsch–Jozsa.

**Extra explanation:** a *query* means one use of a provided black-box function. Query count is not the same thing as the total number of physical gates or total running time.

## 6. Review: many qubits, tensor products, gates and measurement

### 6.1 Why $n$ qubits need $2^n$ basis states

This review assumes you are seeing the multi-qubit picture for the first time.

**Main idea:** every time we add **one more qubit**, the number of possible **basis states** **doubles**. Below: what those states are, why $2^n$, and how the formulas describe amplitudes — without claiming one measurement reads them all.

#### 6.1.1 One qubit: two basis states

A classical bit is only $0$ or $1$.

A qubit has two basic states:

- $\lvert0\rangle$
- $\lvert1\rangle$

These are **basis states** — building blocks for richer quantum states.

| One qubit | |
| --- | --- |
| First basis state | $\lvert0\rangle$ |
| Second basis state | $\lvert1\rangle$ |
| **Total** | **2** basis states |

#### 6.1.2 Two qubits: four combinations

Each qubit is $0$ or $1$. List all pairs:

| First qubit | Second qubit | Combined state |
| --- | --- | --- |
| 0 | 0 | $\lvert00\rangle$ |
| 0 | 1 | $\lvert01\rangle$ |
| 1 | 0 | $\lvert10\rangle$ |
| 1 | 1 | $\lvert11\rangle$ |

Two choices for qubit 1, two for qubit 2:

$$
2\times 2=4.
$$

**Total = 4** basis states: $\lvert00\rangle,\lvert01\rangle,\lvert10\rangle,\lvert11\rangle$.

#### 6.1.3 Three qubits: double again

Take each two-qubit string and append $0$ or $1$:

| Previous | +0 | +1 |
| --- | --- | --- |
| 00 | 000 | 001 |
| 01 | 010 | 011 |
| 10 | 100 | 101 |
| 11 | 110 | 111 |

So

$$
2\times 2\times 2=8
$$

— eight basis strings from $\lvert000\rangle$ through $\lvert111\rangle$.

#### 6.1.4 General rule for $n$ qubits

| Number of qubits | Number of basis states |
| --- | --- |
| 1 | 2 |
| 2 | 4 |
| 3 | 8 |
| 4 | 16 |
| 5 | 32 |
| 6 | 64 |
| $n$ | $2^n$ |

Each extra qubit **doubles** the count. The general formula is

$$
\boxed{\text{Number of basis states}=2^n}.
$$

**Notation trap:** $2^n$ means “2 to the power $n$,” not $2n$ (twice $n$). Examples: $2^2=4$ for two qubits; $2^3=8$ for three; $2^{10}=1024$ for ten.

#### 6.1.5 The quantum state formula

An arbitrary $n$-qubit pure state is written

$$
\boxed{|\psi\rangle=\sum_{x\in\{0,1\}^n}\alpha_x|x\rangle}.
$$

**Meaning:** $|\psi\rangle$ can be a **superposition** of every $n$-bit basis string $\lvert x\rangle$, each with its own **amplitude** $\alpha_x$ (real or complex).

**Two-qubit example.** Basis states $\lvert00\rangle,\lvert01\rangle,\lvert10\rangle,\lvert11\rangle$:

$$
\begin{aligned}
|\psi\rangle={}&
\alpha_{00}|00\rangle\\
&+\alpha_{01}|01\rangle\\
&+\alpha_{10}|10\rangle\\
&+\alpha_{11}|11\rangle.
\end{aligned}
$$

| Basis state | Amplitude |
| --- | --- |
| $\lvert00\rangle$ | $\alpha_{00}$ |
| $\lvert01\rangle$ | $\alpha_{01}$ |
| $\lvert10\rangle$ | $\alpha_{10}$ |
| $\lvert11\rangle$ | $\alpha_{11}$ |

Equal superposition example:

$$
|\psi\rangle=
\frac{1}{2}|00\rangle+
\frac{1}{2}|01\rangle+
\frac{1}{2}|10\rangle+
\frac{1}{2}|11\rangle.
$$

All four amplitudes are equal. That is allowed only if probabilities still sum to 1 (next subsection).

#### 6.1.6 Normalization

Amplitudes must satisfy

$$
\boxed{\sum_x|\alpha_x|^2=1}.
$$

$|\alpha_x|^2$ is the **probability** of measuring basis label $x$.

For the equal example, each amplitude is $1/2$:

| Basis state | Amplitude | Probability |
| --- | --- | --- |
| $\lvert00\rangle$ | $1/2$ | $1/4$ (25%) |
| $\lvert01\rangle$ | $1/2$ | $1/4$ (25%) |
| $\lvert10\rangle$ | $1/2$ | $1/4$ (25%) |
| $\lvert11\rangle$ | $1/2$ | $1/4$ (25%) |

$$
\frac{1}{4}+\frac{1}{4}+\frac{1}{4}+\frac{1}{4}=1.
$$

Total probability must always be 100% for a valid state.

#### 6.1.7 One measurement does not reveal all amplitudes

Take the same two-qubit state:

$$
|\psi\rangle=
\frac12|00\rangle+
\frac12|01\rangle+
\frac12|10\rangle+
\frac12|11\rangle.
$$

**Before measurement:** four amplitudes are specified mathematically.

**After one measurement** in the computational basis you get **one** outcome — $\lvert00\rangle$, $\lvert01\rangle$, $\lvert10\rangle$, or $\lvert11\rangle$ — each with probability 25%. You do **not** see all four labels at once, and you do not “read out” the other amplitudes directly from that single shot.

That is why quantum algorithms apply **gates** to reshape amplitudes **before** measuring, so useful outcomes are more likely.

#### 6.1.8 Summary

1. **One qubit:** basis states $\lvert0\rangle,\lvert1\rangle$ (2 states).
2. **More qubits:** each added qubit **doubles** the basis count.
3. **State:** sum over all $\lvert x\rangle$ with amplitudes $\alpha_x$.
4. **Measurement:** one classical outcome per run, not a dump of all $2^n$ amplitudes.

Key formulas:

$$
\boxed{\text{Number of basis states}=2^n},
\qquad
\boxed{|\psi\rangle=\sum_{x\in\{0,1\}^n}\alpha_x|x\rangle},
\qquad
\boxed{\sum_x|\alpha_x|^2=1}.
$$

Ten qubits means $2^{10}=1024$ amplitudes in the **description** of $|\psi\rangle$ — not 1024 answers from **one** measurement. Keeping that distinction straight is central to quantum computing.

### 6.2 Separate gates on separate qubits

$$
(A\otimes B)(|u\rangle\otimes|v\rangle)=A|u\rangle\otimes B|v\rangle.
$$

The tensor-product symbol $\otimes$ means “combine systems or operators”; it is **not** ordinary addition. It says apply $A$ to the first qubit and $B$ to the second.

### 6.3 Hadamard, X and CNOT

$$
H|0\rangle=|+\rangle=\frac{|0\rangle+|1\rangle}{\sqrt2},\qquad H|1\rangle=|-\rangle=\frac{|0\rangle-|1\rangle}{\sqrt2}.
$$

Applying Hadamard twice returns the original state: $H^2=I$. The X gate flips $0\leftrightarrow1$. In bit notation, $X|b\rangle=|b\oplus1\rangle$, where $\oplus$ is **XOR** (addition modulo 2).

CNOT uses a **control** bit $a$ and **target** bit $b$:

$$
\mathrm{CNOT}|a,b\rangle=|a,b\oplus a\rangle.
$$

| Control $a$ | Target before $b$ | Target after $b\oplus a$ |
|---|---|---|
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

CNOT **can** create entanglement, for example when its control is in superposition, but not for every input.

### 6.4 Measurement and measurement basis

Two ideas tie together here:

1. **Measurement** — one shot gives **one** classical outcome ($0$ or $1$ for a single qubit), not both.
2. **Measurement basis** — applying a **Hadamard** gate $H$ before measurement is one way to measure in the **Hadamard** ($\lvert+\rangle$, $\lvert-\rangle$) basis instead of the usual computational ($\lvert0\rangle$, $\lvert1\rangle$) basis.

#### 6.4.1 What does measurement mean?

A general one-qubit state is

$$
|\psi\rangle=\alpha|0\rangle+\beta|1\rangle.
$$

Think of $\alpha$ and $\beta$ as **amplitudes**: how much of $\lvert0\rangle$ and $\lvert1\rangle$ are present (they can be complex).

**Equal superposition example:**

$$
|\psi\rangle=
\frac{1}{\sqrt{2}}|0\rangle+
\frac{1}{\sqrt{2}}|1\rangle.
$$

| Stage | Meaning |
| --- | --- |
| Before measurement | $\lvert\psi\rangle$ is a **superposition** of 0 and 1 |
| Outcome 0 | 50% — $\lvert\alpha\rvert^2=\frac{1}{2}$ |
| Outcome 1 | 50% — $\lvert\beta\rvert^2=\frac{1}{2}$ |

Possible outcomes when measured in the **computational basis**.

When you measure once, you get **either** 0 **or** 1 — never both from a single measurement.

| Measurement attempt | Result (example run) |
| --- | --- |
| 1 | 0 |
| 2 | 1 |
| 3 | 0 |
| 4 | 0 |
| 5 | 1 |
| 6 | 1 |
| 7 | 0 |
| 8 | 1 |

Each row is a **new** preparation of the same $\lvert\psi\rangle$ followed by one measurement. Over many runs, roughly half may be 0 and half 1.

#### 6.4.2 Why $\lvert\alpha\rvert^2$ and $\lvert\beta\rvert^2$? (Born rule)

If

$$
|\psi\rangle=\alpha|0\rangle+\beta|1\rangle,
$$

then

$$
P(0)=\lvert\alpha\rvert^2,
\qquad
P(1)=\lvert\beta\rvert^2.
$$

**Skewed example:**

$$
|\psi\rangle=
\frac{\sqrt{3}}{2}|0\rangle+
\frac{1}{2}|1\rangle,
$$

with $\alpha=\sqrt{3}/2$, $\beta=1/2$.

**Probability of 0:**

$$
P(0)=\lvert\alpha\rvert^2=
\left(\frac{\sqrt{3}}{2}\right)^2=\frac{3}{4}=75\%.
$$

**Probability of 1:**

$$
P(1)=\lvert\beta\rvert^2=
\left(\frac{1}{2}\right)^2=\frac{1}{4}=25\%.
$$

| Result | Probability |
| --- | --- |
| 0 | 75% |
| 1 | 25% |

And $P(0)+P(1)=1$ — one of the two outcomes must occur.

This matches §6.1.6: amplitudes are not read directly; **squared magnitudes** are measurement probabilities.

#### 6.4.3 Hadamard gate and two bases

§6.3 already defines

$$
H|0\rangle=|+\rangle=\frac{|0\rangle+|1\rangle}{\sqrt2},
\qquad
H|1\rangle=|-\rangle=\frac{|0\rangle-|1\rangle}{\sqrt2}.
$$

$H$ **re-expresses** the qubit in the Hadamard basis.

**Computational basis** (standard):

$$
|0\rangle=\begin{pmatrix}1\\\\0\end{pmatrix},
\qquad
|1\rangle=\begin{pmatrix}0\\\\1\end{pmatrix}.
$$

**Hadamard basis:**

$$
|+\rangle=\frac{1}{\sqrt{2}}(|0\rangle+|1\rangle),
\qquad
|-\rangle=\frac{1}{\sqrt{2}}(|0\rangle-|1\rangle),
$$

or in column form

$$
|+\rangle=\frac{1}{\sqrt{2}}\begin{pmatrix}1\\\\1\end{pmatrix},
\qquad
|-\rangle=\frac{1}{\sqrt{2}}\begin{pmatrix}1\\\\-1\end{pmatrix}.
$$

| Input | After $H$ |
| --- | --- |
| $\lvert0\rangle$ | $\lvert+\rangle$ |
| $\lvert1\rangle$ | $\lvert-\rangle$ |

![Hadamard basis states](../images/concept-03.png)

Measurement probabilities depend on **which basis** you use.

#### 6.4.4 Changing the measurement basis

Take $\lvert\psi\rangle=\lvert+\rangle$.

**Case A — measure in the computational basis**

Since $|+\rangle=\frac{1}{\sqrt{2}}(|0\rangle+|1\rangle)$,

$$
P(0)=\frac{1}{2},\qquad P(1)=\frac{1}{2}.
$$

**Case B — measure in the Hadamard basis**

The state **is** $\lvert+\rangle$. Outcomes are $\lvert+\rangle$ or $\lvert-\rangle$:

- $P(+) = 100\%$
- $P(-) = 0\%$

| Measurement basis | Typical outcomes |
| --- | --- |
| Computational ($0$, $1$) | 50% 0, 50% 1 |
| Hadamard ($+$, $-$) | 100% $+$, 0% $-$ |

**Recipe:** measuring in the Hadamard basis is equivalent to applying $H$, then measuring in the computational basis (and interpreting the bit as $+$ or $-$).

**One line to remember:** for $|\psi\rangle=\alpha|0\rangle+\beta|1\rangle$, a **single** computational-basis measurement yields **one** bit — $0$ with probability $\lvert\alpha\rvert^2$ or $1$ with probability $\lvert\beta\rvert^2$. You do not observe both amplitudes at once; you only sample one outcome per measurement.

## 7. Bit-string dot product and parity

The lecture is building a tool: **pick certain bits** from a binary string and ask whether the number of selected **1**s is **even** or **odd**.

That idea is called the **bit-string dot product (mod 2)**. It shows up constantly in the algorithms ahead.

### 7.1 Imagine three light bulbs

Suppose three bulbs; each is **ON** ($1$) or **OFF** ($0$).

Current state $x=111$:

| Bulb | State ($x$) |
| --- | --- |
| Bulb 1 | 1 (ON) |
| Bulb 2 | 1 (ON) |
| Bulb 3 | 1 (ON) |

Now a second string — a **selection mask**:

$$
s=101.
$$

- **1** in the mask → **select** that bulb.
- **0** in the mask → **ignore** that bulb.

### 7.2 What the mask does (example $s=101$, $x=111$)

| Position | Mask $s$ | Action | Bulb $x$ |
| --- | --- | --- | --- |
| 1 | 1 | **Select** | 1 |
| 2 | 0 | **Ignore** | 1 |
| 3 | 1 | **Select** | 1 |

We selected bulbs 1 and 3. Bulb 2 is ignored.

Among **selected** positions, the ON bits are $1$ and $1$. Count them:

$$
1+1=2.
$$

The lecture cares about **even vs odd**:

- even count → parity **0**
- odd count → parity **1**

Since $2$ is even,

$$
2\bmod 2=0.
$$

So for this pair,

$$
\boxed{s\cdot x=101\cdot111=0}.
$$

That boxed value is the whole definition in action.

### 7.3 Why multiply the bits?

For equal-length strings $s=s_1\dots s_n$ and $x=x_1\dots x_n$,

$$
\boxed{s\cdot x=(s_1x_1+s_2x_2+\cdots+s_nx_n)\bmod 2}.
$$

Multiplication is how the mask **selects**: $s_ix_i=0$ whenever $s_i=0$, so that position contributes nothing.

| Mask $s_i$ | Bulb $x_i$ | Product $s_ix_i$ | Meaning |
| --- | --- | --- | --- |
| 1 | 1 | $1$ | Selected and ON |
| 1 | 0 | $0$ | Selected but OFF |
| 0 | 1 | $0$ | Ignored |
| 0 | 0 | $0$ | Ignored |

**Other checks:** $s=111$, $x=111$ gives $(1+1+1)\bmod 2=1$ (odd). Communication systems use the same “count 1s mod 2” idea for simple parity.

### 7.4 Try it step by step (default example)

Walk through the logic you would get from toggling bits:

**Step 1 — choose mask $s$** (tap each bit to flip $0\leftrightarrow 1$). Start with $s=101$.

**Step 2 — choose input $x$**. Start with $x=111$.

**Step 3 — read the outcome**

| Quantity | Value |
| --- | --- |
| Mask $s$ | $101$ |
| Input $x$ | $111$ |
| Selected products $s_ix_i$ | $1,0,1$ → selected ON count from positions 1 and 3 → two 1s |
| Number of selected 1s | $2$ |
| **Parity** | **0 — EVEN** ($2\bmod 2=0$) |

Change $s$ or $x$ and repeat: only positions with $s_i=1$ matter; parity is the sum of those $x_i$ taken mod 2.

### 7.5 Two identities used later

**Identity 1 — parity distributes over XOR**

$$
s\cdot(x\oplus y)=(s\cdot x)\oplus(s\cdot y).
$$

Here $\oplus$ is **XOR** ($0\oplus0=0$, $0\oplus1=1$, $1\oplus0=1$, $1\oplus1=0$).

You can either XOR $x$ and $y$ first and then take masked parity, or take masked parity of each and XOR the two answers. **Same result** — handy for rearranging algorithm steps.

**Identity 2 — XOR as a product of signs**

$$
(-1)^{a\oplus b}=(-1)^a(-1)^b,
\qquad a,b\in\{0,1\}.
$$

| $a$ | $b$ | $a\oplus b$ | $(-1)^{a\oplus b}$ | $(-1)^a(-1)^b$ |
| --- | --- | --- | --- | --- |
| 0 | 0 | 0 | $+1$ | $+1$ |
| 0 | 1 | 1 | $-1$ | $-1$ |
| 1 | 0 | 1 | $-1$ | $-1$ |
| 1 | 1 | 0 | $+1$ | $+1$ |

Quantum formulas often use $(-1)^{s\cdot x}$:

- parity $0$ → $(-1)^0=+1$
- parity $1$ → $(-1)^1=-1$

**Why identity 2 helps:** if both bits are 1, XOR is 0 so the left side is $+1$, and $(-1)(-1)=+1$ on the right. If exactly one bit is 1, both sides are $-1$. For exponents of $-1$, adding or removing an **even** integer to the exponent does not change the sign.

### 7.6 Why this matters for quantum algorithms

This is not “just” even/odd counting. Many algorithms need to:

1. Take a binary input $x$.
2. Select positions using a mask $s$.
3. Compute parity of the selected 1s ($s\cdot x$).
4. Turn that bit into a **phase** $\pm1$ via $(-1)^{s\cdot x}$.

**Remember in one sentence:** the bit-string dot product **selects** bits with the mask, **counts** how many selected bits are 1, and reports whether that count is **even (0)** or **odd (1)**. Once that picture is clear, the notation is much less scary.

**Check yourself:** $s=1011$, $x=1101$. Selected positions are 1, 3, and 4 with values $(1,0,1)$, so the sum of selected 1s is $2$ and **parity is 0**.

---

## 8. A reversible black-box function $U_f$

| Question | What this section answers |
| --- | --- |
| **Why?** | Classical $x\to f(x)$ is not enough on a quantum computer — we need a **reversible** way to **query** $f$ on states that can be **superposed**. |
| **How?** | Two registers and the oracle map $U_f$; then XOR, CNOT circuits, and $U_f^2=I$. |
| **Where next?** | **§9** phase kickback, **§10–§13** Deutsch / Hadamard machinery — all assume you can call $U_f$ on superpositions. |

The rest of §8 fills in that picture in order: intention → registers → black box → implementation → reversibility → superposition.

### 8.1 The main intention of this section

We are learning how to represent an ordinary mathematical function as a **valid quantum operation**. That is the central goal.

Classically:

$$
x\longrightarrow f(x).
$$

Quantum hardware cannot, in general, **overwrite** $\lvert x\rangle$ with $\lvert f(x)\rangle$ and stay reversible (§8.5). So we use a **quantum oracle** $U_f$: compute $f(x)$ while **keeping** the input register.

$$
\boxed{
|x\rangle|y\rangle
\longrightarrow
|x\rangle|y\oplus f(x)\rangle
}.
$$

This boxed map is the **main equation** of the section. Everything after it explains **why** it is forced, **what** the symbols mean, **how** to build $U_f$ from gates, and **why** it still works on **superpositions**.

### 8.2 Why do we need a quantum oracle?

Picture a **mystery machine**: input $x$, output $f(x)$, **internals hidden** — you may only **query** it.

That is fine classically. Quantum algorithms also need to apply $f$ to **quantum** states, including superpositions. For example,

$$
|\psi\rangle=
\frac{1}{\sqrt{2}}|000\rangle+
\frac{1}{\sqrt{2}}|110\rangle.
$$

We want **one** quantum operation to affect **both** branches consistently. The oracle $U_f$ is the standard, reversible packaging of “evaluate $f$” on such states (linearity in §8.12).

### 8.3 Why do we need two registers?

If we only had

$$
|x\rangle\rightarrow|f(x)\rangle,
$$

distinct inputs could share the same output — the original $x$ would be lost (**irreversible**). Quantum gates must be **unitary** (reversible).

So we use **two** registers:

| Register | Role after $U_f$ |
| --- | --- |
| $\lvert x\rangle$ | **Input** — **unchanged** |
| $\lvert y\rangle$ | **Target** — becomes $\lvert y\oplus f(x)\rangle$ |

$$
U_f|x\rangle|y\rangle=|x\rangle|y\oplus f(x)\rangle.
$$

The input is **preserved**; $f(x)$ is XORed into $y$. That pattern is what makes the black-box step reversible (§8.11) and safe to use inside larger circuits (§9+).

### 8.4 What is a black box?

Picture a machine: input $x$ → **BLACK BOX** (unknown inside) → output $f(x)$.

Classical warm-up: $f(x)=x+5$.

| Input $x$ | Output $f(x)$ |
| --- | --- |
| 1 | 6 |
| 2 | 7 |
| 3 | 8 |
| 4 | 9 |

We need not know *how* addition is implemented — only the input–output map.

In algorithms we **query** the box; in quantum circuits the same role is played by the **quantum oracle** $U_f$. For the algorithms in this course, $f(x)$ is a **single bit** (often parity from §7).

### 8.5 Why can't we simply replace $x$ with $f(x)$?

Classical overwrite: $x=1$, $f(x)=x+5$ might suggest $1\to 6$.

But if $f(1)=6$ and $f(2)=6$, output $6$ alone does not tell you whether the input was $1$ or $2$. Information was **erased** — an **irreversible** map.

Quantum evolution must be reversible (so the state can be undone). So we keep **two registers**:

- **First register:** input $x$ (unchanged).
- **Second register:** target bit $y$ (updated).

The oracle acts as

$$
\boxed{U_f|x\rangle|y\rangle=|x\rangle|y\oplus f(x)\rangle}.
$$

Here $x$ can be $n$ bits, $y$ is one bit, and $f(x)\in\{0,1\}$. On basis states this is the rule; on superpositions it applies **linearly** (§8.12).

### 8.6 Understanding the oracle equation

$$
U_f|x\rangle|y\rangle=|x\rangle|y\oplus f(x)\rangle
$$

| Symbol | Meaning |
| --- | --- |
| $U_f$ | Quantum oracle (black box) |
| $x$ | Input register (preserved) |
| $y$ | Target bit (modified) |
| $\oplus$ | XOR on one bit |

**Before** $U_f$: registers $\lvert x\rangle$, $\lvert y\rangle$. **After** $U_f$: still $\lvert x\rangle$; target becomes $\lvert y\oplus f(x)\rangle$.

The box evaluates $f(x)$ and XORs that bit into $y$. **Why XOR?** — next subsection.

### 8.7 What is XOR ($\oplus$)?

XOR compares two bits:

- same bits → $0$
- different bits → $1$

| $A$ | $B$ | $A\oplus B$ |
| --- | --- | --- |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

Mnemonic: XOR with **0** leaves a bit alone; XOR with **1** **flips** it.

Key identity for reversibility:

$$
\boxed{b\oplus b=0}.
$$

### 8.8 Example: $f(x)=s\cdot x$ with $s=101$

Mask $s=101$, input $x=x_1x_2x_3$. The dot is the **bit-string dot product (mod 2)** from §7 — not ordinary multiplication.

**Step 1 — expand**

$$
f(x)=(1\cdot x_1)\oplus(0\cdot x_2)\oplus(1\cdot x_3)=x_1\oplus x_3.
$$

Read positions 1 and 3; ignore position 2.

**Step 2 — truth table**

| Input $x$ | $x_1$ | $x_2$ | $x_3$ | $f(x)=x_1\oplus x_3$ |
| --- | --- | --- | --- | --- |
| 000 | 0 | 0 | 0 | 0 |
| 001 | 0 | 0 | 1 | 1 |
| 010 | 0 | 1 | 0 | 0 |
| 011 | 0 | 1 | 1 | 1 |
| 100 | 1 | 0 | 0 | 1 |
| 101 | 1 | 0 | 1 | 0 |
| 110 | 1 | 1 | 0 | 1 |
| 111 | 1 | 1 | 1 | 0 |

**Step 3 — CNOT circuit**

CNOT: control $1$ flips the target. Target update:

$$
\text{target after}=\text{target before}\oplus\text{control}.
$$

We need $y\to y\oplus x_1\oplus x_3$: **CNOT** with control $x_1$, then **CNOT** with control $x_3$. $x_2$ is untouched.

![Two CNOTs implement a parity oracle](../images/concept-02.png)

Starting from $\lvert x_1,x_2,x_3\rangle\lvert y\rangle$:

$$
|x_1x_2x_3\rangle|y\oplus x_1\oplus x_3\rangle.
$$

### 8.9 Execute $x=110$, $y=0$

$$
f(110)=x_1\oplus x_3=1\oplus 0=1.
$$

**Steps**

1. Target $y=0$. First CNOT (control $x_1=1$): $0\to 1$.
2. Second CNOT (control $x_3=0$): target stays $1$.

$$
\boxed{|110\rangle|1\rangle}.
$$

Input $\lvert110\rangle$ is preserved; only the target bit changed.

**Interactive:** step through the two CNOTs ($s=101$).

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/animation-02.html?embed=1" title="Parity oracle — two CNOTs step-by-step" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

### 8.10 Four simple one-bit function examples

**A — $f(x)=0$:** $y\to y\oplus 0=y$. **Circuit:** none.

**B — $f(x)=1$:** $y\to y\oplus 1$ (flip). **Circuit:** $X$ on target.

**C — $f(x)=x$:** $y\to y\oplus x$. **Circuit:** one CNOT.

**D — $f(x)=1\oplus x$:** $y\to y\oplus x\oplus 1$. **Circuit:** CNOT, then $X$ on target (CNOT adds $x$; $X$ adds the extra $1$).

| Function | Circuit |
| --- | --- |
| $f(x)=0$ | No gate |
| $f(x)=1$ | $X$ on target |
| $f(x)=x$ | CNOT |
| $f(x)=1\oplus x$ | CNOT then $X$ on target |

| Input $x$ | $f(x)=0$ | $f(x)=1$ | $f(x)=x$ | $f(x)=1\oplus x$ |
| --- | --- | --- | --- | --- |
| 0 | 0 | 1 | 0 | 1 |
| 1 | 0 | 1 | 1 | 0 |

### 8.11 Why is the oracle reversible?

First application:

$$
|x,y\rangle\to|x,y\oplus f(x)\rangle.
$$

Second application XORs $f(x)$ again:

$$
|x,y\oplus f(x)\oplus f(x)\rangle.
$$

Since $f(x)\oplus f(x)=0$,

$$
\boxed{|x,y\rangle}.
$$

So

$$
\boxed{U_f^2=I}.
$$

Apply the same oracle twice and you undo the target change. $U_f$ is its **own inverse** (on computational basis states; see §8.13 for unitary language).

### 8.12 Quantum superposition

So far: basis inputs such as $\lvert110\rangle$. A superposition is allowed, e.g.

$$
|\psi\rangle=
\frac{1}{\sqrt{2}}|000\rangle+
\frac{1}{\sqrt{2}}|110\rangle,
$$

with target $|0\rangle$. For $f(x)=x_1\oplus x_3$, $f(000)=0$, $f(110)=1$. Linearity gives

$$
U_f|\psi\rangle|0\rangle=
\frac{1}{\sqrt{2}}|000\rangle|0\rangle+
\frac{1}{\sqrt{2}}|110\rangle|1\rangle.
$$

Both branches are processed in **one** oracle call — **linearity** of quantum operations.

### 8.13 What does unitary mean?

A valid reversible gate preserves total probability and has an inverse. Such maps are **unitary**.

For this oracle, $U_f^{-1}=U_f$, so also $U_f^\dagger U_f=I$ ($U_f^\dagger$ is the conjugate transpose). This oracle is **unitary** and **self-inverse**.

You do not need the full matrix algebra yet — remember: **reversible oracle $\Rightarrow$ unitary operator**.

### 8.14 Final revision

| Concept | Simple explanation |
| --- | --- |
| Black box | External input–output behaviour without internal details |
| Quantum oracle | $U_f$ evaluates $f$ into the target |
| Reversible | Original registers can be recovered |
| XOR | Same $\to 0$, different $\to 1$ |
| CNOT | XORs control into target |
| $X$ gate | Bit flip on target |
| $U_f$ | $\lvert x\rangle\lvert y\rangle\to\lvert x\rangle\lvert y\oplus f(x)\rangle$ |
| $U_f^2=I$ | Two oracle calls cancel on the target |
| Unitary | Valid reversible quantum map preserving normalization |

**Check your understanding:** oracle, XOR, and reversibility.

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/oracle-quiz.html?embed=1" title="Lesson 8 — quantum oracle quiz" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

---

## 9. Phase kickback: turning function values into signs

**Main shift:** in §8 the oracle **XORs** $f(x)$ into the **target bit**. Here the target starts as $\lvert-\rangle$ so $f(x)$ changes the **sign** on the **input** amplitudes instead of leaving a visible target flip. That trick is **phase kickback** — used in Deutsch and beyond.

### 9.1 Remember what we learned in §8

The oracle is

$$
U_f|x\rangle|y\rangle=|x\rangle|y\oplus f(x)\rangle.
$$

- Input register $\lvert x\rangle$ **unchanged**.
- Target $\lvert y\rangle$ updated by $f(x)$.

Example with $f(x)=1$, $y=0$:

$$
|x\rangle|0\rangle\to|x\rangle|1\rangle.
$$

**New goal:** encode $f(x)$ as a **phase** on $\lvert x\rangle$, not only as a changed target bit. We need one special target state — $\lvert-\rangle$.

### 9.2 What is the minus state $\lvert-\rangle$?

Computational basis: $\lvert0\rangle$, $\lvert1\rangle$. Hadamard basis from §6.3:

$$
|+\rangle=\frac{|0\rangle+|1\rangle}{\sqrt{2}},
\qquad
\boxed{|-\rangle=\frac{|0\rangle-|1\rangle}{\sqrt{2}}}.
$$

Interpretation: $\lvert0\rangle$ with amplitude $+1/\sqrt{2}$, $\lvert1\rangle$ with amplitude $-1/\sqrt{2}$. The **relative** minus matters.

Why use $\lvert-\rangle$ as the target? When $f(x)=1$ the oracle applies **$X$** to the target — and $\lvert-\rangle$ is special under $X$ (§9.3). That is what makes kickback work.

### 9.3 Secret: $X$ on $\lvert-\rangle$

$X$ flips bits: $X|0\rangle=|1\rangle$, $X|1\rangle=|0\rangle$. With $|-\rangle=\frac{|0\rangle-|1\rangle}{\sqrt{2}}$,

$$
X|-\rangle
=\frac{X|0\rangle-X|1\rangle}{\sqrt{2}}
=\frac{|1\rangle-|0\rangle}{\sqrt{2}}
=-\frac{|0\rangle-|1\rangle}{\sqrt{2}}
=\boxed{-|-\rangle}.
$$

| Operation | Result |
| --- | --- |
| $X$ on $\lvert0\rangle$ | $\lvert1\rangle$ |
| $X$ on $\lvert1\rangle$ | $\lvert0\rangle$ |
| $X$ on $\lvert-\rangle$ | $-\lvert-\rangle$ |

The state **direction** is unchanged; only a **sign** appears. That is the seed of phase kickback.

### 9.4 Connect to the oracle

Oracle: $U_f|x\rangle|y\rangle=|x\rangle|y\oplus f(x)\rangle$.

- $f(x)=0$: target unchanged (XOR with 0).
- $f(x)=1$: target bit flipped — on one qubit, XOR with 1 is **$X$**.

**Input:** $|x\rangle|-\rangle$.

**Case A — $f(x)=0$:** target stays $\lvert-\rangle$:

$$
|x\rangle|-\rangle\to|x\rangle|-\rangle.
$$

**Case B — $f(x)=1$:** $X$ on target, $X|-\rangle=-|-\rangle$:

$$
|x\rangle|-\rangle\to|x\rangle(-|-\rangle)=-|x\rangle|-\rangle.
$$

The target is still $\lvert-\rangle$; a **global** minus on the **joint** state is what we track. Algebraically, expand $\lvert-\rangle$ and apply $U_f$:

$$
U_f(|x\rangle|-\rangle)=\frac{1}{\sqrt{2}}\big(U_f|x,0\rangle-U_f|x,1\rangle\big)
=\frac{1}{\sqrt{2}}\left(|x,f(x)\rangle-|x,1\oplus f(x)\rangle\right),
$$

which matches the two cases above.

### 9.5 One equation for both cases

$$
U_f(|x\rangle|-\rangle)=+|x\rangle|-\rangle\quad(f=0),
\qquad
U_f(|x\rangle|-\rangle)=-|x\rangle|-\rangle\quad(f=1).
$$

Combined:

$$
\boxed{
U_f(|x\rangle|-\rangle)=(-1)^{f(x)}|x\rangle|-\rangle
}.
$$

| $f(x)$ | $(-1)^{f(x)}$ | Effect |
| --- | --- | --- |
| 0 | $+1$ | Unchanged sign |
| 1 | $-1$ | Overall minus sign |

$f(x)$ is stored in **phase**, not as a different target bit.

### 9.6 Why a minus sign can matter

**Global phase:** $|\psi\rangle=|0\rangle$ and $|\phi\rangle=-|0\rangle$ give the **same** measurement statistics. A lone minus on a single $\lvert x\rangle$ is not directly useful.

**Relative phase:** Compare

$$
\frac{|0\rangle+|1\rangle}{\sqrt{2}}=|+\rangle,
\qquad
\frac{|0\rangle-|1\rangle}{\sqrt{2}}=|-\rangle.
$$

Both yield 50/50 in the $Z$ basis, but

$$
H|+\rangle=|0\rangle,
\qquad
H|-\rangle=|1\rangle.
$$

| State | Form | After $H$, measure $Z$ |
| --- | --- | --- |
| $\lvert+\rangle$ | $(\lvert0\rangle+\lvert1\rangle)/\sqrt{2}$ | 100% $\lvert0\rangle$ |
| $\lvert-\rangle$ | $(\lvert0\rangle-\lvert1\rangle)/\sqrt{2}$ | 100% $\lvert1\rangle$ |

Gates turn **phase** into **observable** interference. For a superposition input,

$$
\sum_x\alpha_x|x\rangle
\longrightarrow
\sum_x(-1)^{f(x)}\alpha_x|x\rangle,
$$

different $x$ branches can pick up **different** signs — **relative** phases that matter later.

**Interactive:** explore relative signs.

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/animation-03.html?embed=1" title="Phase kickback and relative sign explorer" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

### 9.7 Phase kickback on a superposition

Input (two branches):

$$
|\psi\rangle=\frac{|000\rangle+|110\rangle}{\sqrt{2}},
\qquad
f(x)=x_1\oplus x_3.
$$

$f(000)=0$, $f(110)=1$. Target: $|-\rangle$. Full state:

$$
\frac{|000\rangle+|110\rangle}{\sqrt{2}}|-\rangle.
$$

Oracle:

- $f(000)=0$ → $+|000\rangle|-\rangle$
- $f(110)=1$ → $-|110\rangle|-\rangle$

$$
\boxed{
\frac{|000\rangle-|110\rangle}{\sqrt{2}}|-\rangle
}.
$$

**Before:** $+$ between $\lvert000\rangle$ and $\lvert110\rangle$. **After:** relative **minus**. Target still $\lvert-\rangle$ both times — $f$ is in the **input** interference pattern. Later **Hadamard** steps (§10+) read that pattern out.

### 9.8 Eigenvector connection (short)

$$
X|-\rangle=-|-\rangle
\quad\Leftrightarrow\quad
X|-\rangle=(-1)|-\rangle.
$$

$\lvert-\rangle$ is an **eigenvector** of $X$ with eigenvalue $-1$. When $f(x)=1$ the oracle applies $X$ on the target; the eigenvalue becomes a **phase** on the joint state. Deeper controlled-unitary kickback is postponed — only this $-1$ case is needed here.

### 9.9 §8 vs §9 — same $U_f$, different target

| | §8 (bit kickback) | §9 (phase kickback) |
| --- | --- | --- |
| Target starts as | $\lvert0\rangle$ | $\lvert-\rangle$ |
| $f(x)$ shows up as | $y\to y\oplus f(x)$ | $(-1)^{f(x)}$ on amplitudes |
| Where result lives | Target bit | Relative phase on input |
| Same oracle $U_f$? | Yes | Yes |

**Big idea:** identical $U_f$; preparing $\lvert y\rangle=\lvert0\rangle$ vs $\lvert-\rangle$ switches between **reading the target** and **kicking phase back** into $\lvert x\rangle$.

**Check your understanding:** $\lvert-\rangle$, $X$, and $(-1)^{f(x)}$.

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/phase-kickback-quiz.html?embed=1" title="Lesson 9 — phase kickback quiz" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

---

## 10. Compact Hadamard notation for one bit

The lecture now introduces a formula that will recur in the algorithms.

$$
H|0\rangle=\frac{|0\rangle+|1\rangle}{\sqrt2},\qquad H|1\rangle=\frac{|0\rangle-|1\rangle}{\sqrt2}.
$$

Both can be written as

$$
\boxed{H|b\rangle=\frac1{\sqrt2}\sum_{z\in\{0,1\}}(-1)^{bz}|z\rangle}.
$$

Read the notation slowly: $b$ is the input bit; $z$ is the output-basis label, taking values 0 and 1; $\sum$ means “add both terms”; $(-1)^{bz}$ determines the sign.

| Input $b$ | Output term $z$ | $bz$ | Sign $(-1)^{bz}$ |
|---|---|---|---|
| 0 | 0 | 0 | + |
| 0 | 1 | 0 | + |
| 1 | 0 | 0 | + |
| 1 | 1 | 1 | − |

Only the $b=z=1$ combination produces a minus sign. The transcript has a couple of spoken slips (“both terms zero”); the table and equations above show the intended rule.

### 10.1 Yes — this formula is for **one** qubit

$$
\boxed{H|b\rangle=\frac{1}{\sqrt{2}}\sum_{z\in\{0,1\}}(-1)^{bz}|z\rangle}
$$

is the **single-qubit** Hadamard rule.

| Symbol | Meaning (1 qubit) |
| --- | --- |
| $b$ | Input bit: $0$ or $1$ |
| $z$ | Output label: $\lvert0\rangle$ or $\lvert1\rangle$ |
| $\sum_{z\in\{0,1\}}$ | Add **both** output terms |

The same idea extends to $n$ qubits in §11:

$$
H^{\otimes n}|x\rangle=\frac{1}{\sqrt{2^n}}\sum_{z\in\{0,1\}^n}(-1)^{x\cdot z}|z\rangle,
$$

where $x$ and $z$ are **bit strings** and $x\cdot z$ is the mod-2 dot product from §7.

### 10.2 Simple picture: you do not need the compact form yet

For intuition, two lines are enough:

$$
H|0\rangle=\frac{|0\rangle+|1\rangle}{\sqrt{2}},
\qquad
H|1\rangle=\frac{|0\rangle-|1\rangle}{\sqrt{2}}.
$$

- Input $\lvert0\rangle$ → **both** output amplitudes **positive**.
- Input $\lvert1\rangle$ → one **positive**, one **negative** term.

You do not need to derive or memorize the summation form to see that.

### 10.3 Why the lecture still introduces the compact notation

Three practical reasons:

1. **One equation** instead of separate rules for $b=0$ and $b=1$.
2. **Many qubits** — for $n=3$ there are eight inputs and eight outputs; summation notation scales.
3. **Algorithms** — $(-1)^{x\cdot z}$ (and relatives) control interference in Deutsch, Deutsch–Jozsa, and beyond.

**What to focus on now**

| Topic | Depth |
| --- | --- |
| $H\lvert0\rangle$, $H\lvert1\rangle$ | Understand well |
| Meaning of $\sum$ and $(-1)^{bz}$ | Basic idea — how signs come from the table |
| Memorizing the boxed formula | Optional |
| Proving it from scratch | Not required yet |

**Practical advice:** prioritize **superposition and signs**, not notation drill. The compact rule is a **shortcut** that pays off once multiple qubits appear in §11.

---

## 11. Hadamard on two, three, then $n$ qubits

§10 was the **one-qubit** template. Here $H^{\otimes n}$ means an independent $H$ on each wire.

| Qubits $n$ | Input basis states | Output basis states |
| --- | --- | --- |
| 1 | 2 | 2 |
| 2 | 4 | 4 |
| 3 | 8 | 8 |
| 4 | 16 | 16 |

**Difference:** for one qubit, $b$ and $z$ are bits. For $n$ qubits, $x$ and $z$ are length-$n$ strings and $(-1)^{x\cdot z}$ picks signs from **parity of selected bits** (§7).

### 11.1 Two qubits: expand the tensor product

$$
H^{\otimes2}|x_1x_2\rangle=(H|x_1\rangle)\otimes(H|x_2\rangle).
$$

Using the one-bit rule:

$$
=\frac12\left(|00\rangle+(-1)^{x_2}|01\rangle+(-1)^{x_1}|10\rangle+(-1)^{x_1+x_2}|11\rangle\right).
$$

The 1/2 comes from $(1/\sqrt2)(1/\sqrt2)$. There are four terms because each of two qubits has two choices. The sign for $|01\rangle$ checks $x_2$, for $|10\rangle$ checks $x_1$, and for $|11\rangle$ checks the parity of both.

### 11.2 Three qubits: predict signs without multiplying everything

For output label $z=101$, the sign depends on $x_1\oplus x_3$. For $z=011$, it depends on $x_2\oplus x_3$. This is exactly the bit-string dot product introduced earlier:

$$
x\cdot z=(x_1z_1+x_2z_2+x_3z_3)\bmod2.
$$

There are eight output terms and the common factor is $1/\sqrt8$.

### 11.3 The general Hadamard identity

$$
\boxed{H^{\otimes n}|x\rangle=\frac1{\sqrt{2^n}}\sum_{z\in\{0,1\}^n}(-1)^{x\cdot z}|z\rangle}.
$$

**Decode every part:** $H^{\otimes n}$ means apply H independently to each of $n$ qubits; $x$ is the input bit string; $z$ runs through all $2^n$ output strings; $x\cdot z$ computes selected-bit parity; the sign is + for even parity and − for odd; every basis state has amplitude magnitude $1/\sqrt{2^n}$.

**Why the formula works:** multiply the $n$ individual expansions $H|x_j\rangle=2^{-1/2}\sum_{z_j}(-1)^{x_jz_j}|z_j\rangle$. The $n$ normalization factors multiply to $2^{-n/2}$. The signs multiply to $(-1)^{\sum_jx_jz_j}$, which is the same as $(-1)^{x\cdot z}$. The tensor products of the $|z_j\rangle$ form $|z\rangle$.

The lecture notes that this identity can later be read as a basis change related to the Fourier transform; that connection is deferred.

### 11.4 Worked example: $H^{\otimes2}|10\rangle$

Take $x=10$ and enumerate output strings:

| $z$ | $x\cdot z$ | Sign |
|---|---|---|
| 00 | 0 | + |
| 01 | 0 | + |
| 10 | 1 | − |
| 11 | 1 | − |

Therefore

$$
\boxed{H^{\otimes2}|10\rangle=\tfrac12(|00\rangle+|01\rangle-|10\rangle-|11\rangle)}.
$$

Cross-check: $H|1\rangle\otimes H|0\rangle=|-\rangle\otimes|+\rangle$, which expands to the same answer.

### 11.5 Worked example: $H^{\otimes3}|110\rangle$

Here $x\cdot z=z_1\oplus z_2$. The third input bit is zero, so $z_3$ does not affect the sign.

| $z$ | Parity $z_1\oplus z_2$ | Sign |
|---|---|---|
| 000 | 0 | + |
| 001 | 0 | + |
| 010 | 1 | − |
| 011 | 1 | − |
| 100 | 1 | − |
| 101 | 1 | − |
| 110 | 0 | + |
| 111 | 0 | + |

$$
H^{\otimes3}|110\rangle=\frac1{\sqrt8}(|000\rangle+|001\rangle-|010\rangle-|011\rangle-|100\rangle-|101\rangle+|110\rangle+|111\rangle).
$$

**Interactive:** [Hadamard sign explorer for 1–3 qubits](../animations/animation-04.html). Change the input bits and inspect each output's parity and sign.

## 12. A useful parity-sum identity

If we add all signs from a **non-zero** mask $a$, positive and negative terms **cancel** → sum **0**.

If the mask is **all zeros**, every sign is $+1$ → the sum is the **number of inputs** ($2^n$).

### 12.1 First, understand the formula

$$
\boxed{S(a)=\sum_{x\in\{0,1\}^n}(-1)^{a\cdot x}}
$$

Read it as: fix mask $a$; let $x$ run over **every** $n$-bit string; add the sign $(-1)^{a\cdot x}$ for each.

| Symbol | Meaning |
| --- | --- |
| $S(a)$ | Total of all signs |
| $a$ | Fixed **mask** (bit string) |
| $x$ | Varying input string |
| $n$ | Number of bits |
| $\{0,1\}^n$ | All $2^n$ bit strings |
| $a\cdot x$ | Mod-2 dot product (§7) |
| $(-1)^{a\cdot x}$ | $+1$ or $-1$ |

**Mask:** $a$ marks which positions of $x$ count. Example $a=10$: first bit selected, second ignored. For $a=10$,

$$
a\cdot x=(1\cdot x_1)\oplus(0\cdot x_2)=x_1.
$$

This is **binary** dot product, not ordinary multiplication.

### 12.2 What does the summation cover?

$x\in\{0,1\}^n$ means **all** $2^n$ combinations.

- $n=2$ → $00,01,10,11$ (four strings).
- $n=3$ → eight strings from $\lvert000\rangle$ through $\lvert111\rangle$ labels.

The sum has **$2^n$ terms** — one per $x$.

### 12.3 Case 1: mask all zeros ($a=00\cdots0$)

Take $n=2$, $a=00$:

| $x$ | $a\cdot x$ | $(-1)^{a\cdot x}$ |
| --- | --- | --- |
| 00 | 0 | $+1$ |
| 01 | 0 | $+1$ |
| 10 | 0 | $+1$ |
| 11 | 0 | $+1$ |

Because $a=00$, always $a\cdot x=0\oplus0=0$, so every term is $(-1)^0=+1$:

$$
S(00)=1+1+1+1=\boxed{4}=2^2.
$$

For $n=4$, $a=0000$: sixteen terms, each $+1$ → $\boxed{S(0000)=16=2^4}$.

### 12.4 Case 2: non-zero mask

**Example $a=10$** ($n=2$): $a\cdot x=x_1$.

| $x$ | $x_1$ | $a\cdot x$ | Sign |
| --- | --- | --- | --- |
| 00 | 0 | 0 | $+1$ |
| 01 | 0 | 0 | $+1$ |
| 10 | 1 | 1 | $-1$ |
| 11 | 1 | 1 | $-1$ |

$$
S(10)=1+1-1-1=\boxed{0}.
$$

Two $+1$, two $-1$ → cancellation.

**Example $a=11$:** $a\cdot x=x_1\oplus x_2$.

| $x$ | $a\cdot x$ | Sign |
| --- | --- | --- |
| 00 | 0 | $+1$ |
| 01 | 1 | $-1$ |
| 10 | 1 | $-1$ |
| 11 | 0 | $+1$ |

$$
S(11)=1-1-1+1=\boxed{0}.
$$

### 12.5 Why non-zero $a$ always gives zero

Pick a position $j$ where $a_j=1$. Pair each $x$ with $x'$ equal to $x$ but with bit $j$ **flipped**.

Flipping $x_j$ toggles $a\cdot x$ (because $a_j=1$), so

$$
(-1)^{a\cdot x'}=-(-1)^{a\cdot x}.
$$

Every pair contributes $+1+(-1)=0$. All $2^n$ inputs split into such pairs → **$S(a)=0$**.

For $a=10$, flip bit 1: $(00,10)$ and $(01,11)$ cancel. Same idea for any $n$.

### 12.6 Final identity

$$
\boxed{
S(a)=
\begin{cases}
2^n & \text{if }a=00\cdots0,\\
0 & \text{if }a\ne00\cdots0.
\end{cases}
}
$$

| Mask $a$ | Mechanism | $S(a)$ |
| --- | --- | --- |
| All zeros | Every term $+1$ | $2^n$ |
| At least one 1 | Paired opposite signs | $0$ |

**Notation:** $2^n$ means $2$ **to the power** $n$, not $2\times n$.

### 12.7 Four-bit checks (lecture examples)

**$n=4$, $a=0000$:** $2^4=16$ inputs, all $+1$ → $\boxed{S(0000)=16}$.

**$n=4$, $a=0010$:** mask non-zero (third bit selected). Pair inputs by flipping bit 3 → opposite signs in each pair → $\boxed{S(0010)=0}$ without listing all 16 terms.

### 12.8 Connection to destructive interference

Classical sum: $+1+1-1-1=0$.

In algorithms, $(-1)^{a\cdot x}$ can appear as **relative phase** on amplitudes. When branches combine, opposite phases **cancel** (destructive interference) or **reinforce** (constructive interference).

This identity is the **counting** version: over **all** $x$, non-zero $a$ forces exact balance of $+1$ and $-1$ contributions. It is not a claim about an arbitrary small subset of strings.

### 12.9 Check your understanding

Try the three questions below (think first, then **Check answers**).

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/parity-sum-quiz.html?embed=1" title="Parity sum S(a) quiz" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

### 12.10 What to remember

1. Fix $a$; sum over **all** $x\in\{0,1\}^n$.
2. $a=0\cdots0$ → all signs $+1$ → $S(a)=2^n$.
3. $a\ne0$ → flip at a selected bit pairs opposite signs → $S(a)=0$.

**Big picture:** this explains why Hadamard-style sign patterns can **cancel** unwanted contributions — groundwork for Deutsch and larger algorithms.

---

## 13. Deutsch's problem: one query instead of two

We have a **black box**: input $0$ or $1$, output $0$ or $1$, internals unknown. The task is to learn whether the box **always returns the same answer** (constant) or **different answers** for $0$ vs $1$ (balanced).

**Deutsch's quantum algorithm** answers that with **one** oracle call $U_f$. A **deterministic classical** strategy needs **two** queries in the **worst case** (must try both inputs).

### 13.1 Understand the problem

$$
f:\{0,1\}\to\{0,1\}.
$$

- **Input:** one bit ($0$ or $1$).
- **Output:** one bit ($0$ or $1$).
- **Black box:** we may **query** $f$, not inspect its implementation (same idea as §8).

You might see $f(0)=1$ on one trial and still not know $f(1)$. The goal is **not** to list both outputs — only to classify the function type.

### 13.2 Constant vs balanced functions

Four possible functions (each of $f(0)$, $f(1)$ is independent):

**Constant** — same output for both inputs:

- $f(0)=0$, $f(1)=0$ (always 0).
- $f(0)=1$, $f(1)=1$ (always 1).

**Balanced** — different outputs:

- $f(0)=0$, $f(1)=1$.
- $f(0)=1$, $f(1)=0$.

| $f(0)$ | $f(1)$ | Type | Meaning |
| --- | --- | --- | --- |
| 0 | 0 | Constant | Both outputs 0 |
| 1 | 1 | Constant | Both outputs 1 |
| 0 | 1 | Balanced | Outputs differ |
| 1 | 0 | Balanced | Outputs differ |

For Deutsch's promise, there are exactly two **categories**: outputs **match** (constant) or **don't match** (balanced).

### 13.3 What we are actually trying to find

We do **not** need $f(0)$ and $f(1)$ separately. We need one bit of information:

> Are the two outputs the **same** or **different**?

Use XOR (§8):

$$
\boxed{
f(0)\oplus f(1)=
\begin{cases}
0 & \text{constant},\\
1 & \text{balanced}.
\end{cases}
}
$$

| $f(0)$ | $f(1)$ | $f(0)\oplus f(1)$ | Type |
| --- | --- | --- | --- |
| 0 | 0 | 0 | Constant |
| 1 | 1 | 0 | Constant |
| 0 | 1 | 1 | Balanced |
| 1 | 0 | 1 | Balanced |

XOR table reminder:

| First | Second | XOR |
| --- | --- | --- |
| 0 | 0 | 0 |
| 0 | 1 | 1 |
| 1 | 0 | 1 |
| 1 | 1 | 0 |

Same bits → 0; different bits → 1.

### 13.4 Why a classical algorithm needs two queries

**Query 1:** send $x=0$, observe $f(0)$.

Suppose $f(0)=0$. Two functions still fit:

- Constant: $f(0)=0$, $f(1)=0$.
- Balanced: $f(0)=0$, $f(1)=1$.

One classical query is **never** enough to decide.

**Query 2:** send $x=1$, observe $f(1)$.

If $f(1)=1$, then $f(0)=0$ and $f(1)=1$ → **balanced**. You used **two** queries.

The same logic holds if the first answer is $f(0)=1$: constant vs balanced still splits on $f(1)$.

**Worst case:** after one query you are never certain; a **deterministic** classical algorithm must query **both** inputs to **guarantee** the correct constant/balanced label.

The quantum circuit in §13.5–§13.12 achieves the same classification with **one** $U_f$ call.

### 13.5 How the quantum circuit answers the question

Deutsch's algorithm does **not** read off $f(0)$ and $f(1)$ separately. With **one** oracle query and **interference**, it learns whether those two outputs **match** (constant) or **differ** (balanced).

We follow the lecture order and track the state at each step.

| Step | Operation | Purpose |
| --- | --- | --- |
| Start | $\lvert0\rangle\lvert1\rangle$ | Two registers |
| 1 | $H\otimes H$ | Superposition on input; $\lvert-\rangle$ on target (§9) |
| 2 | $U_f$ | **One** black-box query |
| 3 | $H\otimes I$ | Turn $\lvert+\rangle$ vs $\lvert-\rangle$ into measurable 0 vs 1 |
| 4 | Measure first qubit | Constant vs balanced |

![Deutsch circuit: prepare, query once, read result](../images/concept-04-deutsch-circuit.png)

Read left to right. Only the **first** qubit is measured; the helper stays $\lvert-\rangle$ through the oracle (up to global phase).

### 13.6 Initial state: why $\lvert0\rangle\lvert1\rangle$?

$$
|0\rangle|1\rangle.
$$

- **First qubit:** will represent both inputs $0$ and $1$ in superposition.
- **Second qubit (target):** starts at $\lvert1\rangle$ so that

$$
H|1\rangle=|-\rangle=\frac{|0\rangle-|1\rangle}{\sqrt{2}}
$$

(§9). That $\lvert-\rangle$ target is what turns $f(x)$ into a **sign** on the input branch via phase kickback.

### 13.7 Step 1 — apply $H\otimes H$

$$
(H\otimes H)|0,1\rangle.
$$

Apply $H$ on each wire separately:

$$
H|0\rangle=|+\rangle=\frac{|0\rangle+|1\rangle}{\sqrt{2}},
\qquad
H|1\rangle=|-\rangle=\frac{|0\rangle-|1\rangle}{\sqrt{2}}.
$$

$$
\boxed{|+\rangle|-\rangle}
=
\frac{|0\rangle+|1\rangle}{\sqrt{2}}\otimes\frac{|0\rangle-|1\rangle}{\sqrt{2}}.
$$

The input register holds **both** $0$ and $1$; the target is ready for kickback.

### 13.8 Step 2 — one oracle call $U_f$

Phase kickback (§9):

$$
\boxed{U_f(|x\rangle|-\rangle)=(-1)^{f(x)}|x\rangle|-\rangle}.
$$

$f(x)=0$ → $+1$; $f(x)=1$ → $-1$. The target remains $\lvert-\rangle$; the sign attaches to the input component.

Split $\lvert+\rangle$:

$$
U_f(|+\rangle|-\rangle)
=
\frac{(-1)^{f(0)}|0\rangle+(-1)^{f(1)}|1\rangle}{\sqrt{2}}\otimes|-\rangle.
$$

Each branch gets its own sign from $f(0)$ or $f(1)$.

### 13.9 After $U_f$: constant functions

**$f(0)=0$, $f(1)=0$:**

$$
\frac{|0\rangle+|1\rangle}{\sqrt{2}}\otimes|-\rangle=|+\rangle|-\rangle.
$$

**$f(0)=1$, $f(1)=1$:**

$$
-\frac{|0\rangle+|1\rangle}{\sqrt{2}}\otimes|-\rangle=-|+\rangle|-\rangle.
$$

The overall minus is **global phase** — same physics as $\lvert+\rangle\lvert-\rangle$. For constants, the first qubit is effectively $\lvert+\rangle$.

### 13.10 After $U_f$: balanced functions

**$f(0)=0$, $f(1)=1$:**

$$
\frac{|0\rangle-|1\rangle}{\sqrt{2}}\otimes|-\rangle=|-\rangle|-\rangle.
$$

**$f(0)=1$, $f(1)=0$:**

$$
-\frac{|0\rangle-|1\rangle}{\sqrt{2}}\otimes|-\rangle=-|-\rangle|-\rangle
$$

(global phase again). First qubit is effectively $\lvert-\rangle$.

| After $U_f$ | First qubit | Signs on $\lvert0\rangle$, $\lvert1\rangle$ branches |
| --- | --- | --- |
| Constant | $\lvert+\rangle$ (up to global phase) | Same |
| Balanced | $\lvert-\rangle$ (up to global phase) | Opposite |

Target stays $\lvert-\rangle$. The oracle encoded constant vs balanced in the **relative phase** of the first qubit.

### 13.11 Step 3 — $H\otimes I$ on the first qubit

$H$ on wire 1; identity $I$ on wire 2.

$$
H|+\rangle=|0\rangle,\qquad H|-\rangle=|1\rangle.
$$

**Constant** (effective $\lvert+\rangle\lvert-\rangle$):

$$
(H\otimes I)|+\rangle|-\rangle=|0\rangle|-\rangle.
$$

**Balanced** (effective $\lvert-\rangle\lvert-\rangle$):

$$
(H\otimes I)|-\rangle|-\rangle=|1\rangle|-\rangle.
$$

### 13.12 Step 4 — measure the first qubit

| Outcome | Meaning |
| --- | --- |
| **0** | Constant ($f(0)=f(1)$) |
| **1** | Balanced ($f(0)\ne f(1)$) |

For this problem the result is **certain**, not a probability guess. The oracle was used **once**.

$$
\boxed{\text{Measure }0\iff f(0)=f(1),\qquad\text{Measure }1\iff f(0)\ne f(1).}
$$

Equivalently, the bit is $f(0)\oplus f(1)$ (§13.3).

### 13.13 Why interference: the Hadamard on two amplitudes

For $a_0|0\rangle+a_1|1\rangle$,

$$
H(a_0|0\rangle+a_1|1\rangle)
=
\frac{1}{\sqrt{2}}\left[(a_0+a_1)|0\rangle+(a_0-a_1)|1\rangle\right].
$$

Derivation sketch: use $H|0\rangle$ and $H|1\rangle$, collect $\lvert0\rangle$ and $\lvert1\rangle$ coefficients.

**Destructive interference:** if $a_0=a_1$, then $a_0-a_1=0$ — no $\lvert1\rangle$ amplitude. If $a_0=-a_1$, then $a_0+a_1=0$ — no $\lvert0\rangle$ amplitude.

### 13.14 Plug in Deutsch's amplitudes

After $U_f$, the first qubit is

$$
\frac{(-1)^{f(0)}|0\rangle+(-1)^{f(1)}|1\rangle}{\sqrt{2}},
$$

so $a_0=(-1)^{f(0)}/\sqrt{2}$, $a_1=(-1)^{f(1)}/\sqrt{2}$. Final $H$ gives:

- $\lvert0\rangle$ amplitude $\propto (-1)^{f(0)}+(-1)^{f(1)}$.
- $\lvert1\rangle$ amplitude $\propto (-1)^{f(0)}-(-1)^{f(1)}$.

| Type | $\lvert0\rangle$ amp | $\lvert1\rangle$ amp |
| --- | --- | --- |
| Constant | nonzero | **0** |
| Balanced | **0** | nonzero |

That's why measurement is deterministic.

### 13.15 All four functions

| $f(0)$ | $f(1)$ | Type | First qubit after $U_f$ | Measure |
| --- | --- | --- | --- | --- |
| 0 | 0 | Constant | $\lvert+\rangle$ | 0 |
| 1 | 1 | Constant | $-\lvert+\rangle$ | 0 |
| 0 | 1 | Balanced | $\lvert-\rangle$ | 1 |
| 1 | 0 | Balanced | $-\lvert-\rangle$ | 1 |

You learn **match vs differ**, not which constant or which balanced pair.

**Interactive:** step through the circuit for each of the four functions (one oracle call per run).

<!-- markdownlint-disable MD033 -->
<div class="demo-frame">
<iframe data-qm-embed src="../animations/deutsch-algorithm-interactive.html?embed=1" title="Deutsch algorithm — run all four functions" width="100%" height="120" loading="lazy" style="border:1px solid #dce3ef;border-radius:12px;max-width:100%;display:block;"></iframe>
</div>
<!-- markdownlint-enable MD033 -->

### 13.16 Amplitudes vs probabilities

Interference cancels **amplitudes**: $+1+(-1)=0$. **Probabilities** (nonnegative) do not cancel as $0.5+0.5=1$. Quantum algorithms combine amplitudes first; measurement uses $\lvert\text{amplitude}\rvert^2$.

The circuit does **not** output both $f(0)$ and $f(1)$ — only the XOR property from §13.3.

**Key takeaway:** superposition puts both inputs in one query; kickback tags signs; the final $H$ interferes those signs into a definite 0 or 1.

## 14. Deutsch–Jozsa: the next problem

Let's understand Deutsch–Jozsa **step by step**. This is an extension of Deutsch's problem (§13).

This session ends by motivating the next algorithm. What follows is the **problem statement and classical query argument only**. The quantum circuit and proof are left for the **next session**.

**Main difference:**

| | Deutsch | Deutsch–Jozsa |
| --- | --- | --- |
| Input size | 1 bit | $n$ bits |
| Possible inputs | $2$ | $2^n$ |

The question is still similar: does the black box **always return the same output** (constant), or does it return **0 for half** the inputs and **1 for the other half** (balanced)?

### 14.1 What does $n$ bits mean?

The lecture gives:

$$
f:\{0,1\}^n\to\{0,1\}.
$$

Don't worry about the notation. In plain language:

- $n$ is the **number of input bits**.
- Each input bit is $0$ or $1$.
- The function accepts an **$n$-bit string** and returns **one output bit** ($0$ or $1$).

**Example $n=2$.** Possible inputs:

$$
00,\quad 01,\quad 10,\quad 11
$$

Four inputs total.

**Example $n=3$.** Eight inputs:

$$
000,\ 001,\ 010,\ 011,\ 100,\ 101,\ 110,\ 111
$$

Each bit has two choices, so for three bits $2\times2\times2=8$. In general:

$$
\boxed{\text{Number of possible inputs}=2^n.}
$$

| Input bits ($n$) | Possible inputs ($2^n$) |
| --- | --- |
| 1 | 2 |
| 2 | 4 |
| 3 | 8 |
| 4 | 16 |
| 5 | 32 |
| 10 | 1,024 |
| 20 | 1,048,576 |

The input count grows **exponentially** in $n$.

### 14.2 What does the black box do?

Take $n=2$. There are four possible inputs; each query returns one bit. For example:

$$
f(00)=0,\quad f(01)=1,\quad f(10)=0,\quad f(11)=1.
$$

Our job is to decide whether this unknown $f$ is **constant** or **balanced** (under the promise in §14.5).

Conceptually:

```text
        00 ──►
        01 ──►     ┌─────────────┐
        10 ──► ──► │  Black box  │ ──► one bit: 0 or 1
        11 ──►     │  (oracle f) │
                   └─────────────┘
```

The diagram is schematic: it is **not** one fixed function until you query it.

### 14.3 Constant functions

A **constant** function returns the **same** output for every input.

**All zeros ($n=2$):**

| Input | Output |
| --- | --- |
| 00 | 0 |
| 01 | 0 |
| 10 | 0 |
| 11 | 0 |

**All ones ($n=2$):**

| Input | Output |
| --- | --- |
| 00 | 1 |
| 01 | 1 |
| 10 | 1 |
| 11 | 1 |

$$
\boxed{\text{Constant means ALL outputs are identical.}}
$$

### 14.4 Balanced functions

For Deutsch–Jozsa, **balanced** means: exactly **half** of all $2^n$ inputs yield $0$ and half yield $1$.

For $n=2$ there are four inputs; **two** must be $0$ and **two** must be $1$. Example:

| Input | Output |
| --- | --- |
| 00 | 0 |
| 01 | 0 |
| 10 | 1 |
| 11 | 1 |

Another balanced example:

| Input | Output |
| --- | --- |
| 00 | 1 |
| 01 | 0 |
| 10 | 1 |
| 11 | 0 |

**$n=2$ at a glance:**

| Type | Pattern (one example) | Count of 0s / 1s |
| --- | --- | --- |
| Constant | $0,0,0,0$ | four 0s, no 1s |
| Balanced | $0,0,1,1$ | two 0s, two 1s |

For general $n$, with $2^n$ inputs:

$$
\boxed{\text{Number of zeros}=2^{n-1},\quad \text{Number of ones}=2^{n-1}.}
$$

### 14.5 What the promise means

The problem **promises** that $f$ is **only** one of:

1. **Constant**, or
2. **Balanced**.

Arbitrary labelings are excluded.

**Example $n=5$:** $2^5=32$ inputs. Under the promise:

- Balanced → **16** zeros and **16** ones.
- Constant → **32** zeros and **0** ones, **or** **0** zeros and **32** ones.

A function with **30** zeros and **2** ones is **not allowed** — it is neither constant nor balanced.

Why include the promise? The algorithm only needs to distinguish **two known** categories; we do not handle every possible histogram of outputs.

### 14.6 Why classical computers need many queries

We walk through **$n=3$** first (eight inputs). A classical machine queries **one input at a time** and cannot assume outputs on inputs it has not tried.

**Step 1 — four queries, all outputs 0:**

| Input | Output |
| --- | --- |
| 000 | 0 |
| 001 | 0 |
| 010 | 0 |
| 011 | 0 |
| 100 | ? |
| 101 | ? |
| 110 | ? |
| 111 | ? |

Can we conclude **constant**? **No.** Two completions still match the data:

**Possibility A — constant zero:**

| Input | Output |
| --- | --- |
| all eight | 0 |

**Possibility B — balanced** (zeros exactly on the four inputs already queried):

| Input | Output |
| --- | --- |
| 000–011 | 0 |
| 100–111 | 1 |

Four queries are **not** enough to decide with certainty.

**Step 2 — fifth query** (e.g. $x=100$):

- If the output is **0**, we have **five** zeros. A balanced function on eight inputs can have only **four** zeros → must be **constant-zero**.
- If the output is **1**, we have seen both $0$ and $1$ → cannot be constant → under the promise, must be **balanced**.

For $n=3$:

$$
\boxed{4+1=5\text{ queries in the worst case.}}
$$

The lecture may say $2^{n-1}$ informally first, then clarifies the extra **$+1$** with an example like this.

### 14.7 Generalize to $n$ bits

There are $2^n$ inputs. If $f$ is balanced, exactly $2^{n-1}$ inputs return $0$.

Suppose we have queried **$2^{n-1}$ distinct** inputs and **every** output was $0$. We still cannot decide:

- **Constant-zero:** all $2^n$ outputs are $0$.
- **Balanced:** the $2^{n-1}$ inputs we tried are exactly the zero-producing half; the rest are all $1$.

We need **one more** query:

| Next output | Conclusion |
| --- | --- |
| $0$ (now $2^{n-1}+1$ zeros) | Balanced impossible → **constant** |
| $1$ (both values seen) | Constant impossible → **balanced** |

$$
\boxed{\text{Worst-case classical queries}=2^{n-1}+1.}
$$

### 14.8 How the query count grows

| $n$ | Total inputs $2^n$ | Balanced zeros $2^{n-1}$ | Classical worst-case queries |
| --- | --- | --- | --- |
| 1 | 2 | 1 | 2 |
| 2 | 4 | 2 | 3 |
| 3 | 8 | 4 | 5 |
| 4 | 16 | 8 | 9 |
| 5 | 32 | 16 | 17 |
| 10 | 1,024 | 512 | 513 |
| 20 | 1,048,576 | 524,288 | 524,289 |

For $n=20$, a **deterministic** classical strategy may need **524,289** queries in the worst case.

The Deutsch–Jozsa **quantum** algorithm (next session) decides constant vs balanced with **one oracle query**, independent of $n$.

### 14.9 Check your understanding

**Scenario:** $n=4$ → $16$ inputs. A balanced $f$ has **8** zeros and **8** ones. You have queried **8** distinct inputs; **all** outputs were $0$.

**Question:** Can you conclude the function is constant?

<details>
<summary><strong>Check answer</strong></summary>

**No.** It could still be **balanced**: those eight inputs might be exactly the eight that produce $0$; the other eight could all be $1$.

One more query settles the worst case:

- Next output $0$ → $9$ zeros → balanced impossible → **constant**.
- Next output $1$ → both values seen → **balanced**.

$$
8+1=\boxed{9\text{ queries}}.
$$

</details>

### 14.10 Big picture

| | Deutsch | Deutsch–Jozsa |
| --- | --- | --- |
| Input bits | 1 | $n$ |
| Possible inputs | 2 | $2^n$ |
| Categories | Constant or balanced | Constant or balanced |
| Classical deterministic worst case | 2 | $2^{n-1}+1$ |
| Quantum oracle queries (next session) | 1 | 1 |

**Progression:**

1. Deutsch (§13): phase kickback and interference distinguish constant vs balanced for one input bit.
2. Deutsch–Jozsa: same classification for **$n$** input bits.
3. Classical worst-case queries grow **exponentially** in $n$.
4. The quantum algorithm (later) uses superposition and interference with **one** oracle call.

When $n=1$, balanced means one $0$ and one $1$ — that **is** Deutsch's problem. Deutsch–Jozsa is the natural generalization.

**Clarification:** one quantum query does **not** mean the computer separately reads all $2^n$ truth-table entries. It means the algorithm invokes the oracle **once** in superposition to learn **which category** applies (constant vs balanced), not every output value.

That is the motivation for the next lecture.

## 15. End-of-lecture review

| Concept | What you should now be able to explain |
|---|---|
| Eigenvectors | Why $Av=\lambda v$ means a special nonzero direction |
| Determinant test | Why $\det(A-\lambda I)=0$ finds eigenvalues |
| Unitary matrices | Why their eigenvalues have $\lvert\lambda\rvert=1$ |
| Bit parity | How $s\cdot x$ selects bits and checks even/odd parity |
| Oracle $U_f$ | Why it uses $y\oplus f(x)$ and is reversible |
| Phase kickback | Why $\lvert-\rangle$ turns $f(x)$ into $(-1)^{f(x)}$ |
| Hadamard identity | Why output signs depend on $x\cdot z$ |
| Parity sum | Why nonzero masks produce cancellation |
| Deutsch | Why one oracle call distinguishes constant vs balanced for one-bit inputs |
| Deutsch–Jozsa | What its promise is and why classical worst case is $2^{n-1}+1$ |

### Short practice questions (with answers)

1. **Is $v=0$ an eigenvector?** No, by definition an eigenvector must be nonzero.
2. **What does $\lambda=-1$ mean?** The vector reverses direction without changing length.
3. **For $s=101$, which bits matter?** First and third.
4. **What does $U_f$ do to $|x,0\rangle$?** It gives $|x,f(x)\rangle$.
5. **What does $U_f$ do twice?** Returns the original input.
6. **What is the amplitude sign for $x=10,z=11$ in the Hadamard formula?** Minus, since $x\cdot z=1$.
7. **Why is $|-\rangle$ useful?** It is an X eigenstate with eigenvalue −1, allowing phase kickback.
8. **What does Deutsch output for $f(0)=1,f(1)=0$?** Measurement 1.
9. **For $n=5$, how many deterministic classical oracle queries can be needed for Deutsch–Jozsa?** 17.

<!--
RECONCILIATION REQUIRED: Published MDX body differs from converted Linefolders source.
Review published-mdx.md and obsidian-historical.md in this folder before merging.
Do not drop website-only explanations, LessonEmbed blocks, or interactive components.
-->
