"""Roda tudo: python3 testes/testa_tudo.py

Os testes falam só com o Krome de mentira. Mesmo com um teclado de verdade ligado,
nada é enviado para ele.
"""
import contextlib
import json
import os
import platform
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(RAIZ / 'ponte'), str(RAIZ / 'portas/korg-krome')]
import porta  # noqa: E402
import servidor  # noqa: E402
from krome_simulado import inventa  # noqa: E402
from mapa import ErroDoMapa  # noqa: E402

META = {'_meta': {'io.modelcontextprotocol/protocolVersion': '2026-07-28', 'io.modelcontextprotocol/clientCapabilities': {}}}


class Mapa(unittest.TestCase):
    def test_ida_e_volta(self):
        som = inventa(0, 5, 100)
        self.assertEqual(porta.desempacota(porta.empacota(som)), som)
        novo = porta.MAPA.muda('program', som, {'nome': 'Órgão da Praça', 'camada2.filtro.corte': 40, 'camada1.afinacao': -7, 'eq.agudo': -6, 'camada2.lado': 90, 'camada1.desligada': True})
        self.assertEqual(porta.MAPA.nome('program', novo), 'Orgao da Praca')
        self.assertEqual(porta.MAPA.diferenca('program', som, novo), {
            'nome': ['Som inventado F100', 'Orgao da Praca'], 'camada2.filtro.corte': [80, 40], 'camada1.afinacao': [0, -7],
            'eq.agudo': [0, -6], 'camada2.lado': [64, 90], 'camada1.desligada': [False, True]})

    def test_recusa_o_que_nao_pode(self):
        som = inventa(0, 0, 0)
        for ruim in ({'camada1.filtro.corte': 100}, {'camada1.filtro.corte': '40'}, {'camada1.filtro.corte': True}, {'camada1.brilho': 1},
                     {'camada1.onda.numero': 3}, {'nome': 'x' * 25}, {'nome': ''}, {'camada1.filtro.tipo': 'qualquer'}):
            with self.assertRaises(ErroDoMapa, msg=ruim):
                porta.MAPA.muda('program', som, ruim)

    def test_mapa_bem_formado(self):
        for tipo, t in porta.MAPA.tipos.items():
            for cid, x in t['campos'].items():
                self.assertLess(x['pos'], t['tamanho'], cid)
                self.assertTrue(x['explica'], cid)

    def test_receitas(self):
        for arq in (RAIZ / 'receitas/korg-krome').glob('*.json'):
            r = json.loads(arq.read_text(encoding='utf-8'))
            self.assertEqual((r['formato'], r['teclado']), ('timbre-de-ouvido/receita/1', 'korg-krome'), arq)
            self.assertTrue(r['base']['nome'] and r['por_que'] and r['autor'], arq)
            porta.MAPA.muda(r['tipo'], bytes(porta.MAPA.tipos[r['tipo']]['tamanho']), {'nome': r['nome'], **r['mudancas']})


class Conversa(unittest.TestCase):
    """As IAs novas e as antigas precisam conseguir ligar a ponte."""

    def pede(self, metodo, **p):
        return servidor.atende({'jsonrpc': '2.0', 'id': 1, 'method': metodo, 'params': p})

    def test_nova(self):
        r = self.pede('server/discover', **META)['result']
        self.assertEqual((r['resultType'], r['supportedVersions'], r['cacheScope']), ('complete', ['2026-07-28'], 'public'))
        r = self.pede('tools/list', **META)['result']
        self.assertEqual([f['name'] for f in r['tools']], ['achar', 'copiar', 'ler', 'ouvir', 'gravar', 'voltar'])
        self.assertIn('ttlMs', r)

    def test_antiga(self):
        r = self.pede('initialize', protocolVersion='2025-06-18', capabilities={}, clientInfo={'name': 'x', 'version': '1'})['result']
        self.assertEqual(r['protocolVersion'], '2025-06-18')
        self.assertNotIn('resultType', self.pede('tools/list')['result'])
        self.assertIsNone(servidor.atende({'jsonrpc': '2.0', 'method': 'notifications/initialized'}))

    def test_erros(self):
        self.assertEqual(self.pede('tools/list', _meta={'io.modelcontextprotocol/protocolVersion': '1900-01-01'})['error']['code'], -32022)
        self.assertEqual(self.pede('tools/call', name='apagar_tudo')['error']['code'], -32602)
        self.assertEqual(self.pede('inventado')['error']['code'], -32601)


