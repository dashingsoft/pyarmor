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
import shlex
import textwrap

from os import makedirs, remove as rmfile
from os.path import abspath, exists, join as joinpath, relpath

from . import logger, CliError
from .project import Project
from .shell import PyarmorShell, load_project_domain, load_configer
from .packer import Packer
from .plugin import Plugin9


class Commander:

    EPILOG = textwrap.dedent("""
    Refer to
    https://pyarmor.eke.org.cn/docs/en/stable/man.html
    """)

    def init_parser(self, subparsers):
        parser = subparsers.add_parser(
            'init',
            aliases=['i'],
            formatter_class=argparse.RawDescriptionHelpFormatter,
            description='Create project or append project scripts',
            epilog=self.EPILOG,
        )
        parser.add_argument(
            '-d', '--debug', action='count',
            help=argparse.SUPPRESS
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
            description='Check and set project settings',
            epilog=self.EPILOG,
        )

        parser.add_argument(
            '-d', '--debug', action='count',
            help=argparse.SUPPRESS
        )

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
            help='{info | ls | set | reset | push | pop}'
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
            epilog=self.EPILOG,
        )
        parser.add_argument(
            '-d', '--debug', action='count',
            help=argparse.SUPPRESS
        )

        parser.add_argument(
            '-O', '--output', metavar='PATH',
            help='output path, default is "dist"'
        )

        group = parser.add_argument_group(
            'generate different Pyarmor v9 obfuscated scripts'
        ).add_mutually_exclusive_group()

        group.add_argument(
            '--mini', dest='target', default='vmc',
            action="store_const", const='mini',
            help='generate MINI scripts (high performance)'
        )
        group.add_argument(
            '--vmc', dest='target', default='vmc',
            action="store_const", const='vmc',
            help='generate VMC scripts'
        )
        group.add_argument(
            '--ecc', dest='target', default='vmc',
            action="store_const", const='ecc',
            help='generate ECC scripts (need C compiler)'
        )
        group.add_argument(
            '--rft', dest='target', default='vmc',
            action="store_const", const='rft',
            help='only refactor scripts'
        )

        group.add_argument(
            '--mini-rft', dest='target', default='vmc',
            action="store_const", const='mini-rft',
            help='combine --rft and --mini'
        )
        group.add_argument(
            '--vmc-rft', dest='target', default='vmc',
            action="store_const", const='vmc-rft',
            help='combine --rft and --vmc'
        )
        group.add_argument(
            '--ecc-rft', dest='target', default='vmc',
            action="store_const", const='ecc-rft',
            help='combine --rft and --ecc'
        )

        group.add_argument(
            '--ecc-nogil', dest='target', default='vmc',
            action="store_const", const='ecc-nogil',
            help='generate ECC scripts for free threading'
        )
        group.add_argument(
            '--ecc-rft-nogil', dest='target', default='vmc',
            action="store_const", const='ecc-rft-nogil',
            help='combining --rft and --ecc for free threading'
        )
        group.add_argument(
            '--wasm', dest='target', default='vmc',
            action="store_const", const='wasm',
            help=argparse.SUPPRESS
        )

        group = parser.add_argument_group(
            'pack final scripts to one bundle'
        )
        group.add_argument(
            '--pack',
            choices=('onefile', 'onedir', 'ext', 'F', 'D', 'E')
        )

        group = parser.add_argument_group(
            'other actions'
        ).add_mutually_exclusive_group()
        group.add_argument(
            '--list', dest='target', default='vmc',
            action="store_const", const='list',
            help='list project scripts, modules and packages'
        )
        group.add_argument(
            '--types', dest='target', default='vmc',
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
            description='Obfuscate scripts',
            formatter_class=argparse.RawTextHelpFormatter,
            epilog=self.EPILOG,
        )
        parser.add_argument(
            '-d', '--debug', action='count',
            help=argparse.SUPPRESS
        )
        # parser.add_argument(
        #     '-r', '--recursive', action='store_true',
        #     help='search scripts in recursive mode'
        # )
        parser.add_argument(
            '-x', '--level', action='count', default=0,
            help='use multiple times to increase security'
        )
        parser.add_argument(
            '-f', '--rft', action='store_true',
            help='refactor the scripts'
        )
        parser.add_argument(
            '-j', '--project', action='store_true',
            help='use project settings'
        )
        parser.add_argument(
            '-O', '--output', metavar='PATH',
            help='output path, default is "dist"'
        )
        parser.add_argument(
            'inputs', metavar='SCRIPT', nargs='+',
            help='scripts and packages to be obfuscated'
        )

        parser.set_defaults(func=self.cmd_obf)

    def pack_parser(self, subparsers):
        parser = subparsers.add_parser(
            'pack',
            formatter_class=argparse.RawTextHelpFormatter,
            description='Obfuscate scripts, then pack to bundle',
            epilog=self.EPILOG,
        )

        group = parser.add_argument_group(
            'pack obfuscated scripts to'
        ).add_mutually_exclusive_group()
        group.add_argument(
            '-D', '--onedir', dest='mode', default='onedir',
            action="store_const", const='onedir',
            help='one folder (Default)'
        )
        group.add_argument(
            '-F', '--onefile', dest='mode', default='onedir',
            action="store_const", const='onefile',
            help='one executable file'
        )
        # group.add_argument(
        #     '-E', '--ext', dest='mode', default='onedir',
        #     action="store_const", const='ext',
        #     help='binary extension'
        # )

        parser.add_argument(
            '-d', '--debug', action='count',
            help=argparse.SUPPRESS
        )
        parser.add_argument(
            '-x', '--level', action='count', default=0,
            help='use multiple times to increase security'
        )
        parser.add_argument(
            '-f', '--rft', action='store_true',
            help='refactor the scripts'
        )
        parser.add_argument(
            '-j', '--project', action='store_true',
            help='use project settings'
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

    def auth_parser(self, subparsers):
        parser = subparsers.add_parser(
            'auth',
            formatter_class=argparse.RawTextHelpFormatter,
            description='Start auth server for local dockers',
            epilog=self.EPILOG,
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

        return parser

    def run(self, ctx, argv):
        parser = self.main_parser()
        args = parser.parse_args(argv)
        if hasattr(args, 'func'):
            args.func(ctx, args)
        else:
            parser.print_help()

    def cmd_init(self, ctx, args):
        encoding = ctx.encoding
        cfgfile = ctx.local_config
        cfgpath = ctx.project_cfgpath()
        cfg = load_configer([cfgfile], encoding, cfgpath)

        sectname = 'project'
        if args.clean:
            logger.info('clean old project')
            if cfg.has_section(sectname):
                logger.debug('remove cfg section: project')
                cfg.remove_section(sectname)
            if cfg.has_section('rft'):
                logger.debug('remove cfg section: rft')
                cfg.remove_section('rft')
            proname = None
            for name in ['rft_autofix.rules']:
                profile = joinpath(ctx.project_path(proname), name)
                if exists(profile):
                    logger.debug('remove file: %s', profile)
                    rmfile(profile)

        # Since v9.3.2, add project version
        version = '1'

        if cfg.has_section(sectname):
            logger.info('change project settings')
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

        # Fix src path
        relsrc = relpath(src, cfgpath)
        cfg.set('cfgpath', 'src', joinpath('${cfgpath}', relsrc))

        makedirs(ctx.local_path, exist_ok=True)
        with open(cfgfile, 'w', encoding=encoding) as f:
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
        self.check_pyarmor_version(ctx, 9, 15)

        domain = load_project_domain(ctx, [ctx.local_config])
        env = {sect.name: sect for sect in domain.sections}
        env['project'] = {
            opt.name: opt.value for opt in domain.options
            if opt.value is not None
        }
        Plugin9.install(ctx, env)

        project = Project(ctx)
        logger.info('load project ...')
        project.load(env)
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
            Plugin9.post_build(ctx, output=args.output)
            packer.build()
            logger.info('build target %s end', args.target)

    def _build(self, project, target, output, value=None):
        from pyarmor.cli.core import Pytransform3
        args = [self.ctx, target, project, output, value]
        m = Pytransform3.init(self.ctx)
        m.pre_build(args)

    def cmd_env(self, ctx, args):
        """Get and set project settings

        Enter interactive mode:

            pyarmor env

        Show project src

           pyarmor env get src

        Change project src

           pyarmor env set src ../src

        Append project excludes

           pyarmor env push excludes "test*"

        Remove project excludes

           pyarmor env pop excludes "test*"

        Clear project excludes

           pyarmor env reset excludes

        """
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
            shell.start()

    def _cmd_obf(self, ctx, inputs, args, packmode=None):
        if args.project:
            logger.info('use project settings')
            domain = load_project_domain(ctx, [ctx.local_config])
            env = {sect.name: sect for sect in domain.sections}
            project = {
                opt.name: opt.value for opt in domain.options
                if opt.value is not None
            }
        else:
            logger.info('use default settings')
            env = {}
            project = {}

        env['project'] = project
        project['src'] = abspath('')
        project['scripts'] = []
        project['modules'] = []
        project['packages'] = []

        Plugin9.install(ctx, env)

        target = ('mini' if args.level == 1 else
                  'ecc' if args.level > 2 else
                  'vmc')
        if args.rft:
            target += '-rft'
        logger.info('build target: %s', target)
        output = args.output

        for path in inputs:
            if not exists(path):
                raise RuntimeError('no found "%s"' % path)
            pos = 'scripts' if path.endswith('.py') else 'packages'
            env['project'][pos].append(relpath(path))

        project = Project(ctx)
        project.load(env)

        packer = Packer(project, packmode, output)
        packer.analysis()

        self._build(project, target, output)
        Plugin9.post_build(ctx, output=output)
        packer.build()

    def cmd_obf(self, ctx, args):
        self._cmd_obf(ctx, args.inputs, args)

    def cmd_pack(self, ctx, args):
        self._cmd_obf(ctx, [args.script], args, pack=args.mode)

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
