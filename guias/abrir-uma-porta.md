**Português** · [English](en/open-a-door.md)

# Abrir a porta de outro teclado

Porta é a parte que sabe conversar com um teclado. A do Krome está em `portas/korg-krome`. Cada modelo precisa da sua, e só quem tem o teclado na frente consegue testar. É aí que você entra.

Não precisa saber programar. Precisa do teclado, de um Mac, de uma IA que mexa em arquivos e de paciência para testar.

## O caminho, um degrau por vez

**1. O cartão de visita.** Ligue o teclado no cabo e peça para a IA usar a ferramenta **achar**. Se ele responder, aparece uma linha chamada `cartao_de_visita`. Mande essa linha num [pedido de porta](../CONTRIBUTING.md). Só isso já ajuda.

**2. O documento.** Procure no site do fabricante um arquivo chamado **MIDI Implementation**, **MIDI Reference** ou **Data List**. É nele que está a língua do teclado. Alguns modelos deixam mexer em tudo pelo cabo, outros quase nada, e é melhor descobrir isso agora. Não coloque o documento nesta pasta: ele é do fabricante.

**3. Ler.** Copie `portas/_molde` para `portas/marca-modelo` e entregue para a sua IA junto com o documento. Peça só a leitura. Nesta etapa a porta não pode ter nenhum comando que grave.

**4. Conferir.** Compare o que a ponte leu com o que aparece na tela do teclado, em pelo menos três sons bem diferentes. Mexa em um ajuste no painel, leia de novo e veja se foi ele que mudou.

**5. Ouvir.** Agora a porta pode mandar um som para a tela, sem guardar. Comece com o volume baixo.

**6. Gravar e voltar.** Só depois de ter uma cópia completa e de saber trazer um som de volta. Use uma posição que você não usa. Grave, leia de novo, compare, volte e compare outra vez.

Em cada degrau, escreva no `LEIA-ME.md` da porta o que você testou de verdade, em que modelo e em que versão do sistema. "Só li" é uma informação ótima. "Deve funcionar" não ajuda ninguém.

## Regras da casa

- A porta sempre lê antes de escrever e confere depois de gravar.
- Nenhum comando de atualizar sistema, formatar ou apagar tudo entra aqui, nem para teste.
- O mapa é escrito com as suas palavras, dizendo o que muda no ouvido.
- Nenhum som de fábrica, amostra ou manual vai junto.
