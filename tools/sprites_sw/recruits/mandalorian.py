"""MANDALORIAN (Tatooine, stage 2): the foundling in armour: a crested clan helm with a V visor and a rust cape.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='M', head='MANDO', outfit='armor', weapon='pistol',
    gear=['cape'],
    colors=dict(
        s='#6aa860',
        S='#46784a',
        z='#2a4a2a',
        a='#8a9a7a',
        A='#5e6c52',
        W='#b8c4a8',
        t='#4a4038',
        T='#342c26',
        c='#a05a30',
        C='#7a4020',
        v='#14161e',
        V='#8ad0ff',
        b='#2a2420'),
    rare=dict(
        a='#e0b840',
        A='#a88420',
        W='#fff0a0',
        c='#1e1e24',
        C='#0e0e12',
        t='#2a2a30',
        T='#18181c'),
    name='MANDALORIAN')
