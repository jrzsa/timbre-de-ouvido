[Português](README.md) · **English**

# Timbre de Ouvido

**An open project for creating sounds on your keyboard by talking to an AI.**

In Portuguese, *tocar de ouvido* means to play by ear, and *timbre* is the sound itself. You already play by ear. Now you can make sounds by ear too: you play, listen and decide, and the AI makes the adjustments.

I'm Zé. I play keyboard, I'm not a programmer and I'm not a sound engineer. One day I asked an AI to help me with the sounds on my Korg Krome. I told the story in a video, and a lot of people asked: "what about mine?" This project is the best answer I can give: open up what worked here, so each person can take it to their own keyboard.

## What you can do today

| Path | You need | Status |
|---|---|---|
| **From a photo**: you show the screen, the AI tells you what to turn | A phone and any keyboard that lets you edit sounds | Ready to use. The result depends on your keyboard and on the photo |
| **Over the cable**: the AI reads, changes and saves on the keyboard | A Mac, a USB cable and a keyboard that has a door | Korg Krome only, for now |

The cable path doesn't work on Windows yet. If you know your way around that, [we'd really love your help](CONTRIBUTING.en.md).

## Keyboards

| Keyboard | From a photo | Over the cable |
|---|---|---|
| Korg Krome 61 | yes | [tested](portas/korg-krome/README.en.md) |
| Korg Krome 73 and 88 | yes | same family, nobody has tested it yet |
| Yours | [try it and tell us how it went](guias/en/from-a-photo.md) | [see how to open the door](guias/en/open-a-door.md) |

## Where to start

**With just your phone.** Open the [photo guide](guias/en/from-a-photo.md), copy the request you'll find there and send it to your AI along with a photo of the screen.

**With the cable, on a Mac and with a Krome.** Download this folder ([direct link to the ZIP](https://github.com/jrzsa/timbre-de-ouvido/archive/refs/heads/main.zip), or the green **Code** button on the [project's home page](https://github.com/jrzsa/timbre-de-ouvido)), open it in Claude Code, Codex or Gemini and type:

> Read AGENTS.md and help me change a sound on my keyboard. Talk to me in English.

The AI takes it from there and asks before saving anything. Step by step: [guias/en/install.md](guias/en/install.md).

## What the bridge does

The bridge is the small program that connects the AI to the keyboard. It has six buttons. Their names are in Portuguese, and your AI knows what each one does:

1. **Find** (`achar`) shows which keyboard is on the cable.
2. **Copy** (`copiar`) keeps your sounds on the computer, before anything else. On the Krome, that's the Programs and Combis.
3. **Read** (`ler`) shows how a sound is built, with a name for each setting.
4. **Listen** (`ouvir`) puts the change on the keyboard's screen for you to play. It doesn't save anything.
5. **Save** (`gravar`) stores the sound where you choose. First it shows what goes out, what comes in and which Combinations use that slot, and it waits for your yes.
6. **Go back** (`voltar`) brings back what was there.

It installs nothing, doesn't use the internet and doesn't keep running after you close the AI.

## Can I sell the sounds I make?

Yes. The code, the maps and the recipes here are free to use, change and sell, without asking and without paying me anything. The sound you created is yours.

What you can't sell is what isn't ours: factory sounds, samples and manuals belong to the manufacturer. That's why we share the **recipe** (which sound to start from and what to change), and not a copy of the keyboard. Before you sell, read your brand's own rules too, because they change from one to another. Details in [guias/en/recipes.md](guias/en/recipes.md).

## If you can't see the screen

Over the cable, everything the bridge reads from the keyboard becomes text in the conversation, and a screen reader can speak text. We haven't tested it yet with someone who uses a screen reader every day, and that's one of the most important ways to help this project. [Tell us how it goes](CONTRIBUTING.en.md).

## Want to help?

There's room for people who only play: testing and telling us what you heard already helps a lot. You can write in English. See [CONTRIBUTING.en.md](CONTRIBUTING.en.md).

---

*For developers: a small dependency-free MCP server in Python that reads, edits, auditions and stores sounds over USB MIDI (SysEx). Korg Krome 61 on macOS only for now. Reading, auditioning, storing and restoring Programs and Combis were tested on one unit. Folder names, tool names and code are in Portuguese. License: Apache 2.0.*
