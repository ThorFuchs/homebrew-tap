#!/usr/bin/env python3
# SPDX-License-Identifier: Apache-2.0
"""Build the documentation site of this tap.

    python3 Site/build.py --output _site

A tool is on the site when Formula/NAME.rb exists. Its version comes from the formula. The
commands, options, exit codes and example output come from the installed program, which must
have that version. Texts, colours and example commands are in Site/tools.json.
"""
import argparse
import html
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

SITE = Path(__file__).resolve().parent
REPOSITORY = 'https://github.com/ThorFuchs/homebrew-tap'
SITE_URL = 'https://thorfuchs.github.io/homebrew-tap/'
esc = html.escape


def run(arguments, cwd=None):
    """Run a program and return its exit status and everything it wrote."""
    done = subprocess.run(arguments, cwd=cwd, text=True, encoding='utf-8', stdin=subprocess.DEVNULL,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT, timeout=60)
    return done.returncode, done.stdout


def expect(condition, message):
    if not condition:
        sys.exit(f'error: {message}')


class Tool:
    def __init__(self, name, formula, texts):
        self.name = name
        self.__dict__.update(texts)
        source = formula.read_text()
        url = re.search(r'^  url "[^"]*/releases/download/([^/"]+)/', source, re.M)
        expect(url, f'{formula.name} has no release URL')
        self.version = url.group(1)
        self.manual = self.manual.format(version=self.version)
        expect(shutil.which(name), f'{name} is not installed')
        status, text = run([name, '--version'])
        expect(status == 0 and self.version in text.split(),
               f'{name} --version says {text.strip()!r}, the formula has {self.version}')
        self.read_reference()
        self.run_examples()

    def read_reference(self):
        """Commands as (name, summary, usage, options) and the exit codes."""
        self.reference = []
        if getattr(self, 'capabilities', False):
            data = json.loads(run([self.name, 'capabilities', '--json'])[1])
            expect(data['version'] == 1, f'{self.name} has an unknown capabilities version')
            self.exits = [(e['status'], e['meaning']) for e in data['exitStatuses']]
            for command in data['commands']:
                usage = '\n'.join(' '.join([self.name, command['name'], *form['words'],
                                            *(self.operand(o) for o in form['operands'])]) for form in self.forms(command))
                self.reference.append((command['name'], command['summary'], usage,
                                       [(self.spelling(o), o['summary']) for o in command['options']]))
            self.common = [(self.spelling(o), o['summary']) for o in data.get('commonOptions', [])]
            return
        self.common = []
        for command in self.commands:
            status, text = run([self.name, *command.split(), '--help'])
            lines = text.splitlines()
            usage = [line for line in lines if line.startswith('Usage: ')]
            expect(status == 0 and len(usage) == 1, f'{self.name} {command} --help has no usage line')
            options = [tuple(re.split(r'\s{2,}', line.strip(), maxsplit=1)) for line in lines if line.startswith('  --')]
            self.reference.append((command, lines[0], usage[0][7:].replace(self.alias, self.name, 1), options))
        exits = re.search(r'^Exit: (.+?)\.?$', run([self.name, '--help'])[1], re.M)
        expect(exits, f'{self.name} --help has no exit codes')
        codes = [entry.split(' ', 1)[0] for entry in exits.group(1).split(', ')]
        expect(codes == list(self.exit_codes), f'{self.name} --help lists the exit codes {", ".join(codes)}')
        self.exits = list(self.exit_codes.items())

    @staticmethod
    def forms(command):
        """The ways to call a command. `mdc` and `mtc` list plain operand names instead of forms."""
        if 'forms' in command:
            return command['forms']
        choices = '|'.join(command['operandChoices'])
        return [{'words': [], 'operands': [{'name': choices or name.upper(), 'repeats': False,
                                           'required': not command.get('operandsAreOptional')} for name in command['operands']]}]

    @staticmethod
    def operand(operand):
        name = operand['name'] + ('...' if operand['repeats'] else '')
        return name if operand['required'] else f'[{name}]'

    @staticmethod
    def spelling(option):
        short = [option['short']] if option.get('short') else option.get('aliases', [])
        names = ', '.join([*short, option['name']])
        if option.get('choices'):
            return f"{names} {'|'.join(option['choices'])}"
        return names

    def run_examples(self):
        """Run every example in a copy of its files, in order."""
        folder = SITE / 'examples' / self.name
        with tempfile.TemporaryDirectory() as copy:
            shutil.copytree(folder, copy, dirs_exist_ok=True)
            for example in self.examples:
                example['contents'] = [(file, (folder / file).read_text()) for file in example['files']]
                status, example['output'] = run(['/bin/sh', '-c', example['command']], cwd=copy)
                expect(status == example['exit'],
                       f"{example['command']}: exit status {status}, expected {example['exit']}\n{example['output']}")
                expect(example['output'], f"{example['command']}: no output")
        self.first = next(e for e in self.examples if e['id'] == self.teaser)


