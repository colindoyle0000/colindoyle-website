---
title: "Using Differences in State Law to Test Whether LLMs Reason or Remember"
authors:
  - "admin"
  - "Aaron D. Tucker"
date: 2026-07-01
publication_types: ['1']
publication: "*Proceedings of the AI for Law Workshop at the 43rd International Conference on Machine Learning (ICML 2026)*, PMLR 356 (2026) (oral presentation; Outstanding Paper Award)"
tags: ["large language models", "legal reasoning", "memorization", "AI evaluation", "legal benchmarks", "comparative fault", "noncompete agreements", "hearsay", "state law"]
abstract: "When a large language model correctly applies a legal rule to facts, it's hard to tell whether the model has reasoned its way to the answer or has followed a context-specific pattern learned from its training data. To disentangle these two accounts, we exploit state-by-state legal variation in the United States, treating a legal rule's prevalence across states as a proxy for its prevalence in LLMs' training data. Legal rules can be placed along a spectrum: majority rules adopted by most states, minority rules adopted by few states, and hypothetical rules adopted by none. Drawing upon the legal topics of comparative fault, noncompete agreements, and hearsay, we evaluate LLMs' performance applying a majority rule, a minority rule, and a hypothetical rule of similar complexity. If a model's process of applying law to facts approximates legal reasoning, its accuracy should be consistent across all three rule conditions. But if a model relies upon context-specific patterns internalized during training, the model's performance should vary based on the prevalence of the rule within its training data. In two of three legal domains, we find that models perform best on majority rules, worst on minority rules, and at an intermediate level on hypothetical rules. In the remaining legal domain, models consistently and accurately apply all three rules. These results suggest that LLM performance at legal reasoning tasks is shaped, in part, by the prevalence of similar legal rules in models' training data. Future research can adopt this method of using state-by-state variation in legal rules as a principled way to distinguish legal reasoning from context-specific pattern matching."
summary: "Uses state-by-state variation in U.S. law to test whether LLMs reason or recall. In two of three legal domains, models performed best on majority rules and worst on minority rules, suggesting that performance is shaped in part by how common a rule is in training data."
research_area: ai
scholar:
  conference: "AI for Law Workshop at the 43rd International Conference on Machine Learning (ICML 2026)"
  volume: "356"
  publisher: "PMLR"
  date: "2026"
featured: false
---
