"""Molde de porta. Copie a pasta _molde para portas/marca-modelo e preencha.

Veja portas/korg-krome/porta.py, que está completa. Comece só pela leitura:
deixe poe_na_tela e guarda_a_tela recusando, como estão aqui, até o degrau 5 do
guias/abrir-uma-porta.md.
"""
from pathlib import Path

from cabo import ErroDoCabo
from mapa import Mapa

ID = 'marca-modelo'
NOME = 'Marca Modelo'
MAPA = Mapa(Path(__file__).with_name('mapa.json'))
# Cada tipo de som do teclado: que bancos ele tem e que botão a pessoa aperta para chegar nele.
TIPOS = {'program': {'bancos': 'ABCD', 'botao': 'VOICE'}}
POR_BANCO = 128
NAO_COPIA = 'diga aqui o que a cópia não leva'
AVISO_AO_GUARDAR = ''


def reconhece(identidade):
    """Recebe a resposta de 'quem é você?' e devolve None se não for este teclado."""
    return None  # {'modelo': ..., 'sistema': ..., 'canal': ..., 'situacao': 'só leitura, em teste'}


def desempacota(dados):
    """Desfaz o jeito que este teclado usa para mandar o som pelo MIDI."""
    raise NotImplementedError


def compara(tipo, a, b):
    """Posições em que dois sons são diferentes. Ignore só o que você provou que o teclado muda sozinho."""
    return [k for k in range(len(a)) if a[k] != b[k]]


def usam(som_de_combi, banco, numero):
    """Que partes de uma combinação usam o som dado. Se o teclado não tem combinação, devolva []."""
    return []


def abre_arquivo(tipo, dados):
    """Lê de volta um arquivo salvo pela cópia."""
    raise NotImplementedError


class Teclado:
    def __init__(self, cabo, saida, identidade):
        self.cabo, self.saida = cabo, saida

    def estado(self):
        """{'tela': o que está aberto agora no teclado}"""
        raise NotImplementedError

    def tipo_na_tela(self):
        raise NotImplementedError

    def le(self, tipo, banco, numero):
        """(mensagem original, som)"""
        raise NotImplementedError

    def le_banco(self, tipo, banco):
        """(mensagem original, todos os sons do banco, um depois do outro)"""
        raise NotImplementedError

    def le_tela(self, tipo):
        raise NotImplementedError

    def pronto_para_gravar(self, tipo):
        raise ErroDoCabo('Esta porta ainda só lê. Nada foi gravado.')

    def poe_na_tela(self, tipo, som):
        raise ErroDoCabo('Esta porta ainda só lê. Nada foi mudado.')

    def guarda_a_tela(self, tipo, banco, numero):
        raise ErroDoCabo('Esta porta ainda só lê. Nada foi gravado.')
