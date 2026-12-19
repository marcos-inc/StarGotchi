"""GRAY JEDI (Korriban, stage 4): between both sides: a grey hood, a pale gold blade.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='XL', head='PUREBLOOD_HOOD', outfit='robe', weapon='saber',
    gear=['tabard'],
    colors=dict(
        s='#c8504a',
        S='#8e3030',
        z='#5a1a1a',
        E='#d8d8e8',
        t='#2a2a30',
        T='#1a1a20',
        r='#6a6a72',
        R='#4a4a52',
        b='#2a2a30',
        L='#f0e070'),
    rare=dict(
        r='#2a2a30',
        R='#18181e',
        t='#c8c8d0',
        T='#9a9aa4',
        L='#e8f8ff'),
    name='GRAY JEDI')
