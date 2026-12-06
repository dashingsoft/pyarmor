===============
 License Guide
===============

Pyarmor 共有四种不同类型的许可证，适用于不同的构建环境

如果一个许可证无法满足构建环境的需求，基本解决方案是购买两个许可证组合使用

.. flat-table:: Table-1. 不同许可证适用的构建环境
   :header-rows: 1
   :stub-columns: 1
   :class: flat-table

   * -
     - 试用版
     - 基础版
     - 专家版
     - 集团版
     - 管线版
   * - :term:`基本受限功能`
     - 🚫
     - :cspan:`3` 可用
   * - :term:`高级受限功能`
     - :cspan:`1` 🚫
     - :cspan:`2` 可用
   * - 需要联网
     - 否
     - :cspan:`1` 是
     - 否
     - 是
   * - :term:`稳定型设备`
     - 无限制
     - :cspan:`1` < 100 台
     - < 200 台
     - 🚫
   * - :term:`挥发型设备`
     - :cspan:`1` :rspan:`1` 可用
     - :rspan:`1` 🚫
     - 🚫
     - :rspan:`1` 可用
   * - :term:`本地容器设备`
     - 可用
   * - 付费周期
     - 无费用
     - :cspan:`2` 一次支付
     - 每年付费

使用指南
========

购买许可证
----------

请阅读 :doc:`licenses` 的许可协议并按照其中的购买链接进行购买

注册许可证
----------

请根据应用场景，选择相应的注册流程

.. flat-table:: 表-2. 各种不同场景注册许可证的流程表
   :header-rows: 1
   :stub-columns: 2
   :class: flat-table

   * - :cspan:`1` 构建设备
     - 基础版
     - 专家版
     - 集团版
     - 管线版
   * - :rspan:`2` :term:`稳定型设备`
     - 第一次注册
     - :rspan:`2` :cspan:`1` :ref:`流程 1 <register-workflow-1>`
     - :rspan:`2` :ref:`流程 3 <register-workflow-3>`
     - :rspan:`2` 🚫
   * - 重装后注册
   * - 新设备注册
   * - :rspan:`1` :term:`挥发型设备`
     - 远程
     - :rspan:`1` :ref:`流程 2 <register-workflow-2>`
     - :rspan:`1` 🚫
     - 🚫
     - :rspan:`1` :ref:`流程 2 <register-workflow-2>`
   * - :term:`本地容器设备`
     - :ref:`流程 4 <register-workflow-4>`

续费许可证
----------

仅管线版需要按照年度续费，其他许可证都是支付一次

在管线版许可证到期之前一个月，Pyarmor 开发组会发送收费链接到注册邮箱

按照付费链接支付，管线版许可证将在支付时间之后一年之内有效

升级 Pyarmor
------------

只有从低版本升级 Pyarmor 到下列版本，需要升级许可证的 :term:`注册文件` ，其他的都不会影响许可证的使用，无需任何额外操作

- 8.0
- 9.0
- 9.2

如果更新许可证失败，那么就可能需要重新购买许可证

.. seealso:: :ref:`upgrade-regfile`

功能流程
========

.. seealso:: :doc:`how-to/register`

.. _activate-license:

激活许可证流程
--------------

前提条件

- 已经购买许可证，并且收到包含激活码的邮件
- 当前设备需要联网

操作步骤:

保存邮件到任意文本文件，例如 :file:`regcode.txt`

.. literalinclude:: assets/regcode.txt

执行命令 ``pyarmor reg regcode.txt`` 进行激活

成功之后会在本地生成许可证 :term:`注册文件`

.. _register-workflow-1:

稳定型设备注册流程
------------------

适用条件

- 基础版或者专家版许可证
- 已经激活许可证，生成 :term:`注册文件`
- 构建设备是 :term:`稳定型设备` 并且联网

直接使用下面的命令注册:

.. code-block:: bash

   pyarmor reg pyarmor-regfile-6000.zip

.. note::

   一台设备注册运行注册命令一次即可

   多次注册在某些情况下可能会被认为是两台构建设备

.. _register-workflow-2:

挥发型设备注册流程
------------------

适用条件

- 基础版或者管线版许可证
- 已经请求 :term:`管线注册文件`
- 构建设备是 :term:`挥发型设备` 并且联网

如果没有 :term:`管线注册文件` ，请参考 :ref:`request-ci-regfile`

直接使用下面的命令在挥发型设备进行注册:

.. code-block:: bash

   pyarmor reg pyarmor-ci-7000.zip

.. note:: 该命令在管线中有使用频次限制，超过使用限额会报错

.. _register-workflow-3:

稳定型设备注册流程（集团版）
----------------------------

适用条件

- 集团版许可证
- 构建设备是 :term:`稳定型设备`，可以离线，或者在线
- 已经为该设备申请了相应的 :term:`设备注册文件`

直接在构建设备执行下面的命令注册:

.. code-block:: bash

   pyarmor reg pyarmor-dev-regfile-8000.zip

.. _register-workflow-4:

本地容器设备注册流程（集团版）
------------------------------

适用条件

- Pyarmor 9.3.2+
- Docker 主机作为离线设备已经注册 Pyarmor 集团版许可证

注册流程

- 在 Docker 主机运行下面的命令启动本地许可证服务器::

    pyarmor auth -b

- 在容器中执行命令 ``pyarmor reg docker`` 直接注册 Pyarmor

  .. code-block:: bash

     $ docker run -it python bash

     root@86b180b28a50:/# pip3 install pyarmor.cli
     root@86b180b28a50:/# pyarmor reg docker
     root@86b180b28a50:/# pyarmor gen foo.py

- 退出本地许可证服务器::

    pyarmor auth stop

.. _request-ci-regfile:

管线注册文件请求流程
--------------------

适用条件

- 基础版或者管线版许可证
- 已经激活许可证，生成 :term:`注册文件`
- 当前设备联网

执行下面的命令请求管线文件:

.. code-block:: bash

   pyarmor reg -C pyarmor-regfile-6000.zip

生成 :term:`管线注册文件`: :file:`pyarmor-ci-6000.zip`

管线注册文件有效期最多为一年，过期之后需要重新申请

一个许可证至多可以申请 100 次管线注册文件

升级 Pyarmor 到不兼容的版本时候，也需要重新申请

.. _request-dev-regfile:

设备注册文件请求流程
--------------------

适用条件

- 集团版许可证
- 已经激活许可证，生成 :term:`注册文件`
- 当前设备需要联网，构建设备可以离线，或者在线

如果构建设备可以临时在线，那么使用下面的流程

- 构建设备生成包含设备信息的文件::

    pyarmor reg -g 1

  这会在当前目录下面生成一个文本文件 :file:`pyarmor-group-device.1`

  .. literalinclude:: assets/pyarmor-group-device.1
     :lines: 1-4

- 执行下面的命令::

    pyarmor reg -m pyarmor-group-device.1 pyarmor-regfile-8000.zip

  许可证服务器会自动分配可用的设备编号，返回设备注册文件 :file:`pyarmor-device-regfile-8000.1.zip`

  只有这一步是需要联网，其他步骤都不需要联网

  如果构建设备不可以联网，那么只需要把这一步操作移动到可以联网的设备即可

- 最后执行下面的命令进行注册::

    pyarmor reg pyarmor-device-regfile-8000.1.zip

设备注册文件有效期一般为一年，到期之后需要更新，参考下面的更新流程

升级 Pyarmor 到不兼容的版本，也需要更新

.. _update-dev-regfile:

设备注册文件更新流程
--------------------

适用条件

- 集团版许可证
- 该设备已经分配设备编号

如果构建设备可以临时在线，直接执行下面的命令进行更新

.. code-block:: bash

    pyarmor reg -g 1
    pyarmor reg -m 1 -g 1

设备编号注意和原来的保持一致，否则会报错

如果构建设备不可以在线，则需要拷贝设备文件到可以联网的设备，执行下面的命令进行更新:

.. code-block:: bash

    pyarmor reg -g 1 -m pyarmor-group-device.1 pyarmor-regfile-8000.zip

注意必须使用选项 ``-g`` 指定原来的设备编号，否则会重新分配一台新设备

.. _upgrade-regfile:

注册文件升级流程
----------------

适用条件

- 激活邮件还存在
- 激活次数没有超过 100 次

参考 :ref:`activate-license`，重新申请新的 :term:`注册文件` 即可

如果许可证服务器返回错误信息，那么可能该许可证无法升级

相关概念
========

.. glossary::

   基本受限功能 : 许可证
       主要是不可加密大脚本，字符串混淆功能的限制

   高级受限功能 : 许可证
       主要是不可逆加密功能的限制，包括 BCC, ECC, RFT 等功能

   稳定型设备 : 许可证
       有物理硬盘的设备，核心是硬盘内容不是用完就丢掉的

       虚拟机，云服务器等有固定硬盘镜像文件的设备也是稳定型设备

       CI/CD 中使用本地物理设备作为运行器，也是属于稳定型设备

   挥发型设备 : 许可证
       没有物理硬盘的设备，硬盘内容可以全部删除也无关紧要

       Docker 容器是典型的挥发型设备

       CI/CD 中用完就释放的虚拟机也属于挥发型设备

   本地容器设备 : 许可证
       在本地 :term:`稳定型设备` 上运行的 Docker 容器

   注册文件 : 许可证
       一个压缩文件，其名称一般为 :file:`pyarmor-regfile-NNNN.zip`

   设备注册文件 : 许可证
       一个压缩文件，其名称一般为 :file:`pyarmor-device-regfile-NNNN.N.zip`

       仅用于集团版许可证，用来在离线设备上注册 Pyarmor

   管线注册文件 : 许可证
       一个压缩文件，其名称一般为 :file:`pyarmor-ci-NNNN.zip`

       仅适用于管线版和基础版许可证，用来在管线中注册 Pyarmor