class ComTecladoDeMentira(unittest.TestCase):
    def setUp(self):
        self.pasta = tempfile.TemporaryDirectory()
        self.k = subprocess.Popen([sys.executable, str(RAIZ / 'testes/krome_simulado.py'), 'rede'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.env = {**os.environ, 'TIMBRE_DE_OUVIDO_SIMULADO': self.k.stdout.readline().strip(), 'TIMBRE_DE_OUVIDO_CASA': self.pasta.name}
        self.s = subprocess.Popen([sys.executable, str(RAIZ / 'ponte/servidor.py')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=self.env)

    def tearDown(self):
        self.krome('fim')
        self.s.stdin.close()
        for p in (self.k, self.s):
            p.wait(10)
            p.stdout.close()
        self.k.stdin.close()
        self.pasta.cleanup()

    def krome(self, cmd):
        self.k.stdin.write(cmd + '\n')
        self.k.stdin.flush()
        return '' if cmd == 'fim' else self.k.stdout.readline().strip()

    def memoria(self, t, b, i):
        return bytes.fromhex(self.krome(f'mostra {t} {b} {i}'))

    def usa(self, qual, erro=False, **args):
        self.s.stdin.write(json.dumps({'jsonrpc': '2.0', 'id': 7, 'method': 'tools/call', 'params': {'name': qual, 'arguments': args, **META}}) + '\n')
        self.s.stdin.flush()
        r = json.loads(self.s.stdout.readline())['result']
        d = json.loads(r['content'][0]['text'])
        self.assertEqual(r['isError'], erro, d)
        return d

    def test_do_comeco_ao_fim(self):
        a = self.usa('achar')['conectados'][0]
        self.assertEqual((a['modelo'], a['sistema'], a['pronto'], a['tela_agora']), ('Korg Krome 61', '1.0.4', True, 'PROG'))
        c = self.usa('copiar')
        self.assertEqual(c['sons_copiados'], 1280)
        self.assertEqual(self.usa('ler', procurar='inventado F005')['quantos'], 1)
        self.assertEqual(self.usa('ler', posicao='f5')['nome'], 'Som inventado F005')
        self.assertEqual(self.usa('ler', banco='B')['nomes'][3], 'B003 Som inventado B003')

        original, vizinho = self.memoria(0, 'F', 5), self.memoria(0, 'F', 6)
        r = self.usa('ouvir', base='A007', mudancas={'camada1.filtro.corte': 40})
        self.assertEqual(r['mudou_agora'], {'camada1.filtro.corte': [80, 40]})
        r = self.usa('ouvir', mudancas={'eq.grave': 6})
        self.assertIn('cuidado', r)
        self.assertEqual(set(r['mudou_desde_o_comeco']), {'camada1.filtro.corte', 'eq.grave'})
        self.assertEqual(self.memoria(0, 'A', 7), inventa(0, 0, 7), 'ouvir não pode gravar')

        self.usa('ouvir', comparar='antes')
        self.assertIn('som de antes', self.usa('gravar', erro=True, posicao='F005')['motivo'])
        self.usa('ouvir', comparar='depois')

        plano = self.usa('gravar', posicao='F005', nome='Pad da Praça')
        self.assertEqual((plano['plano']['sai'], plano['plano']['entra']), ('Som inventado F005', 'Pad da Praca'))
        self.assertEqual(len(plano['plano']['combis_que_mudam']), 4)
        self.assertEqual(self.memoria(0, 'F', 5), original, 'o plano não pode gravar')

        g = self.usa('gravar', codigo=plano['codigo'])
        self.assertTrue(g['ok'])
        som = porta.MAPA.le('program', self.memoria(0, 'F', 5))
        self.assertEqual((som['camada1.filtro.corte'], som['eq.grave']), (40, 6))
        self.assertEqual(self.memoria(0, 'F', 6), vizinho)
        self.assertIn('não vale mais', self.usa('gravar', erro=True, codigo=plano['codigo'])['motivo'])

        rec = json.loads(Path(g['receita']).read_text(encoding='utf-8'))
        self.assertEqual((rec['base'], rec['mudancas']), ({'posicao': 'A007', 'nome': 'Som inventado A007'}, {'camada1.filtro.corte': 40, 'eq.grave': 6}))
        self.assertNotIn('atencao', rec)
        self.krome('tela 0 C 9')
        self.assertEqual(self.usa('ouvir', receita=g['receita'])['nome'], 'Pad da Praca')

        self.assertEqual(self.usa('voltar')['gravacoes'][0]['posicao'], 'F005')
        plano = self.usa('voltar', posicao='F005')
        self.assertEqual(plano['plano']['entra'], 'Som inventado F005')
        self.assertTrue(self.usa('voltar', codigo=plano['codigo'])['ok'])
        self.assertEqual(porta.compara('program', self.memoria(0, 'F', 5), original), [])
        copia = Path(c['pasta']).name
        self.assertIn('já está', self.usa('voltar', posicao='F005', copia=copia)['recado'])

    def test_combi(self):
        self.krome('modo 0')
        r = self.usa('ouvir', mudancas={'parte1.volume': 90, 'nome': 'Combi Nova'})
        self.assertEqual(r['mudou_agora']['parte1.volume'], [0, 90])
        plano = self.usa('gravar', posicao='D127')
        self.assertTrue(self.usa('gravar', codigo=plano['codigo'])['ok'])
        self.assertEqual(self.memoria(1, 'D', 127)[841], 90)

    def test_para_quando_deve(self):
        self.krome('protege 1')
        self.assertIn('protegida', self.usa('gravar', erro=True, posicao='F010')['motivo'])
        self.krome('protege 0')
        self.krome('modo 4')
        self.assertIn('SEQ', self.usa('ouvir', erro=True, mudancas={'eq.agudo': 1})['motivo'])
        self.krome('modo 2')
        self.assertIn('não existe', self.usa('gravar', erro=True, posicao='G001')['motivo'])
        self.assertIn('inválido', self.usa('gravar', erro=True, codigo='../../x')['motivo'])

        plano = self.usa('gravar', posicao='F010')
        self.krome('tela 0 B 1')  # a pessoa trocou de som no teclado depois do plano
        self.assertIn('tela mudou', self.usa('gravar', erro=True, codigo=plano['codigo'])['motivo'])
        self.assertEqual(self.memoria(0, 'F', 10), inventa(0, 5, 10))

        plano = self.usa('gravar', posicao='F010')
        self.krome('quebra 1')  # o teclado guardou errado: a conferência precisa pegar
        self.assertIn('ficou diferente', self.usa('gravar', erro=True, codigo=plano['codigo'])['motivo'])
        plano = self.usa('voltar', posicao='F010')
        self.assertTrue(self.usa('voltar', codigo=plano['codigo'])['ok'])
        self.assertEqual(porta.compara('program', self.memoria(0, 'F', 10), inventa(0, 5, 10)), [])

    def test_resposta_perdida(self):
        """Aconteceu no Krome de verdade em 26/12/2026: um banco, no meio da cópia, ficou sem resposta."""
        self.krome(f'cala {0x72}')
        self.assertEqual(self.usa('copiar')['sons_copiados'], 1280)
        self.usa('ouvir', mudancas={'eq.agudo': -4})
        plano = self.usa('gravar', posicao='F020')
        self.krome(f'cala {0x77}')  # gravou, mas a confirmação não chegou: vale o que está na memória
        self.assertTrue(self.usa('gravar', codigo=plano['codigo'])['ok'])
        self.assertEqual(porta.MAPA.valor('program', self.memoria(0, 'F', 20), 'eq.agudo'), -4)

    def test_receita_de_outro_som(self):
        r = {'formato': 'timbre-de-ouvido/receita/1', 'nome': 'X', 'teclado': 'korg-krome', 'tipo': 'program', 'base': {'posicao': 'A001', 'nome': 'Outro Som'}, 'mudancas': {}}
        arq = Path(self.pasta.name) / 'x.json'
        arq.write_text(json.dumps(r))
        self.assertIn('no seu teclado está', self.usa('ouvir', erro=True, receita=str(arq))['motivo'])

    def test_cabo_solto(self):
        self.s.stdin.close()
        self.s.wait(10)
        self.s.stdout.close()
        env = {**self.env, 'TIMBRE_DE_OUVIDO_SIMULADO': '1'}  # ninguém atende nesta porta
        self.s = subprocess.Popen([sys.executable, str(RAIZ / 'ponte/servidor.py')], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True, env=env)
        self.assertIn('Nenhum teclado', self.usa('achar')['recado'])
        self.assertIn('Não achei um teclado', self.usa('copiar', erro=True)['motivo'])


@unittest.skipUnless(platform.system() == 'Darwin', 'só existe no Mac')
class CaboDoMac(unittest.TestCase):
    """O midi_mac.py de verdade, falando com portas MIDI virtuais."""

    @contextlib.contextmanager
    def krome_midi(self):
        from midi_mac import Cabo
        nome = f't{os.getpid()}'
        k = subprocess.Popen([sys.executable, str(RAIZ / 'testes/krome_simulado.py'), 'midi', nome], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        self.assertEqual(k.stdout.readline().strip(), 'midi')
        cabo = Cabo(vale=lambda n: n.endswith(f'(simulado {nome})'))
        try:
            yield cabo
        finally:
            cabo.fecha()
            k.stdin.close()
            k.wait(10)
            k.stdout.close()

    def test_ouvir_e_gravar(self):
        with self.krome_midi() as cabo:
            achado, = cabo.quem_esta_ai()
            self.assertEqual(porta.reconhece(achado['identidade'])['modelo'], 'Korg Krome 61')
            t = porta.Teclado(cabo, achado['saida'], achado['identidade'])
            self.assertEqual(t.tipo_na_tela(), 'program')
            som = porta.MAPA.muda('program', t.le('program', 'C', 9)[1], {'nome': 'Pelo cabo', 'eq.agudo': -12})
            t.poe_na_tela('program', som)
            t.guarda_a_tela('program', 'F', 127)
            self.assertEqual(porta.compara('program', t.le('program', 'F', 127)[1], som), [])

    def test_banco_inteiro(self):
        with self.krome_midi() as cabo:
            achado, = cabo.quem_esta_ai()
            t = porta.Teclado(cabo, achado['saida'], achado['identidade'])
            self.assertEqual(porta.MAPA.nome('program', t.le_banco('program', 'C')[1][127 * 1884:]), 'Som inventado C127')

    def test_uso_normal_ignora_teclado_de_mentira(self):
        from midi_mac import Cabo
        k = subprocess.Popen([sys.executable, str(RAIZ / 'testes/krome_simulado.py'), 'midi', 'x'], stdin=subprocess.PIPE, stdout=subprocess.PIPE, text=True)
        k.stdout.readline()
        cabo = Cabo()  # só lista as portas, não manda nada
        try:
            self.assertFalse([n for _, n in cabo.entradas + cabo.saidas if 'simulado' in n])
        finally:
            cabo.fecha()
            k.stdin.close()
            k.wait(10)
            k.stdout.close()


def todos():
    """Cada teste em um processo, vários ao mesmo tempo: quase todo o tempo é espera."""
    from concurrent.futures import ThreadPoolExecutor
    nomes = [t.id().split('.', 1)[1] for s in unittest.defaultTestLoader.loadTestsFromModule(sys.modules['__main__']) for t in s]
    roda = lambda n: (n, subprocess.run([sys.executable, __file__, n], capture_output=True, text=True, timeout=120))
    ruins = 0
    with ThreadPoolExecutor(6) as ex:
        for n, r in ex.map(roda, nomes):
            ruins += r.returncode != 0
            print(('ok     ' if r.returncode == 0 else 'FALHOU ') + n + (' (pulado)' if 'skipped' in r.stderr else ''))
            if r.returncode:
                print(r.stderr)
    print(f'\n{len(nomes) - ruins} de {len(nomes)} passaram.')
    return ruins


if __name__ == '__main__':
    sys.exit(bool(todos())) if len(sys.argv) == 1 else unittest.main(verbosity=2)
