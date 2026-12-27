"""Um Krome de mentira, para testar a ponte sem encostar em teclado nenhum.

Responde como o Krome 61 responde, mas os sons aqui dentro são inventados: não há
nenhum som de fábrica. Tem dois jeitos de ligar:
    krome_simulado.py rede       ligação interna, funciona em qualquer sistema
    krome_simulado.py midi NOME  portas MIDI virtuais do Mac, para testar o midi_mac.py
O Mac cala uma porta virtual depois de uns 2 segundos de tráfego pesado, então o jeito
midi serve só para conversas curtas. Um teclado de verdade não tem esse limite.
Comandos pela entrada: modo N, protege N, tela tipo banco numero, mostra tipo banco numero, quebra N, cala N, fim.
"""
import socket
import sys
import threading
from pathlib import Path

sys.path[:0] = [str(Path(__file__).resolve().parents[1] / 'ponte'), str(Path(__file__).resolve().parents[1] / 'portas/korg-krome')]
from cabo import CaboBase  # noqa: E402
from porta import desempacota, empacota  # noqa: E402

TAM = (1884, 2628)
H = bytes.fromhex('f04230000115')


def inventa(t, b, i):
    d = bytearray(TAM[t])
    d[:24] = f'{"Som" if t == 0 else "Combi"} inventado {"ABCDEF"[b]}{i:03}'.encode().ljust(24)
    if t == 0:
        d[836], d[612], d[856] = 1, 127, 99
        for o in (1004, 1444):
            d[o], d[o + 211], d[o + 320], d[o + 389] = 1, 80, 100, 64
            d[o + 340:o + 348] = bytes([0, 0, 99, 40, 99, 40, 99, 30])
        d[932] = d[933] = 127
        d[1003] = b * 40 + i % 7  # um byte que o mapa não conhece, com bit alto às vezes
    elif i == 0:
        d[836:839] = bytes([5, 5, 1 << 5])  # a Combi 000 de cada banco usa o Program F005
    return bytes(d)


class Krome:
    def __init__(self):
        self.mem = {(t, b, i): inventa(t, b, i) for t, bs in ((0, 6), (1, 4)) for b in range(bs) for i in range(128)}
        self.tela = {0: self.mem[0, 0, 0], 1: self.mem[1, 0, 0]}
        self.modo, self.protege, self.quebra, self.cala = 2, 0, 0, 0

    def responde(self, r):
        resposta = self._responde(r)
        if self.cala and r[6:7] == bytes([self.cala]):  # a resposta se perde no caminho, uma vez
            self.cala = 0
            return None
        return resposta

    def _responde(self, r):
        if r == bytes.fromhex('f07e7f0601f7'):
            return bytes.fromhex('f07e000602421501050001000400f7')
        if not r.startswith(H):
            return None
        ok, recusa = H + b'\x24\x00\xf7', lambda n: H + bytes([0x24, n, 0xF7])
        f, p = r[6], r[7:-1]
        if f == 0x12:
            return H + bytes([0x42, self.modo, 0, 2, self.protege, 0, 0xF7])
        if f == 0x72:
            t = {0: 0, 1: 1, 15: 0, 17: 1}[p[0]]
            d = b''.join(self.mem[t, p[1], i] for i in range(128)) if p[0] > 1 else self.mem[t, p[1], p[3]]
            return H + bytes([0x73, p[0], p[1], 0, p[3], 0]) + empacota(d) + b'\xf7'
        if f == 0x74:
            return H + bytes([0x75, p[0], 0]) + empacota(self.tela[p[0]]) + b'\xf7'
        if f == 0x75:
            d = desempacota(p[2:])
            if len(d) != TAM[p[0]]:
                return recusa(1)
            if self.modo != (2, 0)[p[0]]:
                return recusa(4)
            self.tela[p[0]] = d
            return ok
        if f == 0x77:
            if self.protege & (1, 2)[p[0]]:
                return recusa(2)
            d = bytearray(self.tela[p[0]])
            if p[0] == 0:
                d[878] = (d[878] + 7) % 100  # o Krome guarda junto a posição dos knobs
            if self.quebra:
                d[1300] ^= 1
                self.quebra -= 1
            self.mem[p[0], p[1], p[3]] = bytes(d)
            return ok
        return recusa(40)


