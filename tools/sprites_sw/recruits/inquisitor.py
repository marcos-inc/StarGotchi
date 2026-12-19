"""INQUISITOR (Mustafar, stage 3): an inquisitor: face markings, black armour, a double red blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='ZABRAK_INK', outfit='armor', weapon='dsaber',
    gear=['collar'],
    colors=dict(
        s='#d89a68',
        S='#a86e44',
        z='#6a3a20',
        x='#3a1a14',
        a='#3a3a44',
        A='#26262e',
        W='#5c5c6c',
        t='#1e1e26',
        T='#121218',
        c='#8a1a1a',
        C='#5a1010',
        b='#121216',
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
    name='INQUISITOR')
