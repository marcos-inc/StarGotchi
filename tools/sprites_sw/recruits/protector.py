"""PROTECTOR (Tatooine, stage 3): polished silver armour and a blue cape.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='MANDO', outfit='armor', weapon='rifle',
    gear=['cape'],
    colors=dict(
        s='#6aa860',
        S='#46784a',
        z='#2a4a2a',
        a='#d0d4dc',
        A='#9098a8',
        W='#ffffff',
        t='#3a3e4a',
        T='#262a34',
        c='#3a5aa0',
        C='#28407a',
        v='#14161e',
        b='#2a2a30'),
    rare=dict(
        a='#e0b840',
        A='#a88420',
        W='#fff0a0',
        c='#1e1e24',
        C='#0e0e12',
        t='#2a2a30',
        T='#18181c'),
    name='PROTECTOR')
