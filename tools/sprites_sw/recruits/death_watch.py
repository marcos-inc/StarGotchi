"""DEATH WATCH (Tatooine, stage 3): blue-grey armour, a jetpack, a carbine.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='MANDO', outfit='armor', weapon='rifle',
    gear=['jetpack'],
    colors=dict(
        s='#6aa860',
        S='#46784a',
        z='#2a4a2a',
        a='#4a6a9a',
        A='#33496e',
        W='#8aa8d0',
        t='#2a2a32',
        T='#1a1a20',
        c='#c03030',
        C='#8a1a1a',
        v='#0e0e14',
        b='#1a1a20'),
    rare=dict(
        a='#3a3a40',
        A='#24242a',
        W='#c03030',
        t='#5a1a1a',
        T='#3a1010'),
    name='DEATH WATCH')
