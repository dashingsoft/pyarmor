#! /usr/bin/env python
# -*- coding: utf-8 -*-
#
#############################################################
#                                                           #
#      Copyright @ 2024 Dashingsoft corp.                   #
#      All rights reserved.                                 #
#                                                           #
#      pyarmor                                              #
#                                                           #
#      Version: 9.1.0 -                                     #
#                                                           #
#############################################################
#
#
#  @File: pyarmor/cli/commander.py
#
#  @Author: Jondy Zhao(pyarmor@163.com)
#
#  @Create Date: Tue Nov 12 16:38:51 CST 2024
#
import argparse
import configparser
import shlex
import textwrap

from os import makedirs, remove as rmfile
from os.path import abspath, exists, join as joinpath, relpath

from . import logger, CliError
from .project import Project
from .shell import PyarmorShell
from .packer import Packer


class Commander:

    def init_parser(self, subparsers):
        parser = subparsers.add_parser(
            'init',
            aliases=['i'],
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )

        parser.add_argument(
            '-s', '--src', metavar='PATH', default='',
            help='where to find scripts, modules and packages'
        )
        parser.add_argument(
            '-e', '--entry', dest='scripts', metavar='FILE',
            action='append',
            help='project entry scripts'
        )
        parser.add_argument(
            '-m', '--module', metavar='FILE',
            dest='modules', action='append',
            help='append extra modules'
        )
        parser.add_argument(
            '-p', '--package', metavar='PATH',
            dest='packages', action='append',
            help='append extra packages'
        )

        parser.add_argument(
            '-x', '--exclude', metavar='PATTERN',
            dest='excludes', action='append',
            help='exclude files or paths'
        )

        parser.add_argument(
            '-r', '--recursive', action='store_true',
            help='Search modules and packages recursively'
        )
        parser.add_argument(
            '-C', '--clean', action='store_true',
            help='remove old project information before init'
        )

        parser.set_defaults(func=self.cmd_init)

    def env_parser(self, subparsers):
        parser = subparsers.add_parser(
            'env',
            aliases=['environ', 'e'],
            formatter_class=argparse.RawDescriptionHelpFormatter,
            description='check and set Pyarmor v9 build environments',
        )

        # parser.add_argument(
        #     '-i', '--interactive', action='store_true',
        #     help='enable interactive mode'
        # )

        group = parser.add_argument_group(
            'select domain (default: project)'
        ).add_mutually_exclusive_group()
        group.add_argument(
            '-l', '--local', dest='domain', default='project',
            action="store_const", const='local',
            help='enter local domain'
        )
        group.add_argument(
            '-g', '--global', dest='domain', default='project',
            action="store_const", const='global',
            help='enter global domain'
        )
        group.add_argument(
            '-p', '--project', dest='domain', default='project',
            action="store_const", const='project',
            help='enter project domain'
        )

        parser.add_argument(
            'exprs', metavar='VERB', nargs='*',
            help='change option by info/ls/set/reset/push/pop'
        )

        parser.set_defaults(func=self.cmd_env)

    def build_parser(self, subparsers):
        """
        Except ECC script, all the other scripts could be executed
        by both non-free and free threading Python.
        """
        parser = subparsers.add_parser(
            'build',
            aliases=['b'],
            formatter_class=argparse.RawTextHelpFormatter,
            description='Obfuscate all the scripts in the project',
            epilog=textwrap.dedent(self.build_parser.__doc__)
        )

        parser.add_argument(
            '-O', '--output', metavar='PATH',
            help='output path, default is "dist"'
        )

        group = parser.add_argument_group(
            'generate different Pyarmor v9 obfuscated scripts'
        ).add_mutually_exclusive_group()

        group.add_argument(
            '--mini', dest='target', default='mini',
            action="store_const", const='mini',
            help='generate MINI scripts (high performance)'
        )
        group.add_argument(
            '--vmc', dest='target', default='mini',
            action="store_const", const='vmc',
            help='generate VMC scripts'
        )
        group.add_argument(
            '--ecc', dest='target', default='mini',
            action="store_const", const='ecc',
            help='generate ECC scripts (need C compiler)'
        )
        group.add_argument(
            '--rft', dest='target', default='mini',
            action="store_const", const='rft',
            help='only refactor scripts'
        )

        group.add_argument(
            '--mini-rft', dest='target', default='mini',
            action="store_const", const='mini-rft',
            help='combine --rft and --mini'
        )
        group.add_argument(
            '--vmc-rft', dest='target', default='mini',
            action="store_const", const='vmc-rft',
            help='combine --rft and --vmc'
        )
        group.add_argument(
            '--ecc-rft', dest='target', default='mini',
            action="store_const", const='ecc-rft',
            help='combine --rft and --ecc'
        )

        group.add_argument(
            '--ecc-nogil', dest='target', default='mini',
            action="store_const", const='ecc-nogil',
            help='generate ECC scripts for free threading'
        )
        group.add_argument(
            '--ecc-rft-nogil', dest='target', default='mini',
            action="store_const", const='ecc-rft-nogil',
            help='combining --rft and --ecc for free threading'
        )

        group = parser.add_argument_group(
            'pack final scripts to one bundle'
        )
        group.add_argument(
            '--pack',
            choices=('onefile', 'onedir', 'F', 'D', 'FC', 'DC')
        )

        group = parser.add_argument_group(
            'other actions'
        ).add_mutually_exclusive_group()
        group.add_argument(
            '--list', dest='target', default='mini',
            action="store_const", const='list',
            help='list project scripts, modules and packages'
        )
        group.add_argument(
            '--types', dest='target', default='mini',
            action="store_const", const='types',
            help=argparse.SUPPRESS
        )
        group.add_argument(
            '--randname', type=int, metavar='{0,1}',
            help='build random name pool'
        )
        group.add_argument(
            '--autofix', type=int, choices=(0, 1, 2, 3),
            help='autofix refactor errors'
        )

        # parser.add_argument(
        #     'project', metavar='PATH', nargs='?',
        #     help='project path (default: current path)'
        # )

        parser.set_defaults(func=self.cmd_build)

    def obf_parser(self, subparsers):
        parser = subparsers.add_parser(
            'obf',
            aliases=['o'],
            formatter_class=argparse.RawTextHelpFormatter,
        )

        parser.add_argument(
            '-S', '--level', type=int, default=5,
            choices=range(1, 6),
            help='security level, default: 5'
        )
        parser.add_argument(
            '-O', '--output', metavar='PATH',
            help='output path, default is "dist"'
        )
        parser.add_argument(
            'inputs', metavar='PATH', nargs='+',
            help='list scripts or packages to be obfuscated'
        )

        parser.set_defaults(func=self.cmd_obf)

    def pack_parser(self, subparsers):
        parser = subparsers.add_parser(
            'pack',
            formatter_class=argparse.RawTextHelpFormatter,
        )

        parser.add_argument(
            '-S', '--level', type=int, default=5,
            choices=range(1, 6),
            help='security level, default: 5'
        )
        parser.add_argument(
            '-D', '--onedir', action='store_true',
            help='pack obfuscated scripts to one dir'
        )
        parser.add_argument(
            '-O', '--output', metavar='PATH',
            help='output path, default is "dist"'
        )

        parser.add_argument(
            'script', metavar='SCRIPT', nargs=1,
            help='list script to be packed'
        )

        parser.set_defaults(func=self.cmd_pack)

    def shell_parser(self, subparsers):
        parser = subparsers.add_parser(
            'shell',
            formatter_class=argparse.RawTextHelpFormatter,
        )
        parser.set_defaults(func=self.cmd_shell)

    def auth_parser(self, subparsers):
        parser = subparsers.add_parser(
            'auth',
            formatter_class=argparse.RawTextHelpFormatter,
        )
        parser.add_argument(
            '-b', '--background', action='store_true',
            help='Enable daemon mode'
        )
        parser.add_argument(
            'regfile', nargs='?',
            help='group device registration file for this machine'
        )
        parser.set_defaults(func=self.cmd_auth)

    def main_parser(self):
        parser = argparse.ArgumentParser(
            prog='pyarmor',
            fromfile_prefix_chars='@',
            formatter_class=argparse.RawDescriptionHelpFormatter,
        )
        parser.add_argument(
            '-v', '--version', action='store_true',
            help='show version information and exit'
        )
        parser.add_argument(
            '-q', '--silent', action='store_true',
            help='suppress all normal output'
        )

        subparsers = parser.add_subparsers(
            title='The most commonly used pyarmor commands are',
        )

        self.env_parser(subparsers)
        self.init_parser(subparsers)
        self.build_parser(subparsers)
        self.obf_parser(subparsers)
        self.pack_parser(subparsers)
        self.shell_parser(subparsers)

        return parser

    def run(self, ctx, argv):
        parser = self.main_parser()
        args = parser.parse_args(argv)
        if hasattr(args, 'func'):
            args.func(ctx, args)
        else:
            parser.print_help()

    def _upgrade_old_project(self, cfg, sect):
        # Prior to 9.3.2, these old values use '%20%' as ' ' and
        # joined with ' '
        for opt in ('scripts', 'modules', 'packages', 'excludes'):
            item = cfg.get(sect, opt, None)
            if not item:
                continue
            cfg.get(sect, opt, '\n'.join([
                x.repleace('%20%', ' ') for x in item.split()
            ]))

    def cmd_init(self, ctx, args):
        logger.debug('init %s', args)

        cfg = configparser.ConfigParser(
            empty_lines_in_values=False,
            interpolation=configparser.ExtendedInterpolation(),
        )
        cfg.read([ctx.local_config], encoding=ctx.encoding)

        sectname = 'project'
        if args.clean:
            logger.info('clean old project')
            if cfg.has_section(sectname):
                logger.debug('remove cfg section: project')
                cfg.remove_section(sectname)
            if cfg.has_section('rft'):
                logger.debug('remove cfg section: rft')
                cfg.remove_section('rft')
            propath = joinpath(ctx.local_path, 'project')
            for name in ['rft_autofix.rules']:
                profile = joinpath(propath, name)
                if exists(profile):
                    logger.debug('remove file: %s', profile)
                    rmfile(profile)

        # Since v9.3.2, add project version
        version = '1'

        if cfg.has_section(sectname):
            logger.info('change project settings')
            self._check_project_version(cfg, sectname, version)
            if cfg.getint(sectname, 'version', None) is None:
                cfg.set(sectname, 'version', version)
                self._upgrade_old_project(cfg, sectname)
        else:
            cfg.add_section(sectname)
            cfg.set(sectname, 'version', version)

        sect = cfg[sectname]
        data = {}
        sep = ','

        if args.src:
            src = abspath(args.src)
            if not sect.get('src'):
                sect['src'] = src
            elif src != sect['src']:
                raise CliError(
                    'project has another src, '
                    'use option "-C" to fix this issue'
                )
        else:
            src = sect.get('src')
            if not src:
                src = abspath('.')
                sect['src'] = src

        if not exists(src):
            raise CliError('no found src "%s"' % src)

        def format_path(plist, raw=False):
            r = []
            for x in sep.join(plist).split(sep):
                x = x.strip()
                r.append(x if raw else relpath(abspath(x), src))
            return r

        if args.scripts:
            data['scripts'] = format_path(args.scripts)

        if args.excludes:
            data['excludes'] = format_path(args.excludes, raw=1)

        if args.modules:
            data['modules'] = format_path(args.modules)

        if args.packages:
            data['packages'] = format_path(args.packages)

        if args.recursive:
            data['recursive'] = '1'

        for key, value in data.items():
            old = sect.get(key)
            if old is not None:
                logger.info('overwrite %s: %s', key, old)
            sect[key] = (
                '\n'.join(value)
                if isinstance(value, (tuple, list)) else
                value
            )

        logger.info('project information')
        for key, value in cfg.items(sectname):
            if key in ('src',):
                value = relpath(value)
            logger.info('%-20s: %s', key, value)

        makedirs(ctx.local_path, exist_ok=True)
        with open(ctx.local_config, 'w', encoding=ctx.encoding) as f:
            cfg.write(f)
        logger.info('project saved')

    def check_pyarmor_version(self, ctx, minor, major):
        x, y = ctx.python_version
        if not (x == 3 and (minor <= y <= major)):
            raise CliError(f'unsupported Python 3.{y}')

    def cmd_build(self, ctx, args):
        """Obfuscate all scripts, modules and packages in project

        Show project information:

            pyarmor i

        Generate plain scripts which no extra extension, the final
        scripts could be taken as input for Nuitka, Cython etc.:

            pyarmor build --rft

        Generate high performance scripts:

            pyarmor build --mini

        """
        self.check_pyarmor_version(9, 15)
        logger.debug('build %s', args)

        cfg = configparser.ConfigParser(
            empty_lines_in_values=False,
            interpolation=configparser.ExtendedInterpolation(),
        )
        cfg.read([ctx.local_config], encoding=ctx.encoding)

        sectname = 'project'
        if not cfg.has_section(sectname):
            raise CliError('no project information')

        cfgdata = dict(cfg.items(sectname))
        logger.debug('project: %s', cfgdata)
        if cfg.getint(sectname, 'version', None) is None:
            logger.info('upgrade old project')
            cfg.set(sectname, 'version', '1')
            self._upgrade_old_project(cfg, sectname)
            with open(ctx.local_config, 'w') as f:
                cfg.write(f)

        domain = PyarmorShell(ctx, domain='project').domain
        project = Project(ctx)
        logger.info('load project ...')
        project.load(domain)
        logger.info('load project end')

        packer = Packer(project, args.pack, args.output)
        packer.analysis()

        if args.target == 'list':
            logger.info('project src: %s', relpath(project.src))
            logger.info('project scripts:')
            for x in project.scripts:
                logger.info('  %s', project.relsrc(x.abspath))
            logger.info('project modules:')
            for x in project.modules:
                logger.info('  %s', project.relsrc(x.abspath))
            logger.info('project packages:')
            for x in project.packages:
                logger.info('  %s', x.name)
                mlist = [m.abspath for m in project.iter_module()]
                mlist.sort()
                for s in mlist:
                    logger.info('    %s', project.relsrc(s))
            return

        if args.autofix is not None:
            value = args.autofix
            logger.info('build auto-fix-table:%s ...', value)
            output = args.output if args.output else 'dist'
            self._build(project, 'autofix', output, value)
            logger.info('build auto-fix-table:%s end', value)
            project.preview_autofix_result(value)
        elif args.randname is not None:
            value = args.randname
            logger.info('build rand-pool:%s ...', value)
            output = args.output if args.output else 'dist'
            self._build(project, 'namepool', output, value)
            logger.info('build rand-pool:%s end', value)
        else:
            logger.info('build target %s ...', args.target)
            self._build(project, args.target, packer.obfpath)
            if args.target.startswith('std'):
                self._cmd_gen(args)
            packer.build()
            logger.info('build target %s end', args.target)

    def _build(self, project, target, output, value=None):
        from pyarmor.cli.core import Pytransform3
        args = [self.ctx, target, project, output, value]
        m = Pytransform3.init(self.ctx)
        m.pre_build(args)

    def _cmd_gen(self, args):
        """If build target is std, then call `pyarmor gen`

        It will obfuscate the scripts with `pyarmor_runtime.so`

        Most of obfuscated options are got from config file, not from
        command line

        Option `--pack` may be still got from command line
        """
        from .generate import Builder
        from .plugin import Plugin

        ctx = self.ctx
        builder = Builder(ctx)
        Plugin.install(ctx)
        builder.process(args)
        Plugin.post_build(ctx)

    def cmd_env(self, ctx, args):
        """Check and change pyarmor settings

        Enter interactive mode:

            pyarmor env

        Show project src

           pyarmor env -p get src

        Change project src

           pyarmor env -p set src ../src

        Append project excludes

           pyarmor env -p push excludes "test*"

        Remove project excludes

           pyarmor env -p pop excludes "test*"

        Clear project excludes

           pyarmor env -p reset excludes

        """
        logger.debug('env %s', args)
        logger.info('enter domain: %s', args.domain)
        shell = PyarmorShell(ctx, domain=args.domain)

        if args.exprs:
            exprs = args.exprs
            n = len(exprs)
            if n < 2:
                logger.error('missing parameters')
                return

            verb = exprs[0]
            opt = exprs[1]

            i = opt.find(':')
            if i > 0:
                section, opt = opt[:i], opt[i+1:]
                shell.do_cd(section)

            if verb == 'reset':
                shell.do_reset(opt)
            elif verb == 'get':
                shell.do_get(opt)
            elif verb == 'info':
                shell.do_info(opt)
            elif n < 3:
                logger.error('missing parameters')
                return
            else:
                arg = shlex.join([opt] + exprs[2:])
                if verb == 'pop':
                    shell.do_pop(arg)
                elif verb == 'push':
                    shell.do_push(arg)
                elif verb == 'set':
                    shell.do_set(arg)
                else:
                    logger.error('unknown verb "%s"', verb)
                    return

            shell.save()

        else:
            shell.cmdloop()

    def cmd_obf(self, ctx, args):
        pass

    def cmd_pack(self, ctx, args):
        pass

    def cmd_shell(self, ctx, args):
        logger.debug('shell %s', args)
        PyarmorShell(ctx, domain='project').cmdloop()

    def cmd_auth(self, ctx, args):
        import sys
        from subprocess import check_call
        args = [sys.executable, '-m', 'pyarmor.cli.docker']
        n = sys.argv.index('auth')
        args.extend(sys.argv[n+1:])
        check_call(args)


def test_main(args, target='rft', log=False):
    import logging.config
    from os.path import expanduser

    from .context import Context
    from .rftbuild import rft_build_project

    home = joinpath('~', '.pyarmor')
    home = abspath(expanduser(home))

    ctx = Context(home)
    if log:
        logging.config.fileConfig(ctx.default_config)
    cmd = Commander()
    cmd._build = rft_build_project
    cmd.run(ctx, args)


if __name__ == '__main__':
    import sys
    test_main(sys.argv[1:], log=True)
