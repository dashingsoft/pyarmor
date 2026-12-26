===============
 License Guide
===============

.. seealso:: :doc:`licenses`, :doc:`How to register <how-to/register>`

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
     - :cspan:`3` 🔑
   * - :term:`Adv. Locked Features`
     - :cspan:`1` 🚫
     - :cspan:`2` 🔑
   * - Internet
     - No
     - :cspan:`1` Required
     - No
     - Required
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
     - :rspan:`2` :cspan:`1` :ref:`Case 1 <register-workflow-1>`
     - :rspan:`2` :ref:`Case 3 <register-workflow-3>`
     - :rspan:`2` 🚫
   * - Register after reinstalled
   * - Register in new device
   * - :rspan:`1` :term:`Volatile Device`
     - Remote
     - :rspan:`1` :ref:`Case 2 <register-workflow-2>`
     - :rspan:`1` 🚫
     - 🚫
     - :rspan:`1` :ref:`Case 2 <register-workflow-2>`
   * - :term:`Local Docker`
     - :ref:`Case 4 <register-workflow-4>`

Renewal License
---------------

Only CI license is paid each year, all the other license is paid once.

One month before CI license expiration, Pyarmor team will send renewal notification to registered email

Please pay by purchase link in the email, it will be valid for one year after original expired date.

Update License
--------------

Only upgrade Pyarmor to these versions, it need update :term:`Regfile`

- 8.0
- 9.0
- 9.2

If it could not be updated, please purchase new license.

.. seealso:: :ref:`update-regfile`

Use cases
=========

.. _activate-license:

Activate license
----------------

Prerequisites

- Have activation email sent from Pyarmor team after purchase license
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

Request CI regfile
------------------

Prerequisites

- Basic or CI license
- :term:`Regfile` (:ref:`activate-license`)
- Internet

Steps:

.. code-block:: bash

   pyarmor reg -C pyarmor-regfile-6000.zip

It will generate one :term:`CI regfile`: :file:`pyarmor-ci-6000.zip`

:term:`CI regfile` will be expired about in 360 days

If CI regfile doesn't work, require new one

One license can request <= 100 CI regfiles

.. _request-dev-regfile:

Request device regfile
----------------------

Prerequisites

- Group License
- :term:`Regfile` (:ref:`activate-license`)
- :term:`Stable device`
- Internet or not

Steps:

- In build device get device information::

      pyarmor reg -g 1

  It will create one text file :file:`pyarmor-group-device.1`

  .. literalinclude:: assets/pyarmor-group-device.1
     :lines: 1-4

- Run this command to request :term:`device regfile`::

      pyarmor reg -m pyarmor-group-device.1 pyarmor-regfile-8000.zip

  Pyarmor license will assign this device with next available device No.

  And generate device regfile :file:`pyarmor-device-regfile-8000.1.zip`

  This step need internet, if build device could connect to internnet in short time, do everything in it

  Otherwise, copy :file:`pyarmor-group-device.1` to another device to complete this step

- Finally in build device register :term:`device regfile`::

      pyarmor reg pyarmor-device-regfile-8000.1.zip

The :term:`device regfile` will be expired after one year, it need (:ref:`update-dev-regfile`)

If upgrade Pyarmor to incompatible version, it also need update :term:`device regfile`

.. _update-dev-regfile:

Update device regfile
---------------------

Prerequisites

- Group license
- Device has been assigned to one device No. (:ref:`register-workflow-3`)

If build device could connect to internet, run this command to update:

.. code-block:: bash

    pyarmor reg -g 1
    pyarmor reg -m 1 -g 1 pyarmor-regfile-8000.zip

The important thing is using right device No. with ``-g``

If build device is offline, copy :file:`pyarmor-group-device.1` to other online device

Then run this command to update:

.. code-block:: bash

    pyarmor reg -g 1 -m pyarmor-group-device.1 pyarmor-regfile-8000.zip

.. _update-regfile:

Update :term:`Regfile`
----------------------

Prerequisite

- Activation email
- Activations has not exceeded 10 times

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
