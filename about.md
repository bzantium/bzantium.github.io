---
title: About
description: A little about me, and how I got here.
permalink: /about/
redirect_from:
  - /about.html
  - /contact.html
  - /contact/
---

<div class="about-intro">
  <img class="avatar" src="{{ site.author.about_photo | default: site.author.avatar | relative_url }}" alt="{{ site.author.name }}" width="160" height="160">
  <div>
    <p class="about-name">{{ site.author.name }}</p>
    <p class="about-role">Research Scientist at TwelveLabs<br>Google Developer Expert in AI/ML<br><span class="about-prev">Previously at Kakao and SK Telecom</span></p>
    <div class="about-actions">
      {% include social.html %}
      <a class="resume-link" href="{{ '/resume.pdf' | relative_url }}" target="_blank" rel="noopener">Résumé (PDF) {% include icon.html name="arrow-up-right" %}</a>
    </div>
  </div>
</div>

Hi, I'm Minho. I fell in love with the idea of machines that can understand people back in grad school, while studying natural language processing, and somehow I've been chasing that idea ever since.

These days I'm a **research scientist at [TwelveLabs](https://www.twelvelabs.io)**, where I work on Pegasus, our video language model, helping it train faster and run more efficiently. Before that, I spent a little over three years at **Kakao** building the Kanana family of language models: everything from large pre-training runs on GPUs and TPUs to the small models that now quietly run inside KakaoTalk. Earlier still, I worked at SK Telecom and volunteered with the EleutherAI community on the side, where we trained and released Polyglot-Ko, one of the first open-source Korean language models.

Since 2025, I've been a **Google Developer Expert in AI/ML**. That role gave me an excuse to do something I already loved: talk with other developers, give talks at events like Google Cloud Next, and contribute back to the open-source tools I use every day, like JAX, MaxText, and Hugging Face Transformers.

I care about technology, but I care just as much about how it changes the way people work and build. So on this blog I try to write in a way that is approachable without being shallow. If anything here sparks a thought, or you just want to say hi, my inbox is always open.

{% include contact-cta.html %}

## Experience

<ol class="timeline">
  <li>
    <span class="when">Nov 2026 – Present</span>
    <p class="what">Research Scientist</p>
    <p class="where">TwelveLabs</p>
    <p class="desc">Training and serving Pegasus, a video language model</p>
  </li>
  <li>
    <span class="when">Aug 2023 – Nov 2026</span>
    <p class="what">Sr. AI Research Engineer</p>
    <p class="where">Kakao</p>
    <p class="desc">Pre-training, post-training, and small models for the Kanana LLM family</p>
    <ul class="did">
      <li>Sped up inference and RL rollouts for DeepSeek-V3-based models on Blackwell GPUs: about 2× from custom FlashMLA kernels and more than 4× overall with speculative decoding.</li>
      <li>Led the Kanana small models, from Kanana-1 Nano to the Kanana-2 3B, 1.3B and 0.9B family, including the on-device models that power KakaoTalk (<a href="https://huggingface.co/collections/kakaocorp/kanana-2-slm">Hugging Face</a>, <a href="https://tech.kakao.com/posts/826">blog</a>).</li>
      <li>Co-led Kanana pre-training on GPUs and TPUs; the 32.5B model rivaled Llama-3.1-70B and Qwen2.5-32B on Korean benchmarks with 3.2T tokens.</li>
      <li>Built Kakao's MaxText and Grain stack for TPU training, scaled to 768 TPU chips (<a href="https://cloud.google.com/blog/products/infrastructure-modernization/kakaos-journey-with-jax-and-cloud-tpus">TPU story</a>).</li>
      <li>Built a production embedding model from Kanana-1 Nano with LLM2Vec, outperforming Llama-3.2-3B and Qwen2.5-3B on Korean retrieval (<a href="https://tech.kakao.com/posts/682">blog</a>).</li>
    </ul>
  </li>
  <li>
    <span class="when">Mar 2022 – Aug 2023</span>
    <p class="what">ML Research Engineer</p>
    <p class="where">EleutherAI (Volunteer)</p>
    <p class="desc">Open-source Korean LLMs and distributed training</p>
    <ul class="did">
      <li>Implemented 1D, 2D and 3D tensor parallelism in <a href="https://github.com/eleutherai/oslo">OSLO</a> for distributed training.</li>
      <li>Co-led pre-training and release of <a href="https://github.com/eleutherai/polyglot">Polyglot-Ko</a>, open Korean LLMs up to 12.8B parameters, on 256 A100 GPUs.</li>
    </ul>
  </li>
  <li>
    <span class="when">Mar 2020 – Aug 2023</span>
    <p class="what">ML Research Engineer</p>
    <p class="where">SK Telecom (T-Brain)</p>
    <p class="desc">Tokenizers for Korean and code, and the generative AI Eraser feature</p>
    <ul class="did">
      <li>Built a tokenizer for Korean and code that cut average sequence length by 20%.</li>
      <li>Led AI Eraser, a generative object-removal feature shipped in the A. (A-dot) app in November 2022 (<a href="https://news.sktelecom.com/183003">news</a>).</li>
    </ul>
  </li>
  <li>
    <span class="when">Jul 2019 – Oct 2019</span>
    <p class="what">Research Intern</p>
    <p class="where">Naver</p>
    <p class="desc">Knowledge distillation for BERT compression</p>
  </li>
</ol>

## Community

<ol class="timeline">
  <li>
    <span class="when">May 2025 – Present</span>
    <p class="what">Google Developer Expert, AI/ML</p>
    <p class="where">Speaker at Google Cloud Next 2025 &amp; 2026 and the 2025 JAX &amp; OpenXLA DevLabs</p>
  </li>
  <li>
    <span class="when">Ongoing</span>
    <p class="what">Open-source contributor</p>
    <p class="where">JAX, MaxText, Grain, Optax, Keras and KerasHub<br>NVIDIA Megatron-LM, Megatron-Bridge, Transformer Engine and NeMo Skills<br>Hugging Face Transformers<br>LM Evaluation Harness, MTEB and LLM2Vec</p>
  </li>
</ol>

## Selected Publications

- **Kanana: Compute-efficient Bilingual Language Models**. Kanana LLM Team, 2025. [arXiv](https://arxiv.org/abs/2502.18934)
- **A Technical Report for Polyglot-Ko: Open-Source Large-Scale Korean Language Models**. H. Ko, K. Yang, M. Ryu, et al., 2023. [arXiv](https://arxiv.org/abs/2306.02254)
- **Knowledge Distillation for BERT Unsupervised Domain Adaptation**. M. Ryu, K. Lee, 2020. [arXiv](https://arxiv.org/abs/2010.11478)

## Education

<ol class="timeline">
  <li>
    <span class="when">2018 – 2020</span>
    <p class="what">M.S. in Industrial Engineering</p>
    <p class="where">Hanyang University</p>
    <p class="desc">Natural Language Processing, Machine Learning</p>
  </li>
  <li>
    <span class="when">2012 – 2018</span>
    <p class="what">B.S. in Industrial Engineering</p>
    <p class="where">Hanyang University</p>
    <p class="desc">Minor in Mathematics</p>
  </li>
</ol>
