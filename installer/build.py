"""用 WiX 3.14 将完整的 Windows x64 便携目录制作成单文件安装包。"""
import argparse
import re
import subprocess
import tempfile
import xml.etree.ElementTree as ET
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

HERE = Path(__file__).resolve().parent
WI = 'http://schemas.microsoft.com/wix/2006/wi'


def identifier(path):
    return 'id' + uuid5(NAMESPACE_URL, path.as_posix().lower()).hex


def harvest(source, work, include_model=True):
    """每个文件使用稳定的组件路径。模型单独装入 CAB，避免超过 2 GB。"""
    wix = ET.Element('Wix', xmlns=WI)
    fragment = ET.SubElement(wix, 'Fragment')
    root = ET.SubElement(fragment, 'DirectoryRef', Id='INSTALLDIR')
    group = ET.SubElement(fragment, 'ComponentGroup', Id='Payload')
    dirs = {Path('.'): root}
    paths = sorted(source.rglob('*'), key=lambda p: p.as_posix().lower())
    for f in paths:
        path = f.relative_to(source)
        if not include_model and path.parts and path.parts[0].lower() == 'models':
            continue
        if f.is_symlink() or f.is_junction():
            raise ValueError(f'安装目录不能包含链接: {path}')
        if path.as_posix() in ('start_server.exe', 'start_client.exe'):
            continue
        parent = dirs[path.parent]
        key = identifier(path)
        if f.is_dir():
            dirs[path] = ET.SubElement(parent, 'Directory', Id=key, Name=f.name)
            continue
        component = ET.SubElement(parent, 'Component', Id=key, Guid='*', Win64='yes')
        disk = '2' if path.parts[0] == 'models' else '1'
        ET.SubElement(component, 'File', Id='F' + key, Source=str(f), KeyPath='yes', DiskId=disk)
        ET.SubElement(group, 'ComponentRef', Id=key)
    ET.ElementTree(wix).write(work / 'Payload.wxs', encoding='utf-8', xml_declaration=True)


def build(source, wix, work, output, include_model=True):
    version = re.search(r"__version__ = '([\d.]+)'", (source / 'config_client.py').read_text('utf8'))[1]
    if not any((source / 'models').rglob('*.gguf')):
        raise ValueError('需要先准备完整的离线模型')
    marker = work / 'installed.flag'
    marker.write_text(version, encoding='utf8')
    harvest(source, work, include_model=include_model)
    msi = work / 'CapsWriter-Offline.msi'
    product_name = 'CapsWriter Offline' if include_model else 'CapsWriter Offline Lite'
    product_upgrade = 'B86B5EC2-449D-4FC4-A744-FAE19242AC24' if include_model else '188C6D97-5F5B-4878-A650-E811832171CF'
    bundle_upgrade = '4C955144-A4B2-4609-AF46-204664900096' if include_model else '4B0B5348-6461-4F82-B47F-01B6A02D6288'
    defines = [f'-dSource={source}', f'-dVersion={version}', f'-dMarker={marker}',
               f'-dIncludeModel={"yes" if include_model else "no"}', f'-dProductName={product_name}',
               f'-dProductUpgradeCode={product_upgrade}', f'-dBundleUpgradeCode={bundle_upgrade}',
               f'-dLocalizationFile={HERE / "zh-CN.wxl"}']
    candle = [wix / 'candle.exe', '-nologo', '-arch', 'x64', *defines]
    light = [wix / 'light.exe', '-nologo', '-sval']
    subprocess.run([*candle, HERE / 'Product.wxs', 'Payload.wxs'], cwd=work, check=True)
    subprocess.run([*light, 'Product.wixobj', 'Payload.wixobj', '-o', msi], cwd=work, check=True)
    bal = ['-ext', 'WixBalExtension']
    subprocess.run([*candle, *bal, f'-dMsi={msi}', HERE / 'Bundle.wxs'], cwd=work, check=True)
    output.mkdir(parents=True, exist_ok=True)
    suffix = 'Setup-x64' if include_model else 'Setup-Lite-x64'
    exe = output / f'CapsWriter-Offline-{version}-{suffix}.exe'
    subprocess.run([*light, *bal, 'Bundle.wixobj', '-o', exe], cwd=work, check=True)
    print(exe)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('--wix', type=Path, required=True, help='包含 candle.exe 的 WiX 3.14 目录')
    parser.add_argument('--output', type=Path, default=Path('dist'))
    parser.add_argument('--work', type=Path)
    parser.add_argument('--no-model', action='store_true', help='构建不含模型的轻量安装包')
    args = parser.parse_args()
    with tempfile.TemporaryDirectory() as tmp:
        work = args.work or Path(tmp)
        work.mkdir(parents=True, exist_ok=True)
        build(args.source.resolve(), args.wix.resolve(), work.resolve(), args.output.resolve(),
              include_model=not args.no_model)
