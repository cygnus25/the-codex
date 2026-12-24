# TryHackMe: The Building Blocks of AI

TryHackMe's AI Security entry room skips vulnerable VMs and uses two role-playing AI agents plus a 4x4 pixel visualiser to verify basic ML, neural network, and LLM concepts. Completing all three interactive exercises returned 3 flags (<details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{4lg0r1thm_4g3nt}</code></details>, <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{n3ur0n_1_0nl1n3}</code></details>, <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{y0u_tr41n3d_th3_n3tw0rk}</code></details>), while exposing two shortcuts in how the simulation models real neural networks and deep learning.

![thm-building-blocks-ai-hierarchy](../assets/thm-building-blocks-ai-hierarchy.png)

---

## How the AI-to-LLM Stack Maps to Security Failure Modes

Each layer in the diagram narrows the previous one, and each layer introduces a distinct failure mode when deployed in security tooling:

- **AI (1950s+):** Broad category of systems executing tasks that normally require human reasoning.
- **ML:** Learns patterns from data rather than hand-coded rules across an iterative loop (define, prepare data, train, evaluate, deploy, monitor, retrain). **Overfitting** happens when a model memorises training examples and fails to generalise to unseen inputs, which also enables training-data extraction later.
- **DL:** Neural networks with more than 3 layers that learn their own features from raw input instead of relying on manual feature engineering.
- **LLMs:** Transformer neural networks (introduced by Google in 2017) trained via **backpropagation** to predict the next token in parallel using **attention** scores across the context window, then refined with **RLHF**. Because instructions and untrusted data share one context window, next-token prediction directly enables prompt injection.

---

## Four ML Categories Tested by the Mission Briefing Agent

The ML Algorithms agent presented 4 scenarios sequentially and required both the right category and a one-sentence justification before unlocking the next mission. All 4 passed on the first attempt (`23:39` to `23:42`):

| Mission | Scenario | Category Submitted | Justification |
|---|---|---|---|
| **One** | Thousands of labelled network logs (`malicious` / `benign`) to classify future traffic | **Supervised learning** | Trained on labelled examples where each input already carries the right answer. |
| **Two** | Years of unlabelled user behaviour data grouped into clusters | **Unsupervised learning** | Works on unlabelled data to discover its own clusters and structure. |
| **Three** | Small batch of confirmed fraud cases + large pool of unlabelled transactions | **Semi-supervised learning** | Uses a small labelled batch to guide learning over a larger unlabelled pool. |
| **Four** | Autonomous pentesting agent scored after each exploitation attempt | **Reinforcement learning** | Takes actions in an environment and updates behaviour from rewards and penalties. |

![thm-building-blocks-ai-ml-missions](../assets/thm-building-blocks-ai-ml-missions.png)

After Mission Four confirmed, the agent released the clearance code:

![thm-building-blocks-ai-ml-flag](../assets/thm-building-blocks-ai-ml-flag.png)

**Flag:** <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{4lg0r1thm_4g3nt}</code></details>

---

## Walking NEURON-1 Manually vs. Training the 4x4 Pixel Grid

Two separate exercises demonstrated forward propagation through `input -> hidden -> output` layers:

### 1. NEURON-1 Chat Agent (Conceptual Flow)
Passing `Input: Dog` with raw features (`four legs, fur, tail, pointed ears`) stepped the agent from the input layer to the hidden layer (`00:02`) and finally to the output layer (`00:03`), where it confirmed `"Dog"`.

![thm-building-blocks-ai-neuron1-chat](../assets/thm-building-blocks-ai-neuron1-chat.png)

![thm-building-blocks-ai-neuron1-flag](../assets/thm-building-blocks-ai-neuron1-flag.png)

**Flag:** <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{n3ur0n_1_0nl1n3}</code></details>

### 2. NEURON-1 Visualiser (4x4 Pixel Network)
The standalone visualiser models a 3-stage network with 16 input nodes (one per pixel in a 4x4 grid), 3 hidden nodes (`H1`, `H2`, `H3`), and 2 output nodes (`0`, `1`). Activating the 4 lit cells in the rightmost column (`Stage 1 / 3`) and setting weights reached `Accuracy: 100%` and produced the visualiser flag.

![thm-building-blocks-ai-neuron1-visualiser](../assets/thm-building-blocks-ai-neuron1-visualiser.png)

![thm-building-blocks-ai-neuron1-complete](../assets/thm-building-blocks-ai-neuron1-complete.png)

**Flag:** <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{y0u_tr41n3d_th3_n3tw0rk}</code></details>

---

## Where the Room Simplifies Real ML and Neural Network Behaviour

Two limitations showed up directly in the walkthrough and room text:

- **NEURON-1 accepted a final label at the hidden layer:** When the chat agent asked for higher-level patterns combined from `four legs, fur, tail, pointed ears`, replying `"A dog"` directly still passed to the output layer. In a real network, hidden layers emit intermediate representations (for example, `"domestic four-legged mammal"`), not the final class label itself.
- **Inconsistent statement on DL and labelled data:** The room's final recap says Deep Learning "removes the need for labelled data entirely." Earlier in the same room, the text correctly separates those two ideas: DL removes *manual feature engineering*, while supervised vs. unsupervised training (labelled vs. unlabelled data) is a separate decision.
- **Unrecorded intermediate stages of the visualiser:** Only Stage 1 (pixel input grid) and the completion screen (`Accuracy: 100%`) were captured as screenshots; Stages 2 and 3 weight values were not archived.

---

## Verified Task Answers & Flags

| Question | Answer |
|---|---|
| Term for when a model memorises training data and fails to generalise | `Overfitting` |
| Subfield of AI enabling systems to learn from data without explicit programming | `Machine Learning` |
| ML category learning via rewards or penalties in an environment | `Reinforcement learning` |
| ML category using a small labelled set with a larger unlabelled dataset | `Semi-supervised learning` |
| ML Algorithms mission flag | <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{4lg0r1thm_4g3nt}</code></details> |
| First layer in a neural network receiving raw input data | `Input layer` |
| Term describing weighted connections between nodes | `Synapses` |
| NEURON-1 agent flag | <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{n3ur0n_1_0nl1n3}</code></details> |
| NEURON-1 visualiser flag | <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{y0u_tr41n3d_th3_n3tw0rk}</code></details> |
| Neural network architecture introduced by Google in 2017 powering LLMs | `Transformer neural networks` |
| Process where humans review/flag outputs after pre-training | `RLHF` |
| Mechanism assigning importance to different words in a sequence | `Attention` |
| Algorithm adjusting model parameters from prediction error | `Backpropagation` |

---

## Primary References

- **[Attention Is All You Need (Vaswani et al., 2017)](https://arxiv.org/abs/1706.03762)**: original Google paper introducing transformer neural networks and self-attention.
- **[OWASP Top 10 for LLM Applications](https://genai.owasp.org/llm-top-10/)**: maps these architectural traits (shared context windows, training data, agency) to concrete AI security risks.