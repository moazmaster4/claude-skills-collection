# proxy-watchdog

Monitor local proxies and the services behind them, and recover them in dependency order when they die. Health means a real request answered, not a process existing. Restart only the dead layer, prove the port replies, and never restart a service whose consumer was intentionally stopped. Use wherever a local proxy chain feeds agents or tools.

Full instructions: [SKILL.md](SKILL.md). Copy this folder into your agent's skills directory, or paste `SKILL.md` into its instructions for the task.
