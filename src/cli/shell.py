#! /usr/bin/env python
# -*- coding: utf-8 -*-
#
#############################################################
#                                                           #
#      Copyright @ 2024 -  Dashingsoft corp.                #
#      All rights reserved.                                 #
#                                                           #
#      Pyarmor                                              #
#                                                           #
#      Version: 9.1.0 -                                     #
#                                                           #
#############################################################
#
#
#  @File: cli/shell.py
#
#  @Author: Jondy Zhao (pyarmor@163.com)
#
#  @Create Date: Fri Nov 15 10:52:00 CST 2024
#
import configparser
import cmd
import glob
import json
import shlex

from .model import SECTIONS, GROUPS


def load_configer(filenames, encoding, cfgpath):
    cfg = configparser.ConfigParser(
        empty_lines_in_values=False,
        defaults={'cfgpath': cfgpath},
        interpolation=configparser.ExtendedInterpolation(),
    )
    cfg.read(filenames, encoding=encoding)
    if not (cfg.defaults().get('cfgpath', cfgpath) == cfgpath):
        cfg.set(configparser.DEFAULTSECT, 'cfgpath', cfgpath)
    return cfg


class CfgEntity:
    """Store option to cfg file"""

    def __init__(self, cfgfiles, encoding=None, **kwargs):
        self._cfgfiles = cfgfiles
        self._reader = None
        self._writer = None
        self._index = -1
        self._encoding = encoding
        self._cfgdefaults = kwargs

    def _load_cfg(self, filenames):
        encoding = self._encoding
        cfgpath = self._cfgdefaults.get('cfgpath')
        return load_configer(filenames, encoding, cfgpath)

    @property
    def cfgfile(self):
        return self._cfgfiles[self._index]

    @property
    def reader(self):
        if self._reader is None:
            self._reader = self._load_cfg(self._cfgfiles)
        return self._reader

    @property
    def writer(self):
        if self._writer is None:
            self._writer = self._load_cfg(self.cfgfile)
        return self._writer

    def store(self, sect, opt, value):
        for cfg in (self.writer, self.reader):
            if not cfg.has_section(sect):
                cfg.add_section(sect)
            cfg.set(sect, opt, value)

    def fetch(self, sect, opt):
        cfg = self.reader
        if cfg.has_section(sect):
            return cfg[sect].get(opt, None)

    def remove(self, sect, opt=None):
        for cfg in (self.writer, self.reader):
            if cfg.has_section(sect):
                if opt is None:
                    cfg.remove_section(sect)
                else:
                    cfg.remove_option(sect, opt)

    def reset(self, index):
        if self._index == index:
            return
        self._index = index
        self._reader = self._writer = None

    def save(self):
        with open(self.cfgfile, 'w', encoding=self._encoding) as f:
            self.writer.write(f)


class Domain:

    def __init__(self, name, default='pyarmor'):
        self.name = name
        self._dirty = False

        self._sections = []
        self._groups = []

        self._default = Section(default, parent=self)
        self._cfgentity = None
        self._children = None

    @property
    def qualname(self):
        return self.name

    @property
    def title(self):
        return '(%s) ' % self.name

    @property
    def dirty(self):
        return self._dirty

    @dirty.setter
    def dirty(self, value):
        self._dirty = value

    @property
    def groups(self):
        for x in self._groups:
            yield x

    @property
    def sections(self):
        for x in self._sections:
            yield x

    @property
    def options(self):
        if self._default:
            for x in self._default.options:
                yield x

    @property
    def children(self):
        if self._children is None:
            items = {x.name: x for x in self.groups}
            items.update({x.name: x for x in self.sections})
            self._children = items
        return self._children

    @property
    def cfgentity(self):
        return self._cfgentity

    def link(self, cfgentity):
        self._cfgentity = cfgentity

    def save(self, force=False):
        cfgentity = self._cfgentity
        if (self.dirty or force) and cfgentity:
            cfgentity.save()
            self._dirty = False

    def add_section(self, name):
        if self._default and self._default.name == name:
            return
        self._sections.append(Section(name, parent=self))

    def add_group(self, name, sections):
        group = Group(name, parent=self)
        group.add_sections(sections)
        self._groups.append(group)


