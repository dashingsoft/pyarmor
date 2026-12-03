==========
 Features
==========

.. contents:: Content
   :depth: 2
   :local:
   :backlinks: top

.. _publish url: https://pyarmor.readthedocs.io/en/stable/features.html

Features and performances of different obfuscated script types
==============================================================

Pyarmor 能够生成 8 种不同类型的加密脚本 (`查看脚本示例`__)

.. glossary::

    old
      Pyarmor 7 生成的最早的加密脚本，属于 Pyrmor 加密脚本中的古董

    spp
      Pyarmor 7 使用不可逆加密方式生成的脚本

    std
      Pyarmor 8 生成的标准脚本

    bcc
      Pyarmor 8 使用不可逆加密方式生成的脚本

    mini
      Pyarmor 9 生成的高性能加密脚本

    vmc
      Pyarmor 9 生成的增强型加密脚本

    ecc
      Pyarmor 9 使用不可逆加密方式生成的高安全性加密脚本

    rft
      Pyarmor 9 通过重命名模块中函数，类，属性和变量等之后生成的脚本

.. flat-table:: 表-1. 加密脚本类型特征表
   :header-rows: 2
   :stub-columns: 1

   * - :rspan:`1` 功能特征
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
   * - 安全指数 [#]_
     - ✫✫
     - ✫✫✫✫
     - ✫✫✫
     - ✫✫✫✫
     - ✫
     - ✫✫✫
     - ✫✫✫✫✫
     -
   * - 运行速度 [#]_
     - ✫✫✫
     - ✫✫✫✫
     - ✫
     - ✫✫
     - ✫✫✫✫
     - ✫✫
     - ✫✫✫
     - ✫✫✫✫✫
   * - 不可逆加密 [#]_
     -
     - ✓
     -
     - ✓
     -
     -
     - ✓
     - ✓
   * - 扩展模块 [#]_
     - :cspan:`1` _pytransform.so
     - :cspan:`1` pyarmor.cli.core [#]_
     - :cspan:`1` pyarmor.mini
     - 不需要 [#]_
   * - Python 版本
     - :cspan:`1` 2.7, 3.0~3.10
     - :cspan:`1` 3.7~3.15
     - :cspan:`3` 3.9~3.15+

.. [#] 安全指数主要是指破解加密脚本的难度，五星最高
.. [#] 运行速度是指相互直接的比较，五星最快，:term:`rft` 接近没有加密的脚本
.. [#] 不可逆加密是指技术上不可能只根据加密脚本恢复成为原来的脚本
.. [#] 需要扩展模块意味着运行环境必须和 CPython 兼容，并安装预编译的扩展模块
.. [#] 查看 `PyPI`__ 上面对应的包中的文件可以知道具体支持的平台
.. [#] 不需要扩展模块意味着可以运行于任何 Python 支持的环境，例如 WASM，Jython 等

__ https://github.com/dashingsoft/pyarmor/tree/master/docs/assets/
__ https://pypi.org/

性能比较
--------

比较运行 1000 次 不同类型的加密脚本消耗的时间（毫秒）

不同环境，不同设备，不同脚本，不同加密选项等都会影响测试结果，所以数据仅供参考

从 Python 3.11 开始，考虑到 Pyarmor 8 :term:`std` 的运行性能，推荐使用 Pyarmor 9 新型加密脚本

.. flat-table:: 表-2. 加密脚本类型性能表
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



Status of all obfuscated script types
=====================================

.. flat-table:: 表-3. 加密脚本类型特征表
   :header-rows: 1
   :stub-columns: 2

   * - :cspan:`1` 脚本类型
     - 状态 （2027 年）
     - 备注
   * - :rspan:`1` Pyarmor 7
     - :term:`old`
     - :rspan:`1` 停止维护
     - :rspan:`1`
   * - :term:`spp`
   * - :rspan:`1` Pyarmor 8
     - :term:`std`
     - :rspan:`1` 修改存在的问题，不再增加新功能，不支持 Python 3.16+
     - :rspan:`1`
   * - :term:`bcc`
   * - :rspan:`3` Pyarmor 9
     - :term:`mini`
     - :rspan:`3` 继续更新，支持 Python 3.16+
     - :rspan:`3`
   * - :term:`vmc`
   * - :term:`ecc`
   * - :term:`rft`

.. _Status of Python versions: https://devguide.python.org/versions/
.. _Python 3.16 PEP: https://peps.python.org/pep-0826/

Obfuscated Scripts Examples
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
   from pyarmor_vmc import __pyarmor__
   __pyarmor__(__name__, b'PYARVMC\x01\x03\r\x00\x00\x00\x00\x00\x00 \x00\x00\x00$\x04...')

ecc
---

.. code-block:: python

   # Pyarmor ECC 2, only for test
   from pyarmor_ecc import __pyarmor__
   __pyarmor__(__name__, b'PYARECC\x02\x03\r\x00\x00 \x00\x00\x00q\x03\x00\x00\xc0\x14...')

rft
---

.. literalinclude:: assets/rft/foo.py
