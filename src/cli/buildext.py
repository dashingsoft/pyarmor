#! /usr/bin/env python
# -*- coding: utf-8 -*-
#
#############################################################
#                                                           #
#      Copyright @ 2026 Dashingsoft corp.                   #
#      All rights reserved.                                 #
#                                                           #
#      pyarmor                                              #
#                                                           #
#      Version: 9.3.2 -                                     #
#                                                           #
#############################################################
#
#
#  @File: pyarmor/cli/buildext.py
#
#  @Author: Jondy Zhao(pyarmor@163.com)
#
#  @Create Date: Fri Dec  4 05:36:03 CST 2026
#

"""Build Pyarmor 9 MINI/VMC/ECC scripts to extension.

1. Build all obfuscated scripts to extensions

  python -m pyarmor.cli.buildext <path>

2. Build obfuscate scripts to c source

  python -m pyarmor.cli.buildext -c dist/foo.py

  gcc $(python-config --cflags) $(python-config --ldflags) \\
        -shared -o dist/foo$(python-config --extension-suffix) \\
        dist/foo.c

3. Use it as plugin with pyarmor

  pyarmor env push plugins BuildextPlugin
  pyarmor build

"""
import argparse
import glob
import logging
import os
import random
import sys

from string import Template
from subprocess import check_call
from sysconfig import get_config_var, get_path, get_platform

from . import logger

C_EXTENSION_HEADER = r'''#define PY_SSIZE_T_CLEAN

#include "Python.h"
#include <stddef.h>

#ifndef EXTNAME
# error "no define EXTNAME"
#endif

#define _MODNAME(name)     #name
#define MODNAME(name)      _MODNAME(name)

#define MULPROCESS_ERROR(name)                              \
  "cannot load " #name "more than once per process"

#define CHECK_MULTPLE_PROCESS()   do {                      \
    PyMutex_Lock(&modinit_mutex);                           \
    if (loaded) {                                           \
      PyMutex_Unlock(&modinit_mutex);                       \
      PyErr_SetString(PyExc_ImportError, MULPROCESS_ERROR); \
      return -1;                                            \
    }                                                       \
    loaded = 1;                                             \
    PyMutex_Unlock(&modinit_mutex);                         \
  } while (0)


#define _MODULE_INIT(name)     PyInit_ ##name (void)
#define _MODULE_EXPORT(name)   PyModExport_ ##name (void)

#define MODULE_INIT(name)      _MODULE_INIT(name)
#define MODULE_EXPORT(name)    _MODULE_EXPORT(name)

static int
main_body(PyObject *self)
{
  PyObject *name = PyModule_GetNameObject(self);
  int level = 0;
'''

C_EXTENSION_BODY = '''
  const char *minipkg = "$minipkg";
  int flag = $flag;
  unsigned char code[] = {
  $code
  };
  Py_ssize_t size = sizeof(code);
'''

C_EXTENSION_FOOTER = '''
  PyObject *m, *d = NULL, *f = NULL, *r = NULL;
  PyObject *fromlist = Py_BuildValue("(s)", "__pyarmor__");

  if (!fromlist)
    return -1;

  m = PyImport_ImportModuleLevel(minipkg,
                                 PyEval_GetGlobals(),
                                 PyEval_GetLocals(),
                                 fromlist,
                                 level);
  if (!m)
    goto load_error;

  d = PyModule_GetDict(m);
  f = PyDict_GetItemString(d, "__pyarmor__");
  if (!f)
    goto load_error;

  r = PyObject_CallFunction(f, "Oy#i", name, code, size, flag);
  Py_XDECREF(name);
  Py_XDECREF(r);

  return r ? 0 : -1;

load_error:
  Py_XDECREF(name);
  Py_XDECREF(fromlist);
  Py_XDECREF(m);
  return -1;
}

#ifdef Py_GIL_DISABLED
static int loaded = 0;
static PyMutex modinit_mutex = {0};
#endif

#if PY_MAJOR_VERSION == 3 && PY_MINOR_VERSION < 13

static struct PyModuleDef module_definition = {
    PyModuleDef_HEAD_INIT,
    MODNAME(EXTNAME),
    NULL,
    0,
    NULL,
    NULL,
    NULL,
    NULL,
    NULL
};

PyMODINIT_FUNC
MODULE_INIT(EXTNAME)
{
  PyObject *m;
  m = PyModule_Create(&module_definition);
  if (m == NULL)
    return NULL;

#ifdef Py_GIL_DISABLED
  PyUnstable_Module_SetGIL(m, Py_MOD_GIL_NOT_USED);
#endif

  return main_body(m) == 0 ? m : NULL;
}

#elif PY_MAJOR_VERSION == 3 && PY_MINOR_VERSION < 15

static int
module_exec(PyObject *m)
{
#ifdef Py_GIL_DISABLED
  CHECK_MULTPLE_PROCESS();
#endif
  return main_body(m);
}

static PyModuleDef_Slot module_slots[] =
  {
   {Py_mod_exec, module_exec},
   {Py_mod_multiple_interpreters, Py_MOD_PER_INTERPRETER_GIL_SUPPORTED},
   {Py_mod_gil, Py_MOD_GIL_NOT_USED},
   {0, NULL}
  };

static struct PyModuleDef module_def = {
    PyModuleDef_HEAD_INIT,
    .m_name = MODNAME(EXTNAME),
    .m_slots = module_slots,
};

PyMODINIT_FUNC
MODULE_INIT(EXTNAME)
{
  return PyModuleDef_Init(&module_def);
}

#else

PyABIInfo_VAR(abi_info);

static int
module_exec(PyObject *m)
{
#ifdef Py_GIL_DISABLED
  CHECK_MULTPLE_PROCESS();
#endif
  return main_body(m);
}

static PySlot module_slots[] = {
    PySlot_STATIC_DATA(Py_mod_abi, &abi_info),
    PySlot_STATIC_DATA(Py_mod_name, MODNAME(EXTNAME)),
    PySlot_FUNC(Py_mod_exec, module_exec),
    PySlot_STATIC_DATA(Py_mod_gil, Py_MOD_GIL_NOT_USED),
    PySlot_STATIC_DATA(Py_mod_multiple_interpreters,
                       Py_MOD_PER_INTERPRETER_GIL_SUPPORTED),
    PySlot_END
};

PyMODEXPORT_FUNC
MODULE_EXPORT(EXTNAME)
{
  if (PyABIInfo_Check(&abi_info, MODNAME(EXTNAME)) < 0) {
      return NULL;
   }
  return module_slots;
}

#endif
'''


