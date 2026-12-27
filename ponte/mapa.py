"""O mapa: traduz o som guardado no teclado (bytes) em nomes que a gente entende, e de volta.

Cada teclado tem o seu em portas/<teclado>/mapa.json. Um campo do mapa diz:
  id       nome curto usado nas receitas, ex.: camada1.filtro.corte
  explica  o que muda no ouvido, em português de gente
  pos      em que byte do som ele mora
  tipo     num (0 a 255), sinal (-128 a 127), sinal16 (dois bytes, com sinal), num16, opcoes, chave (liga/desliga)
  bits     [primeiro bit, quantos bits], quando o campo divide o byte com outro
  min/max  limites aceitos
  opcoes   lista de nomes, quando o valor é uma escolha
  so_leitura  true quando ainda não testamos mudar
"""
import json
import unicodedata


class ErroDoMapa(ValueError):
    pass


class Mapa:
    def __init__(self, arquivo):
        self.tipos = {}
        for tipo, t in json.loads(arquivo.read_text(encoding='utf-8'))['tipos'].items():
            campos = {x['id']: x for x in t['campos']}
            for rep in t.get('repete', []):
                for n in range(rep['vezes']):
                    for x in rep['campos']:
                        y = dict(x, id=f'{rep["prefixo"]}{n + 1}.{x["id"]}', pos=x['pos'] + n * rep['passo'])
                        campos[y['id']] = y
            self.tipos[tipo] = {'tamanho': t['tamanho'], 'nome': t['nome'], 'campos': campos}

    def campo(self, tipo, cid):
        campos = self.tipos[tipo]['campos']
        if cid not in campos:
            fim = cid.split('.')[-1]
            perto = [k for k in campos if fim in k][:6]
            raise ErroDoMapa(f'Não conheço o ajuste "{cid}".' + (f' Parecidos: {", ".join(perto)}.' if perto else ' Use a ferramenta ler para ver os nomes.'))
        return campos[cid]

    @staticmethod
    def _cru(x, d):
        if x['tipo'] in ('sinal16', 'num16'):
            return int.from_bytes(d[x['pos']:x['pos'] + 2], 'little', signed=x['tipo'] == 'sinal16')
        v = d[x['pos']]
        if 'bits' in x:
            ini, n = x['bits']
            v = v >> ini & (1 << n) - 1
        return v - 256 if x['tipo'] == 'sinal' and v > 127 else v

    def valor(self, tipo, d, cid):
        x = self.campo(tipo, cid)
        v = self._cru(x, d)
        if x['tipo'] == 'chave':
            return bool(v) != bool(x.get('invertida'))
        if x['tipo'] == 'opcoes':
            return x['opcoes'][v] if v < len(x['opcoes']) and x['opcoes'][v] else v
        return v

    def nome(self, tipo, d):
        ini, n = self.tipos[tipo]['nome']
        return bytes(d[ini:ini + n]).decode('ascii', 'replace').strip(' \0')

    def le(self, tipo, d):
        return {cid: self.valor(tipo, d, cid) for cid in self.tipos[tipo]['campos']}

    def muda(self, tipo, d, mudancas):
        """Devolve uma cópia do som com as mudanças. Recusa nome errado ou valor fora do limite."""
        d = bytearray(d)
        for cid, v in mudancas.items():
            if cid == 'nome':
                ini, n = self.tipos[tipo]['nome']
                d[ini:ini + n] = limpa_nome(v, n).encode('ascii').ljust(n)
                continue
            x = self.campo(tipo, cid)
            if x.get('so_leitura'):
                raise ErroDoMapa(f'"{cid}" só dá para ler por enquanto. Para trocar a onda, comece de um som que já use a onda que você quer.')
            if x['tipo'] == 'chave':
                if not isinstance(v, bool):
                    raise ErroDoMapa(f'"{cid}" aceita só true ou false.')
                cru = int(v != bool(x.get('invertida')))
            elif x['tipo'] == 'opcoes':
                if v not in [o for o in x['opcoes'] if o]:
                    raise ErroDoMapa(f'"{cid}" aceita: {", ".join(o for o in x["opcoes"] if o)}.')
                cru = x['opcoes'].index(v)
            else:
                if isinstance(v, bool) or not isinstance(v, int) or not x['min'] <= v <= x['max']:
                    raise ErroDoMapa(f'"{cid}" vai de {x["min"]} a {x["max"]}, em número inteiro. Recebi {v!r}.')
                cru = v
            if x['tipo'] in ('sinal16', 'num16'):
                d[x['pos']:x['pos'] + 2] = cru.to_bytes(2, 'little', signed=x['tipo'] == 'sinal16')
            elif 'bits' in x:
                ini, n = x['bits']
                mascara = (1 << n) - 1 << ini
                d[x['pos']] = d[x['pos']] & ~mascara & 255 | cru << ini
            else:
                d[x['pos']] = cru & 255
        return bytes(d)

    def diferenca(self, tipo, a, b):
        """O que mudou de a para b: {id: [antes, depois]}."""
        va, vb = self.le(tipo, a), self.le(tipo, b)
        dif = {k: [va[k], vb[k]] for k in va if va[k] != vb[k]}
        if self.nome(tipo, a) != self.nome(tipo, b):
            dif['nome'] = [self.nome(tipo, a), self.nome(tipo, b)]
        return dif


def limpa_nome(texto, n):
    """O visor do teclado não tem acento: tira o acento e confere o tamanho."""
    s = unicodedata.normalize('NFKD', str(texto)).encode('ascii', 'ignore').decode().strip()
    if not s or len(s) > n or any(not 32 <= ord(ch) < 127 for ch in s):
        raise ErroDoMapa(f'O nome do som precisa ter de 1 a {n} letras. "{texto}" não coube.')
    return s
