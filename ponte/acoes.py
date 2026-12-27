"""Os seis botões: achar, copiar, ler, ouvir, gravar e voltar.

O servidor.py chama este arquivo uma vez por pedido. Também dá para chamar direto:
    python3 ponte/acoes.py ler '{"posicao": "A000"}'
"""
import hashlib
import importlib.util
import json
import os
import re
import secrets
import shutil
import sys
import time
from pathlib import Path

AQUI = Path(__file__).resolve().parent
RAIZ = AQUI.parent
sys.path.insert(0, str(AQUI))
from cabo import ErroDoCabo, abre  # noqa: E402
from mapa import ErroDoMapa, limpa_nome  # noqa: E402

# As cópias têm som de fábrica dentro. Por isso moram fora da pasta do projeto: não vão parar no GitHub.
CASA = Path(os.environ.get('TIMBRE_DE_OUVIDO_CASA') or Path.home() / 'Timbre de Ouvido')
PLANO_VALE = 30 * 60
FABRICAS = {0x42: 'Korg', 0x41: 'Roland', 0x43: 'Yamaha', 0x44: 'Casio', 0x40: 'Kawai', 0x47: 'Akai'}


class Aviso(RuntimeError):
    """Algo que a pessoa resolve. A mensagem vai direto para ela."""


def portas():
    achadas = {}
    for arq in sorted((RAIZ / 'portas').glob('[!_]*/porta.py')):
        spec = importlib.util.spec_from_file_location('porta_' + re.sub(r'\W', '_', arq.parent.name), arq)
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
        achadas[mod.ID] = mod
    return achadas


# ---------- arquivos ----------

def _grava(arq, conteudo):
    arq.parent.mkdir(parents=True, exist_ok=True)
    if isinstance(conteudo, bytes):
        arq.write_bytes(conteudo)
    else:
        arq.write_text(conteudo if isinstance(conteudo, str) else json.dumps(conteudo, ensure_ascii=False, indent=1), encoding='utf-8')


def _json(arq, falta=None):
    return json.loads(arq.read_text(encoding='utf-8')) if arq.exists() else falta


def _pasta_nova(base):
    nome = time.strftime('%Y-%m-%d-%H%M%S')
    p, n = base / nome, 1
    while p.exists():
        n += 1
        p = base / f'{nome}-{n}'
    p.mkdir(parents=True)
    return p


def _ultima_copia(porta):
    prontas = sorted((CASA / 'copias' / porta.ID).glob('*/copia.json'))
    return prontas[-1].parent if prontas else None


def _sons_da_copia(porta, pasta, tipo, banco):
    r = (pasta / f'{tipo}-{banco}.syx').read_bytes()
    d, tam = porta.desempacota(r[12:-1]), porta.MAPA.tipos[tipo]['tamanho']
    return [d[i * tam:(i + 1) * tam] for i in range(porta.POR_BANCO)]


def _posicao(porta, tipo, texto):
    m = re.fullmatch(r'\s*([A-Za-z])[\s:-]?(\d{1,3})\s*', str(texto))
    bancos = porta.TIPOS[tipo]['bancos']
    if not m or m[1].upper() not in bancos or int(m[2]) >= porta.POR_BANCO:
        raise Aviso(f'Posição "{texto}" não existe. Use banco e número, de {bancos[0]}000 a {bancos[-1]}{porta.POR_BANCO - 1:03}.')
    return m[1].upper(), int(m[2])


def _rotulo(b, n):
    return f'{b}{n:03}'


def _quando(pasta):
    a, m, d, h = pasta.name.split('-')[:4]
    return f'{d}/{m}/{a} às {h[:2]}:{h[2:4]}'


# ---------- conexão ----------

