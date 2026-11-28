---
title: "Google I/O Connect China 2025 Through the Eyes of an AI GDE"
subtitle: "A glimpse of the next era of development, through JAX and ADK"
description: "My recap of Google I/O Connect China 2025 as an AI GDE: how JAX, TPUs, and Keras 3 are making high-performance AI accessible, and how ADK turns AI agents into building blocks for multi-agent systems."
date: 2025-08-20 09:00:00 +0900
image: /img/posts/20250820/google_io_connect.jpg
image_alt: "Group photo of attendees at Google I/O Connect China 2025"
tags: [Google I/O, JAX, Keras, TPU, ADK, AI Agent, GDE]
redirect_from:
  - /2025/08/20/1.html
---
Hello! I recently had the chance to attend **Google I/O Connect China 2025 in Shanghai as an AI GDE (Google Developer Expert)**. Unlike the main I/O in May, which centers on product announcements, I/O Connect is packed with in-depth technical sessions and workshops built for working developers. It was my first time attending after being selected as an AI GDE this year, so my expectations were high.

Once again, the energy on site was electric, and I came away feeling like I'd had a sneak peek at the future of development. There were many great sessions, but the ones that excited me most were in the AI and Cloud tracks. In this post, I want to take a deeper (and hopefully fun) look at the technologies I believe will change how we build and use AI: **JAX, TPUs, and the new paradigm of AI agents**.

---

## 1. High-performance AI for everyone: JAX, TPUs, and Keras 3

The AI sessions at this year's I/O Connect sent a clear message: **"High-performance AI research is no longer reserved for a select few."** And at the center of it all were **JAX** and **TPUs**, the beating heart of Google's AI.

### Why look at JAX again?

We already have excellent frameworks in TensorFlow and PyTorch, so why JAX? JAX's real strength isn't just that it's fast. If traditional frameworks feel like snapping together pre-made LEGO bricks (layers), **JAX is more like a magic wand that can transform any piece of wood, meaning any plain Python function.**

* **`jit` (Just-in-Time Compilation):** Analyzes your Python code and compiles it into optimized code via XLA (Accelerated Linear Algebra). You get huge speedups with barely any code changes.
* **`grad` (Gradient):** Turns any function into a differentiable one. Wrap even a complex physics simulation in `grad`, and you can optimize it with gradient descent right away.
* **`vmap` (Vectorization):** Processes data in parallel without writing `for` loops. Write the logic for a single example, and `vmap` efficiently applies it across an entire batch.

These function transformations make JAX far more flexible and expressive than traditional frameworks, and a powerful tool for rapidly prototyping and validating new ideas, especially during research.

### JAX + TPU = ♥️

JAX really shines when paired with TPUs. TPUs are hardware built for massive matrix operations, and JAX features like `pmap` make distributing work across many TPU cores remarkably simple. As a result, developers can train large models in parallel without needing a deep understanding of the underlying hardware. It's no coincidence that massive models like Gemini were born on JAX and TPUs.

### Keras 3: Opening the door to JAX for everyone

Still, JAX's functional programming style has felt a bit unfamiliar to newcomers. The session "Training JAX models with `model.fit(...)` in Keras 3" was Google's smart answer to exactly this problem.

**Flexibility beyond simplicity: taking control of `fit()`**

One of Keras's core principles is **"progressive disclosure of complexity."** Simple tasks should take a single line, `model.fit()`, but needing slightly more complex logic shouldn't push you off a cliff where you have to rewrite everything from scratch.

Keras 3 and JAX implement this principle beautifully. If the default behavior of `fit()` isn't enough, you can subclass `keras.Model` and override just the `train_step` method. `train_step` is the "heart" that `fit()` calls on every batch of data, so you're essentially redefining how that heart beats.

The key idea with the JAX backend is being **stateless**. `train_step` takes the current model state (weights, optimizer variables, and so on) and a batch of data as input, and returns the **new state** along with logs, behaving like a pure function. Instead of mutating variables inside the model, it creates and passes along updated versions of them.

The code below shows how to implement `train_step` yourself.
1.  `compute_loss_and_updates`: The core logic for computing the loss and gradients, used together with JAX's `jax.value_and_grad`.
2.  `train_step`: Called by `fit()` for every batch.
    * Gets the loss and gradients via `grad_fn`.
    * Computes new weights and optimizer state with `optimizer.stateless_apply`.
    * Updates metrics with `metric.stateless_update_state`.
    * Finally, returns all updated state (`trainable_variables`, `optimizer_variables`, etc.) along with the logs.

