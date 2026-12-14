"""Usage: python tools/school_review.py before ICE, then after ICE."""
import sys
import fire_review as review

SCHOOLS = {
    'ICE': ('bang','FROST FROSTLANCE PERMAFROST GLACIER_BREAK'),
    'STORM': ('loi','Q DRAGON THUNDERCLAP STORM_CAGE THUNDER_ROOT PLASMA_RIFT'),
    'WATER': ('thuy','TIDAL KRAKEN LEVIATHAN VOID_TORRENT STEAM_DRAGON'),
    'WIND': ('phong','TEMPEST GALE_REAPERS'),
    'EARTH': ('tho','QUAKE GROUNDBREAK STONE_TITAN GLACIER_BREAK'),
    'LIGHT': ('quang','LOTUS HOLYSMITE SOLAR_FLARE ECLIPSE_DIVE PRISM_CATASTROPHE'),
    'DARK': ('am','R GRAVITY CHAINS ECLIPSE SHADOWRIFT UMBRAL_GRASP ECLIPSE_DIVE VOID_TORRENT'),
}


def select(school):
    name, others = SCHOOLS[school]
    review.KEYS = [f'{school}_{i:02}' for i in range(1,28)]+others.split()
    review.TITLE = review.tr.room_book.SCHOOLS[school][0].upper()
    review.OUT = review.ROOT/'review/vfx'/name
    review.CACHE = review.ROOT/'review/original'/name
    review.CACHE.mkdir(exist_ok=True,parents=True)


if __name__=='__main__':
    for school in sys.argv[2:] or SCHOOLS:
        select(school)
        review.run(sys.argv[1],review.KEYS)
        if sys.argv[1]=='after': review.board()
