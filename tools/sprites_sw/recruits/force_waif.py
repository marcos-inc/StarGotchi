"""FORCE WAIF (Mustafar, stage 1): a Zabrak orphan in rags, little horns, no weapon yet.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='S', head='ZABRAK', outfit='wrap', weapon='none',
    gear=[],
    colors=dict(
        s='#d89a68',
        S='#a86e44',
        z='#6a3a20',
        t='#8a7a6a',
        T='#6a5a4c',
        c='#a04a2a',
        p='#6a5a4c',
        P='#4e4236',
        b='#4a3a2e',
        n='#5a4636'),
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
    name='FORCE WAIF')