By overriding just `train_step`, you can **implement complex training algorithms like GANs or contrastive learning yourself** while **still enjoying everything `fit()` gives you for free (callbacks, distributed training support, and more)!**

```python
import os
# This guide can only be run with the JAX backend.
os.environ["KERAS_BACKEND"] = "jax"
import jax
import keras
import numpy as np

class CustomModel(keras.Model):
    def compute_loss_and_updates(
        self,
        trainable_variables,
        non_trainable_variables,
        x,
        y,
        training=False,
    ):
        y_pred, non_trainable_variables = self.stateless_call(
            trainable_variables,
            non_trainable_variables,
            x,
            training=training,
        )
        loss = self.compute_loss(x, y, y_pred)
        return loss, (y_pred, non_trainable_variables)

    def train_step(self, state, data):
        (
            trainable_variables,
            non_trainable_variables,
            optimizer_variables,
            metrics_variables,
        ) = state
        x, y = data

        # Get the gradient function.
        grad_fn = jax.value_and_grad(self.compute_loss_and_updates, has_aux=True)

        # Compute the gradients.
        (loss, (y_pred, non_trainable_variables)), grads = grad_fn(
            trainable_variables,
            non_trainable_variables,
            x,
            y,
            training=True,
        )

        # Update trainable variables and optimizer variables.
        (
            trainable_variables,
            optimizer_variables,
        ) = self.optimizer.stateless_apply(
            optimizer_variables, grads, trainable_variables
        )

        # Update metrics.
        new_metrics_vars = []
        logs = {}
        for metric in self.metrics:
            this_metric_vars = metrics_variables[
                len(new_metrics_vars) : len(new_metrics_vars) + len(metric.variables)
            ]
            if metric.name == "loss":
                this_metric_vars = metric.stateless_update_state(this_metric_vars, loss)
            else:
                this_metric_vars = metric.stateless_update_state(
                    this_metric_vars, y, y_pred
                )
            logs[metric.name] = metric.stateless_result(this_metric_vars)
            new_metrics_vars += this_metric_vars

        # Return metric logs and updated state variables.
        state = (
            trainable_variables,
            non_trainable_variables,
            optimizer_variables,
            new_metrics_vars,
        )
        return logs, state

# Construct and compile an instance of CustomModel.
inputs = keras.Input(shape=(32,))
outputs = keras.layers.Dense(1)(inputs)
model = CustomModel(inputs, outputs)
model.compile(optimizer="adam", loss="mse", metrics=["mae"])

# Just use `fit` as usual.
x = np.random.random((1000, 32))
y = np.random.random((1000, 1))
model.fit(x, y, epochs=3)
```

---

## 2. A new paradigm: Building AI agents that work on their own

The other star of the event was undoubtedly **AI agents**. The sessions showed that we're entering an era where AI goes beyond answering questions: given a complex goal, it can **make a plan (Planning), use tools (Action), and learn from memory (Memory)** on its own. To help anyone build such agents, Google showcased the **ADK (Agent Development Kit)**, a powerful set of "LEGO bricks."

### The three LEGO bricks of agent building

ADK provides three main kinds of agents (bricks), and complex AI applications are built by combining them.

#### 1) The "thinking" brick: LlmAgent

An LlmAgent is the **brain** of your application. It uses an LLM like Gemini as its core engine to understand natural language, reason, plan, and dynamically decide which tools to use. Imagine building an "event guide agent" that can answer when I ask it at the venue, "What time does the JAX session start?"

* **Give it an identity (`name`, `description`):** Name the agent `io_schedule_agent` and describe it as "Provides session information for I/O Connect China 2025."
* **Give it a soul (`instruction`):** Provide clear guidance such as, "When the user asks about a session, use the `find_session_details` tool to look up the time and location, and answer kindly."
* **Give it hands and feet (`tools`):** Turn a `find_session_details` function that queries the event schedule database into a tool and hand it to the agent. Now the agent can look up "today's session info," something an LLM could never know from its training data alone.

