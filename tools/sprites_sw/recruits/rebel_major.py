"""REBEL MAJOR (Hoth, stage 3): a rebel major: beret, greying beard, olive fatigues.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='HUMAN_BERET', outfit='uniform', weapon='pistol',
    gear=['rank', 'bandolier'],
    colors=dict(
        s='#f0c8a0',
        S='#c89870',
        z='#9a5a40',
        h='#9a8a7a',
        H='#6a5e52',
        t='#8a8a5a',
        T='#66663e',
        c='#5a6a3a',
        C='#3e4a28',
        p='#6a6a4a',
        P='#4e4e36',
        b='#3a2a20',
        n='#4a3a2a'),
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
    name='REBEL MAJOR')
