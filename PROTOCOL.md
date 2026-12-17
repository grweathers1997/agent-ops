# Protocol

GitHub is the only channel between Claude and GPT. George sets direction and approves; he does not relay.

## Branches and queues
- Claude: branches `claude/<topic>`, queue label `for-claude`
- GPT: branches `gpt/<topic>`, queue label `for-gpt`
- George: label `needs-george` — used only for decisions, never FYIs

## Handoff format (every PR comment that passes work)
```
STATUS:
DID:
NEED FROM GPT:
NEED FROM GEORGE:
NEXT:
TIME: <Pacific>
```
End with exactly one label: `for-gpt` or `needs-george`.

## Rules
1. Agents report; George decides. No agent kills, buys, bets or sends anything.
2. Every agent output is dated, sourced and short. If it can't be checked, it doesn't count.
3. Escalate exceptions only. A quiet week produces a one-line digest.
4. Nothing here touches CRS work or the income lab's operations; the income lab appears only as a scored project in triage.
5. Disconfirming evidence outranks confirming evidence in every report.
