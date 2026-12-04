import json
import shlex
import shutil
from pathlib import Path
from . import run


class Rex:
    """A companion opens as a tab right after the origin pane's tab; Rex has no session tree."""

    def __init__(self, env):
        self.origin = env['REX_BLOCK']
        self.rex = shutil.which('rex') or str(Path(env.get('REX_BIN_DIR', '')) / 'rex')

    def start(self, command, cwd):
        window = json.loads(run(self.rex, 'block', 'inspect', self.origin, '--json'))['block']['window_id']
        made = json.loads(run(self.rex, 'window', 'new', '↳ Codex', '-s', self.origin, '-c', str(cwd),
                              '--focus=false', '--json', '--', '/bin/sh', '-c', command))
        run(self.rex, 'window', 'move', made['window_id'], '--after', window)
        return made['block_ids'][0]

    def commands(self, target, agent):
        send = "printf '\\033[200~%s\\033[201~\\r' MESSAGE | " + shlex.join([self.rex, 'send', '-b', target])
        close = shlex.join([self.rex, 'block', 'close', target])
        return send, close
