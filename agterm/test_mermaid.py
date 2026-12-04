import contextlib
import importlib.util
import io
import tempfile
import os
from pathlib import Path
import subprocess
import sys
import unittest
from unittest.mock import patch

SCRIPT = Path(__file__).parent / 'files/.config/agterm/scripts/mermaid-overlay.py'
spec = importlib.util.spec_from_file_location('mermaid_overlay', SCRIPT)
mermaid = importlib.util.module_from_spec(spec)
# The scripts directory is an installation payload; keep Python bytecode out of it.
with patch.object(sys, 'dont_write_bytecode', True):
    spec.loader.exec_module(mermaid)
    bridge_spec = importlib.util.spec_from_file_location(
        'term_bridge', Path(__file__).parent / 'files/.local/bin/term-bridge.py')
    bridge = importlib.util.module_from_spec(bridge_spec)
    bridge_spec.loader.exec_module(bridge)


class MermaidTests(unittest.TestCase):
    def test_selection_accepts_claude_header_and_markdown_fences(self):
        code = 'flowchart LR\n  A --> B'
        for selection in (code, 'mermaid\n' + code, '```mermaid\n' + code + '\n```',
                          '~~~mermaid\n' + code + '\n~~~'):
            self.assertEqual(mermaid.source_from_selection(selection), code)

    def test_empty_selection_requires_selection(self):
        for selection in ('', '  ', 'mermaid', '```mermaid\n```'):
            with self.assertRaises(ValueError):
                mermaid.source_from_selection(selection)

    def test_preserves_quotes_unicode_and_multiline_labels(self):
        code = 'flowchart LR\n  A["Сохранение\\nочереди"] --> B["a & b"]'
        self.assertEqual(mermaid.source_from_selection(code), code)

    def test_selection_cannot_inject_html_or_overlay_controls(self):
        source = '</pre><button data-agterm="session.close">x</button><script>alert(1)</script>'
        page = mermaid.page(source)
        self.assertNotIn(source, page)
        self.assertIn('&lt;/pre&gt;', page)
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', page)

    def test_claude_selection_can_be_read_from_clipboard(self):
        term = FakeTerm(copied='```mermaid\nflowchart LR\nA --> B\n```')
        self.assertEqual(mermaid.selected_source(term), 'flowchart LR\nA --> B')

    def test_native_selection_takes_priority_over_clipboard(self):
        term = FakeTerm(selection='flowchart LR\nA --> B', copied='graph TD\nX --> Y')
        self.assertEqual(mermaid.selected_source(term), 'flowchart LR\nA --> B')

    def test_unrelated_clipboard_does_not_open_a_diagram(self):
        for text in ('', 'ordinary clipboard text', 'https://example.com'):
            with self.assertRaises(ValueError):
                mermaid.selected_source(FakeTerm(copied=text))

    def test_agterm_overlay_targets_origin_and_keeps_files_until_dismissed(self):
        def open_overlay(args, **kwargs):
            self.assertEqual(args[args.index('--target') + 1], 'origin-session')
            self.assertEqual(args[args.index('--socket') + 1], '/origin.sock')
            document = Path(args[args.index('--html') + 1])
            self.assertTrue(document.exists())
            self.assertTrue(document.with_name('mermaid.min.js').exists())
            self.assertIn('--block', args)
            self.document = document
            return subprocess.CompletedProcess(args, 2)

        with patch.dict(os.environ, {'AGT_SELECTION': 'flowchart LR\nA --> B',
                                     'AGT_SESSION_ID': 'origin-session', 'AGT_SOCKET': '/origin.sock'}), \
             patch.object(mermaid, 'load_bridge', return_value=bridge), \
             patch.object(mermaid, 'library_path', return_value=SCRIPT), \
             patch.object(mermaid.subprocess, 'run', side_effect=open_overlay):
            mermaid.main()
        self.assertFalse(self.document.exists())

    def test_rex_opens_the_overlay_at_once_and_ignores_a_second_press(self):
        term = FakeTerm()
        with tempfile.TemporaryDirectory() as tmp, patch.object(mermaid, 'LOCK', Path(tmp) / 'lock'):
            def overlay(command, size=95, bg='', env=None):
                self.assertEqual(command[-2], '--render')
                self.assertEqual(Path(command[-1]).read_text(), 'flowchart LR\nA --> B')
                mermaid.show_rex(second, 'graph TD\nX --> Y')  # pressed again while open
                return 0
            second = FakeTerm()
            term.overlay = overlay
            mermaid.show_rex(term, 'flowchart LR\nA --> B')
            self.assertEqual(second.overlays, [])
            self.assertFalse((Path(tmp) / 'lock').exists())

    def test_termaid_drawing_is_shown_without_starting_chrome(self):
        with tempfile.TemporaryDirectory() as tmp:
            diagram = Path(tmp) / 'diagram.mmd'
            diagram.write_text('flowchart LR\nA --> B')
            out = io.StringIO()
            with patch.object(mermaid.shutil, 'which', return_value='/bin/echo'), \
                 patch.object(mermaid.shutil, 'get_terminal_size', return_value=os.terminal_size((80, 24))), \
                 patch.object(mermaid.subprocess, 'run',
                              return_value=subprocess.CompletedProcess([], 0, '┌───┐\n│ A │\n└───┘\n', '')) as run, \
                 patch.object(mermaid, 'wait_for_escape') as wait, \
                 patch.object(mermaid, 'find_mmdc') as mmdc, \
                 contextlib.redirect_stdout(out):
                mermaid.render_and_show(diagram)
            self.assertEqual(run.call_args[0][0][:3], ['/bin/echo', '--width', '76'])
            self.assertIn('│ A │', out.getvalue())
            wait.assert_called_once()
            mmdc.assert_not_called()

    def test_render_runs_mmdc_then_replaces_itself_with_the_viewer(self):
        def render(args, **kwargs):
            Path(args[args.index('-o') + 1]).write_bytes(b'png')
            return subprocess.CompletedProcess(args, 0, '', '')

        with tempfile.TemporaryDirectory() as tmp:
            diagram = Path(tmp) / 'diagram.mmd'
            diagram.write_text('flowchart LR\nA --> B')
            with patch.object(mermaid, 'show_text', return_value=False), \
                 patch.object(mermaid, 'find_mmdc', return_value='/bin/mmdc'), \
                 patch.object(mermaid.subprocess, 'run', side_effect=render), \
                 patch.object(mermaid.os, 'execv') as execv, \
                 contextlib.redirect_stdout(io.StringIO()):
                mermaid.render_and_show(diagram)
            argv = execv.call_args[0][1]
            self.assertTrue(argv[-2].endswith('term-image.py'))
            self.assertEqual(argv[-1], str(diagram.with_suffix('.png')))


class FakeTerm:
    kind = 'rex'

    def __init__(self, selection='', copied=''):
        self._selection, self._copied, self.overlays = selection, copied, []

    def selection(self):
        return self._selection

    def copied(self):
        return self._copied

    def overlay(self, command, size=95, bg='', env=None):
        self.overlays.append((command, size))
        return 0


if __name__ == '__main__':
    unittest.main()
