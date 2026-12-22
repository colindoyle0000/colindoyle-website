---
title: "LLMs as Method Actors: A Model for Prompt Engineering and Architecture"
authors:
  - "admin"
date: 2024-11-08
publication_types: ['3']
publication: "arXiv preprint arXiv:2411.05778 (2024)"
url_source: "https://arxiv.org/abs/2411.05778"
tags: ["prompt engineering", "large language models", "LLM reasoning", "Connections puzzle", "OpenAI o1", "prompt architecture"]
abstract: "We introduce \"Method Actors\" as a mental model for guiding LLM prompt engineering and prompt architecture. Under this mental model, LLMs should be thought of as actors; prompts as scripts and cues; and LLM responses as performances. We apply this mental model to the task of improving LLM performance at playing Connections, a New York Times word puzzle game that prior research identified as a challenging benchmark for evaluating LLM reasoning. Our experiments with GPT-4o show that a \"Method Actors\" approach can significantly improve LLM performance over both a vanilla and \"Chain of Thoughts\" approach. A vanilla approach solves 27% of Connections puzzles in our dataset and a \"Chain of Thoughts\" approach solves 41% of puzzles, whereas our strongest \"Method Actor\" approach solves 86% of puzzles. We also test OpenAI's newest model designed specifically for complex reasoning tasks, o1-preview. When asked to solve a puzzle all at once, o1-preview solves 79% of Connections puzzles in our dataset, and when allowed to build puzzle solutions one guess at a time over multiple API calls, o1-preview solves 100% of the puzzles. Incorporating a \"Method Actor\" prompt architecture increases the percentage of puzzles that o1-preview solves perfectly from 76% to 87%."
summary: "Introduces \"Method Actors\" as a mental model for prompt engineering: LLMs as actors, prompts as scripts and cues, responses as performances. With GPT-4o, the approach solves 86% of Connections puzzles, versus 27% for a vanilla approach and 41% for \"Chain of Thoughts.\""
research_area: ai
scholar:
  arxiv: "2411.05778"
  journal: "arXiv preprint"
  date: "2024/11/08"
featured: false
---
