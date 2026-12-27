# Timbre de Ouvido

**Projeto aberto para criar sons no seu teclado conversando com uma IA.**

Você já toca de ouvido. Agora dá para fazer timbre de ouvido também: você toca, ouve e decide, e a IA faz os ajustes.

Eu sou o Zé. Eu toco teclado, não sou programador e não sou engenheiro de som. Um dia pedi para uma IA me ajudar com os timbres do meu Korg Krome, contei num vídeo, e muita gente perguntou: "e no meu?". Este projeto é a resposta que eu consigo dar: abrir o que funcionou aqui, para cada um levar ao seu teclado.

## O que dá para fazer hoje

| Caminho | Precisa de | Situação |
|---|---|---|
| **Pela foto**: você mostra a tela, a IA diz o que girar | Celular e qualquer teclado que edite sons | Pronto para usar. O resultado depende do seu teclado e da foto |
| **Pelo cabo**: a IA lê, muda e grava no teclado | Mac, cabo USB e um teclado com porta | Só Korg Krome, por enquanto |

O caminho do cabo ainda não funciona no Windows. Se você sabe mexer com isso, [a gente quer muito a sua ajuda](CONTRIBUTING.md).

## Teclados

| Teclado | Pela foto | Pelo cabo |
|---|---|---|
| Korg Krome 61 | sim | [testado](portas/korg-krome/LEIA-ME.md) |
| Korg Krome 73 e 88 | sim | mesma família, ninguém testou ainda |
| O seu | [tente e conte como foi](guias/pela-foto.md) | [veja como abrir a porta](guias/abrir-uma-porta.md) |

## Por onde começar

**Só com o celular.** Abra o [guia da foto](guias/pela-foto.md), copie o pedido que está lá e mande para a sua IA junto com a foto da tela.

**Com o cabo, no Mac e com um Krome.** Baixe esta pasta (botão verde **Code**, depois **Download ZIP**), abra no Claude Code, no Codex ou no Gemini e escreva:

> Leia o AGENTS.md e me ajude a mudar um som do meu teclado.

A IA faz o resto e pergunta antes de gravar. O passo a passo está em [guias/instalar.md](guias/instalar.md).

## O que a ponte faz

A ponte é o programinha que liga a IA ao teclado. Ela tem seis botões:

1. **Achar** mostra que teclado está no cabo.
2. **Copiar** guarda todos os seus sons no computador, antes de qualquer coisa.
3. **Ler** mostra como um som foi montado, com nome para cada ajuste.
4. **Ouvir** põe a mudança na tela do teclado para você tocar. Não grava nada.
5. **Gravar** guarda o som onde você escolher. Antes, mostra o que sai, o que entra e que combinações usam aquele lugar, e espera o seu sim.
6. **Voltar** traz de volta o que estava ali.

Não instala nada, não usa internet e não fica rodando depois que você fecha a IA.

## Pode vender os sons que eu fizer?

Pode. O código, os mapas e as receitas daqui são livres para usar, mudar e vender, sem pedir e sem me pagar nada. O som que você criou é seu.

Só não dá para vender o que não é nosso: os sons de fábrica, as amostras e os manuais pertencem ao fabricante. Por isso a gente compartilha a **receita** (de que som partir e o que mudar), e não uma cópia do teclado. Antes de vender, leia também as regras da sua marca, porque elas mudam de uma para outra. Os detalhes estão em [guias/receitas.md](guias/receitas.md).

## Para quem não enxerga a tela

Pelo cabo, tudo o que a ponte lê do teclado vira texto na conversa, e texto um leitor de tela consegue falar. Ainda não testamos com quem usa leitor de tela no dia a dia, e essa é uma das ajudas mais importantes que este projeto pode receber. [Conte para a gente](CONTRIBUTING.md).

## Quer ajudar?

Tem lugar para quem só toca: testar e contar o que ouviu já ajuda muito. Veja [CONTRIBUTING.md](CONTRIBUTING.md).

---

*In English: Timbre de Ouvido lets an AI assistant read, edit, audition and store sounds on a keyboard over USB MIDI, through a small dependency-free MCP server. Korg Krome 61 on macOS only for now; reading, auditioning, storing and restoring Programs and Combis were tested on one unit. Apache 2.0. Contributions for other keyboards are welcome, in any language.*
