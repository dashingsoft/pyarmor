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
from textwrap import dedent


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
        Cls = globals().get(self.cls, Option)
        return Cls(self.name, parent=parent, model=self)

    @property
    def many(self):
        """This option may has many values"""
        return self.kwargs.get('many')

    @property
    def value(self):
        """The default value for this option"""
        return self.kwargs.get('value')

    def hints(self):
        return [('Type', self.cls), ('Many', self.many)]


class Option:

    def __init__(self, name, parent=None, model=None):
        self.name = name
        self.parent = parent
        self.model = model
        self._value = None

    @property
    def value(self):
        """any: return real value of this option.

        if this option is not set, return its default value

        if no default value, return None
        """
        if self._value is None:
            self._value = self.parent.fetch(self.name)
            if self._value is None:
                return self.model.value
        return self.normalize()

    @value.setter
    def value(self, data: str):
        if data:
            self.check(data)
            self._value = data
            self.parent.store(self.name, data)
        else:
            self.reset()

    def get(self):
        """str: return raw data for this option."""
        if self._value is None:
            # TODO: not right if default value is list
            if self.model.value is not None:
                return str(self.model.value)
        return self._value

    def check(self, data: str):
        pass

    def normalize(self):
        v = self._value
        assert isinstance(v, str)
        self.check(v)
        return v.splitlines() if self.model.many else v

    def hints(self):
        return ''

    def usage(self):
        fmt = '%-20s: %s'
        hints = [self.hints()]
        hints.extend([(fmt % x) for x in self.model.hints()])
        if getattr(self, 'get_choices', None):
            values = ', '.join(self.get_choices())
            hints.append(fmt % ('Available values', values))
        hints.append('')
        return '\n'.join(hints)

    def push(self, data: str):
        if self._value:
            items = self._value.splitlines()
            value = data.strip()
            if value in items:
                return
            items.append(value)
            self.value = '\n'.join(items)
        else:
            self.value = data.strip()

    def pop(self, data: str):
        if self._value:
            items = self._value.splitlines()
            try:
                items.remove(data.strip())
            except ValueError:
                pass
            else:
                self.value = '\n'.join(items)

    def reset(self):
        """Clear option settings"""
        self.parent.remove(self.name)
        self._value = None


class PathOption(Option):
    pass


class PkgPathOption(PathOption):
    """
    It could be relative path or absolute path.

    If package name is different from last path, use suffix format:

        path@pkgname

    """

    def hints(self):
        return dedent(PkgPathOption.__doc__)


class FileOption(PathOption):
    pass


class BoolOption(Option):

    CHOICES = '0', '1', 'True', 'False'

    def check(self, data: str):
        if data not in BoolOption.CHOICES:
            raise ValueError('invalid %s' % repr(data))

    def normalize(self):
        v = self._value
        self.check(v)
        return 1 if v in ['1', 'True'] else 0


class IntOption(Option):

    def check(self, data: str):
        if not data.isdigit():
            raise ValueError('invalid integer %s' % repr(data))

    def normalize(self):
        v = self._value
        self.check(v)
        return int(v)


class EnumOption(Option):

    def get_choices(self):
        return getattr(self.model.kwargs, 'choices',
                       getattr(self, 'CHOICES', []))

    def check(self, data: str):
        rlist = self.get_choices()
        if data not in rlist:
            raise ValueError(f'invalid choice "{data}", not in {rlist}')


class EnumIntOption(EnumOption):

    def check(self, data: str):
        rlist = self.get_choices()
        if not data.isdigit() or int(data) not in rlist:
            raise ValueError(f'invalid choice "{data}", not in {rlist}')

    def normalize(self):
        self.check(self._value)
        return int(self._value)


class KeyOption(Option):

    def normalize(self):
        v = self._value
        assert isinstance(v, str)
        self._check(v)
        return v.split()

    def push(self, data: str):
        value = data.strip()
        if self._value:
            items = self._value.split()
            if value in items:
                return
            items.append(value)
            self.value = ' '.join(items)
        else:
            self.value = value

    def pop(self, data: str):
        if self._value:
            items = self._value.split()
            try:
                items.remove(data.strip())
            except ValueError:
                pass
            else:
                self.value = ' '.join(items)


class TextOption(Option):

    def load(self, filename):
        with open(filename) as f:
            self.value = f.read()

    def store(self, filename):
        with open(filename, 'w') as f:
            f.write(self.get())


class NameOption(TextOption):
    pass


class PatternOption(TextOption):
    """re or fnmatch pattern"""
    pass


class ListOption(Option):
    pass


class DictOption(Option):
    pass


class RftAttrEnum(EnumOption):
    """When don't know how to rename attribute

      - ask: query user interactively
      - log: log it but no rename
      - yes: always rename
      - no: do thing
      - err: raise error quit
    """

    CHOICES = 'ask', 'log', 'yes', 'no', 'err'


class RftArgEnum(EnumIntOption):
    """How to rename argument

    - 0: no rename arguments
    - 1: rename posonly arguments
    - 2: rename kwonly arguments
    - 3: rename all arguments
    """

    CHOICES = 0, 1, 2, 3


class RftNamePattern(TextOption):
    """Match ast.Name in ast.Tree

    Each pattern includes 2 parts:

    - ModulePattern: fnmatchcase pattern, match module

    - NamePattern: fnmatchcase pattern, match function/class/name
    """
    pass


class RftAttrFilter(ListOption):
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
    pass


PACK_SECTION = [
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
            cls='FileOption',
            many=True,
            restricts=[
                'ext should be .py, .pyw',
                'relative to src, or absolute path',
            ],
            examples=['foo.py', 'test/run.py']
        ),

        OptionModel(
            name='modules',
            cls='FileOption',
            many=True,
        ),

        OptionModel(
            name='packages',
            cls='PkgPathOption',
            many=True,
        ),

        # Only match name, no path separator
        OptionModel(
            name='excludes',
            cls='PatternOption',
            many=True,
            examples=['__pycache__', 'test*']
        ),

        OptionModel(
            name='recursive',
            cls='BoolOption',
            value=0,
        ),
        OptionModel(
            name='pypaths',
            cls='PatternOption',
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
            cls='RftArgEnum',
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
            cls='KeyOption',
            many=True,
        ),
        OptionModel(
            name='include_attrs',
            cls='KeyOption',
            many=True,
        ),
        OptionModel(
            name='external_attrs',
            cls='KeyOption',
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
            value=True,
        ),
        OptionModel(
            name='untouched_nodes',
            cls='EnumOption',
            many=True,
            choices=('Return', 'TryStar', 'Try', 'With', 'Raise', 'Delete'),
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
            choices=('Return', 'TryStar', 'Try', 'With', 'Raise', 'Delete'),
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
