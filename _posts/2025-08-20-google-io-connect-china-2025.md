---
title: "The Research Stack Is Becoming Everyone's Stack: Notes from Google I/O Connect China 2025"
subtitle: "Keras 3, modern JAX parallelism, and agents built with ADK, as seen by an AI GDE"
description: "My recap of Google I/O Connect China 2025 as a first-time AI GDE: the JAX-on-TPU stack behind Gemini is being handed to application developers through Keras 3 and sharding-first JAX, while ADK makes the agents built on top of it composable."
date: 2025-08-20 09:00:00 +0900
image: /img/posts/20250820/google_io_connect_cover.jpg
thumb: /img/posts/20250820/thumb.jpg
image_alt: "Group photo of attendees at Google I/O Connect China 2025"
tags: [Google I/O, JAX, Keras, AI Agent]
redirect_from:
  - /2025/08/20/1.html
---
*Updated November 2026: I refreshed the code samples so they run on current JAX, Keras, and ADK, and tightened the post around its main point. Notes about later changes are marked as updates.*

At Kakao, I pre-train large language models with JAX on Cloud TPUs. For most of the time I have done that, it felt like a specialist's stack: powerful, but something you adopt with a research team behind you, not something you hand to an application developer.

Last week, at **Google I/O Connect China 2025** in Shanghai (August 13–14), I watched Google pitch that same stack to exactly those developers. That is the one idea I brought home, and the rest of this post is the evidence for it: the stack Google trains Gemini with is being turned into everyone's stack, and a new layer of agents is being built on top of it.

<figure class="photo">
  <img src="/img/posts/20250820/venue.jpg" alt="The Google logo on the glass front of the conference venue in Shanghai, with entry tents outside" width="1600" height="1200" loading="lazy">
  <figcaption>Day one, a little before the doors opened.</figcaption>
</figure>

It was my first Google event since being selected as an AI GDE (Google Developer Expert) earlier this year. If you haven't been to an I/O Connect: it isn't the product-launch keynote you watch in May. It's the regional follow-up, where Google's engineers show developers how to build with what was announced. The Shanghai edition was aimed at Chinese developers building products for global markets, and the main stage covered Gemini 2.5, the Gemma open models, and generative media models like Veo 3 and Imagen 4.

<figure class="photo">
  <img src="/img/posts/20250820/main-stage.jpg" alt="A packed main hall under purple stage lights, minutes before the keynote" width="1600" height="1200" loading="lazy">
  <figcaption>The main hall, three minutes before the keynote.</figcaption>
</figure>

I spent most of my time in the AI and Cloud tracks. What I saw there lined up into one story: two barriers to using this stack coming down, and a new layer being built on top of it.

## The first barrier: "JAX is for researchers"

JAX's appeal is that every function you write can be transformed: `jit` compiles it with XLA and `grad` differentiates it. Its cost is the style that comes with it. Everything is a pure function, state is passed in and returned, nothing changes in place. That is a natural fit for a pre-training codebase and an awkward one for a team that just wants to train a model.

The Keras 3 session was about removing that cost. Keras has a design rule called **progressive disclosure of complexity**: simple things take one line, and needing something a little custom should not force you to rewrite everything. With the JAX backend, you still call `model.fit()`. When you need an unusual objective, such as a GAN or a contrastive loss, you override one method, `train_step`, and keep everything else `fit()` gives you: callbacks, progress bars, checkpointing, distribution.

The detail that makes it work on JAX is that this `train_step` is **stateless**. It receives the weights and optimizer state, and returns new ones:

```python
import os
os.environ["KERAS_BACKEND"] = "jax"
import jax
import keras

class CustomModel(keras.Model):
    def train_step(self, state, data):
        trainable, non_trainable, opt_vars, metric_vars = state
        x, y = data

        def loss_fn(trainable):
            y_pred, new_non_trainable = self.stateless_call(
                trainable, non_trainable, x, training=True)
            return self.compute_loss(x=x, y=y, y_pred=y_pred), new_non_trainable

        (loss, non_trainable), grads = jax.value_and_grad(loss_fn, has_aux=True)(trainable)
        trainable, opt_vars = self.optimizer.stateless_apply(opt_vars, grads, trainable)

        # Metric updates omitted for brevity; see the Keras guide.
        return {"loss": loss}, (trainable, non_trainable, opt_vars, metric_vars)

# Everything else stays the same:
# model.compile(optimizer="adam", loss="mse"); model.fit(x, y)
# If you add metrics=[...], update them in train_step too (see the guide).
```

