"""PALACE PAGE (Naboo, stage 1): a Twi'lek page in palace purple with a datapad.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='S', head='TWILEK_BAND', outfit='tunic', weapon='pad',
    gear=[],
    colors=dict(
        s='#78b8d8',
        S='#4e88aa',
        z='#2a4a6a',
        t='#7a4a9a',
        T='#583470',
        c='#e8c040',
        C='#b89020',
        p='#4a3a5a',
        P='#342844',
        b='#3a2a30',
        n='#e8c040',
        y='#fff0a0'),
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
    name='PALACE PAGE')