def code(identifier, text, label):
    return (f'<div class="code"><button class="copy" type="button" data-copy="{identifier}" aria-label="Copy: {esc(label)}">Copy</button>'
            f'<pre id="{identifier}" tabindex="0" role="region" aria-label="{esc(label)}"><code>{esc(text)}</code></pre></div>')


def prompt(command):
    return f'<span class="prompt" aria-hidden="true">$ </span>{esc(command)}'


def file_panel(name, text):
    return (f'<div class="panel"><header>{esc(name)}</header><pre tabindex="0" role="region" aria-label="{esc(name)}">'
            f'<code>{esc(text.rstrip())}</code></pre></div>')


def page(title, description, path, main, tools, home, current=''):
    links = [(home + '#install', 'Install'), (home + '#tools', 'Tools')]
    links += [(f'{home}{t.name}/', t.name) for t in tools]
    links += [(home + '#updates', 'Updates'), (REPOSITORY, 'GitHub')]
    nav = '\n'.join('      <a href="{}"{}>{}</a>'.format(url, ' aria-current="page"' if text == current else '', text)
                    for url, text in links)
    return f'''<!doctype html>
<!-- SPDX-License-Identifier: Apache-2.0
     Written by Site/build.py. Layout adapted from Swift JSON and Swift Math Engine (Apache-2.0). -->
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="color-scheme" content="light dark">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(description)}">
<link rel="canonical" href="{SITE_URL}{path}">
<link rel="icon" href="{home}assets/favicon.svg" type="image/svg+xml">
<link rel="stylesheet" href="{home}assets/site.css">
<link rel="stylesheet" href="{home}assets/tools.css">
<script src="{home}assets/site.js" defer></script>
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top">
  <div class="wrap top-row">
    <a class="brand" href="{home}" aria-label="Swift CLI tools, home">
      <span class="brand-mark" aria-hidden="true">&gt;_</span>
      <span class="brand-name">Swift <span>CLI tools</span></span>
    </a>
    <button class="nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav">Menu</button>
    <nav id="site-nav" class="site-nav" aria-label="Site">
{nav}
    </nav>
  </div>
</header>
{main}
<footer class="foot">
  <div class="wrap foot-grid">
    <p>The commands and outputs on this site come from the released programs: {', '.join(f'{t.name} {esc(t.version)}' for t in tools)}.</p>
    <p><a href="{REPOSITORY}">Source of this site</a> · <a href="https://thorfuchs.github.io/">All Swift packages</a></p>
  </div>
</footer>
</body>
</html>
'''


def card(tool):
    return f'''      <li class="tool tool-{tool.name}">
        <header><span class="brand-mark" aria-hidden="true">{esc(tool.name[0])}</span><h3><a href="{tool.name}/">{tool.name}</a></h3><span class="meta">{esc(tool.format)} · {esc(tool.version)}</span></header>
        <p>{esc(tool.text)}</p>
        {code(f'install-{tool.name}', f'brew install thorfuchs/tap/{tool.name}', f'Install {tool.name}')}
        <p class="links"><a href="{tool.name}/">Commands and examples</a> · <a href="{tool.documentation}">{esc(tool.engine)}</a></p>
      </li>'''


