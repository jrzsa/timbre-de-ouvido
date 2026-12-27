[Português](../receitas.md) · **English**

# Recipes

A recipe says which sound to start from and what to change in it. It's like a cooking recipe: the cake doesn't come with it. That way we share the work without copying the manufacturer's sound.

```json
{
 "formato": "timbre-de-ouvido/receita/1",
 "nome": "Soft EP",
 "autor": "Your name",
 "teclado": "korg-krome",
 "tipo": "program",
 "base": { "posicao": "A046", "nome": "E.Piano Mark I Line" },
 "mudancas": { "camada1.filtro.corte": 58, "eq.agudo": 4 },
 "por_que": "What you wanted to hear and where this sound works."
}
```

Keep the names on the left exactly as they are, because the bridge reads them. What you write on the right, like the sound's name and the reason, can be in English:

| Field | What goes there |
|---|---|
| `nome` | the name of your sound |
| `autor` | your name |
| `teclado` | which keyboard, the same name as its folder in `portas` |
| `tipo` | `program` or `combi` |
| `base` | the sound you start from: `posicao` is the slot, `nome` is its name on the screen |
| `mudancas` | what changes, setting by setting. Your AI finds the names with `ler` (read) |
| `por_que` | why: what you wanted to hear and where it works |

To try one, ask your AI: *let me hear the recipe receitas/korg-krome/ep-macio.json*. It plays without saving.

When you save a sound through the bridge, its recipe is saved by itself in the **Timbre de Ouvido > receitas** folder. Fill in your name and the **por_que**.

## From your keyboard to another one

The numbers from one keyboard don't work on another. What carries over is the **por_que**. Someone with a different model gives the recipe to their AI and asks: *build a sound with this idea on mine*. So write down what you heard, and not only the numbers.

## Selling

- **What's yours:** the sound you created and its recipe. You can sell it, give it away or keep it.
- **What's everyone's:** the recipes, the maps and the code in this folder. You can use them in a paid product under the Apache 2.0 license, which asks you to keep the license notice when you pass along files from here.
- **What's the manufacturer's:** factory sounds, samples and manuals. Don't sell or publish copies.

A recipe you **send here** becomes free for everyone to use and sell. If you want to sell it exclusively, don't send it here.

This is one musician explaining it to another, not legal advice. Each brand has its own rules, and it's worth reading yours before you sell.
