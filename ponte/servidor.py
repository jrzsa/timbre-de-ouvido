#!/usr/bin/env python3
"""A ponte: um servidor MCP pequeno, que a sua IA liga sozinha quando precisa falar com o teclado.

Não instala nada, não usa internet e não fica rodando depois que a IA fecha.
Entende as IAs que falam a versão nova do MCP (2026-07-28) e as anteriores.
"""
import json
import subprocess
import sys
from pathlib import Path

ACOES = Path(__file__).resolve().with_name('acoes.py')
NOVA = '2026-07-28'
ANTIGAS = ['2025-11-25', '2025-06-18', '2025-03-26', '2024-11-05']
QUEM = {'name': 'timbre-de-ouvido', 'version': '0.1.0'}
CHAVE = 'io.modelcontextprotocol/'

COMO_USAR = """Você é a ponte entre uma pessoa que toca e o teclado dela. Fale simples, em português, sem termo técnico sem explicar.
Ordem de trabalho: achar, copiar (uma vez por dia de trabalho), ler, ouvir quantas vezes precisar, e gravar só no fim.
Quem decide se o som está bom é o ouvido da pessoa. Você não ouve: pergunte, mude pouca coisa por vez e ofereça comparar antes e depois.
gravar e voltar têm duas etapas. A primeira devolve um plano e não grava. Mostre o plano, espere a pessoa dizer que pode, e só então mande o código. Nunca mande o código na mesma resposta em que recebeu o plano.
Se uma ferramenta devolver "ok": false, conte o motivo com as palavras dela e pare."""


def _obj(props=None, **k):
    return {'type': 'object', 'properties': props or {}, 'additionalProperties': False, **k}


TIPO = {'type': 'string', 'enum': ['program', 'combi'], 'description': 'program é um som; combi é uma combinação de sons.'}
FERRAMENTAS = [
    {'name': 'achar', 'title': 'Achar o teclado', 'inputSchema': _obj(),
     'description': 'Mostra que teclado está no cabo USB e se a ponte já sabe conversar com ele. Não muda nada.',
     'annotations': {'readOnlyHint': True, 'openWorldHint': False}},
    {'name': 'copiar', 'title': 'Copiar todos os sons', 'inputSchema': _obj(),
     'description': 'Faz uma cópia de segurança de todos os sons e combinações do teclado neste computador. Não muda nada no teclado.',
     'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': False}},
    {'name': 'ler', 'title': 'Ler um som', 'annotations': {'readOnlyHint': True, 'openWorldHint': False},
     'description': 'Lê um som e devolve os ajustes com nome. Sem nada, lê o que está na tela. Também lista os nomes de um banco ou procura um som pelo nome na última cópia.',
     'inputSchema': _obj({'posicao': {'type': 'string', 'description': '"tela" ou banco e número, ex.: A046'}, 'tipo': TIPO,
                          'banco': {'type': 'string', 'description': 'Lista os nomes de um banco, ex.: F'},
                          'procurar': {'type': 'string', 'description': 'Procura pelo nome na última cópia, ex.: strings'},
                          'explicar': {'type': 'boolean', 'description': 'Traz junto o que cada ajuste muda no ouvido'},
                          'completo': {'type': 'boolean', 'description': 'Mostra também as camadas e partes desligadas'}})},
    {'name': 'ouvir', 'title': 'Ouvir uma mudança', 'annotations': {'readOnlyHint': False, 'destructiveHint': False, 'openWorldHint': False},
     'description': 'Põe um som mudado na tela do teclado para a pessoa tocar e ouvir. Não guarda na memória. Cada chamada continua de onde a anterior parou; use base com uma posição para começar de outro som.',
     'inputSchema': _obj({'mudancas': {'type': 'object', 'description': 'Ajustes com os nomes que a ferramenta ler mostra, ex.: {"camada1.filtro.corte": 60}'},
                          'base': {'type': 'string', 'description': '"tela" ou a posição do som de partida, ex.: A046'},
                          'receita': {'type': 'string', 'description': 'Caminho de um arquivo de receita'},
                          'comparar': {'type': 'string', 'enum': ['antes', 'depois'], 'description': 'Toca o som de antes ou o mudado, para comparar'}})},
    {'name': 'gravar', 'title': 'Gravar no teclado', 'annotations': {'readOnlyHint': False, 'destructiveHint': True, 'openWorldHint': False},
     'description': 'Guarda na memória do teclado o som que está na tela, por cima do que estiver na posição. Primeira chamada, com posicao: só devolve o plano e um código. Segunda chamada, com o código: grava. Só mande o código depois que a pessoa vir o plano e disser que pode.',
     'inputSchema': _obj({'posicao': {'type': 'string', 'description': 'Onde guardar, ex.: F100'}, 'nome': {'type': 'string', 'description': 'Nome do som, até 24 letras'},
                          'codigo': {'type': 'string', 'description': 'Código do plano, depois do sim da pessoa'}})},
    {'name': 'voltar', 'title': 'Voltar ao que era', 'annotations': {'readOnlyHint': False, 'destructiveHint': True, 'openWorldHint': False},
     'description': 'Traz de volta o som que estava numa posição. Sem nada, mostra o que dá para voltar. Com posicao, devolve o plano e um código. Com o código, depois do sim da pessoa, grava.',
     'inputSchema': _obj({'posicao': {'type': 'string', 'description': 'Que posição voltar, ex.: F100'}, 'tipo': TIPO,
                          'copia': {'type': 'string', 'description': 'Nome de uma cópia completa, se não for a última gravação'},
                          'codigo': {'type': 'string', 'description': 'Código do plano, depois do sim da pessoa'}})},
]
NOMES = {f['name'] for f in FERRAMENTAS}


