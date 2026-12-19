"""ACOLYTE (Korriban, stage 2): an acolyte in academy black with a red sash.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='M', head='PUREBLOOD', outfit='tunic', weapon='saber',
    gear=['sash'],
    colors=dict(
        s='#c8504a',
        S='#8e3030',
        z='#5a1a1a',
        E='#ffd040',
        t='#2e2a34',
        T='#1c1a22',
        c='#a02a2a',
        C='#701a1a',
        p='#26222a',
        P='#18161c',
        b='#141216',
        n='#141216',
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
    name='ACOLYTE')
