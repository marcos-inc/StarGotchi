"""IMP OFFICER (Hoth, stage 3): an officer of the dark side's fleet: a navy peaked cap and tunic, a rank bar, tall boots.

Original pixel art drawn with the recruit kit (recruit_kit.py); nothing traced.
"""
from recruit_kit import figure, ACTIONS  # noqa: F401 (build.py reads ACTIONS)

ART = figure(
    size='L', head='HUMAN_PEAKED', outfit='uniform', weapon='pistol',
    gear=['rank', 'boots_tall'],
    colors=dict(
        s='#f0c8a0',
        S='#c89870',
        z='#9a5a40',
        h='#3a2a20',
        H='#24180e',
        c='#3a4458',
        C='#262e3e',
        t='#3a4458',
        T='#262e3e',
        n='#1a1a1e',
        b='#16161a',
        B='#2a2a30',
        p='#3a4458',
        P='#262e3e',
        y='#c8c8d0',
        V='#3a7aff'),
    rare=dict(
        c='#e8e8ec',
        C='#b8bcc8',
        t='#e8e8ec',
        T='#b8bcc8',
        p='#e8e8ec',
        P='#b8bcc8',
        y='#e8c040'),
    name='IMP OFFICER')
