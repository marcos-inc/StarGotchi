"""GRAND INQUIS (Mustafar, stage 4): the Grand Inquisitor: pale, lit eyes, a cape, a blade burning orange.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='XL', head='ZABRAK_PALE', outfit='armor', weapon='dsaber',
    gear=['collar', 'cape'],
    colors=dict(
        s='#c8c0b8',
        S='#948a84',
        z='#6a3a20',
        x='#3a1a14',
        E='#ffb030',
        a='#2a2a32',
        A='#1a1a20',
        W='#4e4e5c',
        t='#16161c',
        T='#0e0e12',
        c='#6a1010',
        C='#440a0a',
        b='#0e0e12',
        L='#ff6020'),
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
    name='GRAND INQUIS')
