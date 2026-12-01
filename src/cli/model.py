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
#  @File: cli/model.py
#
#  @Author: Jondy Zhao (pyarmor@163.com)
#
#  @Create Date: Sun Dec  8 07:36:16 CST 2024
#
from textwrap import dedent, shorten


class Item:

    def __init__(self, name, cls=None, require=False, many=False):
        self.name = name
        self.cls = cls
        self.require = require
        self.many = many


class OptionModel:

    def __init__(self, name, cls=None, **kwargs):
        self.name = name
        self.cls = cls
        self.kwargs = kwargs

    def factory(self, parent):
        kwargs = self.kwargs
        many = kwargs.get('many')
        Cls = globals().get(self.cls, TextOption)
        return (
            ListOption(self.name, Cls, parent=parent, **kwargs)
            if many else
            Cls(self.name, parent=parent, **kwargs)
        )


class Option:

    def __init__(self, name, parent=None, **kwargs):
        self.name = name
        self.parent = parent
        self.kwargs = kwargs
        self._value = None

    @property
    def description(self):
        return dedent(self.kwargs.get('description', ''))

    @property
    def value(self):
        """any: return real value of this option.

        if this option is not set, return its default value

        if no default value, return None
        """
        if self._value is None:
            self._value = self.parent.fetch(self.name)
            if self._value is None:
                return self.default_value()
        return self.normalize(self._value)

    def normalize(self, value):
        assert isinstance(value, str)
        self.check(value)
        return value

    @value.setter
    def value(self, data: str):
        if data:
            self.check(data)
            self._value = data
            self.parent.store(self.name, data)
        else:
            self.reset()

    def default_value(self, raw=False):
        value = self.kwargs.get('value')
        if value is not None:
            data = str(value)
            self.check(data)
            return data if raw else self.normalize(data)

    def get(self):
        """str: return raw data for this option."""
        if self._value is None:
            self._value = self.parent.fetch(self.name)
            if self._value is None:
                return self.default_value(raw=True)
        return self._value

    def get_value(self, raw):
        return self.normalize(raw)

    def check(self, data: str):
        """Raise ValueError if not data is invalid."""

    def info_value(self, short=True):
        value = self.get()
        default = self._value is None

        if value is None:
            return

        if short:
            return '%-20s= %s' % (self.name, shorten(value, 40))

        fmt = '%-10s: %s'
        fields = [
            ('section', self.parent.name),
            ('option', self.name),
            ('(value)' if default else 'value', value)
        ]
        return '\n'.join([fmt % item for item in fields])

    def info(self):
        return self.description

    def reset(self):
        """Clear option settings"""
        self.parent.remove(self.name)
        self._value = None


class NameOption(Option):

    def check(self, value):
        if not value.isidentifier():
            raise ValueError(f'invalid name {value}')


class BoolOption(Option):

    def check(self, data: str):
        if data not in ('0', '1'):
            raise ValueError(f'"{data}" is not valid bool value')

    def normalize(self, value):
        self.check(value)
        return int(value)


class IntOption(Option):

    def check(self, data: str):
        int(data)

    def normalize(self, value):
        self.check(value)
        return int(value)


class EnumOption(Option):

    @property
    def choices(self):
        return self.kwargs.get('choices', [])

    def check(self, data: str):
        rlist = self.choices
        if data not in rlist:
            raise ValueError(f'invalid "{data}", not in {rlist}')


class EnumIntOption(EnumOption):

    def check(self, data: str):
        rlist = self.choices
        n = int(data)
        if n not in rlist:
            raise ValueError(f'invalid "{data}", not in {rlist}')

    def normalize(self, value):
        self.check(value)
        return int(value)


class TextOption(Option):
    pass


