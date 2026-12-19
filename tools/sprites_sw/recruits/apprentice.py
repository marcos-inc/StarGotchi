"""APPRENTICE (Mustafar, stage 2): a dark apprentice in black, a red blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='M', head='ZABRAK', outfit='tunic', weapon='saber',
    gear=[],
    colors=dict(
        s='#d89a68',
        S='#a86e44',
        z='#6a3a20',
        t='#3a3030',
        T='#241e1e',
        p='#2a2222',
        P='#1a1616',
        b='#141010',
        n='#1a1414',
        L='#ff3040'),
    rare=dict(
        t='#2a2a30',
        T='#18181e',
        r='#3a3440',
        R='#24202a',
        c='#ff8a20',
        C='#c05a10',
        a='#1a1a20',
        A='#0e0e12',
        W='#ff8a20',
        L='#ff8a20'),
    name='APPRENTICE')