class Ligacao:
    """Abre o cabo, acha um teclado conhecido e fecha no fim."""

    def __enter__(self):
        self.cabo = abre()
        try:
            conhecidos, todas = [], portas()
            for x in self.cabo.quem_esta_ai():
                for p in todas.values():
                    if x['identidade'] and p.reconhece(x['identidade']):
                        conhecidos.append((p, x))
            if not conhecidos:
                raise Aviso('Não achei um teclado que a ponte conheça. Ligue o teclado, confira o cabo USB e use a ferramenta achar para ver o que está conectado.')
            if len(conhecidos) > 1:
                raise Aviso('Achei mais de um teclado conhecido. Deixe só um ligado, para não haver risco de gravar no errado.')
            self.porta, x = conhecidos[0]
            self.info = self.porta.reconhece(x['identidade'])
            self.t = self.porta.Teclado(self.cabo, x['saida'], x['identidade'])
            return self
        except BaseException:
            self.cabo.fecha()
            raise

    def __exit__(self, *_):
        self.cabo.fecha()


def _estado_arq(porta):
    return CASA / '.estado' / porta.ID / 'ouvir.json'


# ---------- os seis botões ----------

def achar(_):
    todas, cabo = portas(), abre()
    try:
        achados = []
        for x in cabo.quem_esta_ai():
            r, item = x['identidade'], {'porta_usb': x['nome']}
            dona = next((p for p in todas.values() if r and p.reconhece(r)), None)
            if dona:
                item.update(dona.reconhece(r), porta=dona.ID, pronto=True)
                item['tela_agora'] = dona.Teclado(cabo, x['saida'], r).estado()['tela']
            elif r:
                item.update(pronto=False, fabricante=FABRICAS.get(r[5], 'não sei'), cartao_de_visita=r.hex(' '),
                            recado='O teclado respondeu, mas ainda não tem porta. Este cartão de visita é o primeiro passo para criar uma: veja guias/abrir-uma-porta.md.')
            else:
                item.update(pronto=False, recado='Está no cabo, mas não disse quem é. Pode ser uma interface de áudio ou um teclado que não responde a essa pergunta.')
            achados.append(item)
        return {'conectados': achados, 'modelos_que_a_ponte_conhece': [p.NOME for p in todas.values()],
                **({} if achados else {'recado': 'Nenhum teclado no cabo. Ligue o teclado, use o cabo USB que leva dados (alguns só carregam) e tente de novo. Sem cabo, dá para usar o caminho da foto: guias/pela-foto.md.'})}
    finally:
        cabo.fecha()


def _copia(l):
    pasta = _pasta_nova(CASA / 'copias' / l.porta.ID)
    try:
        return _copia_em(l, pasta)
    except BaseException:
        shutil.rmtree(pasta)  # cópia pela metade engana: melhor não deixar
        raise


def _copia_em(l, pasta):
    p, nomes, resumo = l.porta, [], {}
    for tipo, x in p.TIPOS.items():
        tam = p.MAPA.tipos[tipo]['tamanho']
        for b in x['bancos']:
            r, d = l.t.le_banco(tipo, b)
            _grava(pasta / f'{tipo}-{b}.syx', r)
            resumo[f'{tipo}-{b}'] = hashlib.sha256(r).hexdigest()
            nomes += [f'{tipo} {_rotulo(b, i)}  {p.MAPA.nome(tipo, d[i * tam:])}' for i in range(p.POR_BANCO)]
    _grava(pasta / 'nomes.txt', '\n'.join(nomes) + '\n')
    _grava(pasta / 'copia.json', {'teclado': l.info, 'arquivos': resumo})  # por último: só existe se deu tudo certo
    return pasta, len(nomes)


def copiar(_):
    with Ligacao() as l:
        pasta, n = _copia(l)
        return {'ok': True, 'sons_copiados': n, 'pasta': str(pasta), 'nao_entram_na_copia': l.porta.NAO_COPIA,
                'recado': 'Cópia feita e nada mudou no teclado. Ela tem sons de fábrica dentro: é sua, para voltar atrás, e não para passar adiante.'}


def _so_uma_porta():
    p = [x for x in portas().values() if _ultima_copia(x)]
    if len(p) != 1:
        raise Aviso('Ainda não há cópia do teclado neste computador. Use copiar primeiro.')
    return p[0]


