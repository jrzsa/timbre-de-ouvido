"""Porta do Korg Krome: como este teclado lê, mostra e guarda um som pelo cabo.

A sequência de gravar (mandar para a tela, pedir para guardar, ler de volta) já tinha
funcionado num Krome 61, sistema 1.0.4, em dezembro de 2026, com os programas
que vieram antes desta ponte. O que foi testado desde então está no LEIA-ME.md.
"""
import time
from pathlib import Path

from cabo import ErroDoCabo
from mapa import Mapa

ID = 'korg-krome'
NOME = 'Korg Krome'
SITUACAO_61 = 'testado: achar, copiar, ler, ouvir, gravar e voltar, com Program e com Combi'
MAPA = Mapa(Path(__file__).with_name('mapa.json'))
TIPOS = {
    'program': {'n': 0, 'bancos': 'ABCDEF', 'modo': 2, 'botao': 'PROG', 'protege': 1, 'banco_inteiro': 15},
    'combi': {'n': 1, 'bancos': 'ABCD', 'modo': 0, 'botao': 'COMBI', 'protege': 2, 'banco_inteiro': 17},
}
POR_BANCO = 128
NAO_COPIA = 'drum kits, sequências do SEQ e ajustes do GLOBAL'
AVISO_AO_GUARDAR = 'O Krome guarda junto a posição em que os knobs estiverem na hora.'
MODOS = {0: 'COMBI', 1: 'COMBI, em edição', 2: 'PROG', 3: 'PROG, em edição', 4: 'SEQ', 6: 'GLOBAL', 7: 'MEDIA'}
RECUSAS = {1: 'o tamanho do som não bateu', 2: 'a memória está protegida', 3: 'a posição não existe',
           4: 'o teclado está em outro modo', 5: 'a memória encheu'}


def reconhece(identidade):
    """Recebe a resposta de 'quem é você?' e diz se é um Krome."""
    r = identidade
    if len(r) != 15 or r[5:8] != b'\x42\x15\x01' or r[9] != 0:
        return None
    e_61 = r[8] == 5
    return {'modelo': 'Korg Krome 61' if e_61 else f'Korg Krome (código de tamanho {r[8]})',
            'sistema': '.'.join(map(str, r[10:13])), 'canal': r[2] + 1,
            'situacao': SITUACAO_61 if e_61 else 'mesma família, mas ninguém testou este tamanho de teclado ainda'}


def empacota(d):
    """MIDI só leva números até 127: cada 7 bytes viram 8, com os bits altos na frente."""
    s = bytearray()
    for k in range(0, len(d), 7):
        b = d[k:k + 7]
        s.append(sum((v >> 7) << i for i, v in enumerate(b)))
        s.extend(v & 127 for v in b)
    return bytes(s)


def desempacota(d):
    return bytes(x | (d[k] >> j & 1) << 7 for k in range(0, len(d), 8) for j, x in enumerate(d[k + 1:k + 8]))


def compara(tipo, a, b):
    """Bytes diferentes que importam. Ao guardar um Program, o Krome troca a faixa dos knobs (864 a 927)."""
    return [k for k in range(len(a)) if a[k] != b[k] and not (tipo == 'program' and 864 <= k < 928)]


def usam(som_de_combi, banco, numero):
    """As partes desta Combi que tocam o Program dado."""
    d, b = som_de_combi, TIPOS['program']['bancos'].index(banco)
    return [n + 1 for n in range(16) if d[838 + 112 * n] >> 5 and (d[837 + 112 * n], d[836 + 112 * n]) == (b, numero)]


def abre_arquivo(tipo, dados):
    """Lê um .syx que a própria ponte salvou."""
    r = dados
    if r[:1] != b'\xf0' or r[3:7] != b'\x00\x01\x15\x73' or r[7] != TIPOS[tipo]['n'] or r[-1] != 0xF7:
        raise ErroDoCabo('Este arquivo não é uma cópia feita pela ponte.')
    return _confere_som(tipo, desempacota(r[12:-1]), 1)


def _confere_som(tipo, d, quantos):
    tam = MAPA.tipos[tipo]['tamanho']
    if len(d) != tam * quantos:
        raise ErroDoCabo(f'O som veio com tamanho diferente do esperado ({len(d)} bytes). Nada foi gravado.')
    for k in range(quantos):
        if not all(v == 0 or 32 <= v < 128 for v in d[k * tam:k * tam + 24]):
            raise ErroDoCabo('O som veio embaralhado. Desligue e ligue o cabo USB e tente de novo. Nada foi gravado.')
    return d


