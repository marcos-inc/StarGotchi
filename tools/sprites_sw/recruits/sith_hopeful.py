"""SITH HOPEFUL (Korriban, stage 1): a Sith pureblood child at the academy gate, a training knife.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='S', head='PUREBLOOD', outfit='wrap', weapon='knife',
    gear=[],
    colors=dict(
        s='#c8504a',
        S='#8e3030',
        z='#5a1a1a',
        E='#ffd040',
        t='#4a4450',
        T='#2e2a34',
        c='#8a2a2a',
        p='#3a3640',
        P='#26222a',
        b='#1e1a20',
        n='#2a2228'),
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
    name='SITH HOPEFUL')
