"""SECURITY OFC (Naboo, stage 2): palace security: a leather cap, a blue tunic, a sidearm.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='M', head='TWILEK_CAP', outfit='uniform', weapon='pistol',
    gear=['pouch'],
    colors=dict(
        s='#78b8d8',
        S='#4e88aa',
        z='#2a4a6a',
        t='#4a6aa0',
        T='#344c78',
        c='#7a5434',
        C='#5a3a20',
        p='#3a3a48',
        P='#2a2a34',
        b='#3a2a20',
        n='#5a3a20'),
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
    name='SECURITY OFC')