def chama(nome, args):
    """Cada pedido roda num processo novo: assim o teclado ligado depois da IA também aparece."""
    try:
        r = subprocess.run([sys.executable, str(ACOES), nome, '-'], input=json.dumps(args), capture_output=True,
                           text=True, encoding='utf-8', timeout=240)
        dados = json.loads(r.stdout)
        erro = r.returncode != 0
    except subprocess.TimeoutExpired:
        dados, erro = {'ok': False, 'motivo': 'O teclado demorou demais para responder. Desligue e ligue o cabo e confira a posição antes de repetir.'}, True
    except ValueError:
        sys.stderr.write(r.stderr)
        fim = (r.stderr.strip().splitlines() or ['sem detalhe'])[-1]
        dados, erro = {'ok': False, 'motivo': f'A ponte tropeçou: {fim}. Se foi durante uma gravação, use ler para conferir a posição.'}, True
    return {'content': [{'type': 'text', 'text': json.dumps(dados, ensure_ascii=False, indent=1)}], 'isError': erro}


def atende(msg):
    """Recebe uma mensagem e devolve a resposta, ou None quando não há o que responder."""
    if not isinstance(msg, dict) or not isinstance(msg.get('method'), str):
        return {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32600, 'message': 'Invalid Request'}}
    if 'id' not in msg:
        return None
    metodo, p = msg['method'], msg.get('params') or {}

    def erro(codigo, texto, **dados):
        return {'jsonrpc': '2.0', 'id': msg['id'], 'error': {'code': codigo, 'message': texto, **({'data': dados} if dados else {})}}

    versao = (p.get('_meta') or {}).get(CHAVE + 'protocolVersion')
    if versao is not None and versao != NOVA:
        return erro(-32022, 'Unsupported protocol version', supported=[NOVA] + ANTIGAS, requested=versao)
    novo = versao == NOVA
    capa = {'resultType': 'complete'} if novo else {}
    guarda = {'ttlMs': 3600000, 'cacheScope': 'public'} if novo else {}

    if metodo == 'initialize':
        v = p.get('protocolVersion')
        r = {'protocolVersion': v if v in ANTIGAS else ANTIGAS[0], 'capabilities': {'tools': {}}, 'serverInfo': QUEM, 'instructions': COMO_USAR}
    elif metodo == 'server/discover':
        if not novo:
            return erro(-32602, 'Missing _meta ' + CHAVE + 'protocolVersion')
        r = {**capa, 'supportedVersions': [NOVA], 'capabilities': {'tools': {}}, 'instructions': COMO_USAR, '_meta': {CHAVE + 'serverInfo': QUEM}, **guarda}
    elif metodo == 'ping':
        r = capa
    elif metodo == 'tools/list':
        r = {**capa, 'tools': FERRAMENTAS, **guarda}
    elif metodo == 'tools/call':
        if p.get('name') not in NOMES:
            return erro(-32602, f'Unknown tool: {p.get("name")}')
        r = {**capa, **chama(p['name'], p.get('arguments') or {})}
    else:
        return erro(-32601, 'Method not found')
    return {'jsonrpc': '2.0', 'id': msg['id'], 'result': r}


def main():
    sys.stdin.reconfigure(encoding='utf-8')
    sys.stdout.reconfigure(encoding='utf-8')
    for linha in sys.stdin:
        if not linha.strip():
            continue
        try:
            r = atende(json.loads(linha))
        except json.JSONDecodeError:
            r = {'jsonrpc': '2.0', 'id': None, 'error': {'code': -32700, 'message': 'Parse error'}}
        if r is not None:
            sys.stdout.write(json.dumps(r, ensure_ascii=False) + '\n')
            sys.stdout.flush()


if __name__ == '__main__':
    main()
