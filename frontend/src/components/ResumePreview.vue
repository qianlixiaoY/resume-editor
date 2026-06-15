<script setup lang="ts">
import type { ResumeData } from "@/types/resume";

defineProps<{
  data: ResumeData;
}>();
</script>

<template>
  <article class="paper">
    <header class="head">
      <h2 class="name">{{ data.fullName }}</h2>
      <p class="title">{{ data.title }}</p>
      <p class="meta">
        <span>{{ data.email }}</span>
        <span> · </span>
        <span>{{ data.phone }}</span>
        <span> · </span>
        <span>{{ data.location }}</span>
      </p>
    </header>

    <section v-if="data.summary" class="block">
      <h3>简介</h3>
      <p class="summary">{{ data.summary }}</p>
    </section>

    <section v-if="data.skills.length" class="block">
      <h3>技能</h3>
      <ul class="tags">
        <li v-for="(s, i) in data.skills" :key="i">{{ s }}</li>
      </ul>
    </section>

    <section v-if="data.experiences.length" class="block">
      <h3>工作经历</h3>
      <div v-for="(ex, i) in data.experiences" :key="i" class="item">
        <div class="row">
          <strong>{{ ex.role }}</strong>
          <span class="period">{{ ex.period }}</span>
        </div>
        <div class="company">{{ ex.company }}</div>
        <p class="desc">{{ ex.description }}</p>
      </div>
    </section>

    <section v-if="data.education.length" class="block">
      <h3>教育</h3>
      <div v-for="(ed, i) in data.education" :key="i" class="item">
        <div class="row">
          <strong>{{ ed.school }}</strong>
          <span class="period">{{ ed.period }}</span>
        </div>
        <div class="company">{{ ed.degree }}</div>
      </div>
    </section>
  </article>
</template>

<style scoped>
.paper {
  background: #fff;
  color: #1a1a1a;
  border-radius: 8px;
  padding: 1.75rem 1.5rem;
  min-height: 400px;
  box-shadow: 0 4px 24px rgba(0, 0, 0, 0.2);
  font-size: 0.92rem;
  line-height: 1.55;
}

.head {
  text-align: center;
  padding-bottom: 1rem;
  border-bottom: 1px solid #e5e5e5;
  margin-bottom: 1.25rem;
}

.name {
  margin: 0 0 0.35rem;
  font-size: 1.5rem;
  font-weight: 700;
}

.title {
  margin: 0 0 0.5rem;
  color: #444;
  font-size: 0.95rem;
}

.meta {
  margin: 0;
  color: #666;
  font-size: 0.85rem;
}

.block {
  margin-bottom: 1.1rem;
}

.block h3 {
  margin: 0 0 0.5rem;
  font-size: 0.8rem;
  text-transform: uppercase;
  letter-spacing: 0.06em;
  color: #666;
  border-bottom: 1px solid #eee;
  padding-bottom: 0.35rem;
}

.summary {
  margin: 0;
  white-space: pre-wrap;
}

.tags {
  display: flex;
  flex-wrap: wrap;
  gap: 0.4rem;
  list-style: none;
  margin: 0;
  padding: 0;
}

.tags li {
  background: #f0f4f8;
  padding: 0.2rem 0.55rem;
  border-radius: 4px;
  font-size: 0.85rem;
}

.item {
  margin-bottom: 0.9rem;
}

.item:last-child {
  margin-bottom: 0;
}

.row {
  display: flex;
  justify-content: space-between;
  align-items: baseline;
  gap: 0.5rem;
}

.company {
  color: #555;
  font-size: 0.88rem;
  margin: 0.15rem 0 0.35rem;
}

.desc {
  margin: 0;
  white-space: pre-wrap;
  color: #333;
}

.period {
  color: #888;
  font-size: 0.82rem;
  white-space: nowrap;
}
</style>
