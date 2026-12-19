# openai-compatible-bridge

Build a small local bridge that exposes a chat service you have an account with through an OpenAI-compatible API, so tools that speak that protocol can use it. Localhost only, health/models/chat endpoints, a strict gate that the returned model name matches the requested one literally, and silent waiting after rate limits. This is a general pattern; review the target platform's terms of service before building or publishing a bridge for any specific service.

Full instructions: [SKILL.md](SKILL.md). Copy this folder into your agent's skills directory, or paste `SKILL.md` into its instructions for the task.
