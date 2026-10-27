"""供离线编辑器脚本使用的蓝图描述工具；只创建新资产，不覆盖团队资产。"""
import json
import unreal

ACTOR = '/Script/Engine.Actor'
MATH = '/Script/Engine.KismetMathLibrary'
SYSTEM = '/Script/Engine.KismetSystemLibrary'
GAME = '/Script/Engine.GameplayStatics'
STRING = '/Script/Engine.KismetStringLibrary'
ROOT = '/Game/Jam/Gameplay'
LEGACY = '/Game/Jam/Prototype'
INTERFACE = LEGACY + '/BPI_Interact.BPI_Interact_C'


def cls(name):
    return ROOT + '/' + name + '.' + name + '_C'


def var(name, typ='bool', default=None, owner=None, **extra):
    out = dict(name=name, type=typ, **extra)
    if default is not None:
        out['default'] = str(default).lower() if isinstance(default, bool) else str(default)
    if owner:
        out['class'] = owner
    return out


def node(id, kind, member='', owner='', **defaults):
    return dict(id=id, kind=kind, member=member, owner=owner,
                defaults={k: str(v).lower() if isinstance(v, bool) else str(v) for k, v in defaults.items()})


def call(id, member, owner='', **defaults):
    return node(id, 'call', member, owner, **defaults)


def get(id, member, owner=''):
    return node(id, 'get', member, owner)


def put(id, member, value=None, owner=''):
    return node(id, 'set', member, owner, **({member: value} if value is not None else {}))


def link(a, ap, b, bp):
    return [a, ap, b, bp]


def flow(*ids):
    return [link(a, 'then', b, 'execute') for a, b in zip(ids, ids[1:])]


def graph(name, nodes, links):
    for i, n in enumerate(nodes):
        n.setdefault('x', (i % 6) * 340)
        n.setdefault('y', (i // 6) * 300)
    return dict(name=name, nodes=nodes, links=links)


def fn(name, inputs=(), outputs=()):
    return dict(name=name, inputs=list(inputs), outputs=list(outputs))


def build(name, parent=ACTOR, **spec):
    if not unreal.SystemLibrary.get_engine_version().startswith('5.8.4-'):
        raise RuntimeError('必须使用 UE 5.8.4')
    path = ROOT + '/' + name
    if unreal.EditorAssetLibrary.does_asset_exist(path):
        unreal.log('保留已有资产：' + path)
        return unreal.load_asset(path)
    result = unreal.JamBlueprintAuthoring.apply_spec(json.dumps(dict(path=path, parent=parent, **spec), ensure_ascii=False))
    if not result.startswith('OK '):
        raise RuntimeError(result)
    return unreal.load_asset(path)


def conjunction(nodes, links, refs, prefix):
    """连接布尔与条件，返回最终输出节点和引脚。"""
    result = refs[0]
    for i, other in enumerate(refs[1:]):
        ident = prefix + str(i)
        nodes.append(call(ident, 'BooleanAND', MATH))
        links.extend([link(*result, ident, 'A'), link(*other, ident, 'B')])
        result = ident, 'ReturnValue'
    return result
