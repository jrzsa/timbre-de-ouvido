[Português](../instalar.md) · **English**

# Connect the keyboard to the AI

This path is for people with a **Mac** and a **Korg Krome**. For anything else, use the [photo path](from-a-photo.md).

## You need

- The keyboard's USB cable, the kind that carries data. Some cables only charge.
- One of these programs: Claude Code, Codex or Gemini CLI.
- This folder on your computer.

## Step by step

1. Turn on the keyboard and plug in the cable.
2. On the Krome, go to **GLOBAL > MIDI** and check that **Enable Exclusive** is on. That's what lets the keyboard talk.
3. Press **PROG** on the Krome.
4. Open this folder in your AI. It will ask if it can use the bridge, which is called **teclado** (keyboard). Say yes.
5. Type: *Read AGENTS.md and help me change a sound on my keyboard. Talk to me in English.*

If the Mac says Python is missing, accept the install it offers. It comes from Apple itself.

## If your AI doesn't ask about the bridge

Ask it: *register the MCP server in this folder, ponte/servidor.py, with the name teclado.* In Claude Code and Codex, that's the same as running one of these commands inside the folder:

```bash
claude mcp add teclado -- python3 "$PWD/ponte/servidor.py"
```

```bash
codex mcp add teclado -- python3 "$PWD/ponte/servidor.py"
```

Then close the AI and open it again.

## If something goes wrong

The bridge's messages are in Portuguese. Your AI translates them, and these are the most common ones:

| What you see | What to do |
|---|---|
| "Nenhum teclado no cabo" (no keyboard on the cable) | Try another cable or USB port. Turn the keyboard on before you ask |
| "O Krome não respondeu" (the Krome didn't answer) | Check Enable Exclusive, leave the edit screen and press PROG |
| "A memória está protegida" (the memory is protected) | On the Krome, GLOBAL > P0 Basic Setup > System Preferences, uncheck Memory Protect |
| "O Mac bloqueou a conversa" (the Mac blocked the conversation) | The AI tried to run the bridge as a regular command. Register it as an MCP server, as shown above |

## Where the copies are

In the **Timbre de Ouvido** folder, inside your home folder. They stay outside the project on purpose, because they have factory sounds inside. They're yours, for going back. Don't publish them or send them to anyone.

The copy has the Programs and the Combinations. It does **not** have drum kits, sequences or the GLOBAL settings. For those, use the keyboard's own Media Save.
