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
from glob import glob
from textwrap import dedent, shorten, wrap as wraptext
from os.path import join as joinpath, abspath, relpath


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
        self._props = kwargs
        self._value = None

    @property
    def description(self):
        return dedent(self._props.get('description', ''))

    @property
    def readonly(self):
        return self._props.get('readonly')

    @property
    def level(self):
        """int: option importance.

        0: necessary
        1: common, for junior
        2: advanced, for senior
        3: special case, for professional
        4: internal, for developer
        """
        return self._props.get('level')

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
        if self.readonly:
            raise ValueError(f'option `{self.name}` is readonly')

        if data:
            self.check(data)
            self._value = data
            self.parent.store(self.name, data)
        else:
            self.reset()

    def default_value(self, raw=False):
        value = self._props.get('value')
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

    def complete(self, prefix, remove=False):
        return []

    def info_value(self, short=True, value=None):
        value = value if value else self.get()
        default = self._value is None

        if value is None:
            return

        if short:
            return '%-20s= %s' % (self.name, shorten(value, 40))

        fmt = '%-10s: %s'
        return '\n'.join([
            fmt % ('section', self.parent.name),
            fmt % ('option', self.name),
            fmt % ('value(*)' if default else 'value', value)
        ])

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

    def complete(self, prefix, remove=False):
        return [] if prefix else ('0', '1')


class IntOption(Option):

    def check(self, data: str):
        int(data)

    def normalize(self, value):
        self.check(value)
        return int(value)


class EnumOption(Option):

    @property
    def choices(self):
        return self._props.get('choices', [])

    def check(self, data: str):
        rlist = self.choices
        if data not in rlist:
            raise ValueError(f'invalid "{data}", not in {rlist}')

    def complete(self, prefix, remove=False):
        return [x for x in self.choices if x.startswith(prefix)]


class EnumIntOption(EnumOption):

    def check(self, data: str):
        rlist = self.choices
        n = int(data)
        if n not in rlist:
            raise ValueError(f'invalid "{data}", not in {rlist}')

    def normalize(self, value):
        self.check(value)
        return int(value)

    def complete(self, prefix, remove=False):
        return [] if prefix else [str(x) for x in self.choices]


class TextOption(Option):
    pass


class ListOption(Option):

    def __init__(self, name, cls, parent=None, **kwargs):
        self.name = name
        self.parent = parent
        self._props = kwargs
        self.sep = kwargs.get(
            'sep',
            ' ' if cls in (NameOption, EnumOption) else
            ', ' if cls is PathOption else
            None
        )
        assert cls is not ListOption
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

    def _join_items(self, rlist):
        sep = '\n' if self.sep is None else self.sep
        return sep.join([str(x) for x in rlist])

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
        if self.readonly:
            raise ValueError(f'option `{self.name}` is readonly')

        if data:
            self.check(data)
            self._value = data
            self.parent.store(self.name, data)
        else:
            self.reset()

    def default_value(self, raw=False):
        value = self._props.get('value')
        if value is not None:
            if isinstance(value, (tuple, list)):
                value = self._join_items(value)
            assert isinstance(value, str)
            result = self.normalize(value)
            return value if raw else result

    def get(self):
        """str: return raw data for this option."""
        value = super().get()
        if value is not None:
            sep = self.sep
            return (value if sep is None else
                    sep.join(value.splitlines()))

    def push(self, data: str):
        old = self.get()
        if old is None:
            self.value = data.strip()
        else:
            items = self._get_items(old)
            value = data.strip()
            if value in items:
                raise ValueError(f'duplicated value "{value}"')
            items.append(value)
            self.value = '\n'.join(items)

    def pop(self, data: str):
        old = self.get()
        if old is None:
            return
        key = data.strip()
        items = self._get_items(old)
        try:
            items.remove(key)
        except ValueError:
            raise ValueError(f'no item "{key}"')
        else:
            self.value = '\n'.join(items)

    def complete(self, prefix, remove=False):
        return (
            self._item.complete(prefix, remove=remove)
            if not remove else
            [str(x).strip()
             for x in self._value.split(self.sep)
             if str(x).strip().startswith(prefix)]
            if self.get() is not None else
            []
        )

    def info_value(self, short=True, value=None):
        value = self.get()
        if value and not short:
            lines = ['']
            lines.extend(wraptext(value) if self.sep else [value])
            value = '\n'.join(lines)
        return super().info_value(short=short, value=value)


