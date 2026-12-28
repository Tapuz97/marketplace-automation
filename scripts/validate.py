"""Build native overlays and validate the release using only Python's standard library."""
import argparse
import json
import re
import tomllib
from pathlib import Path

NAME = 'marketplace-automation'
ROOT = Path(__file__).resolve().parents[1]
PLUGIN = ROOT / 'plugins' / NAME
RUNTIME = PLUGIN / 'runtime'
SKILLS = {'fb-listing','fb-publish','fb-workflow','marketplace-images','y2-listing','y2-publish','y2-workflow'}


def read(path):
    return json.loads(path.read_text(encoding='utf8'))


def write(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, ensure_ascii=False, indent=2)+'\n', encoding='utf8')


def overlays(manifest, server):
    identity = {k: manifest[k] for k in ('name', 'author', 'description', 'version')}
    interface = manifest['extensions']['com.openai']['interface']

    def native(root):
        return {'marketplace-lister': dict(command=server['command'], args=server['args'], cwd=root)}

    return {
        '.codex-plugin/plugin.json': dict(**identity, skills='./skills/', mcpServers='./.codex-plugin/mcp.json',
                                          requires_local_executor=True, interface=interface),
        '.codex-plugin/mcp.json': dict(mcpServers=native('./')),
        '.claude-plugin/plugin.json': dict(**identity, mcpServers=native('${CLAUDE_PLUGIN_ROOT}')),
        '.cursor-plugin/plugin.json': dict(**identity, displayName=interface['displayName'], mcpServers='./.cursor-plugin/mcp.json'),
        '.cursor-plugin/mcp.json': dict(mcpServers=native('${CURSOR_PLUGIN_ROOT}')),
        'gemini-extension.json': dict(name=NAME, version=manifest['version'], description=manifest['description'],
                                      mcpServers=native('${extensionPath}')),
    }


def check_lock():
    lock = tomllib.loads((RUNTIME / 'uv.lock').read_text(encoding='utf8'))
    local = []
    for package in lock['package']:
        if package['source'] == {'editable': '.'}:
            local.append(package['name'])
            continue
        assert package['source'] == {'registry': 'https://pypi.org/simple'}, package['name']
        assets = package.get('wheels',[]) + ([package['sdist']] if 'sdist' in package else [])
        assert assets, package['name']
        for asset in assets:
            assert asset['url'].startswith('https://files.pythonhosted.org/packages/'), package['name']
            assert re.fullmatch('sha256:[0-9a-f]{64}',asset['hash']), package['name']
    assert local == ['fb-marketplace-lister']


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--bump', action='store_true', help='Increment the patch and regenerate host metadata.')
    bump = parser.parse_args().bump
    check_lock()
    catalog = read(ROOT / '.agents/plugins/marketplace.json')
    entry, = catalog['plugins']
    assert entry['name'] == NAME and entry['source'] == {'source':'local','path':'./plugins/'+NAME}
    manifest = read(PLUGIN/'plugin.json')
    assert manifest['name'] == NAME and re.fullmatch(r'\d+\.\d+\.\d+',manifest['version'])
    mcp = read(PLUGIN/'mcp.json')
    for doc,kind in [(manifest,'plugin'),(mcp,'mcp')]:
        assert doc['$schema'] == f'https://agent-plugins.org/schemas/1.0.0/{kind}.schema.json'
    assert set(mcp['mcpServers']) == {'marketplace-lister'}
    server = mcp['mcpServers']['marketplace-lister']
    assert server == dict(command='uv', cwd='${PLUGIN_ROOT}', type='stdio',
                          args=['run','--project','runtime','--frozen','--no-dev','--no-editable','--quiet','scripts/server.py'])
    assert (PLUGIN/'scripts/server.py').is_file()
    assert {d.name for d in (PLUGIN/'skills').iterdir() if d.is_dir()} == SKILLS
    for name in SKILLS:
        body = (PLUGIN/'skills'/name/'SKILL.md').read_text(encoding='utf8')
        assert body.startswith(f'---\nname: {name}\ndescription: ') and '\n---\n' in body, name
    if bump:
        stem, patch = manifest['version'].rsplit('.',1)
        manifest['version'] = f'{stem}.{int(patch)+1}'
        write(PLUGIN/'plugin.json',manifest)
    for relative, data in overlays(manifest,server).items():
        path = PLUGIN/relative
        if bump:
            write(path,data)
        assert read(path)==data, relative
    print(NAME,manifest['version'],'validated')


if __name__ == '__main__':
    main()
