---
title: Tags
description: Posts grouped by topic.
prose: false
permalink: /tags/
---
{%- assign tags = site.tags | sort -%}
<ul class="tag-cloud">
{%- for tag in tags -%}
  <li><a class="tag" href="#{{ tag[0] | slugify }}">#{{ tag[0] }} <span class="count">{{ tag[1].size }}</span></a></li>
{%- endfor -%}
</ul>

<div class="archive">
{%- for tag in tags -%}
  <section class="archive-year" id="{{ tag[0] | slugify }}">
    <h2 class="archive-year-title">#{{ tag[0] }}</h2>
    <ul class="archive-list">
    {%- assign tag_posts = tag[1] | sort: "date" | reverse -%}
    {%- for post in tag_posts -%}
      <li>
        <a href="{{ post.url | relative_url }}">
          <span class="archive-title">{{ post.title }}</span>
          <time datetime="{{ post.date | date_to_xmlschema }}">{{ post.date | date: "%b %-d, %Y" }}</time>
        </a>
      </li>
    {%- endfor -%}
    </ul>
  </section>
{%- endfor -%}
</div>
