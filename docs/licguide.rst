===============
 License Guide
===============

.. seealso:: :doc:`licenses` :doc:`How to register <how-to/register>`

.. contents:: Content
   :depth: 2
   :local:
   :backlinks: top

Pyarmor provides 4 license types for various build environments

.. flat-table:: Table-1. Pyarmor License with Build Environments
   :header-rows: 1
   :stub-columns: 1
   :class: wy-text-center

   * -
     - Trail
     - Basic
     - Pro
     - Group
     - CI
   * - :term:`Basic Locked Features`
     - 🚫
     - :cspan:`3` 🔑🔑
   * - :term:`Adv. Locked Features`
     - :cspan:`1` 🚫
     - :cspan:`2` 🔑
   * - Internet
     - offline
     - :cspan:`1` online
     - offline
     - online
   * - :term:`stable device`
     - unlimited
     - :cspan:`1` < 100
     - < 200
     - 🚫
   * - :term:`volatile device`
     - :cspan:`1` :rspan:`1` Yes
     - :rspan:`1` 🚫
     - 🚫
     - :rspan:`1` Yes
   * - :term:`local docker`
     - Yes

Use guide
=========

Purchase License
----------------

Refer to :doc:`licenses` to accept Pyarmor EULA and purchase from e-shopping site

Register License
----------------

Please select the corresponding registration process based on your case

.. flat-table:: Table-2. Register License in Various Scenarios
   :header-rows: 1
   :stub-columns: 2
   :class: wy-text-center

   * - :cspan:`1` Build Device
     - Basic
     - Pro
     - Group
     - CI
   * - :rspan:`2` :term:`Stable Device`
     - First register
     - :rspan:`2` :cspan:`1` :ref:`Register 1 <register-workflow-1>`
     - :rspan:`2` :ref:`Register 3 <register-workflow-3>`
     - :rspan:`2` 🚫
   * - Register after reinstalled
   * - Register in new device
   * - :rspan:`1` :term:`Volatile Device`
     - Remote
     - :rspan:`1` :ref:`Register 2 <register-workflow-2>`
     - :rspan:`1` 🚫
     - 🚫
     - :rspan:`1` :ref:`Register 2 <register-workflow-2>`
   * - :term:`Local Docker`
     - :ref:`Register 4 <register-workflow-4>`

Renewal License
---------------

Only CI license is paid each year, all the other license is paid once.

One month before CI license expiration, Pyarmor team will send renewal notification to registered email

Please pay by purchase link in the email, it will be valid for one year after the payment date.

Upgrade Pyarmor
---------------

Only upgrade Pyarmor to these versions, it need upgrade :term:`Regfile`

- 8.0
- 9.0
- 9.2

If could not be updated, it need purchse new license.

.. seealso:: :ref:`upgrade-regfile`

Use cases
=========

.. _activate-license:

Activate license
----------------

Prerequisites

- Activation email from Pyarmor team
- Device with pyarmor installed
- Internet

Steps:

- Save activation email to any text file. For example :file:`regcode.txt`

.. literalinclude:: assets/regcode.txt

- Run command ``pyarmor reg regcode.txt``

- A :term:`Regfile` will be generated in the current path

.. _register-workflow-1:

Stable device registration
--------------------------

Prerequisites

- Basic or Pro License
- :term:`Regfile` (:ref:`activate-license`)
- :term:`Stable Device`
- Internet

Step:

.. code-block:: bash

   pyarmor reg pyarmor-regfile-6000.zip

.. note::

   One device run this command once

.. _register-workflow-2:

Volatile device registration
----------------------------

Prerequisites

- Basic or CI license
- :term:`Regfile` (:ref:`activate-license`)
- :term:`CI regfile` (:ref:`request-ci-regfile`)
- :term:`Volatile Device`
- Internet

Step:

.. code-block:: bash

   pyarmor reg pyarmor-ci-7000.zip

.. note:: It has rate limits to run this command

.. _register-workflow-3:

Stable device registration (Group)
----------------------------------

Prerequisites

- Group License
- :term:`Stable Device`
- :term:`Device Regfile` (:ref:`request-dev-regfile`)
- Not need internet

Step:

.. code-block:: bash

   pyarmor reg pyarmor-dev-regfile-8000.zip

.. _register-workflow-4:

Local docker registration (Group)
---------------------------------

Prerequisites

- Pyarmor 9.3.2+
- Docker host is :term:`stable device`
- Group license (:ref:`register-workflow-3`)

Steps:

- In docker host to start pyarmor auth server in background::

    pyarmor auth -b

- In docker container run command ``pyarmor reg docker`` to register Pyarmor

  .. code-block:: bash

     $ docker run -it python bash

     root@86b180b28a50:/# pip3 install pyarmor.cli
     root@86b180b28a50:/# pyarmor reg docker
     root@86b180b28a50:/# pyarmor gen foo.py

- In docker host stop auth server::

    pyarmor auth stop

.. _request-ci-regfile:

管线注册文件请求流程
--------------------

Prerequisites

- 基础版或者管线版许可证
- 已经激活许可证，生成 :term:`Regfile`
- 当前设备联网

执行下面的命令请求管线文件:

.. code-block:: bash

   pyarmor reg -C pyarmor-regfile-6000.zip

生成 :term:`CI regfile`: :file:`pyarmor-ci-6000.zip`

管线注册文件有效期最多为一年，过期之后需要重新申请

一个许可证至多可以申请 100 次管线注册文件

升级 Pyarmor 到不兼容的版本时候，也需要重新申请

.. _request-dev-regfile:

设备注册文件请求流程
--------------------

Prerequisites

- 集团版许可证
- 已经激活许可证，生成 :term:`Regfile`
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

Update device regfile
---------------------

Prerequisites

- Device has been registerd with Group license
- Device has been assigned to one device No.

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

Upgrade :term:`Regfile`
-----------------------

Prerequisite

- Activation email
- Activations has not exceeded 100 times

Refer to :ref:`activate-license`, request one new :term:`Regfile`

Definitions
===========

.. glossary::

   Basic Locked Features : License
       Big script obfuscation, mix string features etc.

   Adv. Locked Features : License
       Irreversible Obfuscation, anythine related to BCC, ECC, RFT features

   Stable Device : License
       Devices with physical hard drives, also includes virtual machines, cloud servers, and other devices with fixed hard disk image files

       The key is hard drive contents aren't volatile, and Machine Id (got by `pyarmor` command) is not changed after reboot

       In CI/CD pipeline, if the runner is local physical device and match these conditions, it should be stable device, not :term:`volatile device`

   Volatile Device : License
       Devices without physical hard drives, it doesn't matter to elimate the contents of whold hard drive

       Docker containers are typical volatile devices

       In the CI/CD pipeline, virtual machines are released after use are also considered volatile devices

   Local Docker : License
       Docker container in local :term:`stable device`, not in remote server

   Regfile : License
       One zipfile, filename looks like :file:`pyarmor-regfile-NNNN.zip`

   Device Regfile : License
       One zipfile, filename looks like :file:`pyarmor-device-regfile-NNNN.N.zip`

       Only for Group license to register Pyarmor in device no internet connection

   CI Regfile : License
       One zipfile, filename looks :file:`pyarmor-ci-NNNN.zip`

       Only for CI and Basic license to register Pyarmor in CI/CD pipelines
