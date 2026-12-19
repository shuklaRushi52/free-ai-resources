# Connect Claude to HighLevel

HighLevel's official connection (they call it the HighLevel MCP server) lets Claude read and change things in your HighLevel sub-account when you ask in plain English. Pick **one** route.

The link you need for both routes:

```
https://services.leadconnectorhq.com/mcp/anthropic/v2
```

---

## Route A: the Claude app (no terminal)

Works in Claude on the web (claude.ai). Custom connectors depend on your Claude plan: if you don't see **Add custom connector**, use Route B.

1. Open Claude → **Settings** → **Connectors** → **Add custom connector**.
2. Name it after the sub-account, for example `HighLevel – Test account`.
3. Paste the link above as the server URL, save it, and click **Connect**.
4. A HighLevel window opens. **Sign in** with your HighLevel login.
5. **Pick the sub-account(s)** Claude may use. Start with a test sub-account if you have one.
6. **Tick only the permissions you need** (for the starter prompts: Contacts, Workflows, Social Planner, Emails; add more later) and click **Allow**.
7. Start a **new chat** and test it:

```
Show me the last 5 contacts I added in HighLevel.
```

If Claude lists them, you're connected.

---

## Route B: Claude Code (one command)

1. Open a terminal and paste:

```
claude mcp add --transport http highlevel https://services.leadconnectorhq.com/mcp/anthropic/v2
```

2. Start Claude Code (`claude`), type `/mcp`, choose **highlevel** and sign in. A browser window opens: sign in to HighLevel, pick the sub-account(s), approve the permissions.
3. Check it's there (in a normal terminal):

```
claude mcp list
```

4. Test it inside Claude Code:

```
Show me the last 5 contacts I added in HighLevel.
```

Want it in one project only? Run the `claude mcp add` command from inside that project's folder (it's added for that project by default).

---

## If something's off

| What you see | What to do |
|---|---|
| Claude says it can't do something you expected | Ask: `What HighLevel operations are available to me?` The answer depends on the permissions you ticked and the features your sub-account has switched on. |
| You need a permission you didn't tick | Disconnect and connect again, ticking it this time. Refreshing doesn't add new permissions; start a new chat afterwards. |
| Only one sub-account shows up | Each request works on one sub-account. Multi-sub-account access for agencies needs HighLevel's bulk install option, which is still rolling out. |
| Nothing happens after the sign-in | Close the chat, start a new one, and try the test prompt again. In Claude Code, run `/mcp` again. |

Source: HighLevel help center, "How to Setup and Use the HighLevel MCP Server" and "HighLevel MCP: Supported Features and Capabilities" (both updated 3 Dec 2026); HighLevel developer docs, LeadConnector MCP Server.
