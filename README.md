# AI Code Reviewer

A GitHub Action that reviews your pull requests with Gemini and posts the feedback as a comment.

![Demo: add the action, open a pull request, get a review](demo.gif)

## Setup

**1. Get a key.** Create a Gemini API key in [Google AI Studio](https://aistudio.google.com/apikey).

**2. Save it as a secret.** In your repo, go to **Settings > Secrets and variables > Actions > New repository secret**. Name it `LLM_API_KEY` and paste your key.

**3. Add the workflow.** Create `.github/workflows/ai-review.yml` with this:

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

Open a pull request, and the review appears as a comment.

## Options

| Input | Default | What it does |
|---|---|---|
| `api-key` | Required | Your Gemini API key, passed from a secret |
| `checks` | `bugs,security,performance,style` | What to look for. You can also add `tests`. |
| `model` | `gemini-3.8-flash` | Which Gemini model to use |
| `github-token` | Set automatically | Reads the pull request and posts the comment |

## Good to know

- Your code changes are sent to Google's Gemini API.
- AI reviews can be wrong, so check a suggestion before you apply it.
- If Gemini is busy, the action tries up to 5 times. If it still fails, re-run the job or set a different `model`.
- Pull requests from forks won't get a review, because GitHub doesn't share secrets with them.

## Tests and evaluation

- **Tests:** run `pip install -r requirements.txt pytest`, then `python -m pytest`. No Gemini key is needed.
- **Evaluation:** go to **Actions > Evaluate reviewer > Run workflow**. It reviews 20 samples with one planted problem each and 10 clean samples, then reports how many problems it caught and how many false alarms it raised.