def make_macro_for_customized_bytecodes(bytecodes):
    n = len(bytecodes)
    i = random.randrange(0, n)
    j = random.randrange(0, n)
    k = random.randrange(0, 256)
    bytecodes[i] -= 1
    bytecodes[j] ^= k
    return r'''
#define CUSTOMIZE_BYTECODES(bytecodes) do { \
        bytecodes[%s] ++;                  \
        bytecodes[%s] ^= %s;               \
    } while (0)
''' % (i, j, k)


def make_c_source(filename):
    with open(filename) as fs:
        for line in fs:
            if line.startswith('#'):
                continue
            if not line.startswith('from pyarmor.mini'):
                raise ValueError('unsupported obfuscated script')
            break
        minipkg = line.split()[1]

        for line in fs:
            marker = '__pyarmor__(__name__, '
            if not line.startswith(marker):
                raise ValueError('unsupported obfuscated script')
            n = len(marker)
            code, flag = eval(line.strip()[n:-1], {}, {})
            return ''.join([
                C_EXTENSION_HEADER,
                Template(C_EXTENSION_BODY).substitute(
                    code=str(list(bytearray(code)))[1:-1],
                    flag=flag,
                    minipkg=minipkg,
                ),
                C_EXTENSION_FOOTER,
            ])


def build_extension(src):
    name = os.path.basename(src).rsplit('.', 1)[0]
    logger.info('extension name is "%s"', name)

    source = make_c_source(src)
    csrc = f'{src}.c'
    with open(csrc, 'w') as f:
        f.write(source)

    platname = get_platform()
    cflags = [f'-DEXTNAME={name}']

    cc = os.environ.get('PYARMOR_CC', 'gcc')
    logger.debug('CC: %s', cc)
    cmdlist = [cc, '-shared', '-o', f'{src[:-3]}.so']
    cmdlist.extend([
        '-I%s' % get_path(x) for x in ('include', 'platinclude')
    ])

    if not get_config_var('Py_ENABLE_SHARED'):
        cc.add_library_dir(get_config_var('LIBPL'))
    abiflags = sys.abiflags if hasattr(sys, 'abiflags') else ''
    pyflags = 'python' + get_config_var('VERSION') + abiflags

    cflags.extend(get_config_var('CFLAGS').split())
    ldflags = get_config_var('LIBS').split()
    ldflags.extend(get_config_var('SYSLIBS').split())

    logger.debug('CFLAGS %s', cflags)
    logger.debug('LDFLAGS %s', ldflags)
    cmdlist.extend(cflags)
    cmdlist.append(csrc)
    cmdlist.extend(ldflags)
    cmdlist.extend(['-Wl,-undefined,dynamic_lookup'])
    check_call(cmdlist)


def excepthook(type, exc, traceback):
    if hasattr(exc, 'args'):
        logging.error(exc.args[0], *exc.args[1:])
    else:
        logging.error('%s', exc)
    sys.exit(1)


def main():
    parser = argparse.ArgumentParser(
        description='build obfuscated scripts to extensions',
        formatter_class=argparse.RawDescriptionHelpFormatter,
    )
    parser.add_argument(
        '-d', '--debug',
        default=False,
        action='store_true',
        dest='debug',
        help='print debug log (default: %(default)s)'
    )
    parser.add_argument(
        '-c',
        default=True,
        action='store_false',
        dest='build',
        help='generate .c file only (default: False)'
    )
    parser.add_argument(
        '-i',
        default=False,
        action='store_true',
        dest='inplace',
        help='remove script after build (default: %(default)s)'
    )
    parser.add_argument(
        'scripts',
        metavar='PATH',
        nargs='+',
        help="obfuscated script or path"
    )

    args = parser.parse_args(sys.argv[1:])
    if args.debug:
        logger.setLevel(logging.DEBUG)
    else:
        sys.excepthook = excepthook

    filelist = []
    for pat in args.scripts:
        if pat.endswith('.py'):
            filelist.append(pat)
        elif os.path.isdir(pat):
            filelist.extend(glob.glob(os.path.join(pat, '*.py')))
        else:
            logger.warning('Ignore %s', pat)
    filelist.sort()

    random.seed()
    sources = [make_c_source(x, extra=args.executable) for x in filelist]
    sources = [x for x in sources if x]

    if args.build:
        make_extensions(sources, executable=args.executable)
        if not args.debug:
            [os.remove(x) for x in sources]

    if args.inplace and sources:
        logger.info('Remove obfuscated scripts')
        [os.remove(x[:-2] + '.py') for x in sources]


if __name__ == '__main__':
    logging.basicConfig(level=logging.INFO)
    main()
