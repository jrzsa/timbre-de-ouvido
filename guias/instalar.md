**Português** · [English](en/install.md)

# Ligar o teclado na IA

Este caminho é para quem tem um **Mac** e um **Korg Krome**. Para os outros casos, use o [caminho da foto](pela-foto.md).

## Você precisa de

- O cabo USB do teclado, daqueles que levam dados. Alguns cabos só carregam bateria.
- Um destes programas: Claude Code, Codex ou Gemini CLI.
- Esta pasta no seu computador.

## Passo a passo

1. Ligue o teclado e o cabo.
2. No Krome, confira em **GLOBAL > MIDI** se **Enable Exclusive** está marcado. É ele que deixa o teclado conversar.
3. Aperte **PROG** no Krome.
4. Abra esta pasta na sua IA. Ela vai perguntar se pode usar a ponte chamada **teclado**. Aceite.
5. Escreva: *Leia o AGENTS.md e me ajude a mudar um som do meu teclado.*

Se o Mac disser que falta o Python, aceite a instalação que ele oferece. É da própria Apple.

## Se a sua IA não perguntar pela ponte

Peça para ela: *registre o servidor MCP desta pasta, ponte/servidor.py, com o nome teclado.* No Claude Code e no Codex, isso equivale a um destes comandos, rodado dentro da pasta:

```bash
claude mcp add teclado -- python3 "$PWD/ponte/servidor.py"
```

```bash
codex mcp add teclado -- python3 "$PWD/ponte/servidor.py"
```

Depois feche e abra a IA de novo.

## Se der errado

| O que aparece | O que fazer |
|---|---|
| "Nenhum teclado no cabo" | Troque o cabo ou a entrada USB. Ligue o teclado antes de perguntar |
| "O Krome não respondeu" | Confira o Enable Exclusive, saia da tela de edição e aperte PROG |
| "A memória está protegida" | No Krome, GLOBAL > P0 Basic Setup > System Preferences, desmarque Memory Protect |
| "O Mac bloqueou a conversa" | A IA tentou rodar a ponte como um comando comum. Registre como servidor MCP, como está acima |

## Onde ficam as cópias

Na pasta **Timbre de Ouvido**, dentro da sua pasta pessoal. Elas ficam fora do projeto de propósito, porque têm som de fábrica dentro. São suas, para voltar atrás. Não publique nem mande para ninguém.

A cópia leva os Programs e as Combis. Ela **não** leva drum kits, sequências nem os ajustes do GLOBAL. Para esses, use o Media Save do próprio teclado.