That one signature is the bridge between the two worlds. The application developer keeps the Keras workflow; the step itself is ordinary functional JAX, the same kind of code we write for pre-training. The [official guide](https://keras.io/guides/custom_train_step_in_jax) has the full version with metrics.

## The second barrier: "scaling means rewriting"

If you learned JAX a few years ago, you learned `pmap` for multiple devices: you wrote the program from the point of view of one device and managed the rest yourself. The JAX team now treats `pmap` as the old way. (Update: in later releases, `pmap` itself was reimplemented on top of `jit` and `shard_map`.)

The current approach inverts the work. You describe the devices once, say how each array is split across them, and the compiler inserts the communication:

```python
import jax
import jax.numpy as jnp
from jax.sharding import AxisType, NamedSharding, PartitionSpec as P

def loss(w, X, Y):
    return ((X @ w - Y) ** 2).mean()

grad_fn = jax.jit(jax.grad(loss))
n = 8 * jax.device_count()                       # batch size divisible by the device count
w, X, Y = jnp.zeros(3), jnp.ones((n, 3)), jnp.ones(n)

mesh = jax.make_mesh((jax.device_count(),), ("data",), axis_types=(AxisType.Auto,))
X, Y = jax.device_put((X, Y), NamedSharding(mesh, P("data")))   # split the batch across devices
grads = grad_fn(w, X, Y)   # the same jitted function; XLA adds the cross-device reductions
```

This is the idea our own training stack is built on. MaxText, Google's open-source JAX library for LLM training, which we used for pre-training at Kakao and which I contribute to, scales by annotating how arrays are sharded, not by writing per-device code. Going from a few chips to many is mostly a change to the mesh shape, and that is what makes experiments at scale cheap. For explicit per-device control, such as custom collectives, `shard_map` is still there.

Seen next to the Keras session, the direction is clear. Keras hides the training loop; sharding hides the device count. Neither takes the low-level control away, but neither asks you to start with it.

Update: on recent JAX releases, `make_mesh` defaults to *explicit* sharding, where JAX asks you to spell out how ambiguous results should be sharded. Passing `AxisType.Auto`, as above, keeps the classic behavior where the compiler decides.

## The third layer: agents as software, not prompts

Once training and scaling are within reach, the question becomes what developers build on top. In Shanghai the answer was everywhere: **agents**, systems that plan, call tools and keep state across steps.

The talk that framed it best for me was *"Agent is All You Need: building agents with ADK, A2A, MCP, and Agent Engine"*, by the general manager of the TEX AI center at Transsion, a phone maker that ships to markets around the world. His opening slide described three shifts in AI: LLMs that express themselves fluently even in long-tail languages; models that "think slowly" with chain-of-thought, like Gemini 2.5 Pro; and now agents that can **connect and act**, reaching tools through MCP and other agents through A2A.

<figure class="photo">
  <div class="pair">
    <img src="/img/posts/20250820/slide-agent-is-all-you-need.jpg" alt="Title slide: Agent is All You Need, building agents with ADK, A2A, MCP and Agent Engine" width="1600" height="1200" loading="lazy">
    <img src="/img/posts/20250820/slide-ai-third-shift.jpg" alt="Slide showing AI's third shift: from LLM, to Gemini 2.5 Pro with CoT and ToT, to agents with MCP and A2A" width="1600" height="1200" loading="lazy">
  </div>
  <figcaption>"AI's third qualitative shift: the ability to connect and act." Two slides from Transsion's agent talk.</figcaption>
</figure>

The three acronyms are easy to blur, so it helps to keep them apart: **MCP** connects an agent to tools and data, **A2A** connects it to other agents, even ones built with a different framework, and **ADK** (Agent Development Kit) is what you build the agent itself with.

What I liked about ADK is that it treats an agent the way the Keras session treated a training loop: as a component with a small, predictable interface. There are agents that reason with an LLM (`LlmAgent`), and agents that only orchestrate others, in order, in parallel or in a loop (`SequentialAgent`, `ParallelAgent`, `LoopAgent`). The LLM handles the fuzzy parts, like understanding a request and choosing a tool. The control flow stays deterministic, so you can test it like any other code.

A session recommender for the event shows the shape. Two agents search the AI and Cloud tracks at the same time, and a third merges what they found:

```python
from google.adk.agents import LlmAgent, ParallelAgent, SequentialAgent

SCHEDULE = [  # mock data
    {"title": "Training JAX models with model.fit(...) in Keras 3", "track": "AI", "time": "15:20"},
    {"title": "JAX in Practice", "track": "AI", "time": "14:25"},
    {"title": "Agent is All You Need", "track": "Cloud", "time": "10:30"},
]

def list_sessions(track: str) -> list[dict]:
    """Returns every session in the given track ("AI" or "Cloud")."""
    return [s for s in SCHEDULE if s["track"] == track]

ai_search = LlmAgent(
    name="AITrackSearcher", model="gemini-2.5-flash", tools=[list_sessions],
    instruction="Call list_sessions('AI') and keep only sessions about JAX or TPUs.",
    output_key="ai_sessions",            # the answer is saved to shared session state
)
cloud_search = LlmAgent(
    name="CloudTrackSearcher", model="gemini-2.5-flash", tools=[list_sessions],
    instruction="Call list_sessions('Cloud') and keep only sessions about agents or ADK.",
    output_key="cloud_sessions",
)
recommender = LlmAgent(
    name="Recommender", model="gemini-2.5-pro",
    instruction=(
        "Merge these into one short, friendly list with times.\n"
        "AI track: {ai_sessions}\nCloud track: {cloud_sessions}"   # filled in from state
    ),
)

pipeline = SequentialAgent(
    name="SessionRecommender",
    sub_agents=[ParallelAgent(name="Search", sub_agents=[ai_search, cloud_search]), recommender],
)
```

Three details carry most of the design. A plain Python function becomes a tool, because ADK reads its type hints and docstring. Each agent writes its answer to shared state through `output_key`, and later instructions read it back with `{placeholders}`, which is how agents hand off work. And each step can use a different model, so a cheap one searches and a stronger one writes, one of the easiest cost wins in agent systems. The [parallel agents guide](https://adk.dev/agents/workflow-agents/parallel-agents/) covers more patterns.

## What I'm taking home

**The gap between the research stack and everyone's stack is closing, from both ends.** From the top, Keras 3 lets application developers use JAX without adopting its style first. From the bottom, sharding-first JAX lets the same code run on one chip or many. Before this event, I would have recommended this stack to a team with research engineers. After Shanghai I would recommend it to anyone training a model.

**Agents are turning into an engineering problem, not a prompt problem.** The most convincing part of the agent sessions wasn't any single demo. It was that the hard questions sounded like normal software questions: how components pass state, what can run in parallel, where you want deterministic control flow. That is a much healthier place for the field to be.

**Being there in person mattered.** I could have read all of this online, but a packed hall of developers building for global markets makes it concrete in a way documentation can't. As a first-time GDE, it was also a reminder of what the role is for: closing the distance between what is possible and what people actually get to use.

<figure class="photo portrait">
  <img src="/img/posts/20250820/atrium.jpg" alt="The venue's multi-story atrium hung with I/O Connect China banners" width="1200" height="1600" loading="lazy">
  <figcaption>The atrium between sessions.</figcaption>
</figure>

If you want to try it yourself, here's where I'd start:

- **Keras 3 + JAX:** set `KERAS_BACKEND="jax"` on a model you already have, then follow the [custom `train_step` guide](https://keras.io/guides/custom_train_step_in_jax).
- **Modern JAX parallelism:** read [Distributed arrays and automatic parallelization](https://docs.jax.dev/en/latest/notebooks/Distributed_arrays_and_automatic_parallelization.html), and the [`pmap` migration guide](https://docs.jax.dev/en/latest/migrate_pmap.html) if you have older code.
- **ADK:** build one `LlmAgent` with a single tool, then wrap two of them in a [`ParallelAgent`](https://adk.dev/agents/workflow-agents/parallel-agents/).

Thanks to the Google for Developers team and everyone I met in Shanghai. See you at the next one.
