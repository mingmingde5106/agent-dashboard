# Integration evidence • 2026-11-27

| Source | Evidence | v0.1 decision |
| --- | --- | --- |
| Codex App Server | On macOS, bundled CLI 0.171.0-alpha.13.2 accepted initialize → initialized → thread/list over stdio against a new temporary CODEX_HOME. The list was empty as expected. | Opt-in metadata sync. Group by working directory, retain a short folder label and a hash. A newly launched server has limited visibility into other clients. Unknown when no reliable evidence exists. |
| Codex hooks | Published stdin schemas include session_id, cwd, turn_id and event name. Prompt submission has a turn ID. Stop may trigger another turn or continuation. | Opt-in local hook. Count distinct submitted turns. Record observed permission requests and tool progress. Stop/Interrupt clear transient state to unknown. |
| Codex navigation | The documented codex://threads/<thread-id> opens a local chat. | Links for validated thread IDs. |
| ChatGPT | Sign in with ChatGPT grants identity and optional inference access. The official guide explicitly excludes conversation access. | User-provided link and optional manual status. |
| Work / Dot | Documentation describes the built-in task/activity views. No public API for enumerating an individual user's complete cross-product activity was verified. A locally executing Work hook depends on the host. | Manual records. No account scraping, private endpoints, browser cookies or inferred activity. |

App Server list responses can contain previews. The collector projects each response in memory and only persists allowed metadata. A thread's update time supports discovery, not a claim about an individual user interaction. No real thread data is required for development or distribution.

Sources: [App Server](https://learn.chatgpt.com/docs/app-server), [hooks](https://learn.chatgpt.com/docs/hooks), [deep links](https://learn.chatgpt.com/docs/reference/commands), [Sign in with ChatGPT](https://developers.openai.com/cookbook/articles/sign-in-with-chatgpt), [Dot controls](https://learn.chatgpt.com/docs/dots/controls).
