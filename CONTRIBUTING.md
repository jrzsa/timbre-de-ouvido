**Português** · [English](CONTRIBUTING.en.md)

# Como ajudar

Este projeto é de quem toca. Você não precisa saber programar para fazer diferença aqui.

Pode escrever em português ou em inglês.

## Se você toca

- **Teste e conte.** Abra uma conversa em **Issues > Testei no meu teclado**. Diga o modelo, o que pediu, o que ouviu e o que deu errado. O que deu errado vale tanto quanto o que deu certo.
- **Mande uma receita.** Um som que funcionou no seu palco, com o porquê. Veja [guias/receitas.md](guias/receitas.md).
- **Peça uma porta.** Em **Issues > Quero o meu teclado aqui**. Se conseguir o cartão de visita, melhor ainda.
- **Se você usa leitor de tela**, conte o que travou. A gente quer que funcione para você também.

## Se você programa

- **Windows.** A ponte só fala com o Mac. Falta um `ponte/midi_windows.py` igual ao `midi_mac.py`, sem instalar nada, se der.
- **Outra porta.** Siga [guias/abrir-uma-porta.md](guias/abrir-uma-porta.md).
- **Rode os testes** antes de mandar: `python3 testes/testa_tudo.py`. Eles usam um teclado de mentira e nunca encostam no seu.
- A ponte usa só o que já vem no Python. Quanto menos coisa para instalar, mais gente consegue usar.

## O que não entra

- Som de fábrica, amostra, cópia de banco (`.syx`, `.pcg`) ou manual de fabricante.
- Som de outra pessoa sem autorização.
- Porta que grava sem ler antes e conferir depois.

## Licença do que você manda

O que você manda para cá entra com a mesma licença do projeto, a Apache 2.0: qualquer pessoa pode usar e vender. Mande só o que é seu. O seu nome fica na receita ou na porta que você fez.

## Conversa

Aqui tem quem começou ontem e quem programa há vinte anos. Pergunta simples é bem-vinda. Trate todo mundo como você trataria um colega de banda.
