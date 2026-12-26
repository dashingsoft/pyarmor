## 9.3.2

Release date: 2026-12-17

### Fix issues
* issue #2413: in BCC script, `return` statement not return value in `for` or `while` statement
* issue #2414: `pyarmor gen --enable-rft` can not handle `from X import *`
* issue #2418: `pyarmor gen` generated scripts may raise `UnboundLocalError: cannot access local variable `__assert_armored__` in runtime
* `pyarmor -d` does not print debug log
* `pyarmor build` failed if there is Lambda in ListComp

### Improvement in features
* Use option `-d` at any position to print debug log, for example `pyarmor build -d`
* `pyarmor env` could set project options without extra option `-p`. For exmaple `pyarmor env set name value`
* `pyarmor build` will generate `vmc` script by default
* Rename option `-r/--recursive` to `-a/--auto-search` in command `pyamor init`
* Type `pyarmor env` without argument could enter Pyarmor Shell, which support more completion

### Major Enhancements for Pyarmor 9

*  By default VMC/ECC scripts obfuscate string constant which length between 6 and 200. Use project option `mix_str` to control this feature, disable it by `pyarmor env set mix_str 0`
* Add new command `pyarmor obf` to obfuscate scripts directly
* Add new command `pyarmor pack` to pack scripts to one bundle (experiment)
* `pyarmor build` support option `--pack` to pack scripts to one bundle (experiment)
* Convert obfuscated scripts to Python extension module by `pyarmor env push plugins BuildextPlugin` (experiment)
* `pyarmor build --rft` could rename module filenames by `pyarmor env set rft:rename_module_mode 1` (experiment)

### New documentation

* Comparion of all Pyarmor 7/8/9 obfuscated scripts
  https://pyarmor.readthedocs.io/en/latest/features.html

* New license guide
  https://pyarmor.readthedocs.io/en/latest/licguide.html

* Rewrite Pyarmor 9 documentation
  https://pyarmor.eke.org.cn/docs/en/stable/
