# parallel-build-supervision

Supervise a long parallel build — many agents or workers producing files over hours — without collisions, silent death, or false recovery claims. Separate scopes with one owner per slice, one supervisor, an append-only checkpoint, gradual parallelism measured against memory, and recovery proven by output rising between two checks. Use for large file-producing runs, not short tasks.

Full instructions: [SKILL.md](SKILL.md). Copy this folder into your agent's skills directory, or paste `SKILL.md` into its instructions for the task.
