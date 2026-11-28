---
title: Projects
description: Things I've built, and where I contribute in open source.
permalink: /projects/
prose: false
wide: true
---
{% include project-grid.html %}

<section class="section-block">
  <h2 class="block-title">Open-source contributions</h2>
  <ul class="contrib-list">
    {%- for c in site.data.contributions -%}
    <li>
      <a href="{{ c.url }}" target="_blank" rel="noopener">{{ c.repo }} {% include icon.html name="arrow-up-right" %}</a>
      <p>{{ c.summary }}</p>
    </li>
    {%- endfor -%}
  </ul>
</section>
