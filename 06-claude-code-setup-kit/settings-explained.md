# The settings snippet, line by line

```json
{
  "cleanupPeriodDays": 365,
  "permissions": {
    "deny": [
      "Bash(git push *)",
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)"
    ]
  }
}
```

| Line | What it does | Change it? |
|---|---|---|
| `"cleanupPeriodDays": 365` | Claude Code deletes old session transcripts after 30 days by default. This keeps them for a year, so you can later ask Claude what you keep re-explaining (trick 10). | Any number of days. Bigger means more disk space used. |
| `"Bash(git push *)"` | Claude can never push to GitHub (or any git remote). You push yourself, so nothing goes public until you press the button. | Delete this line if you want Claude to push. |
| `"Read(./.env)"`, `"Read(./.env.*)"` | Claude can't read `.env` files, where passwords and API keys usually live. | Keep it. |
| `"Read(./secrets/**)"` | Claude can't read anything inside a `secrets` folder. | Rename it to wherever you keep private files. |

**Why deny rules?** Auto mode decides case by case whether an action looks safe. A deny rule never bends, however the request is worded (trick 23). Deny rules beat allow rules.

## How to merge it

**Your settings file is empty or doesn't exist:** paste the whole snippet in and save.

**Your settings file already has settings:** add the lines inside the outer `{ }`, with commas between entries. For example, if you had:

```json
{
  "model": "opus"
}
```

it becomes:

```json
{
  "model": "opus",
  "cleanupPeriodDays": 365,
  "permissions": {
    "deny": [
      "Bash(git push *)",
      "Read(./.env)",
      "Read(./.env.*)",
      "Read(./secrets/**)"
    ]
  }
}
```

**You already have a `"permissions"` section:** don't add a second one. Add a `"deny": [ … ]` list inside the one you have, or add the four lines to your existing `deny` list.

**Easiest of all:** paste this to Claude Code and let it do the merge:

```
Merge the settings from settings-snippet.json into my user settings file. Keep everything I already have, don't create a second "permissions" section, and show me the final file.
```

Then run `/doctor` in a new session to check the file still parses.
