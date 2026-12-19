"""SITH WARRIOR (Korriban, stage 3): horned battle helm, black armour, a red blade and cape.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='SITH_HELM', outfit='armor', weapon='saber',
    gear=['cape'],
    colors=dict(
        s='#c8504a',
        S='#8e3030',
        z='#5a1a1a',
        E='#ff3030',
        a='#3a3a44',
        A='#24242c',
        W='#6a6a78',
        t='#1c1a22',
        T='#100e14',
        c='#8a1a1a',
        C='#5a1010',
        b='#141216',
        v='#0e0e14',
        L='#ff3040'),
    rare=dict(
        t='#5a1420',
        T='#3a0c14',
        r='#6a1018',
        R='#440a10',
        a='#2a2a2e',
        A='#18181c',
        W='#c8a040',
        c='#c8a040',
        C='#8a6a20',
        L='#b060ff'),
    name='SITH WARRIOR')