class Section:

    def __init__(self, name, parent=None):
        self.parent = parent
        self.name = name
        self.models = SECTIONS.get(name, [])
        self._options = None
        self._children = {}

    @property
    def qualname(self):
        parent = self.parent
        name = self.name
        return ':'.join([parent.qualname, name])

    @property
    def title(self):
        return '({0})[{1}] '.format(*self.qualname.split(':', 1))

    @property
    def options(self):
        if self._options is None:
            self._options = [x.factory(self) for x in self.models]

        for x in self._options:
            yield x

    @property
    def children(self):
        return self._children

    def find(self, name):
        for opt in self.options:
            if name == opt.name:
                return opt

    @property
    def cfgentity(self):
        return self.parent.cfgentity

    def store(self, opt, value):
        self.cfgentity.store(self.name, opt, value)

    def fetch(self, opt):
        return self.cfgentity.fetch(self.name, opt)

    def remove(self, opt):
        self.cfgentity.remove(self.name, opt)


class Group(Section):

    def __init__(self, name, parent=None, sections=None):
        super().__init__(name, parent=parent)
        self._groups = []
        self._sections = []

    @property
    def group(self):
        for x in self._group:
            yield x

    @property
    def sections(self):
        for x in self._sections:
            yield x

    @property
    def children(self):
        if self._children is None:
            items = {x.name: x for x in self.groups}
            items.update({x.name: x for x in self.sections})
            self._children = items
        return self._children

    def add_group(self, name, sections):
        group = Group(name, parent=self)
        group.add_sections(sections)
        self._group.append(group)

    def add_sections(self, sections):
        self._sections.extend([
            Section(x, parent=self) for x in sections
        ])


def init_domains(ctx, filenames):
    entity = CfgEntity(
        filenames,
        encoding=ctx.encoding,
        cfgpath=ctx.project_cfgpath()
    )

    gs = Domain('global')
    ls = Domain('local')
    ps = Domain('project', default='project')

    gs.link(entity)
    ls.link(entity)
    ps.link(entity)

    sections = 'finder', 'builder', 'runtime', 'pack'
    [(gs.add_section(x), ls.add_section(x)) for x in sections]

    for domain in (gs, ls):
        for name in ('filter', 'bcc'):
            domain.add_group(name, GROUPS[name])

    ps.add_section('rft')
    ps.add_section('mini')
    ps.add_section('vmc')
    ps.add_section('ecc')
    ps.add_section('pack')

    return entity, {'global': gs, 'local': ls, 'project': ps}


def load_project_domain(ctx, filenames):
    entity, domains = init_domains(ctx, filenames)
    return domains['project']


