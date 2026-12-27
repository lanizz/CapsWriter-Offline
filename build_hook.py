import sys
import os
from os.path import dirname, join, exists

# 将「执行文件所在目录」添加到「模块查找路径」
# 这确保了可以找到复制的源文件（config.py, core/ 等）
executable_dir = dirname(sys.executable)
sys.path.insert(0, executable_dir)

# PyInstaller 打包时，第三方依赖（DLL, PYD）放在 internal/ 目录
# 需要将 internal/ 也添加到路径，否则 Python 无法找到这些依赖
internal_dir = join(executable_dir, 'internal')
if exists(internal_dir):
    sys.path.insert(0, internal_dir)

# 安装版的程序目录只读。首次运行时为当前用户复制配置和热词，
# 此后更新程序时保留用户修改。服务进程始终只加载安装目录的代码。
if sys.platform == 'win32' and exists(join(executable_dir, 'installed.flag')):
    import shutil
    from pathlib import Path

    if os.path.basename(sys.executable).lower() == 'start_client.exe':
        profile = Path(os.environ['LOCALAPPDATA']) / 'CapsWriter-Offline'
        profile.mkdir(parents=True, exist_ok=True)
        for name in ('config_client.py', 'hot.txt', 'hot-rule.txt'):
            if not (profile / name).exists():
                shutil.copyfile(join(executable_dir, name), profile / name)
        if not (profile / 'LLM').exists():
            shutil.copytree(join(executable_dir, 'LLM'), profile / 'LLM')
        sys.path.insert(0, str(profile))
        os.chdir(profile)

if '--service' in sys.argv and os.path.basename(sys.executable).lower() == 'start_server.exe':
    os.environ['CAPSWRITER_SERVICE'] = '1'

if os.environ.get('CAPSWRITER_SERVICE'):
    # Windows 服务没有交互式控制台。
    for name, mode in [('stdin', 'r'), ('stdout', 'w'), ('stderr', 'w')]:
        if getattr(sys, name) is None:
            setattr(sys, name, open(os.devnull, mode))
