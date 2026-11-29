# Edit settings for the story: In This Town, Everyone Hated Me for No Reason
EXTRA = {'t_end': .8, 't_suspend': .45, 't_forwhat': .3, 't_suspicious': .3, 't_won': .7, 't_run': .35, 't_cops': .35, 't_except': .2}
def config(L, S0):
    Y = 165
    CARDS = {
        't_hook': [("EVERYONE HATED ME", "#ff5050", .15, 9, 100, Y)],
        't_cops': [("POLICE!", "#ff5050", .35, 9, 120, Y)],
        't_money': [("+ $100", "#7dff8a", .45, 9, 130, Y)],
        't_kidnap': [("KIDNAPPER?!", "#ff5050", .65, 9, 110, Y)],
        't_suspend': [("SUSPENDED", "#ff5050", .05, 9, 150, Y)],
        't_suspicious': [("BEING SUSPICIOUS", "#ffd34d", .05, 9, 100, Y)],
        't_locked': [("LOCKED OUT", "#ff5050", .9, 9, 130, Y)],
        't_chat': [("GROUP CHAT", "#7dd3ff", .1, 9, 110, Y), ("new message: avoid him", "#ffffff", .5, 9, 56, 270)],
        't_taxes': [("TAXES", "#ffd34d", .1, 9, 140, Y)],
        't_sign': [("TAXES +500%", "#ff5050", 1.9, 9, 130, Y)],
        't_won': [("NEW MAYOR!", "#ffd34d", .05, 9, 140, Y)],
        't_lower': [("TAXES -50%", "#7dff8a", .3, 9, 130, Y)],
        't_except': [("EXCEPT HIS", "#ff5050", .5, 9, 110, Y)],
        't_end': [("WOULD YOU?", "#ffd34d", .1, 9, 120, Y)],
    }
    EMPH = {"hated": "#ff5050", "police.": "#ff5050", "hundred": "#7dff8a", "dollars.": "#7dff8a", "kidnapped": "#ff5050", "stole": "#ff5050",
            "nice.": "#ffd34d", "suspended.": "#ff5050", "suspicious.": "#ffd34d", "locked": "#ff5050", "chat": "#7dd3ff", "mayor.": "#ffd34d",
            "taxes.": "#ffd34d", "it's": "#ffd34d", "me.": "#ffd34d", "five": "#ff5050", "hundred": "#ff5050", "percent.": "#ff5050", "twin.": "#ffd34d",
            "twin": "#ffd34d", "won.": "#7dff8a", "taxes.": "#7dff8a", "brother's.": "#ff5050", "him.": "#ff5050", "mayor": "#ffd34d", "Honest.": "#ffd34d"}
    SFX = [("Steps1", S0('t_arrive'), .6), ("Click1", S0('t_bag'), .5), ("Sting1", S0('t_cops') + .1, .8), ("Win1", S0('t_money') + .45, .6),
           ("Spotted1", S0('t_kidnap') + .6, .8), ("Crash1", S0('t_suspend') + .05, .8), ("Metal1", S0('t_suspicious'), .5), ("DoorLatch1", S0('t_locked') + .9, 1.0),
           ("Click1", S0('t_chat') + .1, .8), ("Click1", S0('t_chat') + .5, .7), ("Sting1", S0('t_taxes') + .1, .8), ("Jumpscare1", S0('t_photo') + .2, .6),
           ("Glimpse1", S0('t_twin'), .8), ("Win1", S0('t_won') + .05, 1.0), ("Win1", S0('t_lower') + .3, .8), ("Sting1", S0('t_except') + .1, .8)]
    duck = "0.10"
    return dict(hud=[], cards=CARDS, emph=EMPH, sfx=SFX, duck=duck, meow=[], music_start=8,
                grade={'t_hook': "eq=contrast=1.08:saturation=1.1"})
