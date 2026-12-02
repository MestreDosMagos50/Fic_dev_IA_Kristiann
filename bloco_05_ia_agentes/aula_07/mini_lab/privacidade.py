"""Inventário e exclusão lógica transacional do banco SQLite deste laboratório.

Não considera apagar páginas de disco/backups nem dados no provedor. Opera num
banco dedicado ao lab, sem escritas concorrentes, inspecionando todas as tabelas.
"""
import sqlite3
import time
from contextlib import closing, contextmanager

from medicao import normalizar


@contextmanager
def conectar(arquivo):
    # O context manager nativo do sqlite3 confirma/reverte, mas NÃO fecha.
    with closing(sqlite3.connect(arquivo)) as con:
        with con:
            yield con


def identificador(nome):
    return '"' + nome.replace('"', '""') + '"'


def tabelas(con):
    return [r[0] for r in con.execute(
        "SELECT name FROM sqlite_master WHERE type='table' AND name NOT LIKE 'sqlite_%' ORDER BY name")]


def colunas(con, tabela):
    return [r[1] for r in con.execute(f'PRAGMA table_info({identificador(tabela)})')]


def inventario_conexao(con, marcadores):
    marcadores = [normalizar(m) for m in marcadores if m]
    if not marcadores:
        raise ValueError('Informe ao menos um identificador para inspecionar.')
    resultado = {}
    for tabela in tabelas(con):
        linhas = con.execute(f'SELECT * FROM {identificador(tabela)}').fetchall()
        ocorrencias = sum(any(m in normalizar(str(linha)) for m in marcadores) for linha in linhas)
        resultado[tabela] = {'registros': len(linhas), 'com_marcador': ocorrencias}
    return resultado


def inventario(arquivo, marcadores):
    with conectar(arquivo) as con:
        return inventario_conexao(con, marcadores)


def tem_ocorrencias(inventario):
    return any(v['com_marcador'] for v in inventario.values())


def tabela_necessidade(banco, user_id):
    resultado = []
    for m in banco.get_user_memories(user_id=user_id) or []:
        texto = m.memory
        excede = any(x in normalizar(texto) for x in ('enxaqueca', 'neurolog', 'saude', 'diagnostic'))
        resultado.append({'memory_id': m.memory_id, 'texto': texto,
                          'necessaria': not excede,
                          'justificativa': ('Diagnóstico de saúde excede a conferência de compras; remover a memória inteira ou revisar o trecho.'
                                           if excede else 'Relevância aparente ao atendimento; classificação didática a revisar.'),
                          'metodo': 'triagem por palavras; não é classificador geral de dados pessoais'})
    return resultado


def eliminar(arquivo, user_id, marcadores=()):
    """Apaga por vínculo estruturado, verifica todas as tabelas e reverte se sobrar.

    Em vez de depender de duas APIs não atômicas do framework, executa uma
    transação SQLite sobre o esquema efetivamente instalado. Um novo destino
    de dados sem vínculo reconhecido provoca erro e rollback, não sucesso falso.
    """
    if not user_id:
        raise ValueError('user_id obrigatório para exclusão.')
    marcadores = [user_id, *marcadores]
    with conectar(arquivo) as con:
        con.execute('PRAGMA foreign_keys=ON')
        con.execute('PRAGMA secure_delete=ON')
        con.execute('BEGIN IMMEDIATE')
        antes = inventario_conexao(con, marcadores)
        nomes = tabelas(con)
        sessoes = []
        for nome in nomes:
            cols = colunas(con, nome)
            if 'user_id' in cols and 'session_id' in cols:
                sessoes.extend(r[0] for r in con.execute(
                    f'SELECT DISTINCT session_id FROM {identificador(nome)} WHERE user_id=?', (user_id,)) if r[0])
        sessoes = sorted(set(sessoes))
        removidos = {}
        # Filhos (execuções e ferramentas) antes das sessões.
        nomes.sort(key=lambda n: (n == 'agno_sessions', n))
        for nome in nomes:
            cols = colunas(con, nome)
            if 'user_id' in cols:
                cur = con.execute(f'DELETE FROM {identificador(nome)} WHERE user_id=?', (user_id,))
            elif 'session_id' in cols and sessoes:
                # Tabelas sem user_id só podem ser apagadas por sessão se não há
                # outro titular vinculado ao mesmo identificador de conversa.
                for outro in nomes:
                    if {'user_id', 'session_id'} <= set(colunas(con, outro)):
                        vagas = ','.join('?' for _ in sessoes)
                        compartilhada = con.execute(
                            f'SELECT 1 FROM {identificador(outro)} WHERE session_id IN ({vagas}) AND user_id IS NOT NULL AND user_id<>? LIMIT 1',
                            (*sessoes, user_id)).fetchone()
                        if compartilhada:
                            raise RuntimeError('Sessão compartilhada entre titulares; exclusão cancelada.')
                vagas = ','.join('?' for _ in sessoes)
                cur = con.execute(f'DELETE FROM {identificador(nome)} WHERE session_id IN ({vagas})', sessoes)
            else:
                continue
            removidos[nome] = cur.rowcount
        depois = inventario_conexao(con, marcadores)
        if tem_ocorrencias(depois):
            raise RuntimeError('Restaram marcadores em tabela sem vínculo coberto; transação revertida.')
        con.commit()
    # O Agno usa WAL; tenta consolidar o diário após o commit. Não é garantia de
    # remoção física em SSD, snapshots ou cópias externas.
    with conectar(arquivo) as con:
        checkpoint = list(con.execute('PRAGMA wal_checkpoint(TRUNCATE)').fetchone())
    return {'antes': antes, 'removidos': removidos, 'depois': depois,
            'checkpoint_wal': checkpoint, 'nenhum_marcador_restante': True}


def expurgar(arquivo, dias=30, agora=None):
    """Política didática: elimina o titular após 30 dias de inatividade total.

    A última atividade é o maior timestamp entre sessões, execuções e memórias.
    Usuário com sessão ativa é preservado integralmente. Não usa created_at de
    memória antiga para apagar dados de atendimento ainda em andamento.
    """
    if dias <= 0:
        raise ValueError('Retenção deve ser positiva.')
    limite = (time.time() if agora is None else agora) - dias*86400
    ultimas = {}
    with conectar(arquivo) as con:
        for nome in tabelas(con):
            cols = colunas(con, nome)
            if 'user_id' not in cols or 'created_at' not in cols:
                continue
            expressao = 'COALESCE(updated_at,created_at)' if 'updated_at' in cols else 'created_at'
            for user, instante, sem_data in con.execute(
                    f'SELECT user_id, MAX({expressao}), SUM(CASE WHEN {expressao} IS NULL THEN 1 ELSE 0 END) FROM {identificador(nome)} GROUP BY user_id'):
                if user:
                    # Timestamp ausente bloqueia o expurgo automático do titular.
                    ultimas[user] = max(ultimas.get(user, 0), instante if instante is not None and not sem_data else float('inf'))
    resultado = []
    for user, ultima in ultimas.items():
        if ultima < limite:
            resultado.append({'user_id': user, 'ultima_atividade': ultima,
                              'exclusao': eliminar(arquivo, user)})
    return {'dias': dias, 'limite': limite, 'expurgados': resultado,
            'politica': '30 dias desde a última atividade de todas as tabelas do titular.'}
