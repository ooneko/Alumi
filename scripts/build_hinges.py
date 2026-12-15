"""从独立 Sculta 配件生成三种柜门安装示例和本地交互预览。"""
import argparse
import base64
import json
from pathlib import Path
import re
import subprocess

from frame import sculta

ROOT = Path(__file__).resolve().parents[1]
EXAMPLE = ROOT / 'examples/furniture/hinges'
ASSETS = ROOT / 'assets'
MODES = {'Full': ('全盖', -18, -8), 'Half': ('半盖', -9, -4), 'Inset': ('无盖', 2, 18)}
BLUE = 'mat("adapter",color=(0.12,0.43,0.46),metallic=0.41,roughness=0.36)'
STEEL = 'mat("screw",color=(0.40,0.45,0.49),metallic=0.68,roughness=0.28)'
BRASS = 'mat("track",color=(0.77,0.55,0.25),metallic=0.64,roughness=0.35)'
OAK = 'mat("oak",color=(0.83,0.65,0.43),roughness=0.54)'


def assembly(mode):
    title, edge, back = MODES[mode]
    key = 'Concealed' + mode
    profile = (ASSETS / 'profiles/2040.sculta').read_text().split('# 示例杆')[0]
    src = (ASSETS / 'hardware/hinges' / (key + '.sculta')).read_text()
    definitions, sample = src.split('# 放置示例')
    settings, meshes = sample.split('\n' + key + ' = ', 1)
    settings = settings.replace(f'open{key} = 85', f'open{key} = angle')
    rows = [f'# {title}暗铰链装配示例 · mm · --scene 保留全部组件',
            profile, definitions.replace('units("mm")', ''), (EXAMPLE / 'mount.inc').read_text(),
            f'''# 放置示例。angle 在 0 至 90 度之间，span 从立柱右面到门板自由端。
angle = 0
span = 180
height = 320
level = height/2-64
back = {back}
{settings}
PostFront = rail2040(height+16) | rot(0,0,90) | move(-10,20,-height/2-8)
PostRear = rail2040(height+16) | rot(0,0,90) | move(-10,60,-height/2-8)''']
    motion = f' | rot(0,0,-angle) | move(doorX{key},doorY{key},0)'
    hardware = [(name.removesuffix(key) or 'Arm', expr) for name, expr in
                re.findall(r'^(\w+) = (.+)$', key + ' = ' + meshes, re.M)]
    hardware.append(('Adapter', f'adapter(back) | move(0,-back,0) | {BLUE}'))
    for i, z in enumerate((-1, 1)):
        hardware.extend([
            (f'Wood{i}', f'cupScrew() | move(26,0,{z*22.5}){motion} | {STEEL}'),
            (f'BaseBolt{i}', f'fixing(6,3.5) | move(6.5,35,{z*16}) | {STEEL}'),
        ])
        for j, y in enumerate((30, 50)):
            hardware.extend([
                (f'Nut{i}{j}', f'trackNut() | move(0,{y}-back,{z*27}) | {BRASS}'),
                (f'Bolt{i}{j}', f'fixing(8,3.9) | move(4,{y}-back,{z*27}) | {STEEL}'),
            ])
    for side in ('R', 'L') if mode == 'Half' else ('R',):
        # 绕立柱中心线翻转，左右两扇相向开启。
        flip = '' if side == 'R' else ' | rot(0,180,0) | move(-20,0,0)'
        rows.append(f'{side}Panel = door(span-edge{key},height,18,level){motion} | move(0,back,0){flip} | {OAK}')
        for number, position in enumerate(('level', '-level')):
            for name, expr in hardware:
                rows.append(f'{side}{number}{name} = {expr} | move(0,back,{position}){flip}')
    return '\n'.join(rows) + '\n'


def build(dest, sync=False):
    dest.mkdir(parents=True, exist_ok=True)
    command = sculta()
    models = {}
    for mode, (title, edge, back) in MODES.items():
        path = (dest / mode).with_suffix('.sculta')
        source = assembly(mode)
        if sync:
            (EXAMPLE / path.name).write_text(source, encoding="utf8")
        path.write_text(source)
        glb = path.with_suffix('.glb')
        run = subprocess.run(command + ['eval', '--strict', '--scene', '--json', '--out',
                                        glb, '--out', path.with_suffix('.step'), path],
                             capture_output=True, text=True)
        if run.returncode:
            raise RuntimeError(run.stderr or run.stdout)
        report = json.loads(run.stdout)
        if report['boolean_approximate'] or not all(p['watertight'] and p['components'] == 1 for p in report['parts'].values()):
            raise ValueError(f'{mode} 包含未通过检查的实体')
        print(mode, len(report['parts']), flush=True)
        models[mode] = dict(title=title, edge=edge, back=back, source=source,
                            glb=base64.b64encode(glb.read_bytes()).decode())
    viewer = ASSETS / 'viewer'
    js = '/*' + (viewer / 'LICENSE-three.txt').read_text() + '*/\n' + (viewer / 'three.min.js').read_text()
    template = (EXAMPLE / 'viewer.html').read_text()
    (dest / 'index.html').write_text(template.replace('/*LIB*/', js).replace('/*MODELS*/', json.dumps(models, ensure_ascii=False)))


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--out', type=Path, default=ROOT / 'build/hinges')
    parser.add_argument('--sync', action='store_true', help='先用配件库和 mount.inc 重建三份示例源码，会覆盖对示例的直接编辑')
    args = parser.parse_args()
    build(args.out, args.sync)
