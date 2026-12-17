# Security policy

## Reporting a vulnerability

Please **don't open a public issue** for security problems. Instead use GitHub's private reporting: go to the **Security** tab of this repo and choose **Report a vulnerability**.

Please include what you found, how to reproduce it and what an attacker could do with it. You'll get a reply as soon as possible.

## Keeping your keys safe

- Put API keys only in your local `.env` file. It is git-ignored; never commit it.
- Never paste keys into issues, pull requests, screenshots or logs.
- If a key leaks, revoke it straight away on the provider's website and create a new one.
- Use `--mode private` when you want nothing to leave your computer.
- The web UI (`friday serve`) only listens on `127.0.0.1` and rejects requests from other hosts and websites. Don't expose it to the internet.
