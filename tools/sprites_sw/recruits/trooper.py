"""TROOPER (Hoth, stage 2): a snow trooper: padded helmet, goggles, a parka with a fur hood.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='M', head='HUMAN_SNOW', outfit='parka', weapon='rifle',
    gear=[],
    colors=dict(
        s='#f0c8a0',
        S='#c89870',
        z='#9a5a40',
        h='#8a5a30',
        H='#5e3c20',
        a='#e8e8ec',
        A='#b0b4bc',
        W='#ffffff',
        v='#3a4a5a',
        V='#a0e0ff',
        t='#d8dce2',
        T='#a8acb8',
        c='#c8b090',
        C='#9a8460',
        p='#7a7c84',
        P='#5a5c64',
        b='#3a3a40',
        n='#5a4a3a'),
    rare=dict(
        t='#3a3e46',
        T='#262a30',
        c='#2a2e36',
        C='#1a1c22',
        p='#30343c',
        P='#202328',
        a='#4a4e58',
        A='#30343c',
        W='#8a90a0'),
    name='TROOPER')
