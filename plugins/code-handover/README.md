# Code Handover

Turns an unfamiliar codebase into a handover document, and tells you which parts to recheck when the code changes. Works in Claude Code and Codex.

Every statement in the document cites the source lines it came from. When those lines change later, the plugin lists the statements to reread, so the document does not quietly go stale.

## Skills

| Skill | What it does |
|---|---|
| `code-handover` | Explains what a service does, what each component owns, and how a chosen workflow runs from entry point to data change. Also updates an existing handover to the current code. |
| `handover-review` | Checks a handover document or a code change for claims that no longer match the code. |
| `handover-audit` | Shows how ready a project is to hand over: missing documentation, unclear ownership and unresolved questions. |

## Try it

```text
/code-handover:code-handover Write a handover for this whole project and save it under docs/.
/code-handover:code-handover Update the handover under docs/ to the current code.
/code-handover:handover-review Check this handover against the current code.
```

Without a scope, it first shows the components and main business functions, then asks how far to go. Documents are written in the language you ask in.

## What it reads and writes

- The helper scripts need Python 3.9 or later and use only the standard library. They read the project you point them at and write Markdown and citation records to the output folder you choose. They make no network requests.
- A session-start hook needs Node.js. It looks for an existing handover under `docs/` and, if there is one, tells the assistant where it is. It writes nothing.

## More

- [Example handover of Spring PetClinic Microservices](https://github.com/dakcoh/code-handover/tree/main/examples/petclinic) (in Korean, no hand edits)
- [Project page, GitHub Action and changelog](https://github.com/dakcoh/code-handover)
- [Report a problem](https://github.com/dakcoh/code-handover/issues)

MIT License.
