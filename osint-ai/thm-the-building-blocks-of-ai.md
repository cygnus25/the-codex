# TryHackMe: The Building Blocks of AI

Foundational entry room for TryHackMe's AI Security learning path. Rather than exploiting a vulnerable box, the room uses interactive AI agents and a 4×4 pixel neural network visualiser to walk through how AI, ML, neural networks, and LLMs work before Room 2 introduces AI attacks and defences.

![thm-building-blocks-ai-hierarchy](../assets/thm-building-blocks-ai-hierarchy.png)

---

## Core Concepts Covered

- **AI vs. ML vs. DL:** AI is the overarching field of machines mimicking human reasoning. ML learns patterns from data without explicit rules (following a define → prepare → train → evaluate → deploy → monitor/retrain lifecycle). DL scales ML with neural networks containing more than three layers that extract their own features from raw input.
- **Overfitting:** When a model memorises training examples instead of learning general patterns, failing on new unseen data.
- **LLMs:** Built on **transformer neural networks** (Google, 2017) using **attention** to weigh word relationships across context in parallel, trained via **backpropagation** during pre-training, then refined into assistants using **RLHF**.

---

## Lab 1: Machine Learning Algorithms (Agent Mission Briefing)

The room's interactive agent presents four covert scenarios and requires both the correct ML algorithm category and a one-sentence justification for each.

| Mission | Scenario | Algorithm Category | Reasoning |
|---|---|---|---|
| **One** | Thousands of labelled network logs (`malicious` / `benign`) to classify future traffic | **Supervised learning** | Trained on labelled examples where each input already has the correct answer attached. |
| **Two** | Years of unlabelled user behaviour data grouped into clusters | **Unsupervised learning** | Works with unlabelled data to discover structure and clusters on its own. |
| **Three** | Small batch of confirmed fraud cases + much larger pool of unlabelled transactions | **Semi-supervised learning** | Uses a small labelled set to guide learning across a much larger unlabelled pool. |
| **Four** | Autonomous pentesting agent learning from scores after each attempt | **Reinforcement learning** | Learns through actions, rewards, and penalties in an environment to improve over time. |

![thm-building-blocks-ai-ml-missions](../assets/thm-building-blocks-ai-ml-missions.png)

Completing all four missions returned the clearance code:

![thm-building-blocks-ai-ml-flag](../assets/thm-building-blocks-ai-ml-flag.png)

**Flag:** <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{4lg0r1thm_4g3nt}</code></details>

---

## Lab 2: NEURON-1 Agent (Manual Neural Network Flow)

The NEURON-1 agent walks through the three stages of a neural network using a user-chosen input:

1. **Input Layer:** Provided `Input: Dog` with raw features `four legs, fur, tail, pointed ears`.
2. **Hidden Layer:** Combined raw features into a higher-level pattern.
3. **Output Layer:** Confirmed the final classification as `Dog`.

![thm-building-blocks-ai-neuron1-chat](../assets/thm-building-blocks-ai-neuron1-chat.png)

![thm-building-blocks-ai-neuron1-flag](../assets/thm-building-blocks-ai-neuron1-flag.png)

**Flag:** <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{n3ur0n_1_0nl1n3}</code></details>

---

## Lab 3: NEURON-1 Visualiser (4×4 Pixel Network)

The companion visualiser turns the same concept into a 3-stage interactive 4×4 pixel grid (16 input nodes → 3 hidden nodes `H1`/`H2`/`H3` → 2 output nodes `0`/`1`). Stage 1 maps each lit pixel in the right column to its corresponding input node before adjusting weights to classify the input at 100% accuracy.

![thm-building-blocks-ai-neuron1-visualiser](../assets/thm-building-blocks-ai-neuron1-visualiser.png)

![thm-building-blocks-ai-neuron1-complete](../assets/thm-building-blocks-ai-neuron1-complete.png)

**Flag:** <details><summary>[ REDACTED // Reveal flag ]</summary><code>THM{y0u_tr41n3d_th3_n3tw0rk}</code></details>

---

## Caveats & Notes

- **Hidden-layer shortcut in NEURON-1:** In the chat agent exercise, entering `"A dog"` directly at the hidden-layer prompt was accepted even though a real hidden layer produces intermediate abstractions (e.g., `"domestic four-legged mammal"`) before the output layer selects the final class.
- **Label nuance in the room recap:** The recap loosely says Deep Learning removes the need for labelled data entirely. As the room's own earlier section notes, DL removes *manual feature engineering*; whether a dataset is labelled is a separate training choice.

---

## Summary of Answers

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