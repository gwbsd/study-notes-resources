# LIBERO DeepSeek SFT

with_reasoning/all.jsonl contains every demonstration in source order, with consecutive turns for each. Each line contains one public student prompt and one assistant completion with reasoning_content and a single python tool call. Train on the current completion. The later prompt retains the actual earlier code, its feedback, the current frame and the robot state. Image paths are relative to all.jsonl. episode-index.jsonl gives the first line (one-based) and the number of turns for each demonstration.

The student uses the skill-free baseline prompt and interfaces from commit a0e50afd7f425798b4db3b12d2d72ce89cdde0c4. Each explanation was newly written and independently reviewed by DeepSeek/DeepSeek-V4.1-Flash-1017. The review had no access to teacher skills or future outcomes. cluster-side private references and receipts are stored outside this student dataset.
