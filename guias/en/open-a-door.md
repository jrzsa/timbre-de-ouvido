[Português](../abrir-uma-porta.md) · **English**

# Open the door to another keyboard

A door is the part that knows how to talk to one keyboard. The Krome's is in `portas/korg-krome` (*porta* means door). Each model needs its own, and only someone with that keyboard in front of them can test it. That's where you come in.

You don't need to know how to code. You need the keyboard, a Mac, an AI that can work with files, and the patience to test.

## The way there, one step at a time

**1. The calling card.** Plug the keyboard in and ask your AI to use the **find** tool (`achar`). If the keyboard answers, you'll see a line called `cartao_de_visita`. Send that line in a [door request](../../CONTRIBUTING.en.md). That alone already helps.

**2. The document.** Look on the manufacturer's site for a file called **MIDI Implementation**, **MIDI Reference** or **Data List**. That's where the keyboard's language is written down. Some models let you change everything over the cable, others almost nothing, and it's better to find out now. Don't put the document in this folder: it belongs to the manufacturer.

**3. Read.** Copy `portas/_molde` to `portas/brand-model` and give it to your AI together with the document. Ask for reading only. At this stage, the door can't have any command that saves.

**4. Check.** Compare what the bridge read with what the keyboard shows on its screen, on at least three very different sounds. Move one setting on the panel, read it again and see if that's the one that changed.

**5. Listen.** Now the door can send a sound to the screen, without storing it. Start with the volume low.

**6. Save and go back.** Only after you have a full copy and you know how to bring a sound back. Use a slot you don't use. Save, read it again, compare, go back and compare once more.

At each step, write down in the door's `LEIA-ME.md` or `README.en.md` what you really tested, on which model and on which system version. "I only read it" is great information. "It should work" doesn't help anyone. There's an English template in [portas/_molde/README.en.md](../../portas/_molde/README.en.md).

## House rules

- The door always reads before it writes and checks after it saves.
- No command that updates the system, formats or erases everything goes in here, not even for testing.
- Write the map in your own words, saying what changes to the ear. English is fine for the descriptions. The setting names follow the ones in the Krome map.
- No factory sound, sample or manual comes along.
