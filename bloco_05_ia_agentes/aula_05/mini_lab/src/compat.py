"""Compatibilidade com sandbox que bloqueia o self-pipe AF_UNIX do asyncio.

Sem permissão para send() no socketpair local, callbacks de threads ficam
enfileirados sem despertar o selector. Um timer permite processá-los. Em um
terminal normal, a política padrão permanece intacta.
"""
import asyncio
import errno
import socket

def configurar_asyncio():
    leitor, escritor = socket.socketpair()
    try:
        escritor.send(b'x')
        return False
    except OSError as exc:
        if exc.errno not in (errno.EPERM, errno.EACCES):
            raise
    finally:
        leitor.close()
        escritor.close()

    class PoliticaComTimer(asyncio.DefaultEventLoopPolicy):
        def new_event_loop(self):
            loop = super().new_event_loop()
            def despertar():
                if not loop.is_closed():
                    loop.call_later(0.05, despertar)
            loop.call_soon(despertar)
            return loop

    asyncio.set_event_loop_policy(PoliticaComTimer())
    return True
