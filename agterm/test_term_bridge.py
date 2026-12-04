import importlib.util
import json
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).parent / 'files/.local/bin/term-bridge.py'
spec = importlib.util.spec_from_file_location('term_bridge', SCRIPT)
bridge = importlib.util.module_from_spec(spec)
with patch.object(sys, 'dont_write_bytecode', True):
    spec.loader.exec_module(bridge)

BLOCK = 'block:0000-1111'


def done(stdout='', code=0):
    return subprocess.CompletedProcess([], code, stdout, '')


class DetectTests(unittest.TestCase):
    def test_rex_action_wins_over_inherited_variables(self):
        term = bridge.detect({'REX_ORIGIN_BLOCK': BLOCK, 'AGT_SESSION_ID': 's', 'REX_BLOCK': 'block:other'})
        self.assertEqual((term.kind, term.block), ('rex', BLOCK))

    def test_agterm_custom_command(self):
        term = bridge.detect({'AGT_SESSION_ID': 's1', 'AGT_PANE': 'right'})
        self.assertEqual((term.kind, term.key()), ('agterm', 's1.right'))

    def test_rex_pane_shell(self):
        self.assertEqual(bridge.detect({'REX_BLOCK': BLOCK}).key(), 'rex-0000-1111')

    def test_unknown_terminal(self):
        with self.assertRaises(bridge.BridgeError):
            bridge.detect({})


class RexTests(unittest.TestCase):
    def setUp(self):
        self.term = bridge.Rex({'REX_ORIGIN_BLOCK': BLOCK})

    def busy(self, process):
        with patch.object(bridge, '_run', return_value=done(json.dumps(process))):
            return self.term.busy()

    def test_busy_reads_the_foreground_program(self):
        shell = {'pid': 1, 'name': 'zsh'}
        self.assertEqual(self.busy({'child': shell, 'foreground': shell, 'last_exit': None}), 'no')
        self.assertEqual(self.busy({'child': shell, 'foreground': {'pid': 2, 'name': '2.1.336'},
                                    'last_exit': None}), 'yes')
        claude = {'pid': 3, 'name': 'claude'}
        self.assertEqual(self.busy({'child': claude, 'foreground': claude, 'last_exit': None}), 'yes')
        self.assertEqual(self.busy({'child': claude, 'foreground': None, 'last_exit': {'code': 0}}), 'no')

    def test_overlay_opens_a_layer_over_the_origin_window_and_returns_exit_status(self):
        calls = []

        def run(cmd, stdin=None, check=True):
            calls.append(cmd)
            if cmd[1:3] == ['block', 'inspect']:
                return done(json.dumps({'block': {'window_id': 'window:w'}}))
            if cmd[1:3] == ['block', 'call']:
                return done(json.dumps({'pwd': 'file://mac.local/tmp'}))
            if cmd[1:3] == ['api', 'call']:
                return done(json.dumps({'block_ids': ['block:overlay']}))
            if cmd[1] == 'wait':
                return done(json.dumps({'exit_code': 10}))
            raise AssertionError(cmd)

        with patch.object(bridge, '_run', side_effect=run):
            code = self.term.overlay(['revdiff', 'x'], size=90, bg='#123456', env={'A': '1'})
        self.assertEqual(code, 10)
        layer = json.loads(next(c for c in calls if c[1:3] == ['api', 'call'])[-1])
        self.assertEqual(layer['window_id'], 'window:w')
        self.assertEqual(layer['bounds'], [0.05, 0.05, 0.9, 0.9])
        options = layer['layout']['block']['options']
        self.assertEqual(options['command'], ['revdiff', 'x'])
        self.assertEqual(options['cwd'], '/tmp')
        self.assertEqual(options['env'], {'A': '1'})
        self.assertEqual(options['theme'], {'background': '#123456'})
        self.assertIn(['wait', 'block:overlay'], [c[1:3] for c in calls])

    def test_paste_is_a_paste_event_for_the_origin_block(self):
        with patch.object(bridge, '_run', return_value=done('{}')) as run:
            self.assertEqual(self.term.paste('a\nb'), 0)
        args = json.loads(run.call_args[0][0][-1])
        self.assertEqual(args, {'block_id': BLOCK, 'event': {'type': 'paste', 'payload': {'text': 'a\nb'}}})


class AgtermTests(unittest.TestCase):
    def test_split_pane_cannot_be_pasted_into(self):
        term = bridge.Agterm({'AGT_SESSION_ID': 's', 'AGT_PANE': 'right'})
        with patch.object(bridge, '_run') as run:
            self.assertEqual(term.paste('notes'), bridge.CANNOT_PASTE)
            run.assert_not_called()

    def test_overlay_passes_environment_through_env(self):
        term = bridge.Agterm({'AGT_SESSION_ID': 's', 'AGT_SOCKET': '/sock'})
        with patch.object(bridge, '_run', return_value=done(code=10)) as run:
            self.assertEqual(term.overlay(['yazi'], size=95, env={'YAZI_PICK': '/tmp/p'}), 10)
        cmd = run.call_args[0][0]
        self.assertEqual(cmd[cmd.index('open') + 1], '/usr/bin/env YAZI_PICK=/tmp/p yazi')
        self.assertEqual(cmd[-2:], ['--socket', '/sock'])


if __name__ == '__main__':
    unittest.main()
