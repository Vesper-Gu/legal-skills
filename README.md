# Codex Skills

Personal Codex and agent skills exported from local development.

## Included Skills

- `resume-cn-internet`
- `podcast-notes`
- `safeai-us-privacy-expert`
- `security-compliance-cn-data`
- `prospectus-data-compliance`

## Moved to Standalone Repos

- `css-quant-analysis` → [Vesper-Gu/css-quant-analysis](https://github.com/Vesper-Gu/css-quant-analysis)

## Layout

```text
skills/<skill-name>/SKILL.md
```

Some skills include supporting `references/`, `agents/`, or `scripts/` directories.

## Restore Locally

Copy a skill directory into one of the local skill roots:

```bash
cp -R skills/<skill-name> ~/.codex/skills/
```

For project or agent-specific skills, copy it into the relevant `.agents/skills/` directory instead.