def ler(a):
    if a.get('procurar'):
        p = _so_uma_porta()
        pasta, alvo = _ultima_copia(p), a['procurar'].lower()
        linhas = [x for x in (pasta / 'nomes.txt').read_text(encoding='utf-8').splitlines() if alvo in x.lower()]
        return {'achei': linhas[:60], 'quantos': len(linhas), 'na_copia_de': _quando(pasta)}
    with Ligacao() as l:
        p, tipo = l.porta, a.get('tipo')
        if a.get('banco'):
            tipo = tipo or 'program'
            b, _ = _posicao(p, tipo, str(a['banco']) + '0')
            _, d = l.t.le_banco(tipo, b)
            tam = p.MAPA.tipos[tipo]['tamanho']
            return {'tipo': tipo, 'banco': b, 'nomes': [f'{_rotulo(b, i)} {p.MAPA.nome(tipo, d[i * tam:])}' for i in range(p.POR_BANCO)]}
        if str(a.get('posicao', 'tela')).lower() == 'tela':
            tipo, onde = l.t.tipo_na_tela(), 'tela'
            som = l.t.le_tela(tipo)
        else:
            tipo = tipo or 'program'
            b, n = _posicao(p, tipo, a['posicao'])
            onde, som = _rotulo(b, n), l.t.le(tipo, b, n)[1]
        vals = p.MAPA.le(tipo, som)
        usa_duas = vals.get('camadas') in ('duas', 'bateria dupla')
        ligadas = {f'parte{k}' for k in range(1, 17) if vals.get(f'parte{k}.estado', 'desligada') != 'desligada'}
        def mostra(cid):
            g = cid.split('.')[0]
            return not (g == 'camada2' and not usa_duas or re.fullmatch(r'parte\d+', g) and g not in ligadas)
        ajustes = {}
        for cid, v in vals.items():
            if a.get('completo') or mostra(cid):
                ajustes[cid] = {'valor': v, 'o_que_muda': p.MAPA.campo(tipo, cid)['explica']} if a.get('explicar') else v
        return {'tipo': tipo, 'onde': onde, 'nome': p.MAPA.nome(tipo, som), 'ajustes': ajustes}


def _receita(p, caminho):
    arq = Path(caminho).expanduser()
    arq = arq if arq.is_absolute() else RAIZ / arq
    r = _json(arq)
    if not r:
        raise Aviso(f'Não achei a receita {caminho}.')
    if r.get('teclado') != p.ID:
        raise Aviso(f'Esta receita é para {r.get("teclado")}, e o teclado ligado é {p.ID}. Os números não servem de um para o outro. Use o que ela descreve em "por_que" como guia para montar o som aqui.')
    return r


