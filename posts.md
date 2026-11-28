---
title: Posts
description: Everything I have written so far.
prose: false
permalink: /posts/
# Old URLs from the previous theme (removed posts and pagination) land here.
redirect_from:
  - /posts/page2/
  - /posts/page3/
  - /2021/10/08/1.html
  - /2021/10/10/1.html
  - /2021/10/18/1.html
  - /2021/10/28/1.html
  - /2021/10/29/1.html
  - /2021/11/01/1.html
  - /2021/11/04/1.html
  - /2021/11/04/2.html
  - /2021/11/08/1.html
  - /2021/11/09/1.html
  - /2023/02/07/1.html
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