def home_page(tools):
    names = ' '.join(f'thorfuchs/tap/{t.name}' for t in tools)
    some = tools[0]
    lines = '\n\n'.join(f'<span class="tool-{t.name}">{prompt(t.first["command"])}</span>\n<span class="out">{esc(t.first["output"].rstrip())}</span>'
                        for t in tools[:2])
    upgrade = ' '.join(t.name for t in tools)
    main = f'''<main id="main">
<section class="hero" aria-labelledby="hero-title">
  <div class="wrap hero-grid">
    <div class="hero-text">
      <p class="eyebrow">macOS and Linux · Homebrew</p>
      <h1 id="hero-title">Small tools for structured text.</h1>
      <p class="lead">Each command handles one format and is built on one of the Swift engines. They work in scripts as well as by hand, and you don't need Swift to use them.</p>
      <p class="actions">
        <a class="button primary" href="#install">Install</a>
        <a class="button" href="#tools">See the tools</a>
      </p>
    </div>
    <div class="terminal"><pre tabindex="0" role="region" aria-label="Example commands with their output"><code>{lines}</code></pre></div>
  </div>
</section>

<section id="install" class="band" aria-labelledby="install-title">
  <div class="wrap">
    <h2 id="install-title">Install</h2>
    <p class="section-lead">You need <a href="https://brew.sh">Homebrew</a>, on a Mac with Apple silicon and macOS 15 or later, or on Linux.</p>
    <ol class="steps">
      <li>
        <h3>Install {'the tools' if len(tools) > 1 else some.name}</h3>
        {code('install-all', f'brew install {names}', 'Install command')}
        <p class="note">Use the full name. Homebrew then trusts the formulae you name and not the whole tap.</p>
      </li>
      <li>
        <h3>Check that it works</h3>
        {code('check', chr(10).join(f'{t.name} --version' for t in tools), 'Version command')}
      </li>
    </ol>
  </div>
</section>

<section id="tools" class="band alt" aria-labelledby="tools-title">
  <div class="wrap">
    <h2 id="tools-title">Tools</h2>
    <p class="section-lead">Names have three letters and end in c, for compiler.</p>
    <ul class="tools">
{chr(10).join(card(t) for t in tools)}
    </ul>
  </div>
</section>

<section id="updates" class="band" aria-labelledby="updates-title">
  <div class="wrap">
    <h2 id="updates-title">Updates and details</h2>
    <p class="section-lead">For all tools in this tap.</p>
    <div class="columns">
      <div><h3>Update</h3><p>Homebrew looks for new versions in this tap.</p>{code('upgrade', f'brew update{chr(10)}brew upgrade {upgrade}', 'Update commands')}</div>
      <div><h3>Remove</h3><p>This removes the programs and the tap.</p>{code('remove', f'brew uninstall {upgrade}{chr(10)}brew untap thorfuchs/tap', 'Remove commands')}</div>
      <div><h3>Systems</h3><p><strong>macOS</strong> 15 or later on Apple silicon. The programs are signed with a Developer ID and notarized by Apple.</p><p><strong>Linux</strong> on arm64 and x86_64 with glibc 2.34 or later, for example Ubuntu 22.04 or Debian 12.</p></div>
      <div><h3>Problems</h3><p>Trouble installing a tool belongs in <a href="{REPOSITORY}/issues">this repository</a>. Trouble with what a tool does belongs with its engine: {', '.join(f'<a href="{t.repository}/issues">{esc(t.engine)}</a>' for t in tools)}.</p></div>
    </div>
  </div>
</section>
</main>'''
    return page('Swift CLI tools', 'Command line tools for JSON, Liquid and other formats, for macOS and Linux. Install them with Homebrew.'
                if len(tools) > 1 else 'Command line tools for macOS and Linux. Install them with Homebrew.', '', main, tools, './')


def example_block(tool, example):
    files = ''.join(file_panel(name, text) for name, text in example['contents'])
    result = (f'<div class="panel output"><header>Terminal<span>exit status {example["exit"]}</span></header>'
              f'<pre class="command"><code>{prompt(example["command"])}</code></pre>'
              f'<pre tabindex="0" role="region" aria-label="Output"><code>{esc(example["output"].rstrip())}</code></pre></div>')
    body = f'<div class="pair"><div>{files}</div><div>{result}</div></div>' if files else result
    return f'''    <article class="example" id="{example['id']}" aria-labelledby="{example['id']}-title">
      <h3 id="{example['id']}-title">{esc(example['title'])}</h3>
      <p>{esc(example['text'])}</p>
      {body}
    </article>'''


def option_table(options):
    rows = ''.join(f'<tr><td><code>{esc(name)}</code></td><td>{esc(summary)}</td></tr>' for name, summary in options)
    return (f'<div class="scroll"><table class="facts-table options"><thead><tr><th scope="col">Option</th><th scope="col">Effect</th></tr></thead>'
            f'<tbody>{rows}</tbody></table></div>') if options else ''