def ouvir(a):
    with Ligacao() as l:
        p = l.porta
        arq, tipo = _estado_arq(p), l.t.tipo_na_tela()
        est = _json(arq) or {}
        tela = l.t.le_tela(tipo)
        na_mao = est.get('tipo') == tipo and any(not p.compara(tipo, bytes.fromhex(est[k]), tela) for k in ('antes', 'agora'))
        if a.get('comparar'):
            if a['comparar'] not in ('antes', 'depois'):
                raise Aviso('comparar aceita "antes" ou "depois".')
            if not na_mao:
                raise Aviso('O som que está na tela não é o que a gente estava mexendo. Volte para ele ou comece de novo.')
            l.t.poe_na_tela(tipo, bytes.fromhex(est['antes' if a['comparar'] == 'antes' else 'agora']))
            _grava(arq, {**est, 'tocando': a['comparar']})
            return {'ok': True, 'tocando': a['comparar'], 'recado': 'Toque a mesma frase nos dois, no mesmo volume.'}
        mud, base, origem = dict(a.get('mudancas') or {}), tela, a.get('base') or 'tela'
        if a.get('receita'):
            r = _receita(p, a['receita'])
            if r['tipo'] != tipo:
                raise Aviso(f'Esta receita é de {r["tipo"]}. Aperte {p.TIPOS[r["tipo"]]["botao"]} no teclado e tente de novo.')
            origem, mud = r['base']['posicao'], {'nome': r['nome'], **r['mudancas'], **mud}
        if origem != 'tela':
            b, n = _posicao(p, tipo, origem)
            origem, base = _rotulo(b, n), l.t.le(tipo, b, n)[1]
            if a.get('receita') and p.MAPA.nome(tipo, base) != r['base']['nome']:
                raise Aviso(f'A receita parte do som "{r["base"]["nome"]}" em {origem}, mas no seu teclado está "{p.MAPA.nome(tipo, base)}" ali. '
                            f'Procure "{r["base"]["nome"]}" com a ferramenta ler (procurar) e use base com a posição certa e as mesmas mudancas.')
        elif na_mao:
            base = bytes.fromhex(est['agora'])  # continua de onde parou, mesmo se estava ouvindo o "antes"
        novo = p.MAPA.muda(tipo, base, mud)
        continua = na_mao and origem == 'tela'
        if not continua:
            _grava(CASA / '.estado' / p.ID / 'telas' / (time.strftime('%Y-%m-%d-%H%M%S') + f'-{tipo}.bin'), tela)
        antes = bytes.fromhex(est['antes']) if continua else base
        l.t.poe_na_tela(tipo, novo)
        _grava(arq, {'tipo': tipo, 'base': est.get('base') if continua else origem, 'antes': antes.hex(), 'agora': novo.hex()})
        dif = p.MAPA.diferenca(tipo, base, novo)
        sobe = [k for k, (x, y) in dif.items() if isinstance(x, int) and not isinstance(x, bool) and re.search(r'eq\.(grave|medio|agudo|entrada)$|volume|mistura|ressonancia|volta$', k) and '.env.' not in k and y > x]
        return {'ok': True, 'nome': p.MAPA.nome(tipo, novo), 'mudou_agora': dif, 'mudou_desde_o_comeco': p.MAPA.diferenca(tipo, antes, novo),
                **({'cuidado': 'Subi volume ou grave/agudo. Abaixe o volume antes de tocar, ainda mais com fone.'} if sobe else {}),
                'recado': 'Está só na tela, para ouvir. Nada foi guardado: se escolher outro som no teclado, volta ao que era.'}


def _plano_arq(codigo):
    if not re.fullmatch(r'[0-9a-f]{8}', str(codigo)):
        raise Aviso('Código do plano inválido. Peça um plano novo.')
    return CASA / '.estado' / 'planos' / f'{codigo}.json'


def _faz_plano(l, acao, tipo, b, n, novo, extra):
    p = l.porta
    l.t.pronto_para_gravar(tipo)
    ultima = _ultima_copia(p)
    if not ultima or not ultima.name.startswith(time.strftime('%Y-%m-%d')):
        ultima = _copia(l)[0]
    hoje = l.t.le(tipo, b, n)[1]
    if not p.compara(tipo, hoje, novo):
        return {'ok': True, 'recado': f'{_rotulo(b, n)} já está com este som. Não há nada para gravar.'}
    codigo = secrets.token_hex(4)
    _grava(_plano_arq(codigo), {'acao': acao, 'porta': p.ID, 'tipo': tipo, 'banco': b, 'numero': n, 'novo': novo.hex(),
                                'hoje': hoje.hex(), 'ate': time.time() + PLANO_VALE, **extra})
    plano = {'posicao': _rotulo(b, n), 'sai': p.MAPA.nome(tipo, hoje), 'entra': p.MAPA.nome(tipo, novo)}
    if tipo == 'program':
        combis = []
        for bc in p.TIPOS['combi']['bancos']:
            for i, d in enumerate(_sons_da_copia(p, ultima, 'combi', bc)):
                if p.usam(d, b, n):
                    combis.append(f'{_rotulo(bc, i)} {p.MAPA.nome("combi", d)}')
        if combis:
            plano['atencao'] = f'{len(combis)} Combi(s) usam o Program {_rotulo(b, n)} e vão mudar junto.'
            plano['combis_que_mudam'] = combis[:30]
    return {'plano': plano, 'codigo': codigo, 'copia_completa': str(ultima), 'aviso': p.AVISO_AO_GUARDAR,
            'recado': 'Nada foi gravado ainda. Mostre este plano para a pessoa, com o que sai e o que entra, e espere ela dizer que pode. Só então chame de novo com o código.'}


