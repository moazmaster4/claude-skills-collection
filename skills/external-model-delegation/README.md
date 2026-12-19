# external-model-delegation

Delegate a task to an external model or agent service and accept its output only after verification. Brief with scope, expected file count, and prohibitions up front; prove the brief actually sent by reloading the conversation; resend once on failure; never switch models mid-task under congestion; and accept output by counting and checking files on disk, not by trusting the executor's report.

Full instructions: [SKILL.md](SKILL.md). Copy this folder into your agent's skills directory, or paste `SKILL.md` into its instructions for the task.
