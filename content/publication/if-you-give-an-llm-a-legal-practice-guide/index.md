---
title: "If You Give an LLM a Legal Practice Guide"
authors:
  - "admin"
  - "Aaron D. Tucker"
date: 2025-03-25
publication_types: ['1']
publication: "*Proceedings of the Symposium on Computer Science and Law (CSLAW '25)*, ACM (2025)"
doi: "10.1145/3709025.3712220"
tags: ["large language models", "legal reasoning", "retrieval augmented generation", "RAG", "legal practice guides", "reasoning models", "AI evaluation"]
abstract: "Large language models struggle to answer legal questions that require applying detailed, jurisdiction-specific legal rules. Lawyers also find these types of question difficult to answer. For help, lawyers turn to legal practice guides: expert-written how-to manuals for practicing a type of law in a particular jurisdiction. Might large language models also benefit from consulting these practice guides? This article investigates whether providing LLMs with excerpts from these guides can improve their ability to answer legal questions. Our findings show that adding practice guide excerpts to LLMs' prompts tends to help LLMs answer legal questions. But even when a practice guide provides clear instructions on how to apply the law, LLMs often fail to correctly answer straightforward legal questions \u2013 questions that any lawyer would be expected to answer correctly if given the same information. Performance varies considerably and unpredictably across different language models and legal subject areas. Across our experiments' different legal domains, no single model consistently outperformed others. LLMs sometimes performed better when a legal question was broken down into separate subquestions for the model to answer over multiple prompts and responses. But sometimes breaking legal questions down resulted in much worse performance. These results suggest that retrieval augmented generation (RAG) will not be enough to overcome LLMs' shortcomings with applying detailed, jurisdiction-specific legal rules. Replicating our experiments on the recently released OpenAI o1 and o3-mini advanced reasoning models did not result in consistent performance improvements. These findings cast doubt on claims that LLMs will develop competency at legal reasoning tasks without dedicated effort directed toward this specific goal."
summary: "Tests whether excerpts from legal practice guides help LLMs answer legal questions. They tend to help, but LLMs still often fail straightforward questions, suggesting that retrieval augmented generation (RAG) will not be enough to fix LLMs' trouble applying detailed legal rules."
research_area: ai
scholar:
  conference: "Symposium on Computer Science and Law (CSLAW '25)"
  publisher: "ACM"
  firstpage: "194"
  date: "2025/03/25"
featured: false
---