def _executa(l, codigo, acao):
    p, arq = l.porta, _plano_arq(codigo)
    pl = _json(arq)
    if not pl or pl['acao'] != acao or pl['porta'] != p.ID or time.time() > pl['ate']:
        raise Aviso('Este plano não vale mais. Peça um plano novo. Nada foi gravado.')
    arq.unlink()  # cada código serve uma vez só
    tipo, b, n = pl['tipo'], pl['banco'], pl['numero']
    novo, hoje = bytes.fromhex(pl['novo']), bytes.fromhex(pl['hoje'])
    l.t.pronto_para_gravar(tipo)
    r_antes, agora = l.t.le(tipo, b, n)
    if p.compara(tipo, agora, hoje):
        raise Aviso(f'{_rotulo(b, n)} mudou depois do plano. Peça um plano novo. Nada foi gravado.')
    if pl.get('tela') and p.compara(tipo, l.t.le_tela(tipo), bytes.fromhex(pl['tela'])):
        raise Aviso('O som da tela mudou depois do plano. Peça um plano novo. Nada foi gravado.')
    reg = _pasta_nova(CASA / 'gravacoes' / p.ID)
    _grava(reg / 'antes.syx', r_antes)
    ficha = {'tipo': tipo, 'posicao': _rotulo(b, n), 'saiu': p.MAPA.nome(tipo, agora), 'entrou': p.MAPA.nome(tipo, novo), 'acao': acao, 'conferido': False}
    _grava(reg / 'registro.json', ficha)
    l.t.poe_na_tela(tipo, novo)
    l.t.guarda_a_tela(tipo, b, n)
    r_depois, depois = l.t.le(tipo, b, n)
    _grava(reg / 'depois.syx', r_depois)
    errado = p.compara(tipo, novo, depois)
    if errado:
        raise Aviso(f'{_rotulo(b, n)} ficou diferente do que mandei em {len(errado)} pontos. O que estava antes está salvo em {reg / "antes.syx"}. Use voltar com a posição {_rotulo(b, n)}.')
    ficha['conferido'] = True
    _grava(reg / 'registro.json', ficha)
    return pl, {'ok': True, 'posicao': _rotulo(b, n), 'saiu': ficha['saiu'], 'entrou': ficha['entrou'],
                'conferido': 'Li de volta do teclado e está igual ao que mandei.',
                'para_desfazer': f'voltar com a posição {_rotulo(b, n)}'}


def _guarda_receita(p, pl):
    """A receita é o que dá para compartilhar: o nome do som de partida e o que mudou, sem o som de fábrica."""
    if not pl.get('partida'):
        return None
    tipo, partida, novo = pl['tipo'], bytes.fromhex(pl['partida']), bytes.fromhex(pl['novo'])
    mud = {k: v[1] for k, v in p.MAPA.diferenca(tipo, partida, novo).items() if k != 'nome'}
    nome = p.MAPA.nome(tipo, novo)
    rec = {'formato': 'timbre-de-ouvido/receita/1', 'nome': nome, 'autor': '', 'teclado': p.ID, 'tipo': tipo,
           'base': {'posicao': pl.get('base') or 'tela', 'nome': p.MAPA.nome(tipo, partida)}, 'mudancas': mud, 'por_que': ''}
    try:
        inteira = not p.compara(tipo, p.MAPA.muda(tipo, partida, {**mud, 'nome': nome}), novo)
    except ErroDoMapa:
        inteira = False
    if not inteira:
        rec['atencao'] = 'Este som tem ajustes que o mapa ainda não conhece. A receita sozinha não refaz ele por completo.'
    arq = CASA / 'receitas' / p.ID / (re.sub(r'[^a-z0-9]+', '-', nome.lower()).strip('-') + time.strftime('-%Y%m%d-%H%M%S.json'))
    _grava(arq, rec)
    return str(arq)


