# Contributing to FRIDAY

Thanks for helping! FRIDAY aims to stay small, readable and dependency-free, so anyone can understand it in an afternoon.

## Set up

```bash
git clone https://github.com/dmp047-tech/Friday.git
cd Friday
pip install -e .
python -m unittest discover -s tests -t .
```

You don't need any API keys to run the tests: they use fake providers.

## Good things to work on

- Look for issues labelled **good first issue**.
- New providers (Mistral, Groq, DeepSeek, OpenRouter...) go in `friday/providers.py` and need one line in `build_providers()`.
- Better routing rules go in `friday/router.py`.

## Rules of the road

1. **No new required dependencies.** Optional extras are fine if they are truly optional.
2. **Add a test** for every behaviour change in `tests/`.
3. **Never commit keys.** Use `.env`, which is git-ignored.
4. Keep pull requests focused: one change per PR, with a short description of why.

## Reporting bugs

Open an issue with the **Bug report** template. Include your OS, Python version, the command you ran and the error (with any keys removed).