class ListOption(Option):

    def __init__(self, name, cls, parent=None, **kwargs):
        self.name = name
        self.parent = parent
        self.kwargs = kwargs
        self.sep = kwargs.get(
            'sep',
            ' ' if isinstance(cls, (NameOption, EnumOption)) else
            ', ' if isinstance(cls, PathOption) else
            None
        )

        assert not isinstance(cls, ListOption)
        self._item = cls(name, parent=parent, **kwargs)
        self._value = None

    def _get_items(self, value):
        sep = self.sep
        if sep == ' ':
            return value.split()
        if sep is None:
            return value.splitlines()

        items = []
        sep = sep.strip()
        for line in value.splitlines():
            items.extend(line.split(sep))
        return [x.strip().replace('%20%', ' ') for x in items]

    def normalize(self, value):
        item = self._item
        return [item.get_value(x) for x in self._get_items(value)]

    def check(self, data):
        return self.normalize(data)

    @property
    def value(self):
        if self._value is None:
            self._value = self.parent.fetch(self.name)
            if self._value is None:
                return self.default_value()
        return self.normalize(self._value)

    @value.setter
    def value(self, data: str):
        if data:
            self.check(data)
            self._value = data
            self.parent.store(self.name, data)
        else:
            self.reset()

    def default_value(self, raw=False):
        value = self.kwargs.get('value')
        if value is not None:
            data = str(value)
            result = self.normalize(data)
            return data if raw else result

    def get(self):
        """str: return raw data for this option."""
        value = self.value
        if value is not None:
            sep = self.sep
            return ('\n' if sep is None else sep).join(value)

    def push(self, data: str):
        if self._value:
            items = self._get_items(self._value)
            value = data.strip()
            if value in items:
                raise ValueError(f'duplicated value "{value}"')
            items.append(value)
            self.value = '\n'.join(items)
        else:
            self.value = data.strip()

    def pop(self, data: str):
        if self._value:
            items = self._get_items(self._value)
            items.remove(data.strip())
            self.value = '\n'.join(items)

    def load(self, filename):
        with open(filename, encoding='utf-8') as f:
            self.value = f.read()

    def store(self, filename):
        with open(filename, 'w', encoding='utf-8') as f:
            f.write(self.get())


class PathOption(TextOption):
    """
    It could be relative path or absolute path.

    It also could specify one alias for path by suffix:

        path@alias

    For example, package name is different from final path name:

        path@pkg.module
    """


class PatternOption(TextOption):
    """re or fnmatch pattern"""
    pass


class DictOption(Option):
    pass


class RftNamePattern(TextOption):
    """Match ast.Name in ast.Tree

    Each pattern includes 2 parts:

    - ModulePattern: fnmatchcase pattern, match module

    - NamePattern: fnmatchcase pattern, match function/class/name
    """


class RftAttrFilter(TextOption):
    """Filter ast.Attribute transformed to setattr/getattr

    Each ruler include 3 patterns

    - ModulePattern: fnmatchcase pattern, match module

    - ScopePattern: fnmatchcase pattern, match function/class

    - AttributePattern: fnmatchcase pattern, match attribute

      a: match any attribute "a"
      b.a: match only "b.a"
      a*: match any attribute startswith "a"
      b.a*: match any "b" attribute which startswith "a"
      b*.a: match any attribute "a" in parent startswith "b"
      ().a: parent is function call
      [].a: parent is subscript

      *.a: same as "a"
    """


rft_rename_attribute_desc = """
When don't know how to rename attribute

  - ask: query user interactively
  - log: log it but no rename
  - yes: always rename
  - no: do thing
  - err: raise error quit
"""
rft_rename_attribute_choices = ('ask', 'log', 'yes', 'no', 'err')

rft_argument_mode_desc = """
How to rename argument

- 0: no rename arguments
- 1: rename posonly arguments
- 2: rename kwonly arguments
- 3: rename all arguments
"""
rft_argument_mode_choices = 0, 1, 2, 3

untouched_nodes_desc = """
Advanced usage for vmc/ecc scripts
"""

untouched_nodes_choices = (
    'Return', 'TryStar', 'Try', 'With', 'Raise', 'Delete'
)


PACK_SECTION = [
    OptionModel(
        name='enable',
        cls='BoolOption',
        value=0,
    ),
    OptionModel(
        name='pyi_options',
        cls='TextOption',
        many=True,
    ),
]


