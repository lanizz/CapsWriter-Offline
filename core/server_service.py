"""Windows SCM 入口。只在打包后的服务端以 --service 运行时加载。"""
import os
import sys
from pathlib import Path

import servicemanager
import win32api
import win32job
import win32service
import win32serviceutil


class RecognitionService(win32serviceutil.ServiceFramework):
    _svc_name_ = 'CapsWriterASR'
    _svc_display_name_ = 'CapsWriter Offline ASR'

    def __init__(self, args):
        super().__init__(args)
        self.server = None
        self.stopping = False

    def SvcStop(self):
        self.ReportServiceStatus(win32service.SERVICE_STOP_PENDING, waitHint=30000)
        self.stopping = True
        if self.server:
            self.server.loop.call_soon_threadsafe(self.server.stop)

    def SvcShutdown(self):
        self.SvcStop()

    def SvcDoRun(self):
        # 所有识别子进程随服务退出，避免重启时旧进程仍占用内存和端口。
        job = win32job.CreateJobObject(None, '')
        info = win32job.QueryInformationJobObject(job, win32job.JobObjectExtendedLimitInformation)
        info['BasicLimitInformation']['LimitFlags'] |= win32job.JOB_OBJECT_LIMIT_KILL_ON_JOB_CLOSE
        win32job.SetInformationJobObject(job, win32job.JobObjectExtendedLimitInformation, info)
        win32job.AssignProcessToJobObject(job, win32api.GetCurrentProcess())
        self.job = job

        from core.server.app import CapsWriterServer
        self.server = CapsWriterServer()
        if not self.stopping:
            self.server.start()
            if not self.stopping:
                servicemanager.LogErrorMsg('CapsWriter ASR exited unexpectedly')
                self.ReportServiceStatus(win32service.SERVICE_STOPPED, win32ExitCode=1067)


def run_service():
    os.chdir(Path(sys.executable).parent)
    os.environ['CAPSWRITER_SERVICE'] = '1'
    servicemanager.Initialize()
    servicemanager.PrepareToHostSingle(RecognitionService)
    servicemanager.StartServiceCtrlDispatcher()
