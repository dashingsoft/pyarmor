#!/usr/bin/env python3
from __future__ import print_function
'\nN queens problem.\n\nThe (well-known) problem is due to Niklaus Wirth.\n\nThis solution is inspired by Dijkstra (Structured Programming).  It is\na classic recursive backtracking approach.\n'
pyarmor__1 = 8

class pyarmor__16:

    def __init__(pyarmor__2, n=pyarmor__1):
        pyarmor__2.pyarmor__3 = n
        pyarmor__2.pyarmor__4()

    def pyarmor__4(pyarmor__2):
        pyarmor__3 = pyarmor__2.pyarmor__3
        pyarmor__2.pyarmor__5 = [None] * pyarmor__3
        pyarmor__2.pyarmor__6 = [0] * pyarmor__3
        pyarmor__2.pyarmor__7 = [0] * (2 * pyarmor__3 - 1)
        pyarmor__2.pyarmor__8 = [0] * (2 * pyarmor__3 - 1)
        pyarmor__2.pyarmor__9 = 0

    def pyarmor__13(pyarmor__2, x=0):
        for pyarmor__5 in range(pyarmor__2.pyarmor__3):
            if pyarmor__2.pyarmor__10(x, pyarmor__5):
                pyarmor__2.pyarmor__11(x, pyarmor__5)
                if x + 1 == pyarmor__2.pyarmor__3:
                    pyarmor__2.pyarmor__12()
                else:
                    pyarmor__2.pyarmor__13(x + 1)
                pyarmor__2.remove(x, pyarmor__5)

    def pyarmor__10(pyarmor__2, pyarmor__14, pyarmor__5):
        return not pyarmor__2.pyarmor__6[pyarmor__5] and (not pyarmor__2.pyarmor__7[pyarmor__14 - pyarmor__5]) and (not pyarmor__2.pyarmor__8[pyarmor__14 + pyarmor__5])

    def pyarmor__11(pyarmor__2, pyarmor__14, pyarmor__5):
        pyarmor__2.pyarmor__5[pyarmor__14] = pyarmor__5
        pyarmor__2.pyarmor__6[pyarmor__5] = 1
        pyarmor__2.pyarmor__7[pyarmor__14 - pyarmor__5] = 1
        pyarmor__2.pyarmor__8[pyarmor__14 + pyarmor__5] = 1

    def remove(self, x, y):
        self.pyarmor__5[x] = None
        self.pyarmor__6[y] = 0
        self.pyarmor__7[x - y] = 0
        self.pyarmor__8[x + y] = 0
    pyarmor__15 = 0

    def pyarmor__12(pyarmor__2):
        pyarmor__2.pyarmor__9 = pyarmor__2.pyarmor__9 + 1
        if pyarmor__2.pyarmor__15:
            return
        print('+-' + '--' * pyarmor__2.pyarmor__3 + '+')
        for pyarmor__5 in range(pyarmor__2.pyarmor__3 - 1, -1, -1):
            print('|', end=' ')
            for pyarmor__14 in range(pyarmor__2.pyarmor__3):
                if pyarmor__2.pyarmor__5[pyarmor__14] == pyarmor__5:
                    print('Q', end=' ')
                else:
                    print('.', end=' ')
            print('|')
        print('+-' + '--' * pyarmor__2.pyarmor__3 + '+')

def main():
    import sys as pyarmor__17
    pyarmor__15 = 0
    pyarmor__3 = pyarmor__1
    if pyarmor__17.argv[1:2] == ['-n']:
        pyarmor__15 = 1
        del pyarmor__17.argv[1]
    if pyarmor__17.argv[1:]:
        pyarmor__3 = int(pyarmor__17.argv[1])
    pyarmor__18 = pyarmor__16(pyarmor__3)
    pyarmor__18.pyarmor__15 = pyarmor__15
    pyarmor__18.pyarmor__13()
    print('Found', pyarmor__18.pyarmor__9, 'solutions.')
if __name__ == '__main__':
    main()