def tool_page(tool, tools):
    commands = '\n'.join(
        f'      <details><summary><strong>{esc(name)}</strong><span>{esc(summary)}</span></summary>'
        f'<div class="body"><pre tabindex="0" role="region" aria-label="Usage"><code>{esc(usage)}</code></pre>{option_table(options)}</div></details>'
        for name, summary, usage, options in tool.reference)
    if tool.common:
        commands += ('\n      <details><summary><strong>Every command</strong><span>Options that all commands accept.</span></summary>'
                     f'<div class="body">{option_table(tool.common)}</div></details>')
    exits = ''.join(f'<tr><td>{status}</td><td>{esc(meaning[0].upper() + meaning[1:])}</td></tr>' for status, meaning in tool.exits)
    completions = (f'<p class="note">{esc(tool.completions)} <a href="https://docs.brew.sh/Shell-Completion">Set up your shell</a></p>'
                   if getattr(tool, 'completions', '') else '')
    main = f'''<main id="main" class="tool-{tool.name}">
<section class="hero" aria-labelledby="hero-title">
  <div class="wrap hero-grid">
    <div class="hero-text">
      <p class="eyebrow">{tool.name} · {esc(tool.format)}</p>
      <h1 id="hero-title">{esc(tool.headline)}</h1>
      <p class="lead">{esc(tool.text)}</p>
      <dl class="release-facts">
        <div><dt>Version</dt><dd><a href="{tool.repository}/releases/tag/{esc(tool.version)}">{esc(tool.version)}</a></dd></div>
        <div><dt>Also installed as</dt><dd><code>{esc(tool.alias)}</code></dd></div>
        <div><dt>Engine</dt><dd><a href="{tool.documentation}">{esc(tool.engine)}</a></dd></div>
      </dl>
    </div>
    <div>{code('install', f'brew install thorfuchs/tap/{tool.name}', f'Install {tool.name}')}{completions}</div>
  </div>
</section>

<section id="examples" class="band" aria-labelledby="examples-title">
  <div class="wrap">
    <h2 id="examples-title">Examples</h2>
    <p class="section-lead">These commands ran with {tool.name} {esc(tool.version)} when this page was built.</p>
{chr(10).join(example_block(tool, e) for e in tool.examples)}
  </div>
</section>

<section id="commands" class="band alt" aria-labelledby="commands-title">
  <div class="wrap">
    <h2 id="commands-title">Commands</h2>
    <p class="section-lead">Read from the program itself.{long_name}</p>
    <div class="reference">
{commands}
    </div>
    <p class="links"><a href="{tool.manual}">Full manual for {esc(tool.version)}</a></p>
  </div>
</section>

<section id="exit-codes" class="band" aria-labelledby="exit-codes-title">
  <div class="wrap">
    <h2 id="exit-codes-title">Exit codes</h2>
    <p class="section-lead">A script can read the result from the exit code.</p>
    <div class="panel scroll"><table class="facts-table exit-codes"><thead><tr><th scope="col">Code</th><th scope="col">Meaning</th></tr></thead><tbody>{exits}</tbody></table></div>
  </div>
</section>
</main>'''
    # dgc calls itself dgc; the older tools use their long name.
    help_text = run([tool.name, 'help'])[1] or ''
    long_name = '' if help_text.startswith(tool.name + ' ') else f' Help in the terminal uses the longer name <code>{esc(tool.alias)}</code>.'
    return page(f'{tool.name}: {tool.headline.rstrip(".")}', tool.text, f'{tool.name}/', main, tools, '../', tool.name)


def tool_colors(tools):
    keys = ('--accent', '--accent-strong', '--accent-soft')
    rule = lambda t, mode: f'.tool-{t.name} {{ ' + ' '.join(f'{k}: {v};' for k, v in zip(keys, t.colors[mode])) + ' }'
    light, dark = ('\n'.join(rule(t, mode) for t in tools) for mode in ('light', 'dark'))
    return f'/* Written by Site/build.py from Site/tools.json. */\n{light}\n@media (prefers-color-scheme: dark) {{\n{dark}\n}}\n'


def main():
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument('--output', type=Path, required=True, help='new or empty directory')
    parser.add_argument('--formulae', type=Path, default=SITE.parent / 'Formula')
    options = parser.parse_args()
    os.environ.update(NO_COLOR='1', LC_ALL='C.UTF-8')
    texts = json.loads((SITE / 'tools.json').read_text())
    formulae = sorted(options.formulae.glob('*.rb'))
    missing = [f.stem for f in formulae if f.stem not in texts]
    expect(formulae and not missing, f'Site/tools.json has no entry for: {", ".join(missing)}')
    tools = [Tool(f.stem, f, texts[f.stem]) for f in formulae]
    out = options.output
    expect(not out.exists() or not any(out.iterdir()), f'{out} is not empty')
    shutil.copytree(SITE / 'assets', out / 'assets', dirs_exist_ok=True)
    (out / 'assets' / 'tools.css').write_text(tool_colors(tools))
    (out / 'index.html').write_text(home_page(tools))
    for tool in tools:
        (out / tool.name).mkdir()
        (out / tool.name / 'index.html').write_text(tool_page(tool, tools))
    print(f"{out}: {', '.join(f'{t.name} {t.version}' for t in tools)}")


if __name__ == '__main__':
    main()