class CaboDeMentira(CaboBase):
    """O outro lado da ligação interna: é o que a ponte usa durante os testes."""

    def __init__(self, porta):
        super().__init__()
        self.saidas = self.entradas = []
        try:
            self.s = socket.create_connection(('127.0.0.1', porta), 2)
            self.s.settimeout(None)  # o Krome fica quieto uns segundos enquanto guarda um som
        except OSError:
            self.s = None  # como um cabo solto
            return
        self.saidas = self.entradas = [(1, 'KROME (simulado)')]
        threading.Thread(target=self._escuta, daemon=True).start()

    def _escuta(self):
        while True:
            try:
                dados = self.s.recv(4096)
            except OSError:
                return
            if not dados:
                return
            self.junta(1, dados)

    def manda(self, saida, msg):
        self.s.sendall(msg)

    def fecha(self):
        if self.s:
            self.s.close()


def liga_rede(k):
    srv = socket.create_server(('127.0.0.1', 0))

    def atende():
        while True:
            s, _ = srv.accept()
            junta = CaboBase()
            try:
                while dados := s.recv(4096):
                    junta.junta(1, dados)
                    while not junta.fila.empty():
                        s.sendall(k.responde(junta.fila.get()[1]) or b'')
            except OSError:
                pass  # a ponte desligou primeiro, como quem puxa o cabo
            s.close()

    threading.Thread(target=atende, daemon=True).start()
    return srv.getsockname()[1]


def liga_midi(k, nome):
    import ctypes as c
    import struct
    from midi_mac import Cabo, P, U, UTF8
    ajuda = Cabo(vale=lambda n: False)  # reaproveita a leitura de pacotes, sem se ligar a nada
    m = ajuda.m
    texto = lambda t: P(m.CFStringCreateWithCString(None, t.encode(), UTF8))
    fonte, destino = U(), U()
    k.guarda = cb = c.CFUNCTYPE(None, P, P, P)(ajuda._recebe)
    assert not m.MIDISourceCreate(ajuda.cliente, texto(f'KROME KEYBOARD (simulado {nome})'), c.byref(fonte))
    assert not m.MIDIDestinationCreate(ajuda.cliente, texto(f'KROME SOUND (simulado {nome})'), cb, None, c.byref(destino))

    def atende():
        while True:
            r = k.responde(ajuda.fila.get()[1]) or b''
            for i in range(0, len(r), 1024):
                p = r[i:i + 1024]
                buf = c.create_string_buffer(len(p) + 32)
                buf[:14] = struct.pack('<IQH', 1, 0, len(p))
                buf[14:14 + len(p)] = p
                m.MIDIReceived(fonte, buf)

    threading.Thread(target=atende, daemon=True).start()
    return 'midi'


def main():
    k = Krome()
    print(liga_midi(k, sys.argv[2]) if sys.argv[1] == 'midi' else liga_rede(k), flush=True)
    for linha in sys.stdin:
        q = linha.split()
        if q[0] == 'fim':
            break
        if q[0] == 'tela':
            k.tela[int(q[1])] = k.mem[int(q[1]), 'ABCDEF'.index(q[2]), int(q[3])]
        elif q[0] == 'mostra':
            print(k.mem[int(q[1]), 'ABCDEF'.index(q[2]), int(q[3])].hex(), flush=True)
            continue
        elif q[0] in ('modo', 'protege', 'quebra', 'cala'):
            setattr(k, q[0], int(q[1]))
        print('ok', flush=True)


if __name__ == '__main__':
    main()
