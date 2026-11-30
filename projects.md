---
title: Projects
description: Things I've built, and where I contribute in open source.
permalink: /projects/
prose: false
wide: true
---
{% include project-grid.html %}

<section class="section-block" id="open-source-contributions">
  <h2 class="block-title">Open-source contributions</h2>
  <p class="block-sub">Merged pull requests, grouped by ecosystem. Open a project to see its work.</p>
  {%- for g in site.data.contributions %}
  <h3 class="contrib-group">{{ g.group }}</h3>
  <ul class="contrib-list">
    {%- for r in g.repos -%}
    {%- assign owner = r.repo | split: "/" | first -%}
    <li>
      <details class="contrib-item">
        <summary class="contrib-head">
          <img class="contrib-avatar" src="https://github.com/{{ owner }}.png?size=64" alt="" width="28" height="28" loading="lazy">
          <span class="contrib-title">
            <span class="contrib-repo">{{ r.name }}</span>
            <span class="contrib-about">{{ r.about }}</span>
          </span>
          <span class="contrib-count">{% if r.merged %}{{ r.merged }} merged {% if r.merged == 1 %}PR{% else %}PRs{% endif %}{% else %}{{ r.note }}{% endif %}</span>
          <span class="contrib-chevron" aria-hidden="true"></span>
        </summary>
        <a class="contrib-repo-link" href="https://github.com/{{ r.repo }}" target="_blank" rel="noopener">github.com/{{ r.repo }} {% include icon.html name="arrow-up-right" %}</a>
        <ul class="contrib-prs">
          {%- for pr in r.prs -%}
          {%- assign pr_repo = pr.repo | default: r.repo -%}
          <li><a href="https://github.com/{{ pr_repo }}/pull/{{ pr.n }}" target="_blank" rel="noopener"><span class="pr-num">#{{ pr.n }}</span> {{ pr.title }}</a></li>
          {%- endfor -%}
        </ul>
      </details>
    </li>
    {%- endfor -%}
  </ul>
  {%- endfor %}
</section>