class Teclado:
    def __init__(self, cabo, saida, identidade):
        self.cabo, self.saida = cabo, saida
        self.h = bytes([0xF0, 0x42, 0x30 + identidade[2], 0x00, 0x01, 0x15])

    def _pede(self, params, espera, prazo=4, vezes=3):
        """Pergunta e espera. De vez em quando uma resposta se perde no caminho: ler de novo não muda nada, então insiste.
        O que muda o teclado usa vezes=1."""
        h, r = self.h, None
        for _ in range(vezes):
            r = self.cabo.troca(self.saida, h + bytes(params) + b'\xf7',
                                lambda x: x.startswith(h + bytes(espera)) or (x.startswith(h + b'\x24') and x[7]), prazo)
            if r:
                break
        if r is None:
            raise ErroDoCabo('O Krome não respondeu. Confira GLOBAL > MIDI > Enable Exclusive, feche a tela de edição e aperte PROG ou COMBI.')
        if r[6] == 0x24 and r[7]:
            raise ErroDoCabo(f'O Krome recusou: {RECUSAS.get(r[7], "código " + str(r[7]))}.')
        return r

    def estado(self):
        r = self._pede([0x12], [0x42])
        if len(r) != 13:
            raise ErroDoCabo('O Krome respondeu de um jeito que a ponte não conhece. Nada foi gravado.')
        return {'modo': r[7], 'tela': MODOS.get(r[7], str(r[7])),
                'protegido': {t: bool(r[10] & x['protege']) for t, x in TIPOS.items()}}

    def tipo_na_tela(self):
        e = self.estado()
        for t, x in TIPOS.items():
            if e['modo'] == x['modo']:
                return t
        raise ErroDoCabo(f'O Krome está em {e["tela"]}. Aperte PROG (para um som) ou COMBI (para uma combinação) e tente de novo.')

    def pronto_para_gravar(self, tipo):
        x, e = TIPOS[tipo], self.estado()
        if e['modo'] != x['modo']:
            raise ErroDoCabo(f'O Krome está em {e["tela"]}. Aperte {x["botao"]} e tente de novo. Nada foi gravado.')
        if e['protegido'][tipo]:
            raise ErroDoCabo(f'A memória de {tipo} está protegida. No Krome: GLOBAL > P0 Basic Setup > System Preferences, '
                             f'desmarque Memory Protect {tipo.capitalize()}. Nada foi gravado.')

    def le(self, tipo, banco, numero):
        """Devolve (mensagem original, som)."""
        t, b = TIPOS[tipo]['n'], TIPOS[tipo]['bancos'].index(banco)
        r = self._pede([0x72, t, b, 0, numero], [0x73, t, b, 0, numero])
        return r, _confere_som(tipo, desempacota(r[12:-1]), 1)

    def le_banco(self, tipo, banco):
        obj, b = TIPOS[tipo]['banco_inteiro'], TIPOS[tipo]['bancos'].index(banco)
        r = self._pede([0x72, obj, b, 0, 0], [0x73, obj, b], 8)
        return r, _confere_som(tipo, desempacota(r[12:-1]), POR_BANCO)

    def le_tela(self, tipo):
        """O som que está tocando agora, com o que foi mexido e ainda não foi guardado."""
        t = TIPOS[tipo]['n']
        r = self._pede([0x74, t], [0x75, t])
        if r[8] != 0:
            raise ErroDoCabo('Este Krome usa outra versão de dados, que ainda não testamos. Nada foi gravado.')
        return _confere_som(tipo, desempacota(r[9:-1]), 1)

    def poe_na_tela(self, tipo, som):
        """Troca o som que está tocando. Não guarda: escolher outro som no teclado desfaz."""
        self._pede([0x75, TIPOS[tipo]['n'], 0, *empacota(som)], [0x24, 0], 12, vezes=1)
        time.sleep(.5)
        if compara(tipo, som, self.le_tela(tipo)):
            raise ErroDoCabo('O som que ficou na tela do Krome não é igual ao que mandei. Nada foi guardado.')

    def guarda_a_tela(self, tipo, banco, numero):
        """Guarda na memória o que está na tela. É o único comando que grava, e nunca é repetido.
        Se só a confirmação se perder, não dá para saber por ela: quem chama lê a posição e confere."""
        h = self.h + b'\x24'
        r = self.cabo.troca(self.saida, self.h + bytes([0x77, TIPOS[tipo]['n'], TIPOS[tipo]['bancos'].index(banco), 0, numero, 0xF7]),
                            lambda x: x.startswith(h), 12)
        if r and r[7]:
            raise ErroDoCabo(f'O Krome recusou: {RECUSAS.get(r[7], "código " + str(r[7]))}. Nada foi gravado.')
        time.sleep(2.5)