def gravar(a):
    with Ligacao() as l:
        p = l.porta
        if a.get('codigo'):
            pl, r = _executa(l, a['codigo'], 'gravar')
            rec = _guarda_receita(p, pl)
            return {**r, **({'receita': rec} if rec else {})}
        tipo = l.t.tipo_na_tela()
        if not a.get('posicao'):
            raise Aviso('Diga em que posição gravar, por exemplo F100. Para achar um lugar que você não usa, leia os nomes de um banco.')
        b, n = _posicao(p, tipo, a['posicao'])
        tela = l.t.le_tela(tipo)
        novo = p.MAPA.muda(tipo, tela, {'nome': a['nome']}) if a.get('nome') else tela
        est = _json(_estado_arq(p)) or {}
        if est.get('tocando') == 'antes' and est['tipo'] == tipo and not p.compara(tipo, bytes.fromhex(est['antes']), tela):
            raise Aviso('Na tela está o som de antes, da comparação. Chame ouvir com comparar "depois" e grave em seguida. Nada foi gravado.')
        nosso = est.get('tipo') == tipo and not p.compara(tipo, bytes.fromhex(est['agora']), tela)
        extra = {'tela': tela.hex(), **({'partida': est['antes'], 'base': est['base']} if nosso else {})}
        return _faz_plano(l, 'gravar', tipo, b, n, novo, extra)


def voltar(a):
    with Ligacao() as l:
        p = l.porta
        if a.get('codigo'):
            return _executa(l, a['codigo'], 'voltar')[1]
        regs = sorted((CASA / 'gravacoes' / p.ID).glob('*/registro.json'), reverse=True)
        copias = sorted((CASA / 'copias' / p.ID).glob('*/copia.json'), reverse=True)
        if not a.get('posicao'):
            return {'gravacoes': [{'quando': _quando(r.parent), **{k: v for k, v in _json(r).items() if k != 'conferido'}} for r in regs[:20]],
                    'copias_completas': [c.parent.name for c in copias[:20]],
                    'recado': 'Diga a posição que quer de volta. Sem escolher a cópia, volta o que estava ali antes da última gravação.'}
        tipo = a.get('tipo') or l.t.tipo_na_tela()
        b, n = _posicao(p, tipo, a['posicao'])
        if a.get('copia'):
            pasta = CASA / 'copias' / p.ID / limpa_nome(a['copia'], 40)
            if pasta.parent != CASA / 'copias' / p.ID or not (pasta / 'copia.json').exists():
                raise Aviso(f'Não achei a cópia "{a["copia"]}". Chame voltar sem nada para ver a lista.')
            som, de = _sons_da_copia(p, pasta, tipo, b)[n], f'cópia completa de {_quando(pasta)}'
        else:
            meus = [r for r in regs if (lambda f: (f['tipo'], f['posicao']) == (tipo, _rotulo(b, n)))(_json(r))]
            if not meus:
                raise Aviso(f'A ponte não gravou nada em {_rotulo(b, n)}. Se quiser trazer esse som de uma cópia completa, diga qual (copia).')
            som, de = p.abre_arquivo(tipo, (meus[0].parent / 'antes.syx').read_bytes()), f'o que estava ali antes da gravação de {_quando(meus[0].parent)}'
        r = _faz_plano(l, 'voltar', tipo, b, n, som, {})
        return {**r, 'volta_de': de}


BOTOES = {'achar': achar, 'copiar': copiar, 'ler': ler, 'ouvir': ouvir, 'gravar': gravar, 'voltar': voltar}


def executa(nome, args):
    try:
        return BOTOES[nome](args or {}), False
    except (Aviso, ErroDoCabo, ErroDoMapa) as e:
        return {'ok': False, 'motivo': str(e)}, True


if __name__ == '__main__':
    entrada = sys.argv[2] if len(sys.argv) > 2 else '{}'
    saida, erro = executa(sys.argv[1], json.loads(sys.stdin.read() if entrada == '-' else entrada))
    print(json.dumps(saida, ensure_ascii=False, indent=1))
    sys.exit(1 if erro else 0)
