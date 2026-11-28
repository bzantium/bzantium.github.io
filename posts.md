---
title: Posts
description: Everything I have written so far.
prose: false
permalink: /posts/
---
{%- assign by_year = site.posts | group_by_exp: "p", "p.date | date: '%Y'" -%}
<div class="archive">
{%- for year in by_year -%}
  <section class="archive-year">
    <h2 class="archive-year-title">{{ year.name }} <span class="count">{{ year.items.size }}</span></h2>
    <ul class="archive-list">
    {%- for post in year.items -%}
      <li>
        <a href="{{ post.url | relative_url }}">
          <span class="archive-title">{{ post.title }}</span>
          <time datetime="{{ post.date | date_to_xmlschema }}">{{ post.date | date: "%b %-d" }}</time>
        </a>
      </li>
    {%- endfor -%}
    </ul>
  </section>
{%- endfor -%}
</div>