class PyarmorShell(cmd.Cmd):
    """Pyarmor shell with command completer.

    The completer works since Python 3.13 on MacOS.
    """

    intro = 'Type help or ? to list commands.\n'
    col = 60

    pattern_alls = '-a', '*', ''

    def __init__(self, ctx, domain='project'):
        super().__init__()
        self.ctx = ctx
        self._entity, self._domains = init_domains(
            ctx,
            [ctx.default_config,
             ctx.global_config,
             ctx.local_config]
        )
        self._domain = self._section = self._domains[domain]

    def start(self):
        # Refer to Python-3.14.0/Lib/pdb.py
        while True:
            try:
                self.cmdloop()
                break
            except KeyboardInterrupt:
                break
            except Exception as e:
                self.error(str(e))
                self.intro = None

    @property
    def prompt(self):
        return self.section.title

    @property
    def domain(self):
        return self._domain

    @property
    def section(self):
        return self._section

    def printf(self, *args):
        print(*args)

    def error(self, msg):
        print(f'Error: {msg}')

    def default(self, line):
        return (self.do_exit() if line == 'EOF' else
                super().default(line))

    def get_sections(self, name=''):
        obj = self.section
        sects = [x for x in getattr(obj, 'groups', [])]
        sects.extend([x for x in getattr(obj, 'sections', [])])
        return (sects if name in self.pattern_alls else
                [x for x in sects if x.name.startswith(name)])

    def get_options(self, name=''):
        options = [x for x in self.section.options]
        return (options if name in self.pattern_alls else
                [x for x in options if x.name.startswith(name)])

    def find(self, opt, silent=False):
        for item in self.section.options:
            if item.name == opt:
                return item
        if not silent:
            raise ValueError(f'no found option "{opt}"')

    def save(self):
        self._domain.save()

    def do_exit(self, arg=None):
        """Finish config and exit"""
        self.save()
        self.printf('')
        self.printf('Thank you for using Pyarmor')
        return True
    do_q = do_exit

    def do_use(self, arg):
        """Switch domain by one of forms:
            use global
            use local
            use project
        """
        names = list(self._domains.keys())
        if arg not in names:
            self.printf('Invalid name: ', arg)
            self.printf('Please type one of', str(names))
        elif self._domain.name == arg:
            pass
        else:
            self._domain.save()
            if arg == 'global':
                self._entity.reset(index=1)
            elif self._domain.name == 'global':
                self._entity.reset(index=-1)
            self._domain = self._domains[arg]
            self._section = self._domain

    def do_ls(self, arg):
        """List all the available items in current domain"""
        sections = self.get_sections(arg)
        if sections:
            self.printf('Sections:')
            self.columnize([x.name for x in sections], self.col)
            self.printf('')

        options = self.get_options(arg)
        if options:
            self.printf('Options:')
            self.columnize([x.name for x in options], self.col)
            self.printf('')

    def do_cd(self, arg):
        """Switch to section:
            cd <name>
            cd ..
        """
        if arg == '..':
            if self._section is not self._domain:
                self._section = self._section.parent
        elif arg:
            item = self.section.children.get(arg)
            if not item:
                raise ValueError(f'no this item "{arg}"')
            self._section = item
        else:
            self._section = self._domain

    def _check_arg(self, arg, err):
        if not arg:
            raise ValueError(err)

    def _check_arg_2(self, arg, err):
        if not arg or arg.find(' ') == -1:
            raise ValueError(err)

    def do_get(self, arg):
        """Show option value:
            get <name>
        """
        self._check_arg(arg, 'missing option')
        opt = self.find(arg)
        self._show_option(opt)

    def _show_section(self, sect):
        self.do_ls('')
        self.printf('\n'.join(filter(None, [
            x.info_value() for x in sect.options
        ])))

    def _show_option(self, opt):
        info = opt.info_value(short=False)
        self.printf(info if info else 'no value for this option')

    def do_info(self, arg):
        """List all sections, options, and their values:
            info
            info <name>
        """
        if arg == '':
            self._show_section(self.section)
            return
        item = self.section.children.get(arg)
        if item:
            self.do_cd(arg)
            self._show_section(self.section)
            self.do_cd('..')
        else:
            opt = self.find(arg)
            self.printf(opt.info())

    def do_set(self, arg):
        """Set option value:
            set <name> <value>
            set <name> -- <complex value>

        For example
            set auto_search 1
            set pyi_options -- --clean --icon app.icon
        """
        self._check_arg_2(arg, 'missing value for option')
        name, value = arg.split(None, 1)
        opt = self.find(name)
        # c = value[:1]
        # if c in ('"', "'"):
        #     value = value.strip(c)
        opt.value = value
        self._domain.dirty = True

    def do_reset(self, arg):
        """Clear option value:
            reset <name>
        """
        self._check_arg(arg, 'missing option')
        opt = self.find(arg)
        opt.reset()
        self._domain.dirty = True
        self.printf(f'clear option "{arg}"')

    def do_push(self, arg, silent=False):
        """Append item to list option:
             push <name> <value> ...
             push <name> -- <value> ...
             push <name> "<value>"

        For examples,
            push excludes mytest1 mytest2
            push pyi_options -- --hidden-import wiki
            push rft_attr_rules "option value with blank"
        """
        self._check_arg_2(arg, 'missing value')
        name, value = arg.split(None, 1)
        opt = self.find(name)
        for x in shlex.split(value):
            opt.push(x)
        self._domain.dirty = True
        self.do_get(name)

    def do_pop(self, arg):
        """Remove one item from list option:
            pop <name> <value> ...
            pop <name> -- <value> ...
            pop <name> "<value>"
        """
        self._check_arg_2(arg, 'missing value')
        name, value = arg.split(None, 1)
        opt = self.find(name)
        for x in shlex.split(value):
            opt.pop(x)
        self._domain.dirty = True
        self.do_get(name)

    def todo_build(self, arg):
        """Build project: build target"""

    def complete_use(self, text, line, begidx, endidx):
        return [x for x in self._domains.keys() if x.startswith(text)]

    def complete_cd(self, text, line, begidx, endidx):
        return [x for x in self.section.children.keys() if x.startswith(text)]

    def complete_info(self, text, line, begidx, endidx):
        return ([x.name for x in self.get_options(text)] +
                [x for x in self.section.children.keys()
                 if x.startswith(text)])

    def complete_get(self, text, line, begidx, endidx):
        return [x.name for x in self.get_options(text)]
    complete_reset = complete_get

    def complete_set(self, text, line, begidx, endidx):
        fields = line[:begidx].split()
        n = len(fields)
        if n == 1:
            return [x.name for x in self.get_options(text)]
        item = self.find(fields[1])
        if item and hasattr(item, 'complete'):
            return item.complete(text)
    complete_push = complete_pop = complete_set

    def complete_pop(self, text, line, begidx, endidx):
        fields = line[:begidx].split()
        n = len(fields)
        if n == 1:
            return [x.name for x in self.get_options(text)]
        item = self.find(fields[1])
        if item and hasattr(item, 'complete'):
            return item.complete(text, remove=True)

    def complete_load(self, text, line, begidx, endidx):
        if len(line[:begidx].split()) == 1:
            return glob.glob(f'{text}*')
    complete_store = complete_load

    def _do_load(self, arg):
        """Load project settings from json file."""
        self._check_arg(arg, 'missing filename')
        self._load_json_config(arg)
        self._domain.dirty = True

    def _do_store(self, arg):
        """Store project settings to json file."""
        self._check_arg(arg, 'missing filename')
        self._store_json_config(arg)

    def _load_json_config(self, filename):
        with open(filename, encoding='utf-8') as fp:
            env = json.load(fp)

        def set_raw(sect, name):
            data = env.get(name)
            for opt in sect.options:
                value = data.get(opt.name, None)
                if value:
                    assert isinstance(value, str)
                    opt.value = value

        domain = self._domains['project']
        set_raw(domain, 'project')
        [set_raw(x, x.name) for x in domain.sections]

    def _store_json_config(self, filename):
        """Store each option raw data to json file."""
        domain = self._domains['project']

        def get_raw(sect):
            return {opt.name: opt._value for opt in sect.options}

        env = {x.name: get_raw(x) for x in domain.sections}
        env['project'] = get_raw(domain)

        with open(filename, 'w', encoding='utf-8') as fp:
            json.dump(env, fp)


if __name__ == '__main__':
    from os.path import join as joinpath, abspath, expanduser

    from .context import Context

    home = joinpath('~', '.pyarmor')
    home = abspath(expanduser(home))

    ctx = Context(home)
    PyarmorShell(ctx).cmdloop()
