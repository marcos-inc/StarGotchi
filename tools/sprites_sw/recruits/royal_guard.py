"""ROYAL GUARD (Naboo, stage 3): crimson armour, a crested helm, a ceremonial pike.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='TWILEK_HELM', outfit='armor', weapon='pike',
    gear=['cape'],
    colors=dict(
        s='#78b8d8',
        S='#4e88aa',
        z='#2a4a6a',
        a='#c03030',
        A='#8a1c1c',
        W='#f07060',
        t='#5a1a1a',
        T='#3a1010',
        c='#a02020',
        C='#701414',
        b='#2a1414',
        n='#3a1a1a'),
    rare=dict(
        t='#f4f0e4',
        T='#d0c8b0',
        r='#f0ece0',
        R='#c8c0a8',
        a='#f0f0f4',
        A='#b8bcc8',
        W='#ffffff',
        c='#e8c040',
        C='#b89020',
        p='#d8d0bc',
        P='#b0a890'),
    name='ROYAL GUARD')
