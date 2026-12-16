# AI Code Reviewer

A GitHub Action that reviews pull requests with Gemini and posts the feedback as a comment.

## Use it in your repo

1. Get a Gemini API key from [Google AI Studio](https://aistudio.google.com/apikey).
2. In your repo, open **Settings > Secrets and variables > Actions** and save the key as `LLM_API_KEY`.
3. Add this file as `.github/workflows/ai-review.yml`:

```yaml
name: AI Code Review
on:
  pull_request:
    types: [opened, synchronize, reopened]

permissions:
  contents: read
  pull-requests: write

jobs:
  review:
    runs-on: ubuntu-latest
    steps:
      - uses: ruby543/ai-reviewer-final@v1
        with:
          api-key: ${{ secrets.LLM_API_KEY }}
          checks: bugs,security
```

## Inputs

| Input | Required | Default | What it does |
|---|---|---|---|
| `api-key` | Yes | | Your Gemini API key. Always use a secret. |
| `checks` | No | `bugs,security,performance,style` | What to look for, separated by commas. |
| `model` | No | `gemini-3.8-flash` | The Gemini model to use. |
| `github-token` | No | The workflow's own token | Reads the pull request and posts the comment. |

### Checks

| Check | Looks for |
|---|---|
| `bugs` | Logic errors and unhandled edge cases |
| `security` | Hardcoded secrets, injection and similar problems |
| `performance` | Needless repeated work |
| `style` | Unclear names and confusing structure |
| `tests` | Changed behaviour with no test |

## Good to know

- Your code changes are sent to Google's Gemini API.
- Pull requests from forks fail with an "api-key is empty" error, because GitHub doesn't share secrets with them.
- Binary files and very large changes are skipped. The comment says how many.
- Each push to a pull request posts a new comment.