class PathOption(TextOption):
    """
    It could be relative path or absolute path.

    It also could specify one alias for path by suffix:

        path@alias

    For example, package name is different from final path name:

        path@pkg.module
    """

    @property
    def alias(self):
        """str: default value is base name of path."""
        data = self._value
        if isinstance(data, str):
            n = data.rfind('@')
            if n != -1:
                return data[n:]

    @property
    def basepath(self):
        refopt = getattr(self, 'refopt', None)
        if refopt is None:
            rname = self._props.get('relative')
            refopt = self.parent.find(rname) if rname else False
            self.refopt = refopt
        return refopt.value if refopt else abspath('')

    def normalize(self, data):
        """str: always absolute path."""
        assert isinstance(data, str)
        return joinpath(self.basepath, data.rsplit('@', 1)[0])

    def get(self):
        data = super().get()
        if data:
            return relpath(data.split('@', 1)[0])

    def complete(self, prefix, remove=False):
        return glob(f'{prefix}*')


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


project_src_desc = """
section:   project
option:    src
type:      Path
readonly:  1

`src` 路径是相对于工程配置文件的相对路径

工程中的脚本，模块和包等的路径都是相对于 `src` 路径

命令行中的路径都是相对于当前路径

设置 `src`
pyarmor init -s <path>

不允许修改 `src` ，只能重置 `src`

重置 `src` ，会清除工程文件依赖 src 的所有选项值
pyarmor init -C -s <path>

工程的可移动性，如果所有工程脚本都在当前目录下面，那么可以移动整个工程
到其他位置，工程配置依旧有效

"""

project_scripts_desc = """
section:   project
option:    scripts
type:      List(Path)

设置工程的所有脚本

这里设置的脚本都假定不会被其他任何工程文件导入

在自动打包模式中，这里的每一个脚本会分别被转换成为一个可执行文件

脚本不支持通配符

初始化工程脚本

  pyarmor init -e <script> -e <script> ...

添加工程脚本

  pyarmor env push scripts <script> ...

删除工程脚本

  pyarmor env pop scripts <script>

清空工程脚本

  pyarmor env reset scripts
"""

project_modules_desc = """
section:   project
option:    modules
type:      List(PathPattern)

设备工程模块

模块支持使用 fnmatch 的通配符
"""

project_packages_desc = """
section:   project
option:    packages
type:      List(Path)

配置包路径，不支持通配符

包的名称默认是最后一级路径名称

支持使用包含 `@` 的后缀指定包的名称，例如

    ./src@pyarmor.cli    => src 路径下面的包名称是 pyarmor.cli
    lib/pyarmor/cli@3    => 使用 3 级目录作为包名称 lib.pyarmor.cli

"""

project_excludes_desc = """
section:   project
option:    excludes
type:      List(Pattern)

排除工程中的目录和文件，主要应用于搜索包中的脚本，以及包含通配符的模块

只有匹配任何一个模式就认为需要排除

模式是 fnmatch 格式的字符串，只匹配文件名称，不匹配目录

如果仅在某一个包中排除，使用包名称前缀模式 pkgname:pattern

使用 : 开始的模式仅用于排除工程源路径下面的文件和目录

例如，常见的排除模式:
    venv
    __pycache__
    test*.py
    joker:data
    :find.py

下列内置的排除模式无需设置，总是被排除
    venv
    __pycache__

"""

project_auto_search_desc = """
自动搜素工程文件，基本算法

如果工程 `src` 下面有 `__init__.py` 文件，会把 `src` 作为一个包添加到工程

否则的话，搜索 `src` 目录下面的所有文件

其中的 Python 脚本会作为模块增加到工程，子目录会作为包增加到工程
"""

project_pypaths_desc = """
仅用于重构功能，获取导入的外部模块中类型属性
"""

project_mix_str_desc = """
默认混淆长度在 6-200 之间的字符串，该选项支持下列格式
- 0: 禁用混淆字符串
- N: 单个整数 N，表示混淆长度大于 n 的字符串
- N M: 两个整数，表示长度介于两者之间的字符串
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
    'Return', 'Try', 'TryStar', 'With', 'Break', 'Continue',
    'Delete',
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
            readonly=1,
            description=project_src_desc,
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
            relative='..src',
            description=project_scripts_desc,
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
            relative='..src',
            description=project_modules_desc,
            many=True,
        ),

        OptionModel(
            name='packages',
            cls='PathOption',
            description=project_packages_desc,
            many=True,
        ),

        # Only match name, no path separator
        OptionModel(
            name='excludes',
            cls='TextOption',
            sep=', ',
            description=project_excludes_desc,
            many=True,
            examples=['__pycache__', 'test*']
        ),

        OptionModel(
            name='auto_search',
            cls='BoolOption',
            description=project_auto_search_desc,
        ),
        OptionModel(
            name='pypaths',
            cls='PathOption',
            description=project_pypaths_desc,
            many=True,
        ),
        OptionModel(
            name='mix_str',
            cls='TextOption',
            description=project_mix_str_desc,
            value="6 200"
        ),
        OptionModel(
            name='plugins',
            cls='NameOption',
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
            name='rename_module_name',
            cls='BoolOption',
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
            cls='TextOption',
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
            value=('TryStar',),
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
            value=('TryStar',),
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
