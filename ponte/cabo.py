"""O que todo cabo tem em comum: perguntar, esperar a resposta certa e saber quem está do outro lado.

Cada sistema tem o seu arquivo. Hoje existe midi_mac.py. Quem quiser fazer o do Windows
cria midi_windows.py com uma classe Cabo igual, que preencha self.saidas e self.entradas,
ponha cada mensagem recebida em self.fila e saiba mandar (manda) e fechar (fecha).
"""
import os
import platform
import queue
import sys
import time
from pathlib import Path

PERGUNTA_QUEM_E = bytes.fromhex('f07e7f0601f7')  # pergunta padrão do MIDI: "quem é você?"


class ErroDoCabo(RuntimeError):
    pass


class CaboBase:
    def __init__(self):
        self.fila = queue.Queue()  # (número da entrada, mensagem inteira)
        self.partes = {}
        self.entradas, self.saidas = [], []  # listas de (endereço, nome)
        self.ultima_origem = 0

    def manda(self, saida, msg):
        raise NotImplementedError

    def fecha(self):
        raise NotImplementedError

    def junta(self, origem, dados):
        """Mensagens longas chegam em pedaços: monta do F0 ao F7 e só então entrega."""
        parte = self.partes.setdefault(origem, bytearray())
        for v in dados:
            if v == 0xF0:
                parte.clear()
                parte.append(v)
            elif v == 0xF7 and parte:
                parte.append(v)
                self.fila.put((origem, bytes(parte)))
                parte.clear()
            elif v < 128 and parte:
                parte.append(v)
            elif 128 <= v < 0xF0:
                parte.clear()

    def troca(self, saida, msg, serve, prazo):
        """Manda msg e devolve a primeira resposta em que serve(resposta) é verdadeiro, ou None."""
        while not self.fila.empty():
            self.fila.get_nowait()
        self.manda(saida, msg)
        fim = time.monotonic() + prazo
        while True:
            try:
                origem, r = self.fila.get(timeout=max(0, fim - time.monotonic()))
            except queue.Empty:
                return None
            if serve(r):
                self.ultima_origem = origem
                time.sleep(.06)
                return r

    def quem_esta_ai(self, prazo=2):
        """Pergunta em cada saída quem está do outro lado. Só pergunta, não muda nada."""
        return [{'saida': ponta, 'nome': nome,
                 'identidade': self.troca(ponta, PERGUNTA_QUEM_E, lambda r: r[:2] == b'\xf0\x7e' and r[3:5] == b'\x06\x02', prazo)}
                for ponta, nome in self.saidas]


def abre():
    if os.environ.get('TIMBRE_DE_OUVIDO_SIMULADO'):  # só os testes usam: fala com o teclado de mentira e nunca com um de verdade
        sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'testes'))
        from krome_simulado import CaboDeMentira
        return CaboDeMentira(int(os.environ['TIMBRE_DE_OUVIDO_SIMULADO']))
    if platform.system() == 'Darwin':
        from midi_mac import Cabo
        return Cabo()
    raise ErroDoCabo('Por enquanto a ponte só funciona no Mac. Aqui, use o caminho da foto: guias/pela-foto.md.')
