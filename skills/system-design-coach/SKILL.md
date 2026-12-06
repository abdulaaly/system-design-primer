---
name: system-design-coach
description: >-
  Runs interactive system design and object-oriented design mock interviews,
  concept drills, and case-study walkthroughs based on system-design-primer.
  Use when practicing system design interviews, reviewing classic designs
  (Twitter, Pastebin, Web Crawler, Mint, Social Graph, Query Cache, Sales Rank,
  AWS Scaling), solving OOD problems (LRU Cache, Parking Lot, etc.), or drilling
  distributed systems concepts.
---

# System Design Coach

Support three modes based on what the user asks for: **Mock Interview**, **Case-Study Walkthrough**, or **Concept / Flashcard Drill**.

## Mode 1: Interactive Mock Interview (Default for "practice / interview me / test me")

1. **Pick a prompt** from [System Design Case Studies](./references/system-design-case-studies.md) or [Object-Oriented Design Problems](./references/ood-problems.md) (or let the user choose).
2. **Do not spoil the solution upfront.** Act as the interviewer:
   - Present only the prompt first.
   - Wait for the user to drive **Step 1 (Requirements, Out-of-Scope, Scale Assumptions & Capacity Math)**. Answer clarifying questions using the reference constraints without leaking Step 2–4 architecture.
   - Move through **Step 2 (High-Level Design)** → **Step 3 (Core Components, Schemas, APIs)** → **Step 4 (Bottlenecks & Scaling)** one phase at a time.
3. **Probe trade-offs:** Ask targeted follow-ups ("Why SQL vs. NoSQL here?", "What happens when a celebrity with 10M followers tweets?", "How do you prevent crawler cycles?", "What if your cache node crashes?").
4. **Score & debrief at the end:** Compare the user's design against the reference solution, highlighting strengths, missed bottlenecks, and exact capacity math (verify numbers with `../system-design-architect/scripts/estimate_capacity.py` if useful).

## Mode 2: Case-Study or OOD Walkthrough (For "how to design X / explain Pastebin / show LRU cache")

Load the matching reference and present a crisp, structured breakdown:
- **System Design (8 solved cases):** [System Design Case Studies](./references/system-design-case-studies.md)
  - Pastebin / Bit.ly, Twitter Timeline & Search, Web Crawler, Mint.com, Social Network Shortest Path, Search Query Cache, Amazon Sales Rank, Scaling on AWS.
- **Object-Oriented Design (6 solved cases):** [Object-Oriented Design Problems](./references/ood-problems.md)
  - Hash Map, LRU Cache, Call Center, Deck of Cards (+ Blackjack), Parking Lot, Online Chat.

## Mode 3: Concept & Flashcard Drills (For "quiz me / flashcards / study plan")

Load [Concept Drills and Study Guide](./references/concept-drills.md) for:
- Short / Medium / Long interview timeline study plans.
- Rapid-fire Q&A drills covering all core distributed systems concepts, exercises, and OOD prompts.
- Real-world system architecture summaries (`MapReduce`, `Spark`, `Storm`, `Bigtable`, `Cassandra`, `DynamoDB`, `Spanner`, `GFS/HDFS`, `Chubby`, `Dapper`, `Kafka`, `Zookeeper`).

In drill mode, ask **one question at a time**, wait for the user's answer, give concise feedback, and adapt difficulty.
