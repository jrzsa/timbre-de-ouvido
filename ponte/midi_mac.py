"""O cabo no Mac: conversa com o teclado pela USB usando só o que já vem no Python e no macOS."""
import ctypes as c
import platform
import struct
import time

from cabo import CaboBase, ErroDoCabo

P, U = c.c_void_p, c.c_uint32
UTF8 = 0x8000100


def _confere(codigo):
    if codigo == -10833:
        raise ErroDoCabo('O Mac bloqueou a conversa com o teclado: esta IA está rodando num espaço fechado. '
                         'Ligue a ponte como servidor MCP (veja guias/instalar.md).')
    if codigo:
        raise ErroDoCabo(f'O Mac recusou a conexão MIDI (código {codigo}). Desligue e ligue o cabo USB e tente de novo.')


class Cabo(CaboBase):
    """Escuta todas as entradas do Mac e fala com uma saída por vez."""

    def __init__(self, vale=lambda nome: '(simulado' not in nome):
        super().__init__()
        self.vale = vale
        self.m = m = c.CDLL('/System/Library/Frameworks/CoreMIDI.framework/CoreMIDI')
        m.CFStringCreateWithCString.restype = P
        self.cliente, self.porta_e, self.porta_s = U(), U(), U()
        titulo = P(m.CFStringCreateWithCString(None, b'Timbre de Ouvido', UTF8))
        _confere(m.MIDIClientCreate(titulo, None, None, c.byref(self.cliente)))
        self._cb = c.CFUNCTYPE(None, P, P, P)(self._recebe)  # guardado aqui para o Python não apagar
        _confere(m.MIDIInputPortCreate(self.cliente, titulo, self._cb, None, c.byref(self.porta_e)))
        _confere(m.MIDIOutputPortCreate(self.cliente, titulo, c.byref(self.porta_s)))
        self.entradas = self._lista('Source')
        self.saidas = self._lista('Destination')
        for k, (ponta, _) in enumerate(self.entradas):
            _confere(m.MIDIPortConnectSource(self.porta_e, ponta, P(k + 1)))
        time.sleep(.25)

    def fecha(self):
        self.m.MIDIClientDispose(self.cliente)

    def _lista(self, tipo):
        m, achadas = self.m, []
        for i in range(getattr(m, f'MIDIGetNumberOf{tipo}s')()):
            ponta, texto = getattr(m, 'MIDIGet' + tipo)(i), P()
            if m.MIDIObjectGetStringProperty(ponta, P.in_dll(m, 'kMIDIPropertyDisplayName'), c.byref(texto)):
                continue
            buf = c.create_string_buffer(512)
            m.CFStringGetCString(texto, buf, len(buf), UTF8)
            m.CFRelease(texto)
            nome = buf.value.decode(errors='replace')
            if self.vale(nome):
                achadas.append((ponta, nome))
        return achadas

    def _recebe(self, lista, _porta, origem):
        b = lista + 4
        for _ in range(U.from_address(lista).value):
            n = c.c_uint16.from_address(b + 8).value
            self.junta(origem or 0, c.string_at(b + 10, n))
            b += 10 + n
            if platform.machine() == 'arm64':
                b = (b + 3) & ~3

    def manda(self, saida, msg):
        if len(msg) > 65000:
            raise ErroDoCabo('Mensagem grande demais para mandar de uma vez.')
        buf = c.create_string_buffer(len(msg) + 32)
        buf[:14] = struct.pack('<IQH', 1, 0, len(msg))
        buf[14:14 + len(msg)] = msg
        _confere(self.m.MIDISend(self.porta_s, saida, buf))
