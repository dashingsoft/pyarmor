==========
 Features
==========

.. contents:: Content
   :depth: 2
   :local:
   :backlinks: top

.. _publish url: https://pyarmor.readthedocs.io/en/stable/features.html

Pyarmor Key Features:

- Obfuscated scripts remain as standard `.py` files, allowing them to seamlessly replace the original Python scripts in most cases.
- Irreversible obfuscations ensure the obfuscated scripts can't be restored

.. note:: Pyarmor is NOT anti-debug tool, can't protect memory dump

Objuscated Script Types
=======================

Pyarmor could generate these obfuscated scripts

.. glossary::

    old
      Pyarmor 7 earliest obfuscated script

    spp
      Pyarmor 7 first irreversible obfuscated script

    std
      Pyarmor 8 standard obfuscated script

    bcc
      Pyarmor 8 irreversible obfuscated script

    mini
      Pyarmor 9 high performance obfuscated script

    vmc
      Pyarmor 9 more security obfuscated script

    ecc
      Pyarmor 9 highest security obfuscated script

    rft
      Pyarmor 9 Renames functions, methods, classes, variables, and arguments

Combined obfuscated script
--------------------------

Pyarmor 9 obfuscated scripts could be taken as normal scripts, then obfuscated by Pyarmor 8

Features and performances of obfuscated scripts
===============================================

