[Português](CONTRIBUTING.md) · **English**

# How to help

This project belongs to people who play. You don't need to know how to code to make a difference here.

**You can write in English or in Portuguese**, in issues, in recipes and in pull requests. Don't worry about perfect grammar. The code and folder names are in Portuguese, and there's a small dictionary at the end of this page.

## If you play

- **Test it and tell us.** Open **[Issues > I tested it on my keyboard](https://github.com/jrzsa/timbre-de-ouvido/issues/new?template=en-i-tested-it.yml)**. Say which model you have, what you asked for, what you heard and what went wrong. What went wrong is worth as much as what went right.
- **Send a recipe.** A sound that worked on your stage, and why. See [guias/en/recipes.md](guias/en/recipes.md).
- **Ask for a door.** In **[Issues > I want my keyboard here](https://github.com/jrzsa/timbre-de-ouvido/issues/new?template=en-i-want-my-keyboard.yml)**. If you can get its calling card, even better.
- **If you use a screen reader**, tell us where you got stuck. We want this to work for you too.

## If you code

- **Windows.** The bridge only talks to the Mac. We need a `ponte/midi_windows.py` that matches `midi_mac.py`, with nothing to install, if possible.
- **Another door.** Follow [guias/en/open-a-door.md](guias/en/open-a-door.md).
- **Run the tests** before you send anything: `python3 testes/testa_tudo.py`. They use a simulated keyboard and never touch yours.
- The bridge only uses what already comes with Python. The less there is to install, the more people can use it.
- Comments and commit messages in English are fine. Keep the existing Portuguese names in the code and in the maps, so everything still fits together.

## What we don't accept

- Factory sounds, samples, bank dumps (`.syx`, `.pcg`) or manufacturer manuals.
- Someone else's sound without permission.
- A door that saves without reading first and checking afterwards.

## License for what you send

What you send here comes in under the same license as the project, Apache 2.0: anyone can use it and sell it. Only send what's yours. Your name stays on the recipe or the door you made.

## Conversation

Some people here started yesterday and others have been coding for twenty years. Simple questions are welcome. Treat everyone the way you'd treat a bandmate.

## Small dictionary

| In the project | In English |
|---|---|
| `ponte` | bridge: the program that connects the AI to the keyboard |
| `porta`, `portas` | door, doors: the part that knows how to talk to one keyboard model |
| `mapa.json` | map: the name of each setting and where it lives in the keyboard's memory |
| `receitas` | recipes |
| `guias` | guides |
| `testes` | tests |
| `cartao_de_visita` | calling card: how the keyboard introduces itself over the cable |
| `achar`, `copiar`, `ler`, `ouvir`, `gravar`, `voltar` | find, copy, read, listen, save, go back |
| `LEIA-ME.md` | README |
