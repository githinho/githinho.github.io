---
# Feel free to add content and custom Front Matter to this file.
# To modify the layout, see https://jekyllrb.com/docs/themes/#overriding-theme-defaults

layout: default
title: Home
permalink: 
---

<h1>Latest trips</h1>

<ul class="trip-list">
  {%- for post in site.posts limit:3 %}
    {% include trip-card.html post=post %}
  {%- endfor %}
</ul>

{%- if site.posts.size > 3 %}
<p style="margin-top: 2rem;"><a href="{{ '/posts/' | relative_url }}">All posts</a></p>
{%- endif %}

<p style="margin-top: 2rem;"><a href="{{ '/photos/' | relative_url }}">Browse all photo series</a></p>