```python
# A mock database of event schedule information
IO_CONNECT_SCHEDULE = {
    "JAX in Practice": {"time": "14:25", "track": "AI", "desc": "An introduction to JAX and the Flax library, used to build models like Gemini"},
    "Training JAX models with model.fit(...) in Keras 3": {"time": "15:20", "track": "AI", "desc": "How to train models with JAX using the familiar Keras API"},
    "Agents Are All You Need": {"time": "10:30", "track": "Cloud", "desc": "How to build multi-agent systems with ADK and Agent Engine"}
}

# Tool function: look up a session by its title
def find_session_details(session_title: str) -> str:
  """Looks up the time, track, and description of a Google I/O Connect China 2025 session by title."""
  if session_title in IO_CONNECT_SCHEDULE:
    return str(IO_CONNECT_SCHEDULE[session_title])
  return f"Could not find a session titled '{session_title}'. Please check the title and try again."

# Define the "event guide agent"
io_schedule_agent = LlmAgent(
    model="gemini-2.0-flash",
    name="io_schedule_agent",
    description="Provides session information for Google I/O Connect China 2025.",
    instruction="""You are an I/O Connect event guide.
When the user asks about a session, identify the session's full title and use the `find_session_details` tool.
Then answer the user kindly based on the information you found.
""",
    tools=[find_session_details] # Pass the function directly as a tool
)
```

#### 2) The "managing" brick: Workflow Agents

One smart employee (an LlmAgent) is great, but with a capable manager directing several of them, you can take on much more complex work. Workflow Agents don't think for themselves the way LLMs do; instead, they **manage** and **orchestrate** the flow of work between other agents according to fixed rules.

* **`SequentialAgent`:** Runs agents one at a time, in a set order.
* **`LoopAgent`:** Repeats a task until a given condition is met.
* **`ParallelAgent`:** Runs independent tasks at the same time to save time.

#### 3) The "special" brick: Custom Agents

Sometimes you need **conditional logic**, like "If agent A succeeds, run B; if it fails, run C." That's where **Custom Agents** come in. They're the "expert mode" brick: you write plain Python with `if-else` statements, `for` loops, and so on to freely design highly complex and original workflows.

### Agents are stronger as a team: multi-agent systems

ADK's real power lies in combining these three kinds of agents into a **multi-agent system**, an **AI dream team**. Imagine an I/O Connect attendee asking, "Recommend sessions about JAX or ADK from the AI and Cloud tracks." To handle this complex request, several agents work together.

```python
# 1. Define sub-agents (the specialist team), each owning one task

# "Session search" agents (run in parallel)
ai_track_search_agent = LlmAgent(
    name="AITrackSearcher",
    model="gemini-2.0-flash",
    instruction="""Find every session in the AI track list that mentions 'JAX' or 'TPU'.
    Search target: {session_list}""",
    output_key="ai_session_results"
)

cloud_track_search_agent = LlmAgent(
    name="CloudTrackSearcher",
    model="gemini-2.0-flash",
    instruction="""Find every session in the Cloud track list that mentions 'ADK' or 'Agent'.
    Search target: {session_list}""",
    output_key="cloud_session_results"
)

# The "search team" agent that runs both searches in parallel
parallel_search_agent = ParallelAgent(
    name="ParallelSearchTeam",
    sub_agents=[ai_track_search_agent, cloud_track_search_agent],
)


# The "recommendation writer" agent
recommendation_agent = LlmAgent(
    name="RecommendationGenerator",
    model="gemini-2.5-pro-preview-03-25", # Use a more capable model for the final summary
    instruction="""You are a personalized guide for I/O Connect.
    Based on the two search results below, combine the sessions to recommend into a single, clean list.
    Include each session's time and key points, and summarize them in an engaging way.

    AI track search results:
    {ai_session_results}

    Cloud track search results:
    {cloud_session_results}
    """,
    output_key="recommended_list",
)

# 2. Use a SequentialAgent to build the "session recommendation pipeline"
session_recommendation_pipeline = SequentialAgent(
    name="SessionRecommendationPipeline",
    sub_agents=[parallel_search_agent, recommendation_agent],
    description="Searches for relevant sessions in parallel, then combines the results into a final recommendation list.",
)
```

---

## Closing thoughts: Getting ready for a new era of development

If I had to sum up the biggest shifts I felt at Google I/O Connect China 2025:

1.  **The democratization of high-performance AI:** With JAX and Keras 3 coming together, anyone can now build and train expert-level AI models more easily and flexibly.
2.  **A shift in the development paradigm:** It's time to think beyond being "engineers" who write code, and toward being **architects or directors who assemble and lead teams of AI agents** built from ADK's LEGO bricks.

As an AI GDE, it's thrilling to be on the front lines of this kind of innovation. A new era where AI is woven into every step of development feels like it's just around the corner. Why not start small today, by trying the JAX backend in Keras or building a simple agent with the Gemini API? I hope we can build the amazing future these new tools will make possible, together.