.. flat-table:: Table-1. Features of Obfuscated Scripts
   :header-rows: 2
   :stub-columns: 1

   * - :rspan:`1` Feature
     - :cspan:`1` Pyarmor 7
     - :cspan:`1` Pyarmor 8
     - :cspan:`3` Pyarmor 9
   * - :term:`old`
     - :term:`spp`
     - :term:`std`
     - :term:`bcc`
     - :term:`mini`
     - :term:`vmc`
     - :term:`ecc`
     - :term:`rft`
   * - Security [#]_
     - ✫✫
     - ✫✫✫✫
     - ✫✫✫
     - ✫✫✫✫
     - ✫
     - ✫✫✫
     - ✫✫✫✫✫
     -
   * - Performance [#]_
     - ✫✫✫
     - ✫✫✫✫
     - ✫
     - ✫✫
     - ✫✫✫✫
     - ✫✫
     - ✫✫✫
     - ✫✫✫✫✫
   * - Irreversible [#]_
     -
     - ✓
     -
     - ✓
     -
     -
     - ✓
     - ✓
   * - Extension [#]_
     - :cspan:`1` _pytransform.so
     - :cspan:`1` pyarmor.cli.core
     - :cspan:`1` pyarmor.mini
     - Not [#]_
   * - Python
     - :cspan:`1` 2.7, 3.0~3.10
     - :cspan:`1` 3.7~3.15
     - :cspan:`3` 3.9~3.15+
   * - no-gil [#]_
     - :cspan:`3`
     - :cspan:`3` ✓

.. [#] Difficult level to restore scripts, more stars more hard
.. [#] Runtime performance, more star more fast
.. [#] It can't be restored to original script any more
.. [#] Check supported platforms for available prebuilt binary extensions
.. [#] It can run in any Python platform. For example, WASM，Jython etc.
.. [#] It can run by free-threading Python

Performance test data
---------------------

Obfuscate test script :file:`queens.py` to different forms, compare the elapse time (in milliseconds) of 1000 run

Since Python 3.11, Pyarmor 8 :term:`std` is too slow compared with plain script

.. flat-table:: Table-2. Performance of Obfuscated Script Types
   :header-rows: 2
   :stub-columns: 1

   * - :rspan:`1` Python
     -
     - Pyarmor 7
     - :cspan:`1` Pyarmor 8
     - :cspan:`3` Pyarmor 9
   * - plain
     - :term:`old`
     - :term:`std`
     - :term:`bcc`
     - :term:`mini`
     - :term:`rft`
     - :term:`vmc`
     - :term:`ecc`
   * - 3.9
     - 7752
     - 13340
     - 27761
     - 15018
     - 9050
     - 9005
     - 19472
     - 13930
   * - 3.10
     - 9110
     - 14887
     - 28812
     - 15588
     - 8340
     - 8321
     - 19631
     - 14271
   * - 3.11
     - 4242
     -
     - 39158
     - 15053
     - 4147
     - 4276
     - 17719
     - 12042
   * - 3.12
     - 3316
     -
     - 43559
     - 16106
     - 3899
     - 3858
     - 18757
     - 13245
   * - 3.13
     - 3411
     -
     - 53675
     - 16702
     - 4107
     - 3734
     - 18130
     - 13299
   * - 3.14
     - 3897
     -
     - 69700
     - 15868
     - 3811
     - 3745
     - 19286
     - 12704
   * - 3.15
     - 3531
     -
     - 67339
     - 15882
     - 3491
     - 3471
     - 18293
     - 12355

Supported platforms
===================

.. flat-table:: Table-3. Supported Platforms
   :header-rows: 1
   :stub-columns: 1

   * - 系统架构
     - Pyarmor 7 [#]_
     - Pyarmor 8 [#]_
     - Pyarmor 9 [#]_
   * - linux
     - * x86_64
       * x86
       * arm
       * armv6
       * armv7
       * aarch32
       * aarch64
       * ppc64
     - * x86_64
       * x86
       * armv7
       * aarch64
       * mips32el
       * mips64el
       * ppc64le
       * riscv64
       * loongarch64
     - * x86_64
       * aarch64
   * - windows
     - :cspan:`1` x86_64, x86
     - x86_64
   * - darwin
     - :cspan:`2` x86_64, arm64
   * - alpine
     - * x86_64
       * arm
       * mips32
     - * x86_64
       * aarch64
       * mips32el
       * mips64el
       * ppc64le
       * riscv64
     -
   * - android
     - * armv7
       * aarch64
       * x86_64
       * x86
     - * armv7
       * aarch64
       * x86_64
       * x86
     -
   * - freebsd
     - :cspan:`1` x86_64
     -
   * - centos
     - x86_64
     - :cspan:`1`
   * - cygwin
     -
     - x86_64
     -

.. [#] Refer to `Pyarmor 7 doc`__ for more
.. [#] Check package `pyarmor.cli.core`__ files for supported Python versions
.. [#] Check package `pyarmor.mini`__ files for supported Python versions

__ https://pyarmor.readthedocs.io/en/v7.7/platforms.html
__ https://pypi.org/project/pyarmor.cli.core/#files
__ https://pypi.org/project/pyarmor.mini/#files

Status of all obfuscated script types
=====================================

.. flat-table:: Table-4. Status of Obfuscated Script Types
   :header-rows: 1
   :stub-columns: 2

   * - :cspan:`1` Script Type
     - Status @2027
     - Remark
   * - :rspan:`1` Pyarmor 7
     - :term:`old`
     - :rspan:`1` End-of-Life
     - :rspan:`1`
   * - :term:`spp`
   * - :rspan:`1` Pyarmor 8
     - :term:`std`
     - :rspan:`1` Bugfix and security, no new features, no support Python 3.16+
     - :rspan:`1`
   * - :term:`bcc`
   * - :rspan:`3` Pyarmor 9
     - :term:`mini`
     - :rspan:`3` Active, would support Python 3.16+
     - :rspan:`3`
   * - :term:`vmc`
   * - :term:`ecc`
   * - :term:`rft`

.. _Status of Python versions: https://devguide.python.org/versions/
.. _Python 3.16 PEP: https://peps.python.org/pep-0826/

Obfuscated scripts examples
===========================

Plain script :file:`foo.py`

.. literalinclude:: assets/plain/foo.py

old
---

.. code-block:: python

   from pytransform import pyarmor_runtime
   pyarmor_runtime()
   __pyarmor__(__name__, __file__, b'\x50\x59\x41\x52\x4d...', 2)

std
---

.. code-block:: python

   # Pyarmor 9.3.2 (group), 006000, btarmor, 2026-11-28T21:45:27.057263
   from pyarmor_runtime_006000 import __pyarmor__
   __pyarmor__(__name__, __file__, b'PY006000\x00\x03\r\x00\xf3\r\r\n\x80\...')

bcc
---

.. code-block:: python

   # Pyarmor 9.3.2 (group), 006000, btarmor, 2026-11-28T21:45:27.643343
   from pyarmor_runtime_006000 import __pyarmor__
   __pyarmor__(__name__, __file__, b'PY006000\x00\x03\r\x01\x00\x00\x00\x00\x80...')

mini
----

.. code-block:: python

   # Pyarmor MINI r2, requires: pyarmor.mini >= 4.0
   from pyarmor.mini.pyarmor_mini import __pyarmor__
   __pyarmor__(__name__, b'PYARMIN\x02\x03\rP`o\x10\x0f\x0f~\x00\x00\x00\x85\x03...')

vmc
---

.. code-block:: python

   # Pyarmor VMC 2, requires: pyarmor.mini >= 4.0
   from pyarmor.mini.pyarmor_mini import __pyarmor__
   __pyarmor__(__name__, b'PYARVMC\x01\x03\r\x00\x00\x00\x00\x00\x00 \x00\x00\x00$\x04...')

ecc
---

.. code-block:: python

   # Pyarmor ECC 2, requires: pyarmor.mini >= 4.0
   from pyarmor.mini.pyarmor_mini import __pyarmor__
   __pyarmor__(__name__, b'PYARECC\x02\x03\r\x00\x00 \x00\x00\x00q\x03\x00\x00\xc0\x14...')

rft
---

.. literalinclude:: assets/rft/foo.py