SECTIONS = {
    'pyarmor': [],
    'finder': [],
    'builder': [],
    'pack': PACK_SECTION,

    # Group: filter
    'assert.import': [],
    'assert.call': [],
    'mix.str': [],

    # Group bcc
    'bcc': [],

    # Scope project
    'project': [

        OptionModel(
            name='src',
            cls='PathOption',
            examples=[
                '', '.', 'src', '../src',
                '/home/jondy/project/src1',
                'my projects/project/src4'
                'C:\\test\\src2', 'C:\\工程\\src3',
            ]
        ),

        OptionModel(
            name='scripts',
            cls='PathOption',
            many=True,
            restricts=[
                'ext should be .py, .pyw',
                'relative to src, or absolute path',
            ],
            examples=['foo.py', 'test/run.py']
        ),

        OptionModel(
            name='modules',
            cls='PathOption',
            many=True,
        ),

        OptionModel(
            name='packages',
            cls='PathOption',
            many=True,
        ),

        # Only match name, no path separator
        OptionModel(
            name='excludes',
            cls='TextOption',
            sep=', ',
            many=True,
            examples=['__pycache__', 'test*']
        ),

        OptionModel(
            name='recursive',
            cls='BoolOption',
            value=0,
        ),
        OptionModel(
            name='rpaths',
            cls='PathOption',
            many=True,
        ),
    ],

    'pack': PACK_SECTION,

    'rft': [
        OptionModel(
            name='remove_assert',
            cls='BoolOption',
            value=0,
        ),
        OptionModel(
            name='remove_docstr',
            cls='BoolOption',
            value=0,
        ),
        OptionModel(
            name='builtin_mode',
            cls='BoolOption',
            value=0,
        ),
        OptionModel(
            name='argument_mode',
            cls='EnumIntOption',
            description=rft_argument_mode_desc,
            choices=rft_argument_mode_choices,
            value=3,
        ),
        OptionModel(
            name='export_mode',
            cls='BoolOption',
            value=0,
        ),
        OptionModel(
            name='extra_builtins',
            cls='NameOption',
            many=True,
        ),
        OptionModel(
            name='exclude_names',
            cls='RftNamePattern',
            many=True,
        ),
        OptionModel(
            name='exclude_funcs',
            cls='RftNamePattern',
            many=True,
        ),
        OptionModel(
            name='rename_module_mode',
            cls='EnumIntOption',
            choices=(0, 1, 2),
            value=0,
        ),
        OptionModel(
            name='untouched_module_names',
            cls='EnumOption',
            many=True,
        ),
        OptionModel(
            name='external_types',
            cls='NameOption',
            many=True,
        ),
        OptionModel(
            name='include_attrs',
            cls='NameOption',
            many=True,
        ),
        OptionModel(
            name='external_attrs',
            cls='NameOption',
            many=True,
        ),
        OptionModel(
            name='attr_rules',
            cls='RftAttrFilter',
        ),
        OptionModel(
            name='call_rules',
            cls='RftAttrFilter',
        ),
        OptionModel(
            name='arg_rules',
            cls='RftAttrFilter',
        ),
        OptionModel(
            name='var_types',
            cls='DictOption',
        ),

        OptionModel(
            name='obf_attribute',
            cls='BoolOption',
        ),
        OptionModel(
            name='obf_attr_filters',
            cls='RftAttrFilter',
        ),
        OptionModel(
            name='rft_import',
            cls='BoolOption',
        ),
        OptionModel(
            name='rft_ximport',
            cls='BoolOption',
        ),
        OptionModel(
            name='wildcard_import_table',
            cls='DictOption',
        ),
    ],
    'mini': [
        OptionModel(
            name='import_from',
            cls='NameOption',
            value='pyarmor.mini.pyarmor_mini',
        ),
    ],
    'vmc': [
        OptionModel(
            name='return_mode',
            cls='BoolOption',
            value=1,
        ),
        OptionModel(
            name='untouched_nodes',
            cls='EnumOption',
            many=True,
            description=untouched_nodes_desc,
            choices=untouched_nodes_choices,
        ),
    ],
    'ecc': [
        OptionModel(
            name='return_mode',
            cls='BoolOption',
            value=1,
        ),
        OptionModel(
            name='untouched_nodes',
            cls='EnumOption',
            many=True,
            description=untouched_nodes_desc,
            choices=untouched_nodes_choices,
        ),
    ],
}


GROUPS = {
    'filter': ('assert.import', 'assert.call', 'mix.str'),
    'bcc': ('bcc',
            'linux.x86_64.bcc', 'linux.x86.bcc',
            'linux.aarch64.bcc', 'linux.armv7.bcc',
            'darwin.x86_64.bcc', 'darwin.aarch64.bcc',
            'windows.x86_64.bcc', 'windows.x86.bcc',
            'android.x86_64.bcc', 'android.x86.bcc',
            'android.aarch64.bcc', 'android.armv7.bcc',
            'alpine.x86_64.bcc', 'alpine.aarch64.bcc',
            'freebsd.x86_64.bcc'),
}

BUSINESS_MODELS = {

    'Project': [
        Item('scripts', cls='Python.Script', many=True),
        Item('modules', cls='Python.Module', many=True),
        Item('packages', cls='Python.Package', many=True),
    ],

    'StdScript': [
        Item('script', cls='Python.Script', require=True),
        Item('pyarmor_runtime', cls='Python.Extension', require=True),
    ],

    'MiniScript': [
        Item('script', cls='Python.Script', require=True),
        Item('pyarmor_mini', cls='Python.Extension', require=True),
    ],

    'EccScript': [
        Item('script', cls='Python.Script', require=True),
        Item('pyarmor_ecc', cls='Python.Extension', require=True),
    ],

    'VmcScript': [
        Item('script', cls='Python.Script', require=True),
        Item('pyarmor_ecc', cls='Python.Extension', require=True),
    ],

    'RftScript': [
        Item('script', cls='Python.Script', require=True),
    ]
}
