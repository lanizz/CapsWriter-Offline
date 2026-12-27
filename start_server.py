from multiprocessing import freeze_support
import sys

if __name__ == '__main__':
    freeze_support()
    if '--service' in sys.argv:
        from core.server_service import run_service
        run_service()
    else:
        from core.server.app import CapsWriterServer
        CapsWriterServer().start()
