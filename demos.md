---
title: Demos
description: Things you can open and play with. Each one has a post on how it was made.
permalink: /demos/
prose: false
wide: true
---
<div class="demo-list">
{%- for d in site.data.demos -%}
<article class="post-card is-featured">
  <a class="post-card-media" href="{{ d.path | relative_url }}" tabindex="-1" aria-hidden="true">
    <img src="{{ d.image | relative_url }}" alt="" loading="lazy" decoding="async">
  </a>
  <div class="post-card-body">
    <div class="meta">
      <time datetime="{{ d.date }}">{{ d.date | date: "%b %-d, %Y" }}</time>
    </div>
    <h3 class="post-card-title"><a href="{{ d.path | relative_url }}">{{ d.title }}{% if d.title_ko %} ({{ d.title_ko }}){% endif %}</a></h3>
    <p class="post-card-excerpt">{{ d.summary }}</p>
    <p class="demo-links">
      <a href="{{ d.path | relative_url }}">Open the demo {% include icon.html name="arrow-right" %}</a>
      {%- assign live_post = site.posts | where: "url", d.post | first -%}
      {%- if live_post %}<a href="{{ d.post | relative_url }}">How it was made</a>{% endif -%}
      {%- if d.repo %}<a href="{{ d.repo }}" target="_blank" rel="noopener">Code {% include icon.html name="arrow-up-right" %}</a>{% endif -%}
    </p>
  </div>
</article>
{%- endfor -%}
</div>